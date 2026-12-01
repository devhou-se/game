#!/usr/bin/env python3
"""generate_houses.py — a generic interior for every house in a town (issue #208).

The konbini recipe (tools/generate_konbinis.py), for homes: it finds a town's
HOUSES in the town's map data, builds one small interior room per house from a
layout rule, opens the house's front door (collider off, a hidden transporter
on the door cell, replaced in place) and wires the way back out to the
pavement cell in front of it. A re-run on an unchanged world is a no-op.
A house that is no longer on the town's map loses its room, the room's
tiled/*.tmj and its old door on the next run (roomgen.drop_stale, issue #243).
A room is keyed by its kind, its town and its front's first door cell
(`House<Town>_<x>_<y>`, key_of, issue #487), so the room that goes is the gone
house's own and no other room is renamed; only the number in a display name
follows the town's door order.

WHAT COUNTS AS A HOUSE (roomgen.HOUSE_DOORS):
  * the three townhouse prefabs house-blue / house-red / house-black, found by
    their ground floor (`building-entrance-1/2/3`), door in the middle;
  * the machiya (machiya-black / -red / -blue), door in the middle of its front.
and of those, NOT:
  * a house whose door already leads somewhere else - the station houses, the
    Izakaya in Market ("in use");
  * a house with a shop sign at its front (SHOP_SIGNS: the ramen nobori of
    Asahikawa's ramen alley) - that is a shop, and wants its own interior.
Never a house: 7-Elevens, the discount store, high-rises and apartment
blocks, shrine halls, pagodas, temple halls, landmark buildings, stations.

A house is SKIPPED, and stays sealed, rather than anything else being moved:
  * when the cell in front of its door cannot be stood on or walked to;
  * when an NPC's base or dated position (any content date) is on the door
    or on the cell in front of it;
  * when a blog landmark's stand cell (blog_to_npc.find_spots) is.
The run prints every house it skipped and why.

THE INTERIOR is one lit room floating in the void, like a konbini's: a
two-row back wall (plaster, shoji, fusuma, a window, the tokonoma alcove with
its scroll), six rows of floor, and a genkan sticking out below it - shoes,
the shoe cupboard, and the mat you leave by. Four layouts (LAYOUTS): the
kotatsu room, the quiet futon room, the farmhouse with its sunken hearth, and
the one-room flat with a bed. Each is mirrored or not and takes one of two
tatami, two plasters and two sets of cloth, all from the house's own position
(md5 of town + door), so a re-run rebuilds the same home; the layout is the
one its nearest neighbours do not have (pick_layouts). Nobody lives in them
and nothing is sold: `interior` (so the blog pipeline never offers them),
`shopEnabled: false`, and one flavour line when you bump the kotatsu, the
hearth, the stove, the television or the bookshelf (src/utils/Interactions.js).

A SECOND KIND OF BUILDING, THE TOWER (issue #216, `--lobbies`): every
high-rise, office tower and block of flats (roomgen.TOWER_DOORS: the
highrise-yellow / -blue / -glass / -apartment and midrise-apartment sprites)
gets a door into a `Lobby<Town>_<x>_<y>` room, found, skipped, sealed
and re-run by the same code as a house (KINDS). A tower with a pair of doors
(the glass tower) opens each door that passes the rules, and is skipped only
when none does. Landmark towers (Tokyo Tower, the TV tower, Fukuoka Tower,
castles) are not towers here: each gets an interior of its own
(tools/shopfronts.py), but for San Franbourne's pyramid, which is an office
block (issue #502); and neither is a block whose
ground floor is a store (STOREFRONTS: Sendai's flats, with the town's
7-Eleven standing across their door) - it is in use, entered through the
store. THE LOBBY is one design,
identical everywhere for now (LOBBY): a stone-panelled back wall with two
lifts and the building directory, eleven by six cells of polished floor, the
reception desk, a sofa either side of a glass table, a palm in each corner,
and the entrance mat below the middle of the floor. A bump on the directory
or on a lift says one line. A receptionist stands behind the desk (RECEPTIONIST, issue #468).

AN OFFICE FLOOR (issues #463, #464 and #551, build_office) is up every tower,
built with its lobby: `Office<Town>_<x>_<y>` above `Lobby<Town>_<x>_<y>`, marked
`office: {host, lobby, floor: 2}`. An open-plan floor of timber boards, OW x OH,
wider than the lobby's: the lobby's panelling round the lift, then five panes
of one view of the towers across the avenue; a beer fridge, a kitchenette, a
water cooler and a ping-pong table by the lift; two benches of five desks with
a computer on each and an office chair in front of every desk (a seat), facing
the glass; a lounge on a rug, the lobby's sofas and table and two beanbags;
and a lift on the back wall that is the only way in and out (OFFICE). The
cooler pours the konbini's cup of water and the fridge, the kitchenette, the
panes and the table each say a line (Interactions.js, room: 'office'). It is
the same shaft as the lobby's left-hand lift (LOBBY['up']), at OX + lift,
which is walked into the same way: each threshold leads to the cell beside
the lift on the other floor (lift_exit). The lobby's other lift, on
the street door's column, stays solid: it is the job's. `--office` builds one
floor in memory.

A THIRD KIND, THE SHOP (issue #219, `--shops`): a shopfront in
roomgen.SHOP_DOORS (Tanukikoji's souvenir shop, crab shop and drugstore, Susukino's
karaoke bar, seven in Asahikawa (the ramen alley's three, issue #524), Kyu-Karuizawa Ginza's three, Osaka's crab
house, kushikatsu counter, stand bar, ramen shop, shooting gallery, okonomiyaki house, shogi parlour, gyoza izakaya, retro arcade,
Kanazawa's four Higashi Chaya teahouses and its whisky bar, Asakusa's two Nakamise stall halls, Sendai's Zuihoden, Shirakawa-go's big gassho farmhouse by the bridge, Himeji Castle's keep, San Franbourne's
arts centre, Asahikawa Station's hall (issue #502) and Toyama's port observation tower, Glass Art Museum (issue #516) and black-ramen shop (issue #524), Nara's Great Buddha Hall (issue #522), Sapporo's Akarenga and Clock Tower (issue #518),
Hikone's keep on Lake Biwa (issue #523), Tsutenkaku (issue #519) and Tokyo Tower (issue #500)) gets a
door into a `Shop<Town>_<x>_<y>` room, by the same rules. THE SHOP FLOOR is
one of a few layouts. SHOP, for most: a white back wall with posters, shelves
against it, seven by five cells of floor, a counter with a till, a plant in
each front corner and the mat below the middle. RAMEN, for a ramen shop
(SHOP_LAYOUTS, issues #367, #441 and #443), is a ramen bar: the Izakaya's wall
with the kitchen pass under its noren, the range and prep table, the counter
and stools of generate_ramen_bar_art.py, a home's fridge, the Izakaya's casks
and the crab shop's tile, a counter reached only from a stool, so you order
sitting down.
SHOP reuses the konbini's furniture. A layout may bring
its own floor, wall and furniture (`ground`, `back`, `kit`, issue #371):
OMIYAGE, Tanukikoji's souvenir shop, on boards under a plaster-and-timber
wall, with racks of boxed sweets, a counter, crates and gift boxes; DRUGSTORE,
Tanukikoji's drugstore, on pale tile, a dispensary cabinet under its sign,
drinks and first-aid shelves, a pharmacy counter and sale baskets; CRAB,
Tanukikoji's crab shop (issue #370), on pale steel tile under a tiled wall and a
かに noren, with crab tanks, an ice display, a seafood counter that is the till,
and crates (the tanks and the ice say a line); NAKAMISE, Asakusa's two Nakamise stall halls (issue #479), the
same floor plan on stone flags under a vermilion-and-plaster wall and a 仲見世 sign, a stall of fans and masks
and one of lucky cats, a counter with a cake mould that is the till, and jars of rice crackers (the stalls and
the jars say a line); OKONOMIYAKI, Osaka's okonomiyaki house
(issue #472), on boards, the cook's side shut behind a counter the width of the room with an iron teppan
in it and three stools at the teppan, the customer's side open; GALLERY, Shinsekai's shooting
gallery (issue #474), on boards under a mint-boarded wall hung with paper
targets, a shelf of prizes and a rifle rack, two rows of lane, a counter (the
till) across the room open at the keeper's east end, crates by the door (the
targets, the prizes, the rack and the crates say a line); SHOGI, Shinsekai's shogi parlour (issue #473), on
tatami under a plaster-and-post wall hung with name tags and a framed 王将, three low boards with a home's
cushion either side of each (`flat`: laid on the floor and walked over), the keeper's desk (the till) and a
shelf of boards at the back, boards inside the door; IZAKAYA, Shinsekai's gyoza
izakaya (issue #471), on the Izakaya's boards, a counter the width of the room
with five stools at it and a grill, a shelf and a 餃子 noren behind it; WHISKY, Kanazawa's whisky bar (issue #477), on the
Izakaya's boards under a dark green panelled wall, a back-bar of bottles against it, the counter (the till) in
front of it open at its east end, five stools that are seats, three casks that say a line, two brass lamps
`hung` over the bar, and the room `lanternLight` (`flags`): at night it dims and the lamps glow; BOOKS,
Heiwa-dori's bookshop in Asahikawa (issue #478), on a sage carpet under a back wall that is itself the
bookshelves, with two free-standing stacks, a reading table and its stool, the till counter and a box of
paperbacks (the shelves, the table and the box say a line); FOYER, San Franbourne's arts centre (issue #502), the lobby's floor
with a red carpet up the middle under a plum wall with the box office, the theatre's doors and two posters (they say a
line), a rope for the queue, a sofa and two palms, and nothing sold (`sells=False`); AKARENGA, Sapporo's old
government hall (issue #518), a history hall on a home's boards under plaster over red brick, a red runner up
the middle to a roped-off stair (furniture, not a way up), two portraits, a case with an old map and a model of
the hall under glass, and nothing sold; TOKEIDAI, Sapporo's Clock Tower (issue #518), the clock's hall under
white weatherboards and a green wainscot, the movement behind glass, a window onto the pendulum, two exhibit
boards and four of the station's benches from behind (seats), and nothing sold; and Kyu-Karuizawa Ginza's three
(issue #562), each the inside of its own front, drawn by generate_karuizawa_art.py: BOULANGERIE, the bakery, on
terracotta under the half-timbering, the baker on closed boards behind a pastry case (the till) with the wall of
loaves behind them, a brick oven under the chimney, a table of baskets and a stand of trays (the oven, the
baskets and the trays say a line); JAMSHOP, the jam and souvenir shop, on boards under a back wall that is shelves
of jars, a tasting table, the counter, a rack of postcards and a crate of apples (the jars, the table, the
postcards and the apples say a line); LOUNGE, the cocktail lounge, a stone fireplace with two armchairs (seats)
and a low table on a rug, a short bar (the till) before a back-bar of bottles, two stools, two casks, two lanterns
`hung` over the bar and the room `lanternLight` (the fire and the table say a line). The room is
named by what the front sells (SHOP_TYPES: 'Souvenirs · Sapporo'), its shelves
are that type's, and a bump on the counter opens the shop list of that type
(`shopMenu`, a row of Shop.VENUES: a short list of things it sells, or the crab
shop's own seafood). It is not
a store: `shopEnabled: false`, so no stamp, and the shelves are only to look at.
A clerk stands at the counter of the plain floor, the souvenir shop, the crab
shops and the drugstore (the layout's `clerk` cell, who they are SHOP_CLERKS,
issue #466), and of the bookshop and the shooting gallery (issue #528): a staff NPC who only greets; the counter still sells.
Some shopfronts have a room of their own instead (SHOP_BUILDERS), and Kanazawa's teahouses a third kind: Susukino's karaoke bar is BAR (issue #372), a dark
bar on the same floor and door, its `karaoke-in-*` art drawn by generate_house_art.py; Shinsekai's retro arcade is
ARCADE (issue #470), cabinets, crane machines and a prize counter that sell nothing, its `arcade-in-*` art drawn
and Sendai's Zuihoden below; Asahikawa Station's hall is CONCOURSE (issue #502), on the lobby's floor in the station kit: ticket
machines, a gate line that is shut, the 7-Eleven kiosk (which sells), benches and planters, and no train. A front with
a pair of doors records both in its marker (`shop.doors`), so a town rebuild keeps both.
Sendai's Zuihoden is ZUIHODEN (issue #515), a mausoleum's worship room of black lacquer and gold (the
seated statue, the offering box, candles, a case of relics, the armour) that sells nothing, its `zuihoden-in-*` art
drawn there as well.
The castle keeps are one room each (issue #556), built by build_keep from KEEPS, as a pagoda is
(generate_pagodas.py): the hall on its floor and, drawn over its back wall in the same room, the lookout, reached
by a flat stair walked up through the lookout's floor to a hatch, with no door and no fade. Nothing is sold.
Himeji Castle's keep is HIMEJI_KEEP (issue #520), entered by a gate in its stone base: a hall of dark timber under
white plaster (weapon racks on the wall, two suits of armour, a model of the keep) and four windows over the
castle town; its `himeji-keep-in-*` art drawn by generate_house_art.py.
Okayama Castle's keep is KEEP (issue #521), a display floor of black boards and plaster (a rack of spears, the
armour, a gilded roof fish, a palanquin) and four open windows over Korakuen; its `okayama-keep-in-*` art drawn
there too.
Toyama's two landmarks (issue #516) sell nothing and have rooms of their own too, their `toyama-museum-in-*` and
`toyama-tower-in-*` art drawn by generate_hokuriku_art.py: MUSEUM, the Glass Art Museum, a gallery on the
lobby's floor under cedar louvres, with a boat of glass floats, glass reeds, two works on plinths, a
reception desk and a sofa (its pair of doors both kept: the marker lists them, `doors`); TOWER, the port
tower's small lobby, whose lift on the back wall goes up to LOOKOUT, a room that is all window over the
port and the Tateyama range, its lift down a sill in its front edge. A builder is handed the room's key
and may return the rooms up from it (`Lookout<Town>_<x>_<y>`, marked `{host, of, type}`): reached from that
room only, never from the town.
Hikone's keep on Lake Biwa (issue #523), opened by a pair of doors in a gate in its stone base, is HIKONE, a keep
of one room as the others, its `biwa-keep-in-*` art drawn by generate_lakebiwa_art.py: a small hall on the shop
floor's width, bare boards under white plaster and a bent beam, the Ii clan's red armour, their banner, a gun port,
and up its steep stair three bell windows over the lake.
Shirakawa-go's big gassho farmhouse by the bridge is GASSHO (issue #517), a farmhouse museum on a home's boards
round a home's sunken hearth, farm tools and a straw raincoat on a wall of earth, a roped-off ladder under the
loft's hatch (furniture, not a stair), silkworm trays and rice bales, that sells nothing, its `gassho-in-*` art
drawn by generate_hokuriku_art.py. A front that is skipped takes no number in its room's name.
Two towers have a lift lobby (build_tower_lobby, a layout each in TOWER_LOBBIES), whose lift on the back wall
tools/generate_tower_deck.py opens into the tower's deck: Tsutenkaku's (issue #519, TOWER_LOBBY) sells nothing, and
Tokyo Tower's Foot Town (issue #500, FOOT_TOWN) has two walls of tower souvenirs either side of the lift and a gift
counter that sells the souvenirs list; both take the street door's two leaves under the lift.
Nara's Great Buddha Hall is DAIBUTSUDEN (issue #522), on the lobby's floor under a back wall three rows deep of
white plaster between timber posts: the Great Buddha, one 5x4 sprite whose last row, his dais on its stone
platform, lies on the first floor row, an offering box and an incense burner (the temple's rules), four great
pillars, one with the hole through its foot; it sells nothing, its `daibutsuden-in-*` art drawn by
generate_house_art.py, and its pair of doors at the head of the steps both kept (`doors`).
Kanazawa's teahouses are CHAYA (issue #475): a tatami room with a low table, cushions, a hearth and a gold
screen, in two dresses (`chaya-gunjo`, `chaya-bengara`), the home kit with seven `chaya-in-*` pieces of its own.
Which layout a front gets is its row in tools/shopfronts.py (FRONTS, issue #453), which also says why
every other front stays shut; SHOP_LAYOUTS and SHOP_BUILDERS are keyed by that row's layout key.

Art: tools/extract_house_interior.py (floorboards, a house plant) and
tools/generate_house_art.py (everything else, the lobby's too; the ramen bars' kit is
tools/generate_ramen_bar_art.py's). Run them first.

Run from gamev2/:
    python3 tools/generate_houses.py Asahikawa [<Town> ...]   # build / rebuild those towns' houses
    python3 tools/generate_houses.py --lobbies Osaka [...]    # build / rebuild those towns' tower lobbies and office floors
    python3 tools/generate_houses.py --shops Sapporo [...]    # build / rebuild those towns' shop floors
    python3 tools/generate_houses.py                          # rebuild every town's houses, lobbies and shops that has them
    python3 tools/generate_houses.py --dry-run [--lobbies | --shops] <Town> ...   # say what would be built; write nothing
    python3 tools/generate_houses.py --variants               # every house layout as JSON, nothing written
    python3 tools/generate_houses.py --office                 # one tower's office floor as JSON, nothing written
    python3 tools/generate_houses.py --help                   # this text; nothing is run (an unknown option is an error)
Then:   python3 tools/config_to_tiled.py <each House / Lobby / Office room + the towns>
        node tools/play.js lint <each House / Lobby / Office room + the towns>
(.agent-queue/items/houses_apply.sh <Town> ... and lobbies_apply.sh <Town> ... do all of it.)
"""
import json
import sys

import interiors
import roomgen as rg
import shopfronts
from interiors import Interior

SHOP_SIGNS = ('ramen-banner_0_0',)      # a house with one of these at its front is a shop
STOREFRONTS = ('seven-eleven_0_0',)     # a tower with one of these standing across its door is that store's block
ROOM_W, ROOM_H = 20, 15                 # engine / camera minimum; the home floats inside
FW, FH = 9, 6                           # the floor, in cells
FX, FY = (ROOM_W - FW) // 2, 4          # its top-left cell; the wall is the two rows above

# Each layout: the back wall (one character per column), the floor (FH rows of
# FW), the columns of bare boards, and the genkan's middle column.
#   wall:  p plaster   s shoji   u fusuma   n window   Aa the tokonoma (2 wide)
#   against the wall, on the first floor row (they stand over the wall's lower half):
#          D tansu   S bookshelf   V television   R fridge   Cc the kitchen (2 wide)
#   floor: . free   z a cushion (flat, walked over)   Kk kotatsu (2x2)   Ii the hearth (2x2)
#          Tt low table (2x1)   Ff futon (1x2)   Bb bed (1x2)   H stove   L lamp   P plant
LAYOUTS = {
    'kotatsu': dict(                    # the winter living room: everyone under one quilt, facing the television
        wall='Aasspnppp',
        floor=['....VHCcR',
               'L.zz.....',
               '.zKkz....',
               '.zkkz.FF.',
               '..zz..ff.',
               '........P'],
        boards=[(6, 0, 8, 1)], genkan=4),
    'futon': dict(                      # the quiet room: beds laid out by the closet, tea at the low table
        wall='uusAapppp',
        floor=['.....SCcR',
               'FF.......',
               'ff.zTtz..',
               '....zz..L',
               'H.......P',
               '.........'],
        boards=[(6, 0, 8, 1)], genkan=5),
    'flat': dict(                       # the one-room flat: a bed on the boards, a tatami corner to sit in
        wall='pppnpsAap',
        floor=['CcR.V...S',
               '.........',
               'B..zTtz..',
               'b...zz..L',
               'P........',
               '.........'],
        boards=[(0, 0, 2, 5), (3, 0, 8, 0)], genkan=5),
    'hearth': dict(                     # the farmhouse: boards round the sunken hearth, a tatami room beside it
        wall='ppnppAass',
        floor=['Cc.SD...L',
               '..z.....F',
               'zIiz....f',
               '.iiz..z..',
               '.z......P',
               '.........'],
        boards=[(0, 0, 4, 5)], genkan=4),
}
LAYOUT_NAMES = list(LAYOUTS)

# Things one home has besides its layout's: room key -> [(sprite key, floor column, width)], stood against
# the back wall on the first floor row, in the room's own (mirrored or not) floor columns. The player's home
# in San Franbourne has the souvenir shelf of the progression's ending (#564, src/Souvenirs.js): in front of
# the shoji, bumped from the cushions below it.
EXTRAS = {'HouseSanFranbourne_4_45': [('home-souvenir-shelf_0_0', 2, 2)]}

# character -> (sprite key or a name looked up in the house's cloth, w, h)
FURNITURE = {'K': ('kotatsu', 2, 2), 'I': ('home-irori_0_0', 2, 2), 'T': ('home-table_0_0', 2, 1),
             'F': ('futon', 1, 2), 'B': ('home-bed_0_0', 1, 2), 'H': ('home-stove_0_0', 1, 1),
             'L': ('home-andon_0_0', 1, 1), 'P': ('home-plant_0_0', 1, 1)}
AT_WALL = {'D': ('home-tansu_0_0', 1), 'S': ('home-bookshelf_0_0', 1), 'V': ('home-tv_0_0', 1),
           'R': ('home-fridge_0_0', 1), 'C': ('home-kitchen_0_0', 2)}
WALLS = {'s': 'home-wall-shoji_0_0', 'u': 'home-wall-fusuma_0_0'}
CLOTH = [dict(kotatsu='home-kotatsu-red_0_0', futon='home-futon-blue_0_0',
              cushions=['home-zabuton-indigo_0_0', 'home-zabuton-red_0_0', 'home-zabuton-green_0_0']),
         dict(kotatsu='home-kotatsu-indigo_0_0', futon='home-futon-rose_0_0',
              cushions=['home-zabuton-red_0_0', 'home-zabuton-green_0_0', 'home-zabuton-indigo_0_0'])]
TATAMI = ['home-tatami-green', 'home-tatami-gold']
PLASTER = ['sand', 'moss']
# what a bump says something about (Interactions' flavour rules): each layout has at least one
FLAVOUR = ('home-kotatsu', 'home-irori', 'home-stove', 'home-tv', 'home-bookshelf')

# The lobby of a tower (issue #216): one design. Read like a house layout, on
# a floor LW x LH cells:
#   wall:  p panelling   L a lift   D the directory board
#   up:    the floor column of the lift that is walked into, up to the office floor; the other
#          lift, on the street door's column, is the job's (Career.js) and solid
#   floor: . free   P a palm   Rrr the reception desk (3x1)   Ss a sofa   Bb a sofa seen from
#          behind   Tt the glass table between them (2x1 each)
LW, LH = 11, 6
LX, LY = (ROOM_W - LW) // 2, 4
LOBBY = dict(wall='ppLppLppDpp',
             floor=['P.........P',
                    '...........',
                    '.Rrr...Ss..',
                    '.......Tt..',
                    '.......Bb..',
                    'P.........P'],
             door=5, up=2)
LOBBY_WALL = {'p': ('lobby-wall_0_0', 1), 'L': ('lobby-lift_0_0', 1), 'D': ('lobby-directory_0_0', 1)}
LOBBY_FURNITURE = {'P': ('lobby-plant_0_0', 1), 'R': ('lobby-desk_0_0', 3), 'S': ('lobby-sofa_0_0', 2),
                   'B': ('lobby-sofa-back_0_0', 2), 'T': ('lobby-table_0_0', 2)}
LOBBY_FLAVOUR = ('lobby-directory', 'lobby-lift')
# who stands behind the desk (issue #468): staff, not the cast (#492), on the floor cell behind its middle,
# so the player still walks up to the desk from the row in front of it
# A bump on the receptionist or the desk is one thing (issue #540): a line, and the desk's choice of jobs
RECEPTIONIST = dict(name='Receptionist', sprite='sam', at=(2, 1),
                    dialogue=['Welcome in! Looking for work?',
                              'Three teams are hiring. Take your pick.'])

# An office floor up a tower (issues #463, #551), reached by its lift only: an open-plan floor OW x OH, wider than
# the lobby's, whose lift is the lobby's shaft (OX + lift is the lobby's LX + up, on the same row). Read like the
# lobby:
#   wall:  p panelling   L the lift (put by build_office: its lower row is the way out)   W a window, two cells
#          wide (the n-th W is pane n of openplan-window)   w the right half of a window (nothing placed)
#   floor: . free   on row 0 against the wall, standing over its lower row: F the beer fridge   Kk the kitchenette
#          (2 wide); on the floor: C the water cooler   Nnn the ping-pong table (3x2: n also on the row below)
#          D a desk with its computer   c an office chair (a seat, src/utils/Seats.js) in front of the desk above it,
#          facing it   P a palm   Ss a sofa   Bb a sofa seen from behind   Tt the glass table between them
#          G H a beanbag west and east of the table (seats)
#   rug:   the rug under the lounge: its floor column, row, cells wide and rows tall
# Every desk has its chair on the row below and nothing else beside it, every chair a free cell below it to get on
# from, and no sofa or beanbag touches a desk (Career.computer takes any seat as sat down). Row 0 stays free
# under every pane (the walk along the glass) and either side of the lift.
OW, OH = 16, 7
OFFICE = dict(wall='ppppLpWwWwWwWwWw',
              floor=['FKk.............',
                     '......DDDDDP....',
                     'C.....ccccc..Ss.',
                     '.Nnn........GTtH',
                     '.nnn..DDDDDP.Bb.',
                     '......ccccc.....',
                     'P..............P'],
              lift=4, rug=(12, 2, 4, 3))
OX, OY = LX + LOBBY['up'] - OFFICE['lift'], LY    # (2, 4): the lobby's shaft, the same room column on both floors
OFFICE_WALL = {'p': ('lobby-wall_0_0', 1)}        # and W, the panes, numbered as they come
OFFICE_AT_WALL = {'F': ('openplan-beer-fridge_0_0', 1), 'K': ('home-kitchen_0_0', 2)}
OFFICE_FURNITURE = {'D': ('office-desk-computer_0_0', 1, 1), 'c': ('office-chair_0_0', 1, 1), 'P': ('lobby-plant_0_0', 1, 1),
                    'C': ('office-watercooler_0_0', 1, 1), 'S': ('lobby-sofa_0_0', 2, 1), 'B': ('lobby-sofa-back_0_0', 2, 1),
                    'T': ('lobby-table_0_0', 2, 1), 'G': ('openplan-beanbag-w_0_0', 1, 1), 'H': ('openplan-beanbag-e_0_0', 1, 1),
                    'N': ('openplan-pingpong_0_0', 3, 2)}
OFFICE_FLAVOUR = ('lobby-lift', 'openplan-window', 'openplan-beer-fridge', 'home-kitchen', 'office-watercooler')


def lift_exit(lift):
    """Step out to the right of the lift under plain panelling, so holding north cannot board again."""
    return (LX + lift + 1, LY)


# The walk-in lift serves the same column on both floors. The street mat faces the job lift.
assert LOBBY['wall'][LOBBY['up']] == 'L' and LOBBY['floor'][0][LOBBY['up'] + 1] == '.' and LOBBY['wall'][LOBBY['up'] + 1] == 'p'
assert LOBBY['door'] != LOBBY['up'] and LOBBY['wall'][LOBBY['door']] == 'L'
_lift = OFFICE['lift']
assert OX + _lift == LX + LOBBY['up'] and OY == LY, 'the office lift is not the lobby\'s shaft'
assert OFFICE['wall'][_lift] == 'L' and OFFICE['wall'][_lift - 1] == OFFICE['wall'][_lift + 1] == 'p'
assert OFFICE['floor'][0][_lift - 1:_lift + 2] == '...', 'the office lift is not free to walk to and step out of'
assert all(OFFICE['floor'][0][c] == '.' for c, ch in enumerate(OFFICE['wall']) if ch in 'Ww'), 'the glass is not free to walk along'

# The shop floor behind a shopfront (issue #219): a layout, on a floor SW x SH cells:
#   wall:  w white wall   p a poster on it
#   floor: . free   S a shelf (the type's own, against the wall)   Cc the counter (2x1, the till on its
#          right half)   Bb a length of counter (2x1, no till)   T a stool (a seat: src/utils/Seats.js)   P a plant
#          _ closed floor (a collider, nothing placed)
# A layout may also bring (issue #371) `ground`, key_of(c, r) for the floor; `back`, the wall tile, or key_of(c)
# for one that changes along the wall (issue #478) (the wall is
# as many rows deep as it is tall, and a wall of two rows or more is inside the boundary, issue #441); and `kit`,
# a character -> (sprite, cells wide[, rows tall]) of its own pieces: on `wall` hung on the wall, on `floor` a
# prop, or with rows a tall piece standing on this, its foot cell, its top over the rows above; on `wall`, an
# entry with rows is a length of the wall itself, as deep as it (issue #443); and `flat`
# (issue #473), a character -> sprite laid on the floor and walked over (Over Floor: a cushion); and (issue #477)
# `hung`, (sprite, column, row) of pieces hung from the ceiling (the sprite's top-left floor cell, on Tops,
# nothing solid: a lamp), and `flags`, room flags on top of shopEnabled / shopMenu (lanternLight); and `clerk`
# (issue #466), (column, row, the counter's letters): the free cell the shop's clerk stands on, behind the counter
# (the row above it) or, where the counter stands against the wall, at its end on its row; never in the door's
# column (who they are is the front's row in SHOP_CLERKS); and `sells=False` (issue #502) for a floor where nothing is
# sold: no `shopMenu`, its counters only say a line. A
# lower-case letter only shows the cells a wide piece covers and places nothing.
SW, SH = 7, 5
SX, SY = (ROOM_W - SW) // 2, 5
SHOP = dict(wall='wpwwwpw',
            floor=['SS...SS',
                   '.......',
                   '.Cc....',
                   '.......',
                   'P.....P'],
            door=3, clerk=(2, 1, 'Cc'))
# a ramen bar (issues #367, #441 and #443): a kitchen behind a counter that can only be reached from a stool
RAMEN = dict(wall='wwNnnww',          # the Izakaya's wall, two rows; in the middle the kitchen pass under its noren
             floor=['GgggMmR',     # the kitchen: the range (fryer, noodle boiler, stock pots), the prep table, a fridge
                    '_______',     # the cook's aisle: floor nobody walks
                    'KkkkkkQ',     # the counter (the till), closed by a stack of sake casks
                    'UUUUUU.',     # a stool at every place
                    '.......'],    # the customers' side, open
             door=3, back='izakaya-in-wall_0_0', clerk=(3, 1, 'Kk'), server=(6, 3, 'Kk'),
             ground=lambda c, r: 'crabshop-floor_0_0' if r < 2 else f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
             kit={'N': ('ramenya-in-wall-noren_0_0', 3, 2), 'G': ('ramenya-in-range_0_0', 4, 2),
                  'M': ('ramenya-in-prep_0_0', 2, 2), 'R': ('home-fridge_0_0', 1, 2),
                  'K': ('ramenya-in-counter_0_0', 6), 'Q': ('izakaya-in-casks_0_0', 1, 2),
                  'U': ('ramenya-in-stool_0_0', 1)})
# Tanukikoji's souvenir shop (issue #371): racks of boxed sweets, the counter, crates and gift boxes on boards
OMIYAGE = dict(wall='wwNnnww',
               floor=['Rr...Rr',
                      '.......',
                      '.Kk.XY.',
                      '.......',
                      'Y.....X'],
               door=3, clerk=(2, 1, 'Kk'), ground=lambda c, r: 'home-wood-floor_0_0', back='omiyage-in-wall_0_0',
               kit={'N': ('omiyage-in-sign_0_0', 3), 'R': ('omiyage-in-rack_0_0', 2), 'K': ('omiyage-in-counter_0_0', 2),
                    'X': ('omiyage-in-crates_0_0', 1), 'Y': ('omiyage-in-boxes_0_0', 1)})
# Tanukikoji's drugstore (issue #371): the dispensary behind a pharmacy counter, drinks and first-aid shelves
DRUGSTORE = dict(wall='wwNnnww',
                 floor=['DDMmmAA',
                        '..Kkk..',
                        '.......',
                        '.......',
                        'G.....G'],
                 door=3, clerk=(5, 1, 'Kk'), ground=lambda c, r: f"konbini-floor-{'ab'[(c + r) % 2]}_0_0",
                 kit={'N': ('drugstore-in-sign_0_0', 3), 'D': ('drugstore-in-shelf-drinks_0_0', 1),
                      'A': ('drugstore-in-shelf-aid_0_0', 1), 'M': ('drugstore-in-cabinet_0_0', 3),
                      'K': ('drugstore-in-counter_0_0', 3), 'G': ('drugstore-in-basket_0_0', 1)})
# Tanukikoji's crab shop (issue #370): a tiled wall under a かに noren, a crab tank in each back corner, the
# seafood counter (the till) and an ice display in the middle row, styrofoam crates in the front corners
CRAB = dict(wall='wwNnnww',
            floor=['Vv...Vv',
                   '.......',
                   '.Kk.Ii.',
                   '.......',
                   'X.....X'],
            door=3, clerk=(2, 1, 'Kk'), ground=lambda c, r: 'crabshop-floor_0_0', back='crabshop-wall_0_0',
            kit={'N': ('crabshop-noren_0_0', 3), 'V': ('crabshop-tank_0_0', 2), 'K': ('crabshop-counter_0_0', 2),
                 'I': ('crabshop-ice_0_0', 2), 'X': ('crabshop-crates_0_0', 1)})
# Heiwa-dori's second-hand bookshop in Asahikawa (issue #478): the back wall is the shelves, cornice to skirting,
# two bays alternating; two free-standing stacks, the reading table with a stool at it, the till counter and a
# box of 100-yen paperbacks, on a carpet
BOOKS = dict(wall='wwwwwww',
             floor=['.......',
                    'Aa..Rr.',
                    '....T..',
                    '.Kk..Aa',
                    'X......'],
             door=3, clerk=(0, 3, 'Kk'), ground=lambda c, r: 'bookshop-in-floor_0_0', back=lambda c: f"bookshop-in-wall-{'ab'[c % 2]}_0_0",
             kit={'A': ('bookshop-in-shelf_0_0', 2), 'R': ('bookshop-in-table_0_0', 2), 'K': ('bookshop-in-counter_0_0', 2),
                  'X': ('bookshop-in-pile_0_0', 1), 'T': ('izakaya-stool_0_0', 1)})
# Shinsekai's gyoza izakaya (issue #471): the cook's side shut behind a counter the width of the room - the
# gyoza grill, the back shelf under the menu strips, the way to the kitchen under the 餃子 noren - five stools
# at the counter, and the customer's side open
IZAKAYA = dict(wall='wwMmmNn',
               floor=['GgSss__',
                      'AaBbbAa',
                      '.TTTTT.',
                      '.......',
                      '......X'],
               door=3, back='gyoza-in-wall_0_0', clerk=(5, 0, 'AaBb'),
               ground=lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
               kit={'M': ('gyoza-in-menu_0_0', 3), 'N': ('gyoza-in-noren_0_0', 2), 'G': ('gyoza-in-grill_0_0', 2),
                    'S': ('gyoza-in-shelf_0_0', 3), 'A': ('gyoza-in-counter-a_0_0', 2),
                    'B': ('gyoza-in-counter-b_0_0', 3), 'X': ('osaka-beer-crates_0_0', 1)})
# Osaka's okonomiyaki house (issue #472): the cook's side shut behind a counter the width of the room - a
# dresser either side of the back range, under the sign, the copper hood and the menu plaques - an iron
# teppan in the middle of the counter with three stools at it, and the customer's side open
OKONOMIYAKI = dict(wall='NnHhhMm',
                   floor=['DdRrrDd',
                          'AaGggKk',
                          '..TTT..',
                          '.......',
                          '......X'],
                   door=3, ground=lambda c, r: 'home-wood-floor_0_0', back='okonomiyaki-in-wall_0_0', server=(0, 3, 'AaGgKk'),
                   kit={'N': ('okonomiyaki-in-sign_0_0', 2), 'H': ('okonomiyaki-in-hood_0_0', 3),
                        'M': ('okonomiyaki-in-menu_0_0', 2), 'D': ('okonomiyaki-in-dresser_0_0', 2),
                        'R': ('okonomiyaki-in-range_0_0', 3), 'A': ('okonomiyaki-in-counter-sauce_0_0', 2),
                        'G': ('okonomiyaki-in-counter-teppan_0_0', 3), 'K': ('okonomiyaki-in-counter-till_0_0', 2),
                        'X': ('osaka-beer-crates_0_0', 1)})
# Shinsekai's shooting gallery (issue #474): the targets, the prizes and the rifle rack on the back wall, two
# rows of lane, the counter (the till) across the room with the keeper's east end open, crates by the door
GALLERY = dict(wall='GgTttRr',
               floor=['.......',
                      '.......',
                      'Kkkkkk.',
                      '.......',
                      'X.....X'],
               door=3, clerk=(5, 1, 'Kk'), ground=lambda c, r: 'home-wood-floor_0_0', back='shateki-in-wall_0_0',
               kit={'G': ('shateki-in-prizes_0_0', 2), 'T': ('shateki-in-targets_0_0', 3), 'R': ('shateki-in-rack_0_0', 2),
                    'K': ('shateki-in-counter_0_0', 6), 'X': ('shateki-in-crate_0_0', 1)})
# Shinsekai's shogi parlour (issue #473): tatami under a plaster-and-post wall hung with the club's name tags
# and a framed 王将, the keeper's desk (the till) and a shelf of boards in the back corners, three boards on
# their legs with a cushion either side of each (a home's zabuton: sat on where you stop), boards inside the door
SHOGI = dict(wall='NnnwFfw',
             floor=['D.....H',
                    '.y.y.y.',
                    '.A.G.A.',
                    '.z.z.z.',
                    '.......'],
             door=3, back='shogi-in-wall_0_0', clerk=(1, 0, 'D'),
             ground=lambda c, r: 'home-wood-floor_0_0' if r >= 4 else f"home-tatami-green_{'we'[(c + r) % 2]}",
             kit={'N': ('shogi-in-nameboard_0_0', 3), 'F': ('shogi-in-frame_0_0', 2), 'D': ('shogi-in-desk_0_0', 1),
                  'H': ('shogi-in-shelf_0_0', 1), 'A': ('shogi-in-board-a_0_0', 1), 'G': ('shogi-in-board-b_0_0', 1)},
             flat={'y': 'home-zabuton-indigo_0_0', 'z': 'home-zabuton-red_0_0'})
# Kanazawa's whisky bar (issue #477): the back-bar against the wall, the counter (the till) in front of it,
# open at its east end, five stools, a cask at the bar's end and in each front corner, two lamps over the bar
WHISKY = dict(wall='wwwwwww',          # two rows of panelled wall
              floor=['AaaaaaQ',     # the back-bar (6x2, standing on this row), a cask
                     'Kkkkkk.',     # the counter
                     'HHHHH..',     # a stool at five places; the sixth is stood at
                     '.......',
                     'Q.....Q'],
              door=3, back='whisky-in-wall_0_0', clerk=(3, 0, 'Kk'),     # on the back-bar's foot row, clear of the lamps
              ground=lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
              kit={'A': ('whisky-in-backbar_0_0', 6, 2), 'K': ('whisky-in-counter_0_0', 6),
                   'H': ('whisky-in-stool_0_0', 1), 'Q': ('whisky-in-cask_0_0', 1)},
              hung=[('whisky-in-lamp_0_0', 1, -1), ('whisky-in-lamp_0_0', 4, -1)],
              flags=dict(lanternLight=True))        # at night it dims and its lamps glow (DayNight, Glows)
# the Nakamise stall halls of Asakusa (issue #479): a stall of fans and masks and one of lucky cats against the
# back wall under the 仲見世 sign, the counter (the till) with its cake mould in the middle row, jars of rice crackers
NAKAMISE = dict(wall='wwNnnww',
                floor=['Ff...Mm',
                       '.......',
                       '.Kk..J.',
                       '.......',
                       'J.....J'],
                door=3, clerk=(2, 1, 'Kk'), ground=lambda c, r: 'nakamise-in-floor_0_0', back='nakamise-in-wall_0_0',
                kit={'N': ('nakamise-in-sign_0_0', 3), 'F': ('nakamise-in-stall-fans_0_0', 2),
                     'M': ('nakamise-in-stall-cats_0_0', 2), 'K': ('nakamise-in-counter_0_0', 2),
                     'J': ('nakamise-in-senbei_0_0', 1)})
# Kyu-Karuizawa Ginza's three (issue #562), each the inside of its own front; art: generate_karuizawa_art.py.
# The boulangerie: the wall of loaves behind the baker, who stands on closed boards behind the pastry case (the
# till); the brick oven in the east of the wall, under the front's chimney; a table of baskets; trays and tongs
BOULANGERIE = dict(wall='SsswOow',
                   floor=['___....',
                          'Kkk....',
                          '....Bb.',
                          '.......',
                          'Y......'],
                   door=3, clerk=(1, 0, 'Kk'), back='karuizawa-bakery-in-wall_0_0',
                   ground=lambda c, r: 'karuizawa-bakery-in-floor_0_0',
                   kit={'S': ('karuizawa-bakery-in-wall-shelves_0_0', 3, 2), 'O': ('karuizawa-bakery-in-wall-oven_0_0', 2, 2),
                        'K': ('karuizawa-bakery-in-counter_0_0', 3), 'B': ('karuizawa-bakery-in-breads_0_0', 2),
                        'Y': ('karuizawa-bakery-in-trays_0_0', 1)})
# The jam shop: the back wall is the shelves of jars, two bays alternating; the tasting table, the counter (the
# till) with the shopkeeper behind it, a rack of postcards (1x2, walked behind) and a crate of apples
JAMSHOP = dict(wall='wJwJwJw',
               floor=['.......',
                      '.Tt....',
                      '....Kk.',
                      '.......',
                      'R.....A'],
               door=3, clerk=(5, 1, 'Kk'), back='karuizawa-jam-in-wall-a_0_0',
               ground=lambda c, r: 'home-wood-floor_0_0',
               kit={'J': ('karuizawa-jam-in-wall-b_0_0', 1, 2), 'T': ('karuizawa-jam-in-table_0_0', 2),
                    'K': ('karuizawa-jam-in-counter_0_0', 2), 'R': ('karuizawa-jam-in-postcards_0_0', 1, 2),
                    'A': ('karuizawa-jam-in-apples_0_0', 1)})
# The cocktail lounge: the stone fireplace in the west of the wall, under the front's chimney, two armchairs
# (seats) and a low table on a rug below it; in the east the back-bar, the bartender on closed boards behind the
# bar (the till), two stools and a place to stand; a cask in each front corner; two lanterns over the bar
LOUNGE = dict(wall='FffwBbb',
              floor=['....___',
                     'ATA.Kkk',
                     '....HH.',
                     '.......',
                     'Q.....Q'],
              door=3, clerk=(5, 0, 'Kk'), back='karuizawa-lounge-in-wall_0_0',
              ground=lambda c, r: 'karuizawa-lounge-in-rug_0_0' if c <= 2 and r <= 2
              else f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
              kit={'F': ('karuizawa-lounge-in-wall-fireplace_0_0', 3, 2), 'B': ('karuizawa-lounge-in-wall-backbar_0_0', 3, 2),
                   'K': ('karuizawa-lounge-in-counter_0_0', 3), 'A': ('karuizawa-lounge-in-armchair_0_0', 1),
                   'T': ('karuizawa-lounge-in-table_0_0', 1), 'H': ('whisky-in-stool_0_0', 1), 'Q': ('whisky-in-cask_0_0', 1)},
              hung=[('karuizawa-lounge-in-lantern_0_0', 4, -1), ('karuizawa-lounge-in-lantern_0_0', 6, -1)],
              flags=dict(lanternLight=True))        # at night it dims and the fire, the lanterns and the bottles glow
# San Franbourne's arts centre, the spire (issue #502): its foyer. Nothing is sold: the box office, the doors to the
# theatre and the posters say a line. The floor and the furniture are the lobby's, a red carpet up the middle
FOYER = dict(wall='BbDddPQ',          # two rows: the box office, the doors to the theatre, two posters
             floor=['.......',       # the row the wall is bumped from; its west end is the queue's lane
                    'Rr.....',       # the rope that makes the lane
                    '.....Ss',       # a sofa to wait on (a seat: Seats.js lobby-sofa)
                    '.......',
                    'L.....L'],      # a palm in each front corner
             door=3, sells=False, back='foyer-in-wall_0_0',
             ground=lambda c, r: 'foyer-in-carpet_0_0' if 2 <= c <= 4 else f"lobby-floor_{'ab'[(c + r) % 2]}",
             kit={'B': ('foyer-in-wall-boxoffice_0_0', 2, 2), 'D': ('foyer-in-wall-doors_0_0', 3, 2),
                  'P': ('foyer-in-wall-poster-a_0_0', 1, 2), 'Q': ('foyer-in-wall-poster-b_0_0', 1, 2),
                  'R': ('foyer-in-rope_0_0', 2), 'S': ('lobby-sofa_0_0', 2), 'L': ('lobby-plant_0_0', 1)})
# Sapporo's Akarenga, the old Hokkaido government hall (issue #518): a history hall. Nothing is sold: the stair,
# the portraits, the case and the model say a line. A red runner up the middle to the stair, roped off at its foot
#   wall:  w plaster over red brick   P Q two portraits   Sss the stair (3x2)
#   floor: Ee a case with an old map   M the model of the hall (1x2: it stands on this cell, its glass box over
#          the row above, walked behind)   L a palm in each front corner
AKARENGA = dict(wall='wPSssQw',
                floor=['.......',
                       '.......',
                       '.Ee..M.',
                       '.......',
                       'L.....L'],
                door=3, sells=False, back='akarenga-in-wall_0_0',
                ground=lambda c, r: 'akarenga-in-carpet_0_0' if c == 3 else 'home-wood-floor_0_0',
                kit={'P': ('akarenga-in-wall-portrait-a_0_0', 1, 2), 'Q': ('akarenga-in-wall-portrait-b_0_0', 1, 2),
                     'S': ('akarenga-in-wall-stair_0_0', 3, 2), 'E': ('akarenga-in-case_0_0', 2),
                     'M': ('akarenga-in-model_0_0', 1, 2), 'L': ('lobby-plant_0_0', 1)})
assert AKARENGA['wall'][AKARENGA['door'] - 1:AKARENGA['door'] + 2] == 'Sss', 'the runner does not lead to the stair'
# Sapporo's Clock Tower (issue #518): the clock's hall. Nothing is sold: the movement, the window and the boards
# say a line. Four of the station's benches, from behind, face the movement
#   wall:  w weatherboards over a green wainscot   B D two exhibit boards   Mmm the movement behind glass (3x2)
#          V a window onto the pendulum
#   floor: Hh a bench from behind (2x2: its foot row here, solid; its seat over the row above, a seat by
#          Seats.js station-bench-back)
TOKEIDAI = dict(wall='BwMmmVD',
                floor=['.......',
                       '.......',
                       '.Hh.Hh.',
                       '.......',
                       '.Hh.Hh.'],
                door=3, sells=False, back='tokeidai-in-wall_0_0',
                ground=lambda c, r: 'home-wood-floor_0_0',
                kit={'B': ('tokeidai-in-wall-board-a_0_0', 1, 2), 'D': ('tokeidai-in-wall-board-b_0_0', 1, 2),
                     'M': ('tokeidai-in-wall-works_0_0', 3, 2), 'V': ('tokeidai-in-wall-window_0_0', 1, 2),
                     'H': ('station-bench-back_0_0', 2, 2)})
# a layout key (the `interior` of the front's row in tools/shopfronts.py FRONTS) -> its layout. `generic` is
# today's five fronts on the plain SHOP floor only, never a new front (#448)
SHOP_LAYOUTS = {'generic': SHOP, 'ramenya': RAMEN, 'omiyage': OMIYAGE, 'drugstore': DRUGSTORE, 'crab': CRAB,
                'okonomiyaki': OKONOMIYAKI, 'shateki': GALLERY, 'shogi': SHOGI,
                'izakaya': IZAKAYA, 'whisky': WHISKY, 'books': BOOKS, 'nakamise': NAKAMISE, 'foyer': FOYER,
                'akarenga': AKARENGA, 'tokeidai': TOKEIDAI,
                'boulangerie': BOULANGERIE, 'jamshop': JAMSHOP, 'lounge': LOUNGE}
# what a shopfront sells: the sprite family -> (room label, Shop.VENUES id, its shelves)
SHOP_TYPES = {
    'tanukikoji-shop-souvenir': ('Souvenirs', 'omiyage', 'office-shelf-snacks_0_0'),    # its layout has no S
    'tanukikoji-shop-crab': ('Crab shop', 'crab', 'office-freezer_0_0'),
    'tanukikoji-shop-drug': ('Drugstore', 'drugstore', 'office-shelf-glass_0_0'),
    'susukino-karaoke': ('Karaoke bar', 'bar', 'office-shelf-drinks_0_0'),      # Susukino (stage 4): the bar sells over the counter
    # Asahikawa (issue #219, stage B): Heiwa-dori's sake shop, bakery and woodcraft shop, and one ramen counter
    'heiwa-shop-sake': ('Sake bar', 'standbar', 'office-shelf-drinks_0_0'),
    'heiwa-shop-bakery': ('Bakery', 'bakery', 'office-shelf-snacks_0_0'),
    'heiwa-shop-woodcraft': ('Woodcraft', 'souvenirs', 'office-shelf-glass_0_0'),
    'ramen-shoyu-front': ('Ramen', 'ramenya', 'office-shelf-drinks_0_0'),
    # the ramen alley's other two fronts (issue #524): the same ramen bar, numbered in door order
    'ramen-narrow-front': ('Ramen', 'ramenya', 'office-shelf-drinks_0_0'),
    'ramen-miso-front': ('Ramen', 'ramenya', 'office-shelf-drinks_0_0'),
    'heiwa-shop-books': ('Bookshop', 'books', 'office-shelf-snacks_0_0'),    # its layout has no S
    # Karuizawa (issue #261): Kyu-Karuizawa Ginza's bakery, jam and souvenir shop and cocktail lounge (#562)
    'karuizawa-shop-bakery': ('Bakery', 'bakery', 'office-shelf-snacks_0_0'),        # its layout has no S
    'karuizawa-shop-jam': ('Souvenirs', 'souvenirs', 'office-shelf-glass_0_0'),      # its layout has no S
    'karuizawa-shop-lounge': ('Lounge', 'lounge', 'office-shelf-drinks_0_0'),        # its layout has no S
    # Osaka (issue #398): the crab house on the boardwalk, and Shinsekai's kushikatsu counter, stand bar and ramen shop
    'osaka-crab-restaurant': ('Crab house', 'crab', 'office-freezer_0_0'),
    'osaka-oni-kushikatsu': ('Kushikatsu', 'kushikatsu', 'office-shelf-drinks_0_0'),
    'osaka-tachinomi': ('Stand bar', 'standbar', 'office-shelf-drinks_0_0'),
    'osaka-dragon-ramen': ('Ramen', 'ramenya', 'office-shelf-drinks_0_0'),
    'osaka-gyoza-izakaya': ('Gyoza izakaya', 'gyoza', 'office-shelf-drinks_0_0'),    # its layout has no S
    'osaka-okonomiyaki-front': ('Okonomiyaki', 'okonomiyaki', 'office-shelf-drinks_0_0'),    # its layout has no S (#472)
    # Osaka (issue #474): Shinsekai's shooting gallery
    'osaka-shooting-gallery': ('Shooting gallery', 'shateki', 'office-shelf-snacks_0_0'),    # its layout has no S
    'osaka-shogi-parlour': ('Shogi parlour', 'shogi', 'office-shelf-drinks_0_0'),    # its layout has no S (#473)
    # Toyama's landmarks (issue #516): rooms of their own that sell nothing; the second field is the
    # marker's `type` only, there is no Shop.VENUES row
    'toyama-glass-museum': ('Glass Art Museum', 'glass-museum', None),
    # Toyama (issue #524): the black-ramen shop on Iwase's old street, a ramen bar
    'toyama-ramen': ('Ramen', 'ramenya', 'office-shelf-drinks_0_0'),
    'toyama-port-tower': ('Port tower', 'port-tower', None),
    'osaka-retro-arcade': ('Arcade', 'arcade', None),   # a room of its own (ARCADE); sells nothing
    # Kanazawa (issue #477): Higashi Chaya's whisky bar
    'kanazawa-whisky-bar': ('Whisky bar', 'whisky', 'office-shelf-drinks_0_0'),    # its layout has no S
    # Kanazawa (issue #475): the Higashi Chaya teahouses, a room of their own (CHAYA); the low table sells
    'kanazawa-chaya-a': ('Teahouse', 'teahouse', 'office-shelf-drinks_0_0'),
    'kanazawa-chaya-b': ('Teahouse', 'teahouse', 'office-shelf-drinks_0_0'),
    # Asakusa (issue #479): the two stall halls of Nakamise
    'nakamise-door': ('Nakamise', 'souvenirs', 'office-shelf-snacks_0_0'),    # its layout has no S
    # two landmarks (issue #502): San Franbourne's arts centre (FOYER: sells nothing), and Asahikawa Station's
    # hall, a room of its own (CONCOURSE: its kiosk sells, by the station kit's own rule) where no train stops
    'sfb-spire': ('Theatre', 'foyer', None),       # 'Arts centre · San Franbourne' is too long for the HUD bar
    'asahikawa-station-front': ('Station', 'concourse', None),
    # Sendai (issue #515): Zuihoden, Date Masamune's mausoleum
    'sendai-zuihoden': ('Zuihoden', 'zuihoden', None),   # a room of its own (ZUIHODEN); sells nothing
    # Himeji (issue #520): the castle keep, its hall and the lookout up its stair (#556)
    'himeji-keep': ('Castle', 'himeji-keep', None),   # a room of its own (HIMEJI_KEEP, build_keep); sells nothing
    # Okayama (issue #521): the castle's keep
    'okayama-keep': ('Castle', 'okayama-keep', None),   # a room of its own (KEEP, build_keep); sells nothing
    # Shirakawa-go (issue #517): the big gassho farmhouse by the bridge, kept as a museum
    'shirakawa-gassho': ('Farmhouse', 'gassho', None),   # a room of its own (GASSHO); sells nothing
    # Sapporo's two landmarks (issue #518): they sell nothing; the second field is the marker's `type` only
    'sapporo-akarenga': ('Akarenga', 'akarenga', None),
    'sapporo-clock-tower': ('Clock Tower', 'tokeidai', None),
    # Nara (issue #522): the Great Buddha Hall of Todaiji
    'nara-daibutsuden': ('Daibutsuden', 'daibutsuden', None),   # a room of its own (DAIBUTSUDEN); sells nothing
    'biwa-hikone-keep': ('Hikone keep', 'hikone-keep', None),   # a room of its own (HIKONE, build_keep); sells nothing (#523)
    # Osaka (issue #519): Tsutenkaku's lift lobby
    'osaka-tsutenkaku': ('Tsutenkaku', 'tower', None),    # a lobby, nothing sold: no shopMenu, no shelves (TOWER_LOBBY)
    # Tokyo (issue #500): Tokyo Tower's Foot Town
    'tokyo-tower': ('Tokyo Tower', 'souvenirs', None),    # Foot Town: the gift counter sells the souvenirs list (FOOT_TOWN)
}
# who works a shop floor (issue #466): the front's sprite family -> (their name, a sprite set, what they say,
# over the counter as it opens: #540). Staff, not the cast (#492); they stand on the layout's `clerk` cell,
# facing the customer, and tend the counter beside it
SHOP_CLERKS = {
    'tanukikoji-shop-souvenir': ('Shopkeeper', 'sam', ['Irasshaimase! Sweets to take home?',
                                                       'Everybody asks for the Butter Sand.']),
    'tanukikoji-shop-crab': ('Fishmonger', 'khoi', ['Irasshai! The crab came in this morning.',
                                                    'Have a look in the tanks. What will it be?']),
    'tanukikoji-shop-drug': ('Pharmacist', 'xander', ['Welcome. Long night in Susukino?',
                                                      'The tonic helps. Trust me.']),
    'heiwa-shop-sake': ('Bartender', 'khoi', ["Welcome in. Cold out there, isn't it?",
                                              'The karaage is hot. What will it be?']),
    'heiwa-shop-bakery': ('Baker', 'xander', ['Welcome! The melon pan is still warm.',
                                              'Take your pick.']),
    'heiwa-shop-woodcraft': ('Shopkeeper', 'sam', ['Welcome. Everything is carved here in Asahikawa.',
                                                   'Have a look. Snacks for the road, too.']),
    'karuizawa-shop-bakery': ('Baker', 'sam', ['Welcome! Bread for a walk in the woods?',
                                               'What will it be?']),
    'karuizawa-shop-jam': ('Shopkeeper', 'khoi', ['Welcome. The jam is made just up the road.',
                                                  'Snacks and drinks, too. Take your pick.']),
    'karuizawa-shop-lounge': ('Bartender', 'xander', ['Welcome. Take your time.',
                                                      'Here is the list.']),
    'osaka-crab-restaurant': ('Chef', 'xander', ['Maido! Crab is what we do.',
                                                 'What will it be?']),
    'osaka-oni-kushikatsu': ('Cook', 'khoi', ['Irasshai! One rule: no double dipping.',
                                              'What will it be?']),
    'osaka-tachinomi': ('Bartender', 'sam', ['Maido! Standing room only.',
                                             'What are you drinking?']),
    # the floors opened since (issue #528): at the west end of the bookshop's till, behind the gallery's counter
    'heiwa-shop-books': ('Bookseller', 'sam', ['Welcome. Mind the stacks.',
                                               'Found something? I can ring it up.']),
    'osaka-shooting-gallery': ('Keeper', 'xander', ['Maido! Five corks, three tries.',
                                                    'Knock one down, it is yours.']),
    # the cooks, bartenders and keepers behind a closed counter or at their desk (issue #540)
    'ramen-shoyu-front': ('Cook', 'khoi', ['Irasshai!', 'Shoyu, the way it has always been.']),
    'osaka-dragon-ramen': ('Cook', 'khoi', ['Irasshai!', 'The broth has been on since dawn.']),
    'ramen-narrow-front': ('Cook', 'sam', ['Irasshai!', 'Seven stools. Somebody will get up.']),
    'ramen-miso-front': ('Cook', 'xander', ['Irasshai!', 'Miso and butter, for the cold.']),
    'toyama-ramen': ('Cook', 'sam', ['Irasshai!', 'Black broth. It looks worse than it tastes.']),
    'osaka-gyoza-izakaya': ('Cook', 'xander', ['Irasshai! Gyoza? Of course gyoza.', 'Six to a plate. Nobody stops at one.']),
    'kanazawa-whisky-bar': ('Bartender', 'sam', ['Good evening.', 'Neat, or with one large ice?']),
    'osaka-shogi-parlour': ('Keeper', 'sam', ['A game? Table fee first.', 'Quiet, please. They are thinking.']),
    'nakamise-door': ('Stallkeeper', ('khoi', 'sam'), ['Irasshai! Ningyo-yaki, hot off the iron.', 'A souvenir of Asakusa?']),
    'susukino-karaoke': ('Bartender', 'xander', ['Welcome! A drink before you sing?', 'The microphone is free. For now.']),
}
# who waits on the customers' side (issue #540): the front's sprite family -> (their name, a sprite set or one
# for each shop of the type in door order, what they say); they stand on the layout's `server` cell
SHOP_SERVERS = {
    'ramen-shoyu-front': ('Server', 'xander', ['Sit anywhere. I will take your order.', 'Kaedama is more noodles. Just say.']),
    'osaka-dragon-ramen': ('Server', 'xander', ['Sit anywhere. I will take your order.', 'Kaedama is more noodles. Just say.']),
    'ramen-narrow-front': ('Server', 'khoi', ['Sit anywhere. I will take your order.', 'Kaedama is more noodles. Just say.']),
    'ramen-miso-front': ('Server', 'sam', ['Sit anywhere. I will take your order.', 'Kaedama is more noodles. Just say.']),
    'toyama-ramen': ('Server', 'khoi', ['Sit anywhere. I will take your order.', 'Kaedama is more noodles. Just say.']),
    'osaka-okonomiyaki-front': ('Server', 'sam', ['Maido! The teppan is hot. Mind your sleeves.', 'Pork, squid or everything?']),
    'kanazawa-chaya-a': ('Hostess', ('sam', 'xander'), ['Welcome. Please, sit.', 'Tea and a sweet? One moment.']),
    'kanazawa-chaya-b': ('Hostess', ('sam', 'xander'), ['Welcome. Please, sit.', 'Tea and a sweet? One moment.']),
    'osaka-retro-arcade': ('Attendant', 'khoi', ['Tickets for prizes. Coins for games.', 'The cranes are fair. Mostly.']),
}
SHOP_FLAVOUR = ('office-counter2', 'ramenya-in-counter', 'omiyage-in-counter', 'drugstore-in-counter', 'crabshop-counter', 'crabshop-tank', 'crabshop-ice',
                'okonomiyaki-in-counter', 'shateki-in-counter', 'shogi-in-desk', 'shogi-in-board', 'shogi-in-shelf',
                'gyoza-in-counter', 'whisky-in-counter', 'nakamise-in-counter', 'nakamise-in-stall',
                'bookshop-in-counter', 'bookshop-in-table', 'bookshop-in-shelf',
                'foyer-in-wall-boxoffice', 'foyer-in-wall-doors', 'foyer-in-wall-poster',
                'akarenga-in-wall-stair', 'akarenga-in-wall-portrait', 'akarenga-in-case',
                'tokeidai-in-wall-works', 'tokeidai-in-wall-window', 'tokeidai-in-wall-board',
                'karuizawa-bakery-in-counter', 'karuizawa-bakery-in-wall-oven', 'karuizawa-bakery-in-breads',
                'karuizawa-jam-in-counter', 'karuizawa-jam-in-wall', 'karuizawa-jam-in-table', 'karuizawa-lounge-in-counter',
                'karuizawa-lounge-in-wall-fireplace', 'karuizawa-lounge-in-table')   # every till is reached from below
# Susukino's karaoke bar (issue #372): a room of its own on the shop's floor (SW x SH, the same door column):
#   wall:  Bbb the wall of bottles (3x2)   Ss the karaoke screen (2x2)   w padded wall
#   floor: . free   Ccc the bar (3x1: tap, glasses, the till)   T a stool (a seat)   M the microphone stand   K a speaker
#          (both 1x2: they stand on this cell, their top over the row above)   Ll the low table   Ff the sofa, from behind (a seat)
BAR = dict(wall='BbbwSsw',
           floor=['Ccc...K',
                  '.T..M..',
                  '.......',
                  '....Ll.',
                  '....Ff.'],
           door=3, clerk=(1, -1, 'Cc'))       # the bartender on the bottle wall's lower row, behind the bar
BAR_WALL = {'B': ('karaoke-in-wall-bottles_0_0', 3), 'w': ('karaoke-in-wall_0_0', 1), 'S': ('karaoke-in-wall-screen_0_0', 2)}
BAR_FURNITURE = {'C': ('karaoke-in-bar_0_0', 3), 'T': ('karaoke-in-stool_0_0', 1), 'L': ('karaoke-in-table_0_0', 2),
                 'F': ('karaoke-in-sofa_0_0', 2)}
BAR_STANDS = {'K': 'karaoke-in-speaker_0_0', 'M': 'karaoke-in-mic_0_0'}
# the microphone answers a bump too, but it stands on the floor: play.js lint (flavour-no-front) holds its front
BAR_FLAVOUR = ('karaoke-in-bar', 'karaoke-in-wall-screen')
# Toyama's Glass Art Museum (issue #516): a gallery on the lobby's floor (LW x LH, LX, LY) under two rows of
# cedar louvres (toyama-museum-in-wall), nothing sold:
#   A, B the two works on plinths   R the glass reeds (all three 1x2: they stand on this cell, their top over
#   the row above, walked behind)   Fff the boat of glass floats (3x2; f the rest of it)   Dd the reception desk
#   Ss a sofa from behind (a seat, facing the boat)   P a palm
MUSEUM = dict(floor=['.A..Fff..B.',
                     '....fff....',
                     '..R.....R..',
                     '...........',
                     '.Dd....Ss..',
                     'P.........P'],
              door=5)
MUSEUM_STANDS = {'A': 'toyama-museum-in-work-a_0_0', 'B': 'toyama-museum-in-work-b_0_0', 'R': 'toyama-museum-in-reeds_0_0'}
MUSEUM_FURNITURE = {'F': ('toyama-museum-in-boat_0_0', 3, 2), 'D': ('toyama-museum-in-desk_0_0', 2, 1),
                    'S': ('lobby-sofa-back_0_0', 2, 1), 'P': ('lobby-plant_0_0', 1, 1)}
# Toyama's port observation tower (issue #516): a small lobby whose lift goes up to a lookout. Not the lobby
# kit's lift (Interactions.js makes lobby-lift the job, in any room): its own wall, board and lift.
#   wall:  p plaster over the podium's stone   B the notice board   Ll the lift (2x2: its top row solid, its
#          lower row, the open doors, walked into going north)
#   floor: P a palm
# The lookout is all window (four panes, 2x3 each) with two sofas facing the glass; its lift is a sill in its
# front edge, walked onto going south. A held key repeats the step after the fade (generate_devhouses.py), so
# each end of the lift lands on plain floor that leads away from it, and nobody rides straight back.
TW, TH, TY = 6, 3, 6                    # the tower's lobby: its floor, and the room row of its first floor row
TOWER = dict(wall='pBLlpp', floor=['P....P', '......', '......'], door=3)
TOWER_WALL = {'p': 'toyama-tower-in-wall_0_0', 'B': 'toyama-tower-in-board_0_0'}
UW, UH, UY = 8, 4, 6                    # the lookout up its lift
LOOKOUT = dict(floor=['........', '........', '.Ss..Ss.', '........'], lift=3, panes=4)
# Shinsekai's retro arcade (issue #470): a room of its own on the shop's floor (SW x SH, the same door column).
# Nothing is sold: the counter, the cabinets, the cranes and the tables say a line.
#   wall:  Pp the shelves of prizes (2x2)   Sss the GAME marquee (3x2)   w cladding
#   floor: . free   Cc the prize counter (2x1)   A B D an upright cabinet (pink, blue, mint) and K L a crane machine
#          (pink, mint): each 1x2, standing on this cell, its top over the wall   T a table cabinet
#          W E the stool west / east of a table (a seat, facing it)
ARCADE = dict(wall='PpSssww',
              floor=['CcABDKL',
                     '.......',
                     '.WT.TE.',
                     '.......',
                     '.......'],
              door=3, server=(0, 3, ''))       # the attendant, on the floor below the prize counter; it sells nothing
ARCADE_WALL = {'P': ('arcade-in-wall-prizes_0_0', 2), 'S': ('arcade-in-wall-sign_0_0', 3), 'w': ('arcade-in-wall_0_0', 1)}
ARCADE_FURNITURE = {'C': ('arcade-in-counter_0_0', 2), 'T': ('arcade-in-table_0_0', 1),
                    'W': ('arcade-in-stool-w_0_0', 1), 'E': ('arcade-in-stool-e_0_0', 1)}
ARCADE_STANDS = {'A': 'arcade-in-cabinet-pink_0_0', 'B': 'arcade-in-cabinet-blue_0_0', 'D': 'arcade-in-cabinet-mint_0_0',
                 'K': 'arcade-in-crane-pink_0_0', 'L': 'arcade-in-crane-mint_0_0'}
ARCADE_FLAVOUR = ('arcade-in-counter', 'arcade-in-cabinet', 'arcade-in-crane', 'arcade-in-table')
# The Higashi Chaya teahouses of Kanazawa (issue #475): a room of its own on the shop's floor, in two dresses,
# the same room mirrored - `chaya-gunjo` (the ultramarine room on gold tatami) behind the indigo noren,
# `chaya-bengara` (the red room on green tatami) behind the cream ones, so the row reads as its noren do.
#   wall:  w the earthen wall (the layout's `earth`)   Aa the tokonoma (2 wide)   s a shoji
#   floor: . free   z a cushion (flat, walked over)   Tt the low table (2x1, the till)   R the hearth   L a paper lamp
#          against the wall, on the first row (the top over the wall's lower half): S the tea shelf   Bb the gold screen (2 wide)
#          M the shamisen (1x2: it stands on this cell, its top over the row above)
CHAYA = {
    'chaya-bengara': dict(wall='wAawwsw', floor=['S..Bb.L', 'R.zz...', '.zTtz.M', '..zz...', '.......'], door=3, server=(1, 1, 'Tt'),
                          earth='chaya-in-wall-bengara_0_0', tatami='home-tatami-green',
                          cushions=('home-zabuton-indigo_0_0', 'home-zabuton-green_0_0')),
    'chaya-gunjo': dict(wall='wswwAaw', floor=['L.Bb..S', '...zz.R', 'M.zTtz.', '...zz..', '.......'], door=3, server=(5, 1, 'Tt'),
                        earth='chaya-in-wall-gunjo_0_0', tatami='home-tatami-gold',
                        cushions=('home-zabuton-red_0_0', 'home-zabuton-green_0_0')),
}
CHAYA_WALL = {'A': ('home-tokonoma_0_0', 2), 's': ('home-wall-shoji_0_0', 1)}
CHAYA_FURNITURE = {'T': ('chaya-in-table_0_0', 2), 'R': ('chaya-in-ro_0_0', 1), 'L': ('home-andon_0_0', 1)}
CHAYA_AT_WALL = {'S': ('chaya-in-shelf_0_0', 1), 'B': ('chaya-in-byobu_0_0', 2)}
CHAYA_STANDS = {'M': 'chaya-in-shamisen_0_0'}
# the shamisen answers a bump too, but it stands on the floor: play.js lint (flavour-no-front) holds its front
CHAYA_FLAVOUR = ('chaya-in-table', 'chaya-in-ro', 'chaya-in-byobu')
# Zuihoden, Date Masamune's mausoleum in Sendai (issue #515): a room of its own on the shop's floor (SW x SH,
# the same door column). Nothing is sold: the offering box takes a coin (the temple's rule), the statue, the
# relics and the armour say a line. At night it dims and the candles and the altar glow (lanternLight).
#   wall:  w black lacquer under gilt beams and painted brackets   C the same with the Date crest
#          Zzz the altar (3x2): the seated statue behind its open gilt doors
#   floor: . free   S the offering box   L a candle stand (1x2: it stands on this cell, its top over the wall)
#          Rr the case of relics (2x1)   K the armour on its chest (1x2: its helmet over the row above)
ZUIHODEN = dict(wall='wCZzzCw',
                floor=['L..S..L',
                       '.......',
                       'Rr....K',
                       '.......',
                       '.......'],
                door=3)
ZUIHODEN_WALL = {'w': ('zuihoden-in-wall_0_0', 1), 'C': ('zuihoden-in-wall-crest_0_0', 1),
                 'Z': ('zuihoden-in-shrine_0_0', 3)}
ZUIHODEN_FURNITURE = {'S': ('zuihoden-in-saisen_0_0', 1), 'R': ('zuihoden-in-case_0_0', 2)}
ZUIHODEN_STANDS = {'L': 'zuihoden-in-shokudai_0_0', 'K': 'zuihoden-in-armour_0_0'}
# the armour answers a bump too, but it stands on the floor: play.js lint (flavour-no-front) holds its front
ZUIHODEN_FLAVOUR = ('zuihoden-in-shrine', 'zuihoden-in-saisen', 'zuihoden-in-case')
# The castle keeps (issues #520, #521, #523; one room each, #556): each is ONE room, as a pagoda is
# (generate_pagodas.py), on a floor `fw` x 5 cells whose first row is room row KEEP_Y, in a room KEEP_H tall.
# Up a flat stair in the hall's back wall, walked through the lookout's floor, the lookout stands over the wall:
#   rows 3-4    the lookout's wall: its window panes and a plain wall bay (solid, inside the boundary)
#   rows 5-7    the lookout's boards; on the stair's column of row 7 the hatch the stair comes out of
#   row 8       the lookout floor's cut edge (`edge`), drawn on every column, walked only on the stair's
#   rows 9-10   the hall's back wall, the stair's column left out of it
#   rows 11-15  the hall's boards and what stands on them
#   row 16      the mat out to the street
# The stair (`stair-up`, 1x3, flat on Over Floor) covers rows 8-10 of its column: you walk it up and down, there
# is no door and no fade between the floors. It is off the street door's column, so a key held in from the
# street stops at what stands on the door's axis, and the lookout is as wide as the hall: a plain wall bay
# fills the columns no pane starts on. Nothing is sold: the racks, the stands and the windows say a line.
KEEP_Y, KEEP_H = 11, 18                 # the hall's first board row; the room's height
# Himeji Castle's keep (issue #520): a hall of dark timber under white plaster, 9 x 5 cells, four windows over
# the castle town.
#   wall:  w plaster over dark boards   Rr a weapon rack (2 wide)   U the stair up
#   floor: . free   A a suit of armour   M a model of the keep (1x2 each: it stands on this cell, its top over
#          the row above)
HIMEJI_KEEP = dict(wall='RrwUwwwRr',
                   floor=['.........',
                          '.A..M..A.',
                          '.........',
                          '.........',
                          '.........'],
                   door=4, art='himeji-keep-in-', ground=lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
                   walls={'w': ('himeji-keep-in-wall_0_0', 1), 'R': ('himeji-keep-in-wall-rack_0_0', 2)},
                   stands={'A': ('himeji-keep-in-armour_0_0', 1), 'M': ('himeji-keep-in-model_0_0', 1)},
                   panes=(0, 2, 5, 7),
                   # the armour and the model answer a bump too, but stand on the floor: play.js lint
                   # (flavour-no-front) holds them
                   flavour=('himeji-keep-in-wall-rack', 'himeji-keep-in-window'),
                   wide=('himeji-keep-in-wall-rack', 'himeji-keep-in-window'))

# Okayama Castle's keep (issue #521): up the steps from the landing, a display floor of black boards and plaster
# two columns wider than the shop's, four open windows over Korakuen. A held key from the street stops at the
# palanquin, up the stair at a window, and out of the door on the quay (its boat steps carry no water).
#   wall:  w black boards under white plaster   Rr the rack of spears and matchlocks (2x2)   U the stair up
#   floor: . free   A the armour   S the gilded roof fish (1x2 each: foot here, top over the row above)
#          Nnn the palanquin (3x2: foot here, its top over the row above)
KEEP = dict(wall='wRrwwwUww',
            floor=['.........',
                   'A..Nnn..S',
                   '.........',
                   '.........',
                   '.........'],
            door=4, art='okayama-keep-in-', ground=lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
            walls={'w': ('okayama-keep-in-wall_0_0', 1), 'R': ('okayama-keep-in-wall-rack_0_0', 2)},
            stands={'A': ('okayama-keep-in-armour_0_0', 1), 'S': ('okayama-keep-in-shachi_0_0', 1),
                    'N': ('okayama-keep-in-palanquin_0_0', 3)},
            panes=(0, 2, 5, 7),
            flavour=('okayama-keep-in-wall-rack', 'okayama-keep-in-window'),
            wide=('okayama-keep-in-wall-rack', 'okayama-keep-in-window'))
# The big gassho farmhouse of Shirakawa-go, kept as a museum (issue #517): a room of its own on the shop's
# floor (SW x SH, the same door column). Nothing is sold: the hearth, the tools, the straw coat, the ladder,
# the silkworm trays and the rice bales say a line.
#   wall:  w earth between timber posts   H the same with the loft's hatch   Tt farm tools on pegs (2 wide)
#          M a straw raincoat and a sedge hat
#   floor: . free   z a cushion (flat, walked over: a seat)   Ii the sunken hearth (2x2, a home's)   B rice bales
#          against the wall, on the first row (1x2: it stands on this cell, its top over the wall's lower half):
#          S a rack of silkworm trays   L the ladder to the loft, under the hatch: furniture, not a way up
GASSHO = dict(wall='wHTtwMw',
              floor=['SL.z...',
                     '.zIiz..',
                     '..ii...',
                     '...z...',
                     '......B'],
              door=3, cushions=('home-zabuton-red_0_0', 'home-zabuton-indigo_0_0'))   # the first, at the hearth's head, is red
GASSHO_WALL = {'w': ('gassho-in-wall_0_0', 1), 'H': ('gassho-in-wall-hatch_0_0', 1),
               'T': ('gassho-in-wall-tools_0_0', 2), 'M': ('gassho-in-wall-mino_0_0', 1)}
GASSHO_FURNITURE = {'I': ('home-irori_0_0', 2, 2), 'B': ('gassho-in-bales_0_0', 1, 1)}
GASSHO_STANDS = {'S': 'gassho-in-trays_0_0', 'L': 'gassho-in-ladder_0_0'}
# the hearth and the bales answer a bump too, but stand on the floor: play.js lint (flavour-no-front) holds their fronts
GASSHO_FLAVOUR = ('gassho-in-wall-tools', 'gassho-in-wall-mino', 'gassho-in-ladder', 'gassho-in-trays')
assert GASSHO['wall'][GASSHO['floor'][0].index('L')] == 'H', 'the ladder does not stand under the hatch'
# The Great Buddha Hall of Todaiji, Nara (issue #522): a room of its own on the lobby's floor (LW x LH, the
# same door column) under a back wall three rows deep. Nothing is sold: the offering box takes a coin and the
# incense burner gives its smoke (the temple's rules), the Great Buddha and the pillars say a line. At night
# it dims and the halo and the burner's embers glow (lanternLight).
#   wall:  w plaster between timber posts, under the beams   Bbbbb the Great Buddha (5x4): a wall piece whose
#          fourth row, his dais on its platform, lies on the first floor row
#   floor: . free   b the platform under him (solid, nothing placed)   S the offering box   J the incense burner
#          P a great pillar, H the one with the hole (1x3: it stands on this cell, its top over the two rows above)
DAIBUTSUDEN = dict(wall='wwwBbbbbwww',
                   floor=['...bbbbb...',
                          '.P...S...H.',
                          '...........',
                          '.....J.....',
                          '...........',
                          '.P.......P.'],     # a row clear of the pair behind, or they read as one column
                   door=5, depth=3)
DAIBUTSUDEN_WALL = {'w': ('daibutsuden-in-wall_0_0', 1), 'B': ('daibutsuden-in-buddha_0_0', 5)}
DAIBUTSUDEN_FURNITURE = {'S': 'daibutsuden-in-saisen_0_0', 'J': 'daibutsuden-in-jokoro_0_0'}
DAIBUTSUDEN_STANDS = {'P': 'daibutsuden-in-pillar_0_0', 'H': 'daibutsuden-in-pillar-hole_0_0'}
# the Buddha and the pillars answer a bump too, but not from the cell check_interior looks at (a wall three
# rows deep, a piece standing on the floor): play.js lint (flavour-no-front) holds their fronts
DAIBUTSUDEN_FLAVOUR = ('daibutsuden-in-saisen', 'daibutsuden-in-jokoro')
# Tsutenkaku's lift lobby (issue #519): a room of its own on a floor TW x TH cells, its street door two leaves wide.
# Nothing is sold; the sign by the lift says a line, and the lift goes up to the deck.
#   wall:  p panelling   Ll the lift up to the deck (2x2, stamped sealed: tools/generate_tower_deck.py opens
#          its lower row, roomgen.DECK_DOORS, and roomgen keeps it open through a rebuild of this room)
#   floor: . free   P a palm   S the sign by the lift (1x2, its foot here)   Q a length of queue rope
TOWER_LOBBY_FURNITURE = {'P': ('lobby-plant_0_0', 1), 'Q': ('osaka-queue-rope_0_0', 1)}
TOWER_LOBBY = dict(wall='pppLlppp',
                   floor=['P....S.P',
                          '........',
                          'QQ....QQ',
                          '........',
                          'P......P'],
                   door=3, lift='tsutenkaku-in-lift_0_0', sign='tsutenkaku-in-sign_0_0', kit=TOWER_LOBBY_FURNITURE)
# Tokyo Tower's Foot Town (issue #500): the tower lobby's kit on a floor ten wide, its street door two leaves wide
# under the lift. The gift counter sells (the room's shopMenu, SHOP_TYPES); the shelves say a line.
#   wall:  p panelling   Gg a wall of tower souvenirs (2x2)   Ll the lift up to the deck (as TOWER_LOBBY's)
#   floor: . free   P a palm   S the sign by the lift (1x2, its foot here)   Kk the gift counter (2x1, the till)
#          Q a length of queue rope
FOOT_TOWN = dict(wall='pGgpLlpGgp',
                 floor=['P.....S..P',
                        '..........',
                        '.Kk....QQ.',
                        '..........',
                        'P........P'],
                 door=4, lift='tokyo-tower-in-lift_0_0', sign='tokyo-tower-in-sign_0_0',
                 kit={'P': ('lobby-plant_0_0', 1), 'Q': ('osaka-queue-rope_0_0', 1), 'K': ('omiyage-in-counter_0_0', 2)},
                 walls={'G': 'tokyo-tower-in-wall-gifts_0_0'}, sells=True,
                 clerk=(2, 1, 'Kk', 'Attendant', 'khoi', ['Welcome to the tower. Souvenirs?', 'The Main Deck is up the lift.']))
# a tower's front (its sprite family) -> its lobby's layout
TOWER_LOBBIES = {'osaka-tsutenkaku': TOWER_LOBBY, 'tokyo-tower': FOOT_TOWN}

# Hikone's keep on Lake Biwa (issue #523): a small hall on the shop floor's width, bare boards under white
# plaster and a bent beam, three bell windows over the lake.
#   wall:  w white plaster between posts   L the same with a gun port   Bbb the bent beam (3x2)   U the stair up
#   floor: N the Ii banner   A the red armour: each 1x2, standing on the first row, its top over the wall
# The armour stands on the door's axis, so a held key from the street stops at it.
HIKONE = dict(wall='LwBbbUw',
              floor=['.N.A...',
                     '.......',
                     '.......',
                     '.......',
                     '.......'],
              door=3, art='biwa-keep-in-', ground=lambda c, r: 'home-wood-floor_0_0',
              walls={'w': ('biwa-keep-in-wall_0_0', 1), 'L': ('biwa-keep-in-wall-loophole_0_0', 1),
                     'B': ('biwa-keep-in-wall-beam_0_0', 3)},
              stands={'A': ('biwa-keep-in-armour_0_0', 1), 'N': ('biwa-keep-in-banner_0_0', 1)},
              against_wall=True,         # its stands stand on the hall's first row, their tops over the wall
              panes=(1, 3, 5),
              # the beam not `wide`: its middle cell has the armour in front of it
              flavour=('biwa-keep-in-wall-beam', 'biwa-keep-in-wall-loophole', 'biwa-keep-in-armour',
                       'biwa-keep-in-banner', 'biwa-keep-in-window'),
              wide=('biwa-keep-in-window',))
# a keep's interior key (shopfronts.interior(family), the shop marker's `type`) -> its layout
KEEPS = {'himeji-keep': HIMEJI_KEEP, 'okayama-keep': KEEP, 'hikone-keep': HIKONE}

# The kinds of building this generator opens: the room-key prefix, the key
# on the interior that marks it (and holds its host and door), the sprites that
# carry its doors -> the door cells relative to the sprite, and its name.
KINDS = {
    'house': dict(prefix=rg.HOUSE_PREFIX, marker='house', label='House', what='house',
                  doors={k: [v] for k, v in rg.HOUSE_DOORS.items()}),
    'lobby': dict(prefix=rg.LOBBY_PREFIX, marker='lobby', label='Lobby', what='tower', doors=rg.TOWER_DOORS),
    # a shop is named by its type (`labels`), numbered only among its own type
    'shop': dict(prefix=rg.SHOP_PREFIX, marker='shop', label='Shop', what='shop', doors=rg.SHOP_DOORS,
                 labels={family: t[0] for family, t in SHOP_TYPES.items()}),
}


def seed_of(host, door):
    return interiors.seed_of(f'{host}:{door[0]},{door[1]}')


def key_of(prefix, host, door):
    """The room key of the interior behind the front whose first door cell is `door`: its kind, its town
    and that cell, nothing else, so opening or removing another front renames no room (issue #487)."""
    return f'{prefix}{host}_{door[0]}_{door[1]}'


def parse(layout, mirror):
    """A layout's pieces in floor coordinates: walls [(key or None, col, w)],
    at-wall and floor furniture [(char, col, row, w, h)], cushions, boards,
    the genkan's middle column - flipped left to right when `mirror`."""
    spec = LAYOUTS[layout]
    flip = (lambda c, w=1: FW - c - w) if mirror else (lambda c, w=1: c)
    walls, c = [], 0
    while c < FW:
        ch = spec['wall'][c]
        w = 2 if ch == 'A' else 1
        walls.append((ch, flip(c, w), w))
        c += w
    items, cushions = [], []
    for r, row in enumerate(spec['floor']):
        assert len(row) == FW, (layout, row)
        for c, ch in enumerate(row):
            if ch == 'z':
                cushions.append((flip(c), r))
            elif ch in AT_WALL:
                assert r == 0, f'{layout}: {ch} must stand against the wall'
                items.append((ch, flip(c, AT_WALL[ch][1]), r, AT_WALL[ch][1], 1))
            elif ch in FURNITURE:
                _, w, h = FURNITURE[ch]
                items.append((ch, flip(c, w), r, w, h))
    boards = set()
    for x0, y0, x1, y1 in spec['boards']:
        boards |= {(flip(x), y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    return walls, items, sorted(cushions, key=lambda c: (c[1], c[0])), boards, flip(spec['genkan'])


def build_interior(name, host, front, layout, seed, room_key=None):
    """(room, arrival cell) for one home. `seed` picks the mirror and the swaps; `room_key`, its EXTRAS."""
    mirror, tatami, plaster = bool(seed & 1), TATAMI[(seed >> 1) & 1], PLASTER[(seed >> 2) & 1]
    cloth, shoes = CLOTH[(seed >> 3) & 1], (seed >> 4) & 1
    walls, items, cushions, boards, g = parse(layout, mirror)
    it = Interior(FW, FH, ox=FX, oy=FY, w=ROOM_W, h=ROOM_H)

    # the floor: tatami laid as two-cell mats, each row half a mat along from the last; boards
    # where the layout says; the step you come up over, above the genkan
    it.floor(lambda c, r: 'home-wood-floor_0_0' if (c, r) in boards else f"{tatami}_{'w' if (c + r) % 2 == 0 else 'e'}")
    for c in (g - 1, g, g + 1):
        it.put('Floor', c, FH - 1, 'home-agari_0_0')

    # the back wall, two rows of it, and what stands against it (over the wall's lower half)
    it.back_wall([(c, 'home-tokonoma_0_0' if ch == 'A' else f'home-wall-window-{plaster}_0_0' if ch == 'n'
                   else WALLS.get(ch, f'home-wall-{plaster}_0_0'), w) for ch, c, w in walls], 2)
    for ch, c, r, w, h in items:
        if ch in AT_WALL:
            it.stand(AT_WALL[ch][0], c, 0, w)
        else:
            key = FURNITURE[ch][0]
            it.prop(cloth.get(key, key), c, r, w, h)
    for i, (c, r) in enumerate(cushions):
        it.put('Over Floor', c, r, cloth['cushions'][0 if i % 3 else 1 + (i // 3) % 2])
    # ...and what this home has of its own, on first-row cells its layout leaves free
    taken = {(c + dx, r + dy) for ch, c, r, w, h in items for dx in range(w) for dy in range(h)} | set(cushions)
    for sprite, c, w in EXTRAS.get(room_key, []):
        assert all((c + dx, 0) not in taken for dx in range(w)), f'{room_key}: {sprite} at column {c} is on {layout} furniture'
        it.stand(sprite, c, 0, w)

    # the genkan: three cells of stone a step down from the floor - shoes left on one side,
    # the shoe cupboard on the other, the way in between them - and the mat you leave by
    for c in (g - 1, g, g + 1):
        it.put('Floor', c, FH, 'home-genkan_0_0')
        it.walk.add(it.cell(c, FH))
    side = -1 if mirror else 1
    it.prop(f"home-shoes-{'ab'[shoes]}_0_0", g - side, FH)
    it.prop('home-getabako_0_0', g + side, FH)
    # you arrive in the genkan, among the shoes; the mat is the cell below
    (arrive,) = it.doorway(g, host, front, n=1, fy=FH + 1, mat='home-genkan_0_0')
    it.put('Over Floor', g, FH + 1, 'home-doormat_0_0')

    # movement is confined to the lit floor, the genkan and the mat: the void needs no colliders
    room = it.room(name, shopEnabled=False)          # a home: nothing in it sells
    check_interior(name, it)
    return room, arrive


def build_lobby(name, host, front, office):
    """(room, arrival cell) for a tower's lobby: the one design, LOBBY. `office` is the key of the office
    floor its lift at LOBBY['up'] goes up to."""
    it = Interior(LW, LH, ox=LX, oy=LY, w=ROOM_W, h=ROOM_H)
    it.floor(lambda c, r: f"lobby-floor_{'ab'[(c + r) % 2]}")
    assert len(LOBBY['wall']) == LW and len(LOBBY['floor']) == LH, 'the lobby does not fit its floor'
    # the back wall, two rows of it; the lift that goes up is built as build_office builds its own: only its
    # top row is solid, and its lower row, the lift's doors, is a way out
    up = LOBBY['up']
    it.back_wall([(c, *LOBBY_WALL[ch]) for c, ch in enumerate(LOBBY['wall']) if c != up], 2)
    it.prop('lobby-lift_0_0', up, -2)
    for r, row in enumerate(LOBBY['floor']):
        assert len(row) == LW, row
        for c, ch in enumerate(row):
            if ch in LOBBY_FURNITURE:
                key, w = LOBBY_FURNITURE[ch]
                it.prop(key, c, r, w)

    # the entrance: one cell below the floor, the mat on it; you arrive just inside the doors
    (arrive,) = it.doorway(LOBBY['door'], host, front, n=1, mat='lobby-floor_a')
    it.put('Over Floor', LOBBY['door'], LH, 'lobby-mat_0_0')
    # the way up, after the mat (the mat is the first transporter: the tests and regress.js read it so)
    it.doorway(up, office, lift_exit(up), n=1, fy=-1, inward=1)
    fx, fy = RECEPTIONIST['at']
    assert LOBBY['floor'][fy][fx] == '.' and LOBBY['floor'][fy + 1][fx] in 'Rr', 'the receptionist is not behind the desk'
    desk = rg.make_npc(RECEPTIONIST['name'], RECEPTIONIST['sprite'], *it.cell(fx, fy), RECEPTIONIST['dialogue'],
                       staff=True, stationary=True, tends=it.cell(LOBBY['floor'][fy + 1].index('R'), fy + 1))
    room = it.room(name, npcs=[desk], shopEnabled=False)          # nothing in it sells
    check_interior(name, it, flavour=LOBBY_FLAVOUR, wide=())
    return room, arrive


def build_office(name, host, front):
    """(room, arrival cell) for an office floor, OFFICE, OW x OH at (OX, OY), with its lift on the back wall at floor
    column OFFICE['lift']. Its threshold on the lower row leads down to `front` in `host`.
    `host` is the lobby's key and `front` the cell you step out on there (lift_exit).
    The back wall is inside the room's outline (view=True): on a landscape phone the room is then too tall
    to be held, and the camera follows you up to the lift instead of leaving it off the top of the screen."""
    lift = OFFICE['lift']
    it = Interior(OW, OH, ox=OX, oy=OY, w=ROOM_W, h=ROOM_H)
    it.floor(lambda c, r: 'home-wood-floor_0_0')
    assert len(OFFICE['wall']) == OW and len(OFFICE['floor']) == OH, 'the office does not fit its floor'
    rc, rr, rw, rh = OFFICE['rug']
    for c in range(rc, rc + rw):
        for r in range(rr, rr + rh):
            it.put('Over Floor', c, r, 'openplan-rug_0_0')
    # the back wall, two rows of it: panelling, the panes, and where the lift stands only its top row is solid,
    # its lower row, the lift's doors, being the way out
    pieces, panes = [], 0
    for c, ch in enumerate(OFFICE['wall']):
        if ch == 'W':
            panes += 1
            pieces.append((c, f'openplan-window-{panes}_0_0', 2))
        elif ch in OFFICE_WALL:
            pieces.append((c, *OFFICE_WALL[ch]))
    it.back_wall(pieces, 2, view=True)
    it.prop('lobby-lift_0_0', lift, -2)
    for r, row in enumerate(OFFICE['floor']):
        assert len(row) == OW, row
        for c, ch in enumerate(row):
            if ch in OFFICE_AT_WALL:
                assert r == 0, f'{name}: {ch} stands against the wall, on row 0'
                key, w = OFFICE_AT_WALL[ch]
                it.stand(key, c, 0, w)
            elif ch in OFFICE_FURNITURE:
                key, w, h = OFFICE_FURNITURE[ch]
                it.prop(key, c, r, w, h)

    # the way down: no mat, the lift's threshold is the exit
    (arrive,) = it.doorway(lift, host, front, n=1, fy=-1, inward=1)
    room = it.room(name, shopEnabled=False)          # nothing in it sells
    # the ping-pong table is not in `flavour`: check_interior knows no 3x2 piece (play.js lint holds it)
    check_interior(name, it, flavour=OFFICE_FLAVOUR, wide=('openplan-window', 'home-kitchen'))
    return room, arrive


ORDINALS = {}          # room key -> which of its town's shops of its type it is (whose look its staff wear, #540)


def ordinal_of(key):
    return ORDINALS.get(key, 1)


def build_shop(name, host, front, family, key=None):
    """(room, arrival cell) for the shop floor behind a shopfront of `family`: the layout its row in
    tools/shopfronts.py declares (SHOP_LAYOUTS). `key`, the room's key, is not used."""
    n = ordinal_of(key)
    _, menu, shelf = SHOP_TYPES[family]
    layout = SHOP_LAYOUTS[shopfronts.interior(family)]
    it = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)
    ground = layout.get('ground', lambda c, r: 'office-warm-autotile_center')
    kit = layout.get('kit', {})
    flat = layout.get('flat', {})
    it.floor(ground)
    assert len(layout['wall']) == SW and len(layout['floor']) == SH, 'the shop does not fit its floor'
    posters = ['office-poster-menu_0_0', 'office-poster-photo_0_0']
    back = layout.get('back', 'office-wall-white_0_0')
    depth = 1 if callable(back) else rg.sprite_cells(back)[1]    # one row of it, as a konbini's, unless its tile is taller
    pieces, c = [], 0                 # west to east: the wall's tile, or a kit piece with rows in place of it
    while c < SW:
        piece = kit.get(layout['wall'][c], ())
        key, w = piece[:2] if len(piece) == 3 else (back(c) if callable(back) else back, 1)
        assert len(piece) < 3 or piece[2] == depth, f'{key} is not as deep as the wall'
        pieces.append((c, key, w))
        c += w
    it.back_wall(pieces, depth, view=depth > 1)
    for c, ch in enumerate(layout['wall']):
        if ch == 'p':
            it.put('Other', c, -1, posters.pop(0))
        elif ch in kit and len(kit[ch]) == 2:
            it.put('Other', c, -1, kit[ch][0])
    for r, row in enumerate(layout['floor']):
        assert len(row) == SW, row
        for c, ch in enumerate(row):
            if ch in kit:
                key, w, *tall = kit[ch]
                if tall:
                    it.stand(key, c, r, w, tall[0])
                else:
                    it.prop(key, c, r, w)
            elif ch in flat:
                it.put('Over Floor', c, r, flat[ch])
            elif ch == '_':
                it.solid(c, r)
            elif ch == 'S':
                it.prop(shelf, c, r)
            elif ch == 'P':
                it.prop('office-plant-a_0_0', c, r)
            elif ch == 'C':
                it.prop('office-counter2_0_0', c, r, 2)
                it.put('Tops', c + 1, r, 'office-register_0_0')
            elif ch == 'B':
                it.prop('office-counter2_0_0', c, r, 2)
            elif ch == 'T':
                it.prop('izakaya-stool_0_0', c, r)
    for key, c, r in layout.get('hung', ()):
        it.put('Tops', c, r, key)

    # the way out: one cell below the floor, the mat on it
    (arrive,) = it.doorway(layout['door'], host, front, n=1, mat=ground)
    it.put('Over Floor', layout['door'], SH, 'lobby-mat_0_0')
    staff = shop_staff(name, layout, family, it.cell, n)
    room = it.room(name, npcs=staff,
                   shopEnabled=False,                # not a store: no stamp, and the shelves are only to look at...
                   # ...but the counter sells this type's short list (Shop.VENUES), unless nothing here is sold
                   **({'shopMenu': menu} if layout.get('sells', True) else {}),
                   **layout.get('flags', {}))
    stand_clear(name, it, staff)
    check_interior(name, it, flavour=SHOP_FLAVOUR, wide=())
    return room, arrive


def build_bar(name, host, front, family, key=None):
    """(room, arrival cell) for the karaoke bar: the layout BAR, on the shop's floor. `key` is not used."""
    n = ordinal_of(key)
    _, menu, _ = SHOP_TYPES[family]
    it = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)
    it.floor(lambda c, r: f"karaoke-in-floor-{'ab'[(c + r) % 2]}_0_0")
    assert len(BAR['wall']) == SW and len(BAR['floor']) == SH, 'the bar does not fit its floor'
    it.back_wall([(c, *BAR_WALL[ch]) for c, ch in enumerate(BAR['wall']) if ch in BAR_WALL], 2, view=True)
    for r, row in enumerate(BAR['floor']):
        assert len(row) == SW, row
        for c, ch in enumerate(row):
            if ch in BAR_FURNITURE:
                key, w = BAR_FURNITURE[ch]
                it.prop(key, c, r, w)
            elif ch in BAR_STANDS:
                it.stand(BAR_STANDS[ch], c, r)
    (arrive,) = it.doorway(BAR['door'], host, front, n=1, mat='karaoke-in-floor-a_0_0')
    it.put('Over Floor', BAR['door'], SH, 'karaoke-in-mat_0_0')
    staff = shop_staff(name, BAR, family, it.cell, n)
    room = it.room(name, npcs=staff, shopEnabled=False, shopMenu=menu)
    stand_clear(name, it, staff)
    check_interior(name, it, flavour=BAR_FLAVOUR, wide=('karaoke-in-wall-screen',))
    return room, arrive


def build_museum(name, host, front, family, key=None):
    """(room, arrival cell) for Toyama's Glass Art Museum: the gallery MUSEUM, on the lobby's floor."""
    it = Interior(LW, LH, ox=LX, oy=LY, w=ROOM_W, h=ROOM_H)
    it.floor(lambda c, r: f"lobby-floor_{'ab'[(c + r) % 2]}")
    assert len(MUSEUM['floor']) == LH, 'the museum does not fit its floor'
    it.back_wall([(c, 'toyama-museum-in-wall_0_0', 1) for c in range(LW)], 2, view=True)
    for r, row in enumerate(MUSEUM['floor']):
        assert len(row) == LW, row
        for c, ch in enumerate(row):
            if ch in MUSEUM_STANDS:
                it.stand(MUSEUM_STANDS[ch], c, r)
            elif ch in MUSEUM_FURNITURE:
                sprite, w, h = MUSEUM_FURNITURE[ch]
                it.prop(sprite, c, r, w, h)
    # the entrance, as a lobby's: one cell below the floor, the mat on it
    (arrive,) = it.doorway(MUSEUM['door'], host, front, n=1, mat='lobby-floor_a')
    it.put('Over Floor', MUSEUM['door'], LH, 'lobby-mat_0_0')
    room = it.room(name, shopEnabled=False)          # nothing in it sells
    # the boat, the reeds and the works stand on the floor: play.js lint (flavour-no-front) holds their fronts
    check_interior(name, it, flavour=('toyama-museum-in-desk',), wide=())
    return room, arrive


def build_port_tower(name, host, front, family, key):
    """(lobby, arrival cell, {'Lookout...': lookout}) for Toyama's port tower: the lobby TOWER, whose lift on the
    back wall goes up to the lookout LOOKOUT, whose lift is a sill in its front edge (the held-key rule)."""
    low = Interior(TW, TH, oy=TY, w=ROOM_W, h=ROOM_H)
    high = Interior(UW, UH, oy=UY, w=ROOM_W, h=ROOM_H)
    up = 'Lookout' + key[len(rg.SHOP_PREFIX):]       # as an office takes its lobby's: LookoutToyama_37_8
    lift, sill = TOWER['wall'].index('L'), LOOKOUT['lift']
    assert len(TOWER['wall']) == TW and len(TOWER['floor']) == TH, 'the tower does not fit its floor'
    assert len(LOOKOUT['floor']) == UH and all(len(row) == UW for row in LOOKOUT['floor']), 'nor the lookout'
    # a held key repeats the step after the fade: in front of each end of the lift, plain floor
    assert TOWER['floor'][0][lift:lift + 2] == '..', f'{name}: something stands in front of the lift'
    assert LOOKOUT['floor'][UH - 2][sill:sill + 2] == '..', f'{name}: something stands in front of the sill'
    assert TOWER['floor'][TH - 1][TOWER['door']] == '.', f'{name}: something stands inside the door'

    # the lobby: the lift's top row solid, its doors walked into
    low.floor(lambda c, r: f"lobby-floor_{'ab'[(c + r) % 2]}")
    low.back_wall([(c, TOWER_WALL[ch], 1) for c, ch in enumerate(TOWER['wall']) if ch in TOWER_WALL], 2, view=True)
    low.prop('toyama-tower-in-lift_0_0', lift, -2, 2, 1)
    low.view |= {low.cell(lift + i, -2) for i in (0, 1)}
    for r, row in enumerate(TOWER['floor']):
        for c, ch in enumerate(row):
            if ch == 'P':
                low.prop('lobby-plant_0_0', c, r)
    # the street doorway first, so the room's first transporter is its mat
    (arrive,) = low.doorway(TOWER['door'], host, front, n=1, mat='lobby-floor_a')
    low.put('Over Floor', TOWER['door'], TH, 'lobby-mat_0_0')
    below = low.doorway(lift, up, [high.cell(sill + i, UH - 1) for i in (0, 1)], n=2, fy=-1, inward=1,
                        mat='lobby-floor_a')

    # the lookout: boards, the window wall, two sofas facing it, the sill down
    high.floor(lambda c, r: 'home-wood-floor_0_0')
    high.back_wall([(n * 2, f'toyama-tower-in-window-{n + 1}_0_0', 2) for n in range(LOOKOUT['panes'])], 3, view=True)
    for r, row in enumerate(LOOKOUT['floor']):
        for c, ch in enumerate(row):
            if ch == 'S':
                high.prop('lobby-sofa-back_0_0', c, r, 2, 1)
    above = high.doorway(sill, key, below, n=2, mat='home-wood-floor_0_0')
    high.put('Over Floor', sill, UH, 'toyama-tower-in-sill_0_0')
    assert above == [high.cell(sill + i, UH - 1) for i in (0, 1)], f'{name}: the lift does not meet itself'

    room = low.room(name, shopEnabled=False)          # nothing in it sells
    check_interior(name, low, flavour=('toyama-tower-in-board',), wide=())
    lookout = high.room(interiors.named(rg._cfg, 'Lookout', host), shopEnabled=False, daylight=True)
    return room, arrive, {up: lookout}


def build_arcade(name, host, front, family, key=None):
    """(room, arrival cell) for Shinsekai's retro arcade: the layout ARCADE, on the shop's floor. Nothing is sold."""
    n = ordinal_of(key)
    it = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)
    it.floor(lambda c, r: f"arcade-in-floor-{'ab'[(c + r) % 2]}_0_0")
    assert len(ARCADE['wall']) == SW and len(ARCADE['floor']) == SH, 'the arcade does not fit its floor'
    it.back_wall([(c, *ARCADE_WALL[ch]) for c, ch in enumerate(ARCADE['wall']) if ch in ARCADE_WALL], 2, view=True)
    for r, row in enumerate(ARCADE['floor']):
        assert len(row) == SW, row
        for c, ch in enumerate(row):
            if ch in ARCADE_FURNITURE:
                key, w = ARCADE_FURNITURE[ch]
                it.prop(key, c, r, w)
            elif ch in ARCADE_STANDS:
                it.stand(ARCADE_STANDS[ch], c, r)
    (arrive,) = it.doorway(ARCADE['door'], host, front, n=1, mat='arcade-in-floor-a_0_0')
    it.put('Over Floor', ARCADE['door'], SH, 'arcade-in-mat_0_0')
    staff = shop_staff(name, ARCADE, family, it.cell, n)
    room = it.room(name, npcs=staff, shopEnabled=False)
    stand_clear(name, it, staff)
    check_interior(name, it, flavour=ARCADE_FLAVOUR, wide=())
    return room, arrive


def build_chaya(name, host, front, family, key=None):
    """(room, arrival cell) for a Higashi Chaya teahouse: its layout in CHAYA, on the shop's floor."""
    n = ordinal_of(key)
    _, menu, _ = SHOP_TYPES[family]
    spec = CHAYA[shopfronts.interior(family)]
    it = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)
    assert len(spec['wall']) == SW and len(spec['floor']) == SH, 'the teahouse does not fit its floor'
    it.floor(lambda c, r: f"{spec['tatami']}_{'w' if (c + r) % 2 == 0 else 'e'}")
    it.put('Floor', spec['door'], SH - 1, 'home-agari_0_0')      # the step board you come up over
    pieces, c = [], 0
    while c < SW:
        key, w = CHAYA_WALL.get(spec['wall'][c], (spec['earth'], 1))
        pieces.append((c, key, w))
        c += w
    it.back_wall(pieces, 2, view=True)
    cushions = 0
    for r, row in enumerate(spec['floor']):
        assert len(row) == SW, row
        for c, ch in enumerate(row):
            if ch == 'z':
                it.put('Over Floor', c, r, spec['cushions'][cushions % 2])
                cushions += 1
            elif ch in CHAYA_FURNITURE:
                key, w = CHAYA_FURNITURE[ch]
                it.prop(key, c, r, w)
            elif ch in CHAYA_AT_WALL:
                assert r == 0, f'{ch} must stand against the wall'
                key, w = CHAYA_AT_WALL[ch]
                it.stand(key, c, 0, w)
            elif ch in CHAYA_STANDS:
                it.stand(CHAYA_STANDS[ch], c, r)
    (arrive,) = it.doorway(spec['door'], host, front, n=1, mat='home-genkan_0_0')
    it.put('Over Floor', spec['door'], SH, 'home-doormat_0_0')      # the houses' sign for the way out
    staff = shop_staff(name, spec, family, it.cell, n)
    room = it.room(name, npcs=staff, shopEnabled=False, shopMenu=menu)
    stand_clear(name, it, staff)
    check_interior(name, it, flavour=CHAYA_FLAVOUR, wide=())
    return room, arrive


# Asahikawa Station's hall (issue #502): a concourse with no platform, on the lobby's floor (LW x LH), in the
# station kit (tools/generate_station_art.py). No train stops (#446): the gates are shut, the board says no service.
#   floor: . free   Mmm the ticket machines (3x2)   E e the cabinets that end the gate line (1x2, standing on this
#          cell)   G a shut gate (1x2, solid)   Kkkk the 7-Eleven kiosk (4x3: its counter sells)   B a bench (2x2,
#          standing on this cell; a seat)   P Q a planter (2x2, standing on this cell)   : the tactile path
#   a lower-case letter only shows the cells a wide piece covers
CONCOURSE = dict(floor=['MmmEGGeKkkk',     # the gate line, every cell solid
                        'mmm..:.kkkk',
                        '.....:.kkkk',
                        'bb...:.....',     # the kiosk's front
                        'Bb.pp:qq.bb',
                        '...Pp:Qq.Bb'],
                 door=5, names=(0, 8), departures=3)
CONCOURSE_FURNITURE = {'M': ('station-ticket-machines_0_0', 3, 2), 'K': ('station-kiosk_0_0', 4, 3)}
CONCOURSE_STANDS = {'E': ('station-gate-end-w_0_0', 1), 'e': ('station-gate-end-e_0_0', 1),
                    'G': ('station-gate-shut_0_0', 1), 'B': ('station-bench_0_0', 2),
                    'P': ('station-planter-a_0_0', 2), 'Q': ('station-planter-b_0_0', 2)}
CONCOURSE_FLAVOUR = ('station-gate-shut',)


def build_concourse(name, host, front, family, key=None):
    """(room, arrival cell) for Asahikawa Station's hall: the layout CONCOURSE, on the lobby's floor. Nothing
    but the kiosk sells, and no train stops: it is not a config.stations room."""
    it = Interior(LW, LH, ox=LX, oy=LY, w=ROOM_W, h=ROOM_H)
    assert len(CONCOURSE['floor']) == LH, 'the concourse does not fit its floor'
    it.floor(lambda c, r: 'station-floor_0_0' if r == 0 else 'station-concourse_0_0')
    # the back wall, two rows of the branch line's green, the town's name board at each end, the board over the gates
    it.back_wall([(c, 'station-wall-green_0_0', 1) for c in range(LW)], 2, view=True)
    for c in CONCOURSE['names']:
        it.put('Other', c, -1, 'station-name-asahikawa_0_0')
    it.put('Tops', CONCOURSE['departures'], -2, 'station-departures-none_0_0')
    for r, row in enumerate(CONCOURSE['floor']):
        assert len(row) == LW, row
        for c, ch in enumerate(row):
            if ch in CONCOURSE_FURNITURE:
                key, w, h = CONCOURSE_FURNITURE[ch]
                it.prop(key, c, r, w, h)
            elif ch in CONCOURSE_STANDS:
                key, w = CONCOURSE_STANDS[ch]
                it.stand(key, c, r, w)
            elif ch == ':':
                it.put('Over Floor', c, r, 'station-tactile-stop_0_0' if r in (1, LH - 1) else 'station-tactile-v_0_0')
    assert all(ch not in '.:' for ch in CONCOURSE['floor'][0]), 'a way through the gate line: no train stops here'
    (arrive,) = it.doorway(CONCOURSE['door'], host, front, n=1, mat='station-concourse_0_0')
    it.put('Over Floor', CONCOURSE['door'], LH, 'lobby-mat_0_0')
    # no lanternLight: a concourse is lit at night, as Flinders Street's
    room = it.room(name, shopEnabled=False)
    check_interior(name, it, flavour=CONCOURSE_FLAVOUR, wide=())
    kiosk = CONCOURSE['floor'][0].index('K')
    assert all(it.cell(kiosk + dx, 3) in it.reached for dx in range(4)), f'{name}: the kiosk cannot be walked up to'
    return room, arrive


def build_zuihoden(name, host, front, family, key=None):
    """(room, arrival cell) for Zuihoden's worship room: the layout ZUIHODEN, on the shop's floor. Nothing is sold."""
    it = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)
    ground = lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0"
    it.floor(ground)
    assert len(ZUIHODEN['wall']) == SW and len(ZUIHODEN['floor']) == SH, 'Zuihoden does not fit its floor'
    it.back_wall([(c, *ZUIHODEN_WALL[ch]) for c, ch in enumerate(ZUIHODEN['wall']) if ch in ZUIHODEN_WALL], 2, view=True)
    for r, row in enumerate(ZUIHODEN['floor']):
        assert len(row) == SW, row
        for c, ch in enumerate(row):
            if ch in ZUIHODEN_FURNITURE:
                key, w = ZUIHODEN_FURNITURE[ch]
                it.prop(key, c, r, w)
            elif ch in ZUIHODEN_STANDS:
                it.stand(ZUIHODEN_STANDS[ch], c, r)
    (arrive,) = it.doorway(ZUIHODEN['door'], host, front, n=1, mat=ground)
    it.put('Over Floor', ZUIHODEN['door'], SH, 'lobby-mat_0_0')
    room = it.room(name, shopEnabled=False, lanternLight=True)
    check_interior(name, it, flavour=ZUIHODEN_FLAVOUR, wide=())
    return room, arrive


def build_tower_lobby(name, host, front, family, key=None):
    """(room, [arrival cells]) for a tower's lift lobby: its layout in TOWER_LOBBIES (Tsutenkaku's TOWER_LOBBY,
    Tokyo Tower's FOOT_TOWN), on a floor of its own as big as the layout. `front` is the cell in front of the
    street door, or a list of one for each leaf. The lift on the back wall is stamped sealed; its two lower cells
    are inside the room's outline, so once tools/generate_tower_deck.py opens them they are walked into. A layout
    that `sells` sells its front's list (SHOP_TYPES) at its counter; any other sells nothing."""
    lay = TOWER_LOBBIES[family]
    width, height = len(lay['wall']), len(lay['floor'])
    it = Interior(width, height, ox=(ROOM_W - width) // 2, oy=5, w=ROOM_W, h=ROOM_H)
    it.floor(lambda c, r: f"lobby-floor_{'ab'[(c + r) % 2]}")
    assert it.ox >= 1 and it.oy + height + 1 < ROOM_H, 'the lobby does not fit its room'
    lift, walls = lay['wall'].index('L'), lay.get('walls', {})
    it.back_wall([(c, 'lobby-wall_0_0', 1) for c, ch in enumerate(lay['wall']) if ch == 'p'], 2)
    for c, ch in enumerate(lay['wall']):
        if ch in walls:
            it.prop(walls[ch], c, -2, 2, 2)
    it.prop(lay['lift'], lift, -2, 2, 2)
    it.view |= {it.cell(lift, -1), it.cell(lift + 1, -1)}      # not the whole wall (#481): only what is walked into
    for r, row in enumerate(lay['floor']):
        assert len(row) == width, row
        for c, ch in enumerate(row):
            if ch in lay['kit']:
                piece, w = lay['kit'][ch]
                it.prop(piece, c, r, w)
            elif ch == 'S':
                it.stand(lay['sign'], c, r)
    assert lay['floor'][0][lift:lift + 2] == '..', 'something stands in front of the lift'
    assert lay['door'] == lift, 'the two leaves of the street door are not in the columns of the lift'
    # the way out: both leaves of the street door, each with its own mat; you arrive just inside the leaf you came by
    inside = it.doorway(lay['door'], host, front, n=2, mat='lobby-floor_a')
    for c in (lay['door'], lay['door'] + 1):
        it.put('Over Floor', c, height, 'lobby-mat_0_0')
    if lay.get('sells'):
        c, r, _, who, sprite, lines = lay['clerk']       # behind the gift counter, on the row above it (#540)
        staff = [rg.make_npc(who, sprite, *it.cell(c, r), list(lines), staff=True, stationary=True,
                             tends=it.cell(c, r + 1))]
        room = it.room(name, npcs=staff, shopEnabled=False, shopMenu=SHOP_TYPES[family][1])
        stand_clear(name, it, staff)
    else:
        room = it.room(name, shopEnabled=False)      # nothing in it sells: no shopMenu
    flavour = (lay['sign'].removesuffix('_0_0'), *(k.removesuffix('_0_0') for k in walls.values()))
    check_interior(name, it, flavour=flavour + (('omiyage-in-counter',) if lay.get('sells') else ()),
                   wide=tuple(k.removesuffix('_0_0') for k in walls.values()))
    return room, inside


def build_keep(name, host, front, family, key=None):
    """(room, arrival cell) for a castle keep (KEEPS, by its interior key): the hall on its floor and, over its
    back wall in the same room, the lookout, reached by a flat stair walked up through the lookout's floor to a
    hatch, as in a pagoda (#556). Nothing is sold."""
    lay = KEEPS[shopfronts.interior(family)]
    wall, floor, door, art, ground = lay['wall'], lay['floor'], lay['door'], lay['art'], lay['ground']
    fw, fh = len(wall), len(floor)
    it = Interior(fw, fh, oy=KEEP_Y, w=ROOM_W, h=KEEP_H)
    stair = wall.index('U')
    assert fh == 5 and all(len(row) == fw for row in floor), f'{name}: the keep does not fit its floor'
    assert KEEP_Y - 8 >= 1 and KEEP_Y + fh + 1 < KEEP_H, f'{name}: the keep does not fit its room'
    # the stair's column is free floor all the way down, and is not the door's
    assert all(row[stair] == '.' for row in floor), f'{name}: something stands in the stair\'s column'
    assert stair != door and floor[-1][door] == '.', f'{name}: the stair stands in the street door\'s line'

    # the hall: the boards, the back wall two rows high with the stair's column left out, the stands
    it.floor(ground)
    it.back_wall([(c, *lay['walls'][ch]) for c, ch in enumerate(wall) if ch in lay['walls']], 2, view=True)
    for r, row in enumerate(floor):
        for c, ch in enumerate(row):
            if ch in lay['stands']:
                assert r == 0 or not lay.get('against_wall'), f'{name}: {ch} stands off the back wall'
                piece, w = lay['stands'][ch]
                it.stand(piece, c, r, w)

    # the lookout, over the back wall: its wall of panes and plain bays (as back_wall(view=True) puts one),
    # its boards, the cut edge of its floor on every column
    pieces, c = [], 0
    while c < fw:
        w = 2 if c in lay['panes'] else 1
        pieces.append((c, f"{art}window-{lay['panes'].index(c) + 1}_0_0" if w == 2 else f'{art}wall_0_0', w))
        c += w
    assert c == fw, f'{name}: the panes and plain bays do not fill the lookout\'s wall'
    for c, piece, w in pieces:
        it.prop(piece, c, -8, w, 2)
        it.view |= {it.cell(c + dx, -8 + dy) for dx in range(w) for dy in (0, 1)}
    for c in range(fw):
        for r in (-6, -5, -4):
            it.put('Floor', c, r, ground(c, r))
            it.walk.add(it.cell(c, r))
        it.put('Floor', c, -3, f'{art}edge_0_0')
    # the stair: one flat sprite through the cut edge and both wall rows, and the hatch it comes out of
    it.put('Over Floor', stair, -3, f'{art}stair-up_0_0')
    it.walk |= {it.cell(stair, r) for r in (-3, -2, -1)}
    it.put('Over Floor', stair, -4, f'{art}stair-down_0_0')

    # the street door (the mat is the room's one transporter)
    (arrive,) = it.doorway(door, host, front, n=1, mat=ground)
    it.put('Over Floor', door, fh, 'lobby-mat_0_0')
    room = it.room(name, shopEnabled=False)          # nothing in it sells; lit, as the halls were
    check_interior(name, it, flavour=lay['flavour'], wide=lay['wide'])
    return room, arrive


def build_gassho(name, host, front, family, key=None):
    """(room, arrival cell) for the gassho farmhouse museum: the layout GASSHO, on the shop's floor. Nothing is sold."""
    it = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)
    assert len(GASSHO['wall']) == SW and len(GASSHO['floor']) == SH, 'the farmhouse does not fit its floor'
    it.floor(lambda c, r: 'home-wood-floor_0_0')
    it.put('Floor', GASSHO['door'], SH - 1, 'home-agari_0_0')     # the step board you come up over
    it.back_wall([(c, *GASSHO_WALL[ch]) for c, ch in enumerate(GASSHO['wall']) if ch in GASSHO_WALL], 2, view=True)
    cushions = 0
    for r, row in enumerate(GASSHO['floor']):
        assert len(row) == SW, row
        for c, ch in enumerate(row):
            if ch == 'z':
                it.put('Over Floor', c, r, GASSHO['cushions'][min(cushions, 1)])
                cushions += 1
            elif ch in GASSHO_FURNITURE:
                key, w, h = GASSHO_FURNITURE[ch]
                it.prop(key, c, r, w, h)
            elif ch in GASSHO_STANDS:
                assert r == 0, f'{ch} must stand against the wall'
                it.stand(GASSHO_STANDS[ch], c, r)
    (arrive,) = it.doorway(GASSHO['door'], host, front, n=1, mat='home-genkan_0_0')
    it.put('Over Floor', GASSHO['door'], SH, 'home-doormat_0_0')     # the houses' sign for the way out
    room = it.room(name, shopEnabled=False)
    check_interior(name, it, flavour=GASSHO_FLAVOUR, wide=('gassho-in-wall-tools',))
    return room, arrive


def build_daibutsuden(name, host, front, family, key=None):
    """(room, arrival cell) for the Great Buddha Hall: the layout DAIBUTSUDEN, on the lobby's floor under a wall
    three rows deep. Nothing is sold."""
    spec = DAIBUTSUDEN
    it = Interior(LW, LH, ox=LX, oy=LY, w=ROOM_W, h=ROOM_H)
    assert len(spec['wall']) == LW and len(spec['floor']) == LH, 'the hall does not fit its floor'
    ground = lambda c, r: 'daibutsuden-in-floor_0_0'
    it.floor(ground)
    it.back_wall([(c, *DAIBUTSUDEN_WALL[ch]) for c, ch in enumerate(spec['wall']) if ch in DAIBUTSUDEN_WALL],
                 spec['depth'], view=True)
    for r, row in enumerate(spec['floor']):
        assert len(row) == LW, row
        for c, ch in enumerate(row):
            if ch == 'b':
                assert r == 0 and spec['wall'][c] in 'Bb', 'his platform lies under him, on the first row'
                it.solid(c, r)
            elif ch in DAIBUTSUDEN_FURNITURE:
                it.prop(DAIBUTSUDEN_FURNITURE[ch], c, r)
            elif ch in DAIBUTSUDEN_STANDS:
                it.stand(DAIBUTSUDEN_STANDS[ch], c, r, 1, 3)
    (arrive,) = it.doorway(spec['door'], host, front, n=1, mat=ground)
    it.put('Over Floor', spec['door'], LH, 'lobby-mat_0_0')
    room = it.room(name, shopEnabled=False, lanternLight=True)
    check_interior(name, it, flavour=DAIBUTSUDEN_FLAVOUR, wide=())
    return room, arrive


# a layout key with a room of its own (tools/shopfronts.py FRONTS) -> what builds it instead of build_shop.
# A builder is called (name, host, front, family, key) and returns (room, arrive), or (room, arrive, {key: room})
# with the rooms up from it (the port tower's lookout)
SHOP_BUILDERS = {'bar': build_bar, 'arcade': build_arcade, 'chaya-bengara': build_chaya, 'chaya-gunjo': build_chaya,
                 'concourse': build_concourse, 'zuihoden': build_zuihoden, 'glass-museum': build_museum,
                 'port-tower': build_port_tower, 'okayama-keep': build_keep, 'gassho': build_gassho,
                 'daibutsuden': build_daibutsuden, 'himeji-keep': build_keep,
                 'tsutenkaku': build_tower_lobby, 'tokyo-tower': build_tower_lobby, 'hikone-keep': build_keep}


# the stools a till is ordered from (src/utils/Seats.js): a counter behind one is bumped from it
STOOLS = ('izakaya-stool', 'whisky-in-stool', 'ramenya-in-stool')


def shop_staff(name, layout, family, cell_of, n=1):
    """The staff of a shop floor (#466, #540): staff (#492), standing still, facing the customer, saying the
    front's lines, each tending the counter they serve. Who: the front's row in SHOP_CLERKS for the layout's
    `clerk` cell, in SHOP_SERVERS for its `server` cell (a row's sprite set may be one for each shop of the
    type, the `n`th in door order). Where:
      a clerk on free floor: behind the counter (the row above it) or at its end, never in the door's column;
      a clerk anywhere else (the closed floor of a kitchen, a fixture's cell, row -1: the wall's lower row) has
      the counter right below them, and is never walked to;
      a server on free floor out of the door's column, tending the counter's first cell, or nothing."""
    at = lambda cc, rr: layout['floor'][rr][cc] if 0 <= cc < SW and 0 <= rr < SH else ' '
    look = lambda sprite: sprite if isinstance(sprite, str) else sprite[(n - 1) % len(sprite)]
    staff = []
    if 'clerk' in layout:
        c, r, counter = layout['clerk']
        if at(c, r) == '.':
            assert any(at(*cell) in counter for cell in ((c, r + 1), (c - 1, r), (c + 1, r))), \
                f'{name}: the clerk at {(c, r)} is not behind the counter or at its end'
            assert c != layout['door'], f'{name}: the clerk at {(c, r)} stands in line with the door'
        else:
            assert at(c, r + 1) in counter, f'{name}: the clerk at {(c, r)} is not on free floor, nor behind the counter'
        assert family in SHOP_CLERKS, f'{name}: {family} has a clerk cell and no row in SHOP_CLERKS'
        who, sprite, lines = SHOP_CLERKS[family]
        till = next(cell for cell in ((c, r + 1), (c - 1, r), (c + 1, r)) if at(*cell) in counter)
        staff.append(rg.make_npc(who, look(sprite), *cell_of(c, r), list(lines), staff=True, stationary=True,
                                 tends=cell_of(*till)))
    if 'server' in layout:
        c, r, counter = layout['server']
        assert at(c, r) == '.', f'{name}: the server at {(c, r)} is not on free floor'
        assert c != layout['door'], f'{name}: the server at {(c, r)} stands in line with the door'
        assert family in SHOP_SERVERS, f'{name}: {family} has a server cell and no row in SHOP_SERVERS'
        who, sprite, lines = SHOP_SERVERS[family]
        till = next(((cc, rr) for rr in range(SH) for cc in range(SW) if counter and at(cc, rr) in counter), None)
        staff.append(rg.make_npc(who, look(sprite), *cell_of(c, r), list(lines), staff=True, stationary=True,
                                 tends=till and cell_of(*till)))
    return staff


def stand_clear(name, it, npcs):
    """Hold a finished room to the people standing still in it: every other free cell is still walked to
    round them. Their cells leave `it.reached`, so check_interior, called after this, also holds that
    nothing it knows to be bumped has lost its front cell."""
    taken = {(n['gridX'], n['gridY']) for n in npcs}
    left = it.reached - taken
    still = interiors.reachable(left, [(t['gridX'], t['gridY']) for t in it.exits])
    assert still == left, f'{name}: somebody standing still shuts off {sorted(left - still)}'
    it.reached = left


def check_interior(name, it, flavour=FLAVOUR, wide=('home-kotatsu', 'home-irori')):
    """Every flavour object of a finished home (lobby, shop) can be bumped from the
    cell in front of it, or from a stool there that is got on from a cell in front of
    it (a ramen counter). (That every free cell can be walked to from the way in is
    Interior.room's own check; `it.reached` is what it found.)"""
    things = it.b.L['Collidables']
    stool = lambda x, y: f'{x},{y}' in things and rg._pal[things[f'{x},{y}']].startswith(STOOLS)
    front = lambda x, y: (x, y) in it.reached or (stool(x, y) and (x, y + 1) in it.reached)
    bumps = 0
    for xy, idx in things.items():
        key = rg._pal[idx]
        if key.startswith(flavour):
            x, y = map(int, xy.split(','))
            w, h = (2, 2) if key.startswith(wide) else (1, 2) if y < it.oy else (1, 1)
            assert all(front(x + dx, y + h) for dx in range(w)), f'{name}: {key} at {xy} has no cell in front'
            bumps += 1
    assert bumps, f'{name}: nothing to bump'


# ---- finding the houses ---------------------------------------------------------
def find_houses(cfg, host, kind='house'):
    """Every house front in `host` (or, for kind 'lobby', every tower), in
    (y, x) order of its door, as dicts: key / n / name / door / doors / front /
    family / origin, plus `excluded` (not one: 'in use', 'shop') or `skipped`
    (one that must stay sealed, and why). `doors` are the door cells to open -
    one for a house; for a tower with a pair of doors, each that passes the
    rules - and `door` / `front` the first of them and the cell outside it.
    `kind` is a name in KINDS, or another generator's own row of the same
    shape (generate_pagodas.py finds its pagodas by these rules). The key is
    the kind, the town and the front's first door cell (key_of), so it does not
    change when another front opens or goes; `n`, the front's place in door
    order among those given a key, is only for the display name (issue #487)."""
    import blog_to_npc as bn
    K = KINDS[kind] if isinstance(kind, str) else kind
    room = cfg['rooms'][host]
    found = []
    signs, stores = set(), set()
    for layer in room['layers']:
        for xy, idx in layer['tiles'].items():
            key = rg._pal[idx]
            x, y = map(int, xy.split(','))
            if kind == 'house' and key in SHOP_SIGNS:
                signs.add((x, y))
            elif kind == 'lobby' and key in STOREFRONTS:
                stores.add((x, y))
            elif layer['name'] == 'Collidables' and key in K['doors']:
                cells = [(x + dx, y + dy) for dx, dy in K['doors'][key]]
                dx, dy = K['doors'][key][0]
                found.append(dict(family=key.rsplit('_', 2)[0], origin=(x, y), door=cells[0], all_doors=cells,
                                  front=(cells[0][0], cells[0][1] + 1), span=(x - 1, x + 2 * dx + 1)))
    found.sort(key=lambda h: (h['door'][1], h['door'][0]))

    doors = {(t['gridX'], t['gridY']): t['targetRoom'] for t in room.get('transporters', [])}
    width, height, floored, blocked = bn.room_cells(cfg, host)
    reach = bn.reachable_cells(cfg, host)
    people = {}
    for npc in room.get('npcs', []):
        for when, s in [('always', npc)] + sorted((npc.get('states') or {}).items()):
            if s.get('gridX') is not None and s.get('gridY') is not None:
                people.setdefault((s['gridX'], s['gridY']), f"{npc['name']} ({when})")
    spots = {(x, y): label for label, (r, x, y) in bn.find_spots(cfg, [host]).items() if r == host}

    def sealed_because(door):
        """Why the door at `door` must stay sealed, or None."""
        front = (door[0], door[1] + 1)
        fkey = f'{front[0]},{front[1]}'
        if not (0 <= front[0] < width and 0 <= front[1] < height and fkey in floored and fkey not in blocked):
            return f'the cell in front of its door {front} cannot be stood on'
        if front in doors:
            return f'the cell in front of its door {front} is itself a door'
        if reach is not None and front not in reach:
            return f'the cell in front of its door {front} cannot be walked to'
        why = None
        for cell, what in ((door, 'on its door'), (front, 'in front of its door')):
            if cell in people:
                why = f'{people[cell]} stands {what} {cell}'
            elif cell in spots:
                why = f'the blog spot "{spots[cell]}" is {what} {cell}'
        return why

    houses, n = [], 0
    for h in found:
        door = h['door']
        target = next((doors[d] for d in h['all_doors'] if d in doors and not doors[d].startswith(K['prefix'])), None)
        if target:
            h['excluded'] = f'in use: its door leads to {target}'
        elif any(h['span'][0] <= x <= h['span'][1] and abs(y - door[1]) <= 1 for x, y in signs):
            h['excluded'] = 'a shop: it has a shop sign at its front'
        elif any(y == door[1] + 1 and h['span'][0] < x < h['span'][1] for x, y in stores):
            h['excluded'] = 'in use: the 7-Eleven standing across its door is its ground floor'
        else:
            n += 1
            h['n'] = n
            h['key'] = key_of(K['prefix'], host, h['all_doors'][0])
            why = {d: sealed_because(d) for d in h['all_doors']}
            h['doors'] = [d for d in h['all_doors'] if not why[d]]
            if h['doors']:
                h['door'] = h['doors'][0]
                h['front'] = (h['door'][0], h['door'][1] + 1)
            else:
                h['skipped'] = why[door]
        houses.append(h)
    labels, ordinal = K.get('labels'), {}
    for h in houses:
        if 'key' not in h:
            continue
        if labels:                  # named by its type, numbered only where the town has several of that type that open
            label = labels[h['family']]
            several = sum(1 for o in houses if 'key' in o and 'skipped' not in o and labels[o['family']] == label) > 1
            if 'skipped' not in h:
                ordinal[label] = ordinal.get(label, 0) + 1
                ORDINALS[h['key']] = ordinal[label]     # which of the town's shops of its type: whose look its staff wear
            h['name'] = interiors.named(cfg, label, host, ordinal[label] if several and 'skipped' not in h else None)
        else:                       # by its kind, with its number in door order where the town has several
            h['name'] = interiors.named(cfg, K['label'], host, h['n'] if n > 1 else None)
    return houses


def pick_layouts(host, houses):
    """A layout for every house: its own favourite (from its position) unless
    a house nearby already has that one - then the next the neighbours do not
    have, and of those the one the town has used least. Two houses side by
    side never match, and a small town shows as many layouts as it has houses."""
    placed, used = [], {name: 0 for name in LAYOUT_NAMES}
    for h in houses:
        fav = seed_of(host, h['door']) >> 8
        order = [LAYOUT_NAMES[(fav + i) % len(LAYOUT_NAMES)] for i in range(len(LAYOUT_NAMES))]
        near = {p['layout'] for p in placed
                if max(abs(p['door'][0] - h['door'][0]), abs(p['door'][1] - h['door'][1])) <= 12}
        choice = min([name for name in order if name not in near] or order, key=lambda name: used[name])
        h['layout'] = choice
        used[choice] += 1
        placed.append(h)


def apply(cfg, host, kind='house'):
    """(Re)build `host`'s houses (or, for kind 'lobby', its towers' lobbies) in
    cfg. Returns (built keys, report lines)."""
    K = KINDS[kind]
    marker, prefix, what = K['marker'], K['prefix'], K['what']
    room = cfg['rooms'][host]
    candidates = find_houses(cfg, host, kind)
    houses = [h for h in candidates if 'key' in h]
    if kind == 'house':
        pick_layouts(host, houses)
    built, lines = [], []
    for h in candidates:
        if 'excluded' in h:
            lines.append(f"not a {what}  {host} {h['family']} at {h['origin']} - {h['excluded']}")
    for h in houses:
        if 'skipped' in h:
            for cell in h['all_doors']:
                rg.shut_door(room, cell, prefix)
            lines.append(f"skipped  {h['key']} ({h['family']}, door {h['door']}) - {h['skipped']}")
            continue
        if kind == 'house':
            interior, arrive = build_interior(h['name'], host, h['front'], h['layout'], seed_of(host, h['door']), h['key'])
            interior[marker] = {'host': host, 'door': list(h['door']), 'layout': h['layout']}
            said = f"the {h['layout']} room"
        elif kind == 'shop':
            build = SHOP_BUILDERS.get(shopfronts.interior(h['family']), build_shop)
            # a front with a pair of doors (Tsutenkaku's) is given a cell in front of each leaf when both open
            pair = len(h['all_doors']) > 1
            front = [(x, y + 1) for x, y in h['doors']] if build is build_tower_lobby and len(h['doors']) > 1 else h['front']
            interior, arrive, *above = build(h['name'], host, front, h['family'], h['key'])
            kind_of = SHOP_TYPES[h['family']][1]
            interior[marker] = {'host': host, 'door': list(h['door']), 'type': kind_of}
            if pair:                                             # a pair: both are kept through a town rebuild
                interior[marker]['doors'] = [list(d) for d in h['doors']]
            said = f"the {kind_of} shop floor"
        else:
            upstairs = rg.OFFICE_PREFIX + h['key'][len(prefix):]
            interior, arrive = build_lobby(h['name'], host, h['front'], upstairs)
            interior[marker] = {'host': host, 'door': list(h['door']), 'doors': [list(d) for d in h['doors']]}
            said = 'the lobby' + (f", {len(h['doors'])} doors" if len(h['doors']) > 1 else '')
        cfg['rooms'][h['key']] = interior
        if kind == 'lobby':
            # the office floor up its lift, reached by that lift only
            floor, _ = build_office('Office' + h['name'][len(K['label']):], h['key'], lift_exit(LOBBY['up']))
            floor['office'] = {'host': host, 'lobby': h['key'], 'floor': 2}
            cfg['rooms'][upstairs] = floor
        for cell in h['all_doors']:                          # a door of a pair that may not open stays shut
            if cell not in h['doors']:
                rg.shut_door(room, cell, prefix)
        for i, cell in enumerate(h['doors']):
            # unseal the doorway and wire it in, replacing the door's transporter where it already sits
            # (append only a new one): a re-run on an unchanged world leaves config.json byte-identical.
            # A builder that returns a list of arrival cells (a pair of doors) is given door i -> cell i
            rg.open_door(room, cell, h['key'], arrive[i] if isinstance(arrive, list) else arrive)
        built.append(h['key'])
        lines.append(f"built    {h['key']} \"{h['name']}\" - {h['family']}, door {h['door']}, {said}")
        for up_key, up in (above[0] if kind == 'shop' and above else {}).items():
            # a room up from the front's room: nobody's kept door, as a Devhouse's upper floors
            up[marker] = {'host': host, 'of': h['key'], 'type': interior[marker]['type']}
            cfg['rooms'][up_key] = up
            built.append(up_key)
            lines.append(f"built    {up_key} \"{up['name']}\" - up from {h['key']}")
        if kind == 'lobby':
            built.append(upstairs)
            lines.append(f"built    {upstairs} \"{floor['name']}\" - floor 2 of {h['key']}")
    # what an earlier run left for a building that is gone: its old door (shut), and the town's rooms
    # that no house claims any more (deleted; rg.save_config deletes their maps); a tower's office floor
    # goes with its lobby
    markers = (marker, 'office') if kind == 'lobby' else (marker,)
    stale = [k for k, r in cfg['rooms'].items() if k not in built
             and any((r.get(m) or {}).get('host') == host for m in markers)]
    lines += rg.drop_stale(cfg, host, prefix, [c for h in houses if h['key'] in built for c in h['doors']], stale)
    return built, lines


def variants():
    """Every layout, plain and mirrored, as rooms - for the tests and for a
    look at them (nothing is written)."""
    out = {}
    for i, layout in enumerate(LAYOUT_NAMES):
        for mirror in (0, 1):
            seed = mirror | (i % 2) << 1 | (i // 2) << 2 | ((i + mirror) % 2) << 3 | mirror << 4
            room, arrive = build_interior(f'House · {layout}', 'Asahikawa', (0, 0), layout, seed)
            room['house'] = {'host': 'Asahikawa', 'door': [0, 0], 'layout': layout}
            out[f"{layout}{'-mirrored' if mirror else ''}"] = {'room': room, 'arrive': list(arrive)}
    return out


def office(cfg):
    """The office floor of the first tower that has a lobby, built as apply builds it, its lift going down
    to the lobby's lift_exit - in memory, for the tests and for a look at it (nothing is written)."""
    lobby = next(k for k, r in cfg['rooms'].items() if r.get('lobby'))
    room, arrive = build_office(interiors.named(cfg, 'Office', cfg['rooms'][lobby]['lobby']['host']), lobby,
                                lift_exit(LOBBY['up']))
    return {'lobby': lobby, 'room': room, 'arrive': list(arrive), 'layout': OFFICE, 'size': [OW, OH], 'origin': [OX, OY]}


def main(argv):
    named = rg.cli(__doc__, argv, ('--variants', '--office', '--dry-run', '--lobbies', '--shops'))   # --help: usage, nothing run
    cfg = rg.load_config()
    if '--variants' in argv:
        print(json.dumps({'tilePalette': cfg['tilePalette'], 'variants': variants()}))
        return 0
    if '--office' in argv:
        print(json.dumps({'tilePalette': cfg['tilePalette'], **office(cfg)}))
        return 0
    dry, lobbies = '--dry-run' in argv, '--lobbies' in argv
    only = 'lobby' if lobbies else 'shop' if '--shops' in argv else None
    have = {kind: sorted({r[K['marker']]['host'] for r in cfg['rooms'].values() if r.get(K['marker'])})
            for kind, K in KINDS.items()}
    # named towns: their houses, or with --lobbies their towers, or with --shops their shops;
    # no town: everything there is, of every kind
    jobs = [(only or 'house', t) for t in named] if named else \
        [(kind, t) for kind in ([only] if only else KINDS) for t in have[kind]]
    unknown = [t for t in named if t not in cfg['rooms'] or cfg['rooms'][t].get('interior')
               or t in cfg.get('stations', {})]
    if unknown:
        print(f'not a town: {unknown}')
        return 2
    if not jobs:
        print('no town has houses yet: name the towns to build, e.g. generate_houses.py Asahikawa')
        return 0
    built = []
    for kind, host in jobs:
        keys, lines = apply(cfg, host, kind)
        built += keys
        print('\n'.join(lines) if lines else f"{host}: no {KINDS[kind]['what']}s")
    towns = sorted({host for _, host in jobs})
    if dry:
        print(f"\ndry run: {len(built)} interior(s) would be written, nothing was.")
        return 0
    rg.save_config(cfg)
    print(f"\n{len(built)} {only or 'house'} interior(s) written. Now run config_to_tiled, then play.js lint, for:")
    print('  ' + ' '.join(built + towns))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
