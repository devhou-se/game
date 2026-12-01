#!/usr/bin/env python3
"""generate_devhouses.py — the six Devhouses, a room per floor (issues #69, #552, #558).

The houses the trips stayed in, built from their real floor plans:

  Tokyo   six floors, in Minato: the `devhouse-tokyo` block on the paved square
          north of Tokyo Tower's plaza (the district `Park`, a ported map: the
          building was stamped there once, tools/stamp_prefab.py). The ground
          floor and the one above are not ours - a locked door and the stairs,
          on the same cells as the stair hall of the floors over them - then
          3F the kitchen and the long table, 4F and 6F beds, 5F the tatami
          room, a long table on cushions, and the bath.
  Osaka   four floors on Dotonbori: the `devhouse-osaka` townhouse beside Don
          Quijote (tools/generate_osaka.py stamps it, sealed). 1F the kitchen
          and the tall table, 2F and 3F bedrooms, and on top a tatami room
          that opens onto a zen garden on the roof.

and devhouse 2's four (#552), squared off from the owner's plans at Tokyo's
scale and re-laid from the owner's corrections (#558), each stamped sealed by
its town's generator:

  Shiogama  two floors in Sendai's south-east corner by the bay: 1F the
            bedrooms, the bath, the kitchen, a counter of appliances and the
            six-seat table, two tatami rooms behind paper screens and the
            engawa; 2F two more bedrooms, three cells wide, bed-space-bed
  Kita      four floors at the east end of Shinjuku's promenade, one of them
            under the street: B1 the chill-out room, 1F (grey tile, the way in
            in its east wall) a bedroom, the courtyard room and the wet room,
            2F a bedroom open to the void over the courtyard and the landing
            behind glass, joined by a catwalk, 3F the kitchen and three beds;
            every flight runs east-west and climbs heading west, each one
            where the owner's plan draws it
  Kanazawa  a machiya in Nagamachi: 1F the living room, a tsuboniwa behind a
            fence, the bath, a Japanese room, the WC; 2F the bedrooms and the
            big tatami room with its tokonoma
  Fukuoka   one floor on the lawn north of the station plaza: the kitchen down
            the west wall and the living room, the bath, the library (its bed
            lying east-west along the back wall, the shelves under it), three
            bedrooms (the second open to the corridor), one WC

Each floor is one interior on tools/interiors.py: rooms.Devhouse<City><label>,
named "Devhouse <label> · <City>" (a phone's HUD bar shows the part before the
dot: which floor you are on). A house lists its floor labels bottom to top
and says which is the street floor; a basement is `B1` (not `B1F`: "Devhouse
B1" is the most a phone's bar holds beside the countdown). The marker's
`floor` counts from the street: 1 there, -1 for the floor below it.

The floors are data, FLOORS below: a grid of characters per floor, a string
for its back wall and one for the row below it (`front`; `east`, a column, for
a door in the east wall). Tokyo's and Osaka's are `rows=`: a wall running
east-west (`-`) is a row of its own. The four of #552 are `plan=` (#558):
rows and the lines between them interleaved, a wall running east-west a band
on its line (`-` plaster, `~` paper) that shuts the line and takes no row;
walls running north-south (`|`, `!` paper, `/` glass) keep a cell, and each
takes the floor of the room west of it with the east room's half over it, so
every floor runs to the wall. A space in a floor row is no floor at all, void
(Kita 2F's drop over the courtyard), and in the back wall no wall piece over
it. Every floor has at most 60% of its laid cells to stand
on (tools/tests/devhouse.test.js): a new piece goes on the footprint, not on
a wider floor.

Stairs are hidden exits laid with a stair tile, the way a door mat is: `u`
leads to the floor above, `d` to the one below, `#` is the flight between.
Every stair cell has one ARRIVAL cell: with a `#` directly east or west of it
(a flight run east-west, drawn with the `-h` pieces), the free cell on its
other side; else the one free cell directly north or south of it with no band
between. Taking `u` on
floor N puts you on the arrival cell of `d` on floor N+1, and taking that `d`
puts you on the arrival cell of `u` on floor N. An arrival cell is never an
exit itself.

THE HELD-KEY RULE. A room change does not let go of a held key: after the
fade the same step is taken again from the cell you arrived on. So the two
ends of a flight are entered in opposite directions, and for every stair and
street door, and every direction it can be entered from, that step repeated
from the arrival cell at the other end must not land on another exit. (With
`u` and `d` side by side on the same row, holding DOWN on the ground floor's
stair took you up and straight back down, for ever.) Move a stair only with
tools/tests/devhouse.test.js open: it checks the rule from config.json.

Only the street door is a kept door (roomgen.OWNED_DOORS): the ground floor's
marker carries `door`, the other floors' markers must not.

Art: the home kit (tools/generate_house_art.py) and tools/generate_devhouse_art.py.
The roof garden is `lanternLight`: at night it dims and its stone lantern
glows (src/utils/Glows.js); the other floors are lit rooms.

Run from gamev2/:  python3 tools/generate_devhouses.py     (--help: this text, nothing run)
Before it: tools/generate_devhouse_art.py, tools/make_prefabs.py and the hosts'
generators (generate_osaka, generate_sendai, generate_shinjuku,
generate_kanazawa, generate_fukuoka), which stamp the buildings sealed.
Then:  python3 tools/config_to_tiled.py <the hosts and the nineteen rooms it lists>
       node tools/play.js lint <the same>
A re-run leaves config.json byte-identical.
"""
import sys

import roomgen as rg
from interiors import Interior, VOID

rg.cli(__doc__, sys.argv[1:])           # --help: usage, nothing run
cfg = rg.load_config()

# city: (host room, the building's sprite, its floors' letter in FLOORS, the floor labels bottom to top,
# the index of the street floor among them)
CITIES = {'Tokyo': ('Park', 'devhouse-tokyo_0_0', 'T', ['1F', '2F', '3F', '4F', '5F', '6F'], 0),
          'Osaka': ('Osaka', 'devhouse-osaka_0_0', 'O', ['1F', '2F', '3F', '4F'], 0),
          'Shiogama': ('Sendai', 'devhouse-shiogama_0_0', 'S', ['1F', '2F'], 0),
          'Kita': ('Shinjuku', 'devhouse-kita_0_0', 'N', ['B1', '1F', '2F', '3F'], 1),
          'Kanazawa': ('Kanazawa', 'devhouse-kanazawa_0_0', 'K', ['1F', '2F'], 0),
          'Fukuoka': ('Fukuoka', 'devhouse-fukuoka_0_0', 'F', ['1F'], 0)}


def shell(city, i):
    """The Interior of floor `i` (bottom up): (fw, fh, ox, oy, room height). Tokyo's two stair
    floors are the stair hall of the floors above, on the same room cells; so is Kita's
    basement, under its entrance end."""
    if city == 'Osaka':
        return 9, 10, 5, 4, 17
    if city == 'Shiogama':
        return (14, 7, 3, 4, 15) if i == 0 else (9, 4, 5, 4, 15)
    if city == 'Kita':
        return (6, 5, 10, 4, 15) if i == 0 else (12, 5, 4, 4, 15)
    if city == 'Kanazawa':
        return (9, 9, 5, 4, 16) if i == 0 else (9, 8, 5, 4, 15)
    if city == 'Fukuoka':
        return 14, 7, 3, 4, 15
    return (10, 7, 5, 4, 15) if i >= 2 else (2, 4, 13, 7, 15)


# ---- the legend ---------------------------------------------------------------------------
# 1x1, solid:
ONE = {'-': 'devhouse-wall-h_0_0', '#': 'devhouse-stairwell_0_0',
       'n': 'devhouse-chair-n_0_0', 's': 'devhouse-chair-s_0_0', 'w': 'devhouse-chair-w_0_0',
       'e': 'devhouse-chair-e_0_0', 'o': 'devhouse-stool_0_0', 't': 'devhouse-side-table_0_0',
       'c': 'devhouse-armchair_0_0', 'p': 'home-plant_0_0', 'l': 'home-andon_0_0', 'g': 'home-getabako_0_0',
       'b': 'devhouse-basin_0_0', 'x': 'devhouse-toilet_0_0', 'h': 'devhouse-shower_0_0',
       'm': 'devhouse-washer_0_0', 'r': 'devhouse-rock_0_0', 'y': 'devhouse-shrub_0_0',
       'i': 'devhouse-lantern_0_0', 'q': 'devhouse-garden-seat_0_0', 'k': 'devhouse-water-bowl_0_0',
       'a': 'openplan-beanbag-w_0_0', 'j': 'bookshop-in-wall-a_0_0'}
# more than a cell: the capital is its top-left cell, `+` the rest of its footprint (w, h)
BIG = {'B': ('home-bed_0_0', 1, 2), 'F': ('futon', 1, 2), 'Y': ('devhouse-bunk_0_0', 1, 2),
       'J': ('devhouse-sofa_0_0', 1, 3), 'Q': ('lobby-sofa_0_0', 2, 1), 'T': ('devhouse-table-wide_0_0', 4, 1),
       'M': ('devhouse-table-tall_0_0', 1, 3), 'H': ('devhouse-table-small_0_0', 1, 2),
       'X': ('devhouse-counter_0_0', 2, 1), 'A': ('devhouse-bath_0_0', 1, 2), 'C': ('devhouse-clothes-rack_0_0', 1, 2),
       'N': ('home-table_0_0', 2, 1), 'O': ('home-tokonoma_0_0', 2, 2), 'E': ('devhouse-bed-h_0_0', 2, 1),
       'W': ('devhouse-kitchen-v_0_0', 1, 3), 'U': ('lobby-sofa-back_0_0', 2, 1)}
# tall pieces walked behind: the foot on their row, drawn from the row above (key, width)
TALL = {'K': ('home-kitchen_0_0', 2), 'R': ('home-fridge_0_0', 1), 'D': ('home-tansu_0_0', 1),
        'V': ('home-tv_0_0', 1), 'S': ('home-bookshelf_0_0', 1)}
FUTONS = ['home-futon-blue_0_0', 'home-futon-rose_0_0']
CUSHIONS = ['home-zabuton-indigo_0_0', 'home-zabuton-red_0_0', 'home-zabuton-green_0_0']
FREE = '.z:'                            # what you can stand on: bare floor, a cushion, a stepping stone
WALLS = '|-#!/'                         # what a partition runs into
# partitions running north-south: `|` plaster, `!` a paper screen (#552), `/` glass (#558) -> (its run, its end,
# its face where a wall on a row of its own, `-`, meets it: `rows=` floors only)
RAILS = {'|': ('devhouse-wall-v_0_0', 'devhouse-wall-v-end_0_0', 'devhouse-wall-h_0_0'),
         '!': ('devhouse-shoji-v_0_0', 'devhouse-shoji-v-end_0_0', None),
         '/': ('devhouse-glass-v_0_0',) * 3}
# walls on the line between two rows (#558), in a `plan=` floor's lines: `-` plaster, `~` a paper screen -> the
# band's pieces: (whole, its end at a doorway west, east, joined to a strip east of it, west of it); None where
# the kit has no such piece
BANDS = {'-': ('devhouse-wall-edge_0_0', 'devhouse-wall-edge-cap-w_0_0', 'devhouse-wall-edge-cap-e_0_0',
               'devhouse-wall-edge-arm-e_0_0', 'devhouse-wall-edge-arm-w_0_0'),
         '~': ('devhouse-shoji-h_0_0', 'devhouse-shoji-h-cap-w_0_0', 'devhouse-shoji-h-cap-e_0_0',
               None, 'devhouse-shoji-h-arm-w_0_0')}
# the east half of a floor laid over a north-south wall's cell where the room east of it is laid differently
# (#558): the floor kind -> its half (tatami: by the wall cell's parity)
HALF = {'wood': 'devhouse-half-wood_0_0', 'tile': 'devhouse-half-tile_0_0', 'gravel': 'devhouse-half-gravel_0_0',
        'tatami': ('devhouse-half-tatami-w_0_0', 'devhouse-half-tatami-e_0_0')}
# the back wall, a 1x2 piece a column
BACK = {'p': 'home-wall-sand_0_0', 'n': 'home-wall-window-sand_0_0', 'u': 'home-wall-fusuma_0_0',
        's': 'home-wall-shoji_0_0', 'L': 'devhouse-door_0_0', 'f': 'devhouse-fence_0_0'}
STAIR = {'u': 'devhouse-stairs-up_0_0', 'd': 'devhouse-stairs-down_0_0'}
STAIR_H = {'u': 'devhouse-stairs-up-h_0_0', 'd': 'devhouse-stairs-down-h_0_0'}      # a flight run east-west (#558)
FLOORING = {'grey': 'devhouse-tile-grey_0_0'}          # a zone kind whose tile is not devhouse-<kind>

# The house guestbook (#561), lying on a table: one a house, on the floor everyone passes through; the floor
# cell of the table's legend letter (a `plan=` floor's cell row, not its line). Bumped, it opens the house's
# signature book on the online site (src/utils/Interactions.js, kind house-book) and says a line offline.
BOOKS = {'T3F': (2, 3), 'O1F': (3, 5), 'S1F': (12, 3), 'N1F': (6, 1), 'K1F': (3, 1), 'F1F': (3, 2)}

# What the floor is laid with, where it is not boards: (kind, x0, y0, x1, y1), floor cells.
WET = [('tile', 8, 0, 9, 2)]            # Tokyo's wet rooms, at the head of the stair hall
ZONES = {
    'T3F': WET, 'T4F': WET, 'T5F': WET + [('tatami', 0, 0, 4, 6)], 'T6F': WET,
    'O1F': [('tile', 0, 0, 2, 2)],
    'O2F': [('tile', 0, 0, 2, 2), ('tatami', 0, 4, 2, 5), ('tatami', 0, 7, 2, 9)],
    'O3F': [('tile', 0, 0, 2, 2), ('tile', 7, 9, 8, 9), ('tatami', 4, 0, 8, 2), ('tatami', 0, 6, 2, 9)],
    'O4F': [('gravel', 0, 0, 8, 3), ('tatami', 0, 5, 4, 9)],
    'S1F': [('tile', 5, 0, 5, 1), ('tile', 7, 0, 9, 1), ('tatami', 0, 3, 3, 5), ('tatami', 5, 3, 7, 5)],
    'N1F': [('grey', 0, 0, 11, 4)], 'N3F': [('tile', 11, 0, 11, 4)],
    'K1F': [('gravel', 7, 0, 8, 2), ('tile', 7, 3, 8, 5), ('tile', 8, 6, 8, 7), ('tatami', 0, 5, 3, 8)],
    'K2F': [('tatami', 0, 5, 8, 7)],
    'F1F': [('tile', 0, 5, 4, 6), ('tile', 9, 0, 10, 2), ('tatami', 6, 0, 7, 2), ('tatami', 12, 0, 13, 6)],
}

FLOORS = {
 'T1F': dict(wall='Lp', rows=['.p', '..', '..', '..'], front='=u'),
 'T2F': dict(wall='Lp', rows=['..', '#.', 'd.', '..'], front=' u'),
 'T3F': dict(wall='pnpppppppp', front='         u', rows=[
    '..K+RK+|bx',
    '..........',
    'J.nnnn.|..',
    '+.T+++.|--',
    '+.ssss.|#.',
    'p.oooo.|d.',
    '..X+X+....']),
 'T4F': dict(wall='ppnppnpppp', front='         u', rows=[
    'DY.Q+..|bx',
    '.+........',
    '.......|..',
    '.......|--',
    '.......|#.',
    'B.B.B.p|d.',
    '+.+.+.....']),
 'T5F': dict(wall='uuuuppLppp', front='         u', rows=[   # L: "Staff Only"
    'D....|.|bA',               # a long low table with six cushions round it, no beds
    '.zzz.|...+',
    'T+++.|.|.x',
    '.zzz.|.|--',
    '.......|#.',
    '.....|.|d.',
    'l...p|....']),
 'T6F': dict(wall='pnppnppppp', front='          ', rows=[   # two single beds end to end
    'B.|....|bm',
    '+.........',
    'B.|wHe.|..',
    '+.|w+e.|--',
    '.......|#.',
    'p......|d.',
    'X+X+X+....']),
 'O1F': dict(wall='pnppppppp', front='     =   ', rows=[
    'hb.|K+R..',
    '...|.....',
    'x.......g',
    '----...|#',
    '...n...|#',
    'D.wMe..|#',
    '..w+e..|#',
    '..w+e..|u',
    'p..s.....',
    'p........']),
 'O2F': dict(wall='pnppnpppp', front='         ', rows=[
    'hb.|....p',
    '...|.....',
    'x......|d',
    '----...|#',
    'B.l|..c|#',
    '+.....t|#',
    '----..c|#',
    'B..|...|u',
    '+........',
    '..l|.....']),
 'O3F': dict(wall='pnppnpppp', front='         ', rows=[
    'hb.|.B..t',
    '...|.+...',
    'x..|....l',
    '--.|-.---',
    'm........',
    '----..|du',
    't..|..|##',
    'B.....|##',
    '+..|..|--',
    '..l|....x']),
 'O4F': dict(wall='fffffffff', front='         ', rows=[
    'yyr....:y',
    '.:..k..:y',
    '.:.....:.',
    'i::::qtq.',
    '-.-------',
    '.ztz.|bC#',
    'B.B.B|.+#',
    '+.+.+|..#',
    '........d',
    'l...p|...']),
 # Shiogama 1F: three-bed room, WC, bath, kitchen; the hall, a counter of appliances; the 8J room and the
 # two-bed room on tatami behind paper screens, the stair, the six-seat table; the engawa and the entrance (the getabako
 # beside the way in, so the chairs against the east wall are got onto from the engawa)
 'S1F': dict(wall='pnpppppnppppnp', front='         =    ', plan=[
    'BBB.|x|bhA|K+R',
    '              ',
    '+++.|.|..+|...',
    '---    - -    ',
    '............X+',
    '~~ ~ ~ ~      ',
    '....!B.B!.#wMe',
    '              ',
    'zN+z!+.+!.#w+e',
    '              ',
    '....!...!.uw+e',
    '~ ~~ ~ ~      ',
    '........g.....']),
 # Shiogama 2F: the corridor, two rooms three cells wide (bed, space, bed), the stair
 'S2F': dict(wall='pnppnppnp', front='         ', plan=[
    '.........',
    '- - - -  ',
    'B.B!B.B|d',
    '         ',
    '+.+!+.+|#',
    '         ',
    'l..!...|#']),
 # Kita B1, under the entrance end: the chill-out room - shelf of games, TV, low table, a couch facing it,
 # beanbags; the stair in the south-east corner, climbed heading west from the landing at its east end
 'NB1': dict(wall='pppppp', front='      ', plan=[
    'S..V.p',
    '      ',
    '..N+..',
    '      ',
    'a.U+..',
    '      ',
    'a.....',
    '   -- ',
    'l.p#u.']),
 # Kita 1F, grey tile throughout: the bedroom (kitchenette down its west wall, its door in the south-east
 # corner), the courtyard, and the entrance end - bath, basin, washer and WC along the north wall, the hall
 # with the way in in the east wall, the stairs along the south wall (down at the west end, up at the east)
 'N1F': dict(wall='pnpppnpppppp', front='            ', east='   = ', plan=[
    'D.BB|qp|Abmx',
    '            ',
    '..++|.t|+...',
    '        -- -',
    'W...|...g...',
    '            ',
    '+...|.......',
    '        --- ',
    '+.......d#u.']),
 # Kita 2F: the bedroom, open to the void; the flight to 3F in the void, walked onto from the deck; the
 # catwalk along the south; the deck behind glass, a couch and a table, the stair down along its south side
 'N2F': dict(wall='pnpp   ppnpp', front='            ', below='grey', plan=[
    'D.BB   /Q+..',
    '            ',
    '..++   /N+..',
    '            ',
    'W... ##u...p',
    '            ',
    '+...   /....',
    '         -- ',
    '+........d#.']),
 # Kita 3F: the DK, the stair's opening in the middle (its head at the DK end), three beds, the shower room
 'N3F': dict(wall='pnpppnpppnpp', front='            ', plan=[
    'K+RX+..BBB|h',
    '            ',
    '.......+++|b',
    '     ---    ',
    'wHe..d##....',
    '     ---    ',
    'w+e......D|.',
    '            ',
    'p.........|x']),
 # Kanazawa 1F: living and dining, the tsuboniwa; the bath, washer and basin; the Japanese room; the WC a
 # room of its own (a cell of floor, the toilet at its south end, walled west, north and south), the basin and
 # shoe shelf by the door
 'K1F': dict(wall='pnppnppff', front='      =  ', plan=[
    'K+RQ+V|yi',
    '         ',
    '..wMe..:r',
    '         ',
    '..w+e.|:y',
    '       --',
    '..w+e.|.A',
    '         ',
    'u.......+',
    '-----    ',
    't.....|mb',
    '       --',
    's...|....',
    '         ',
    '....|..|x',
    '        -',
    'l...|..gb']),
 # Kanazawa 2F: as it was, on the new walls
 'K2F': dict(wall='pnppnppnp', front='         ', plan=[
    'C.CB.B.tD',
    '         ',
    '+.++.+...',
    '         ',
    '........c',
    '- -------',
    'd..p|.tBB',
    '         ',
    '......s++',
    '-- ------',
    'l......O+',
    '         ',
    '.zN+z..++',
    '         ',
    'l....D..p']),
 # Fukuoka: the kitchen down the west wall, living-dining, the bath under it; bedroom 3 - the bed lying
 # east-west along the back wall, the shelves under it, the library floor open to the corridor; one WC;
 # the corridor (row 3) running into bedroom 2 (plant, futon, futon, loft bed, as #552); bedroom 1 on boards;
 # the entrance
 'F1F': dict(wall='ppnppppnpppppn', front='          =   ', plan=[
    'WR.Q+|E+|xb|.p',
    '              ',
    '+......j|..|.F',
    '              ',
    '+.oMo|..|..|.+',
    '          -   ',
    '..o+o|.......F',
    '      - -     ',
    'V.o+o|B.B|.|.+',
    '- ---         ',
    'A...m|+.+|.|.Y',
    '              ',
    '+.b.b|q.t|.|.+']),
}


def room_key(city, i):
    return f'{rg.DEVHOUSE_PREFIX}{city}{CITIES[city][3][i]}'


def code_of(city, i):
    """Floor `i`'s key in FLOORS and ZONES: the house's letter and the floor's label."""
    return f'{CITIES[city][2]}{CITIES[city][3][i]}'


def site(city):
    """(door cell, the cell in front of it) of a city's Devhouse, in its host room."""
    host, sprite = CITIES[city][:2]
    found = rg.find_sprites(cfg['rooms'][host], [sprite], rg.DOOR_LAYERS)
    assert len(found) == 1, f'{host}: expected one {sprite}, found {[(x, y) for x, y, _ in found]}'
    x, y, _ = found[0]
    dx, dy = rg.DEVHOUSE_DOORS[sprite][0]
    return (x + dx, y + dy), (x + dx, y + dy + 1)


def grid(city, i):
    """A floor's (rows, lines): `rows=` floors have no lines (their walls are rows of their own); a `plan=`
    floor interleaves its rows with the lines between them (#558): lines[i] runs between rows i and i + 1."""
    spec = FLOORS[code_of(city, i)]
    if 'plan' in spec:
        return spec['plan'][0::2], spec['plan'][1::2]
    return spec['rows'], None


def bands(city, i):
    """The walls on the lines of a `plan=` floor (#558): {(fx, line): (its key, its material, authored)}. An
    authored band ends in a post at a doorway, and runs flush into the side of the floor; a line crossing a
    north-south wall with an authored band beside it is joined across it, in that band's material."""
    code = code_of(city, i)
    rows, lines = grid(city, i)
    if lines is None:
        return {}
    fw = len(rows[0])
    out = {}
    for ln, line in enumerate(lines):
        mat = lambda x: line[x] if 0 <= x < fw and line[x] in BANDS else None
        on_wall = lambda x: rows[ln][x] in RAILS or rows[ln + 1][x] in RAILS
        joined = {}
        for x in range(fw):
            if mat(x) is None and on_wall(x) and (mat(x - 1) or mat(x + 1)):
                joined[x] = mat(x - 1) or mat(x + 1)
        band = lambda x: x < 0 or x >= fw or mat(x) is not None or x in joined
        for x in range(fw):
            if mat(x):
                west, east = band(x - 1), band(x + 1)
                piece = BANDS[mat(x)][0 if west and east else 1 if east else 2 if west else None] if (west or east) else None
                assert piece, f'{code}: the band at {x} on line {ln} stands alone: the kit has no piece for it'
                out[(x, ln)] = (piece, mat(x), True)
            elif x in joined:
                west, east = mat(x - 1), mat(x + 1)
                piece = BANDS[joined[x]][0 if west and east else 3 if east else 4]
                assert piece, f'{code}: no {joined[x]!r} arm east of the wall at {x} on line {ln}'
                out[(x, ln)] = (piece, joined[x], False)
    return out


def exits(city, i):
    """Pass 1. The exits of a floor: {'u' / 'd' / '=': (fx, fy, the ROOM cell you arrive on beside it)}."""
    code = code_of(city, i)
    spec = FLOORS[code]
    fw, fh, ox, oy, _ = shell(city, i)
    body, lines = grid(city, i)
    rows = body + [spec['front']]
    east = spec.get('east', ' ' * fh)
    assert len(body) == fh and len(spec['wall']) == fw and len(east) == fh and all(len(r) == fw for r in rows + (lines or [])), f'{code}: not {fw}x{fh}'
    assert lines is None or len(lines) == fh - 1, f'{code}: {len(lines)} lines between {fh} rows'
    walled = set(bands(city, i))
    at = lambda fx, fy: rows[fy][fx] if 0 <= fy < fh and 0 <= fx < fw else ' '
    # no wall on the line between (fx, fy) and the cell north or south of it
    open_ = lambda fx, fy, y: (fx, min(fy, y)) not in walled
    found = {}
    for fy, row in enumerate(rows):
        for fx, ch in enumerate(row):
            if ch in 'ud=':
                well = [x for x in (fx - 1, fx + 1) if at(x, fy) == '#']
                if ch != '=' and well:
                    # a flight run east-west: you step off it on the side away from its stairwell
                    assert len(well) == 1, f'{code}: {ch} at {fx},{fy} has a stairwell either side'
                    beside = [(2 * fx - well[0], fy)]
                    assert at(*beside[0]) in FREE, f'{code}: {ch} at {fx},{fy} lands on {beside[0]}, not free'
                else:
                    beside = [(fx, y) for y in (fy - 1, fy + 1) if at(fx, y) in FREE and open_(fx, fy, y)]
                assert ch not in found and len(beside) == 1, f'{code}: {ch} at {fx},{fy} needs one free cell north or south: {beside}'
                found[ch] = (fx, fy, (ox + beside[0][0], oy + beside[0][1]))
            else:
                assert fy < fh or ch == ' ', f'{code}: {ch!r} on the row below the floor'
    for fy, ch in enumerate(east):
        if ch == '=':          # a street door in the east wall (Kita): you arrive west of its mat
            assert '=' not in found and at(fw - 1, fy) in FREE, f'{code}: the east door at row {fy}'
            found['='] = (fw, fy, (ox + fw - 1, oy + fy))
        else:
            assert ch == ' ', f'{code}: {ch!r} east of the floor'
    return found


def build(city, i, ways, door, front):
    """Pass 2. The room of floor `i`: `ways` is exits() of every floor of the house,
    `door` and `front` its street door and the cell outside it, in the host."""
    host, _, _, labels, ground = CITIES[city]
    code = code_of(city, i)
    spec = FLOORS[code]
    rows, lines = grid(city, i)
    fw, fh, ox, oy, height = shell(city, i)
    it = Interior(fw, fh, ox=ox, oy=oy, w=20, h=height)
    at = lambda fx, fy: rows[fy][fx] if 0 <= fy < fh and 0 <= fx < fw else ' '
    void = {(fx, fy) for fy, row in enumerate(rows) for fx, ch in enumerate(row) if ch == ' '}
    walls = bands(city, i)

    # a north-south partition's cell: drawn as a face where a wall on a row of its own meets it (`rows=` floors)
    def face(fx, fy):
        return lines is None and at(fx, fy) == '|' and '-' in (at(fx - 1, fy), at(fx + 1, fy))

    # ---- the floor: boards, and what the plan lays elsewhere; none where it is void ---------------
    zone = {cell: kind for kind, x0, y0, x1, y1 in ZONES.get(code, ()) for cell in rg.rect(x0, y0, x1, y1)}

    def kind(fx, fy):
        """What a cell is laid with: a zone's kind, or 'wood'. A north-south wall's cell (#558) takes the
        floor of the room west of it (its own where that is void or off the floor), so a room's floor
        runs to the wall: the room east of it gets its half on Over Floor."""
        if at(fx, fy) in RAILS and not face(fx, fy) and fx > 0 and (fx - 1, fy) not in void:
            fx -= 1
        return zone.get((fx, fy), 'wood')

    def tatami(fx, fy):         # two-cell mats, each row half a mat along from the last
        return 'w' if (fx + fy) % 2 == 0 else 'e'

    def laid(fx, fy):
        if (fx, fy) in void:
            return 'devhouse-drop_0_0' if spec.get('below') else VOID + '_center'
        if at(fx, fy) == ':':
            return 'devhouse-stepping-stone_0_0'
        k = kind(fx, fy)
        if k == 'tatami':
            return f'home-tatami-green_{tatami(fx, fy)}'
        return 'home-wood-floor_0_0' if k == 'wood' else FLOORING.get(k, f'devhouse-{k}_0_0')
    it.floor(laid)
    for fy, row in enumerate(rows):
        for fx, ch in enumerate(row):
            if ch in RAILS and not face(fx, fy) and fx + 1 < fw and (fx + 1, fy) not in void:
                east = zone.get((fx + 1, fy), 'wood')
                if east != kind(fx, fy):
                    assert east in HALF, f'{code}: no half of {east} for the wall at {fx},{fy}'
                    half = HALF[east]
                    it.put('Over Floor', fx, fy, half[tatami(fx, fy) == 'e'] if isinstance(half, tuple) else half)

    # ---- the back wall, two rows of it (none over the void) -----------------------------------------
    it.back_wall([(fx, BACK[ch], 1) for fx, ch in enumerate(spec['wall']) if ch != ' '], 2)

    # ---- the walls on the lines between rows (#558) ---------------------------------------------------
    for (fx, ln), (key, _, _) in walls.items():
        assert (fx, ln) not in void and (fx, ln + 1) not in void, f'{code}: a band at {fx} on line {ln} beside the void'
        it.edge(key, fx, ln)

    # a flight run east-west (#558): a stair or stairwell with a stairwell east or west of it and none north or south
    def flat(fx, fy):
        return any(at(x, fy) in '#ud' for x in (fx - 1, fx + 1)) and not any(at(fx, y) in '#ud' for y in (fy - 1, fy + 1))

    # ---- what stands on the floor -------------------------------------------------------------------
    covered, futons, cushions = set(), 0, 0
    for fy, row in enumerate(rows):
        for fx, ch in enumerate(row):
            if ch in RAILS:
                # a partition running north-south: it runs on where a wall is south of it, or a band on the line
                # under it; else it stops with its own end face. On a `rows=` floor, where a wall on a row of its
                # own meets it, it is that wall's face
                run, end, face_key = RAILS[ch]
                if face(fx, fy):
                    it.prop(face_key, fx, fy)
                else:
                    it.prop(run if at(fx, fy + 1) in WALLS or (fx, fy) in walls else end, fx, fy)
            elif ch == '#' and flat(fx, fy):
                it.prop('devhouse-stairwell-h_0_0', fx, fy)
            elif ch in ONE:
                it.prop(ONE[ch], fx, fy)
            elif ch in BIG:
                key, w, h = BIG[ch]
                if key == 'futon':
                    key, futons = FUTONS[futons % 2], futons + 1
                assert not any((fx + dx, fy + dy) in walls for dx in range(w) for dy in range(h - 1)), f'{code}: {key} at {fx},{fy} lies across a band'
                it.prop(key, fx, fy, w, h)
                covered |= {(fx + dx, fy + dy) for dx in range(w) for dy in range(h)} - {(fx, fy)}
            elif ch in TALL:
                key, w = TALL[ch]
                assert not any((fx + dx, fy - 1) in walls for dx in range(w)), f'{code}: {key} at {fx},{fy} stands south of a band'
                it.stand(key, fx, fy, w)
                covered |= {(fx + dx, fy) for dx in range(1, w)}
            elif ch == 'z':
                it.put('Over Floor', fx, fy, CUSHIONS[cushions % 3])
                cushions += 1
            else:
                assert ch in FREE + 'ud+ ', f'{code}: {ch!r} at {fx},{fy} is not in the legend'
    plus = {(fx, fy) for fy, row in enumerate(rows) for fx, ch in enumerate(row) if ch == '+'}
    assert plus == covered, f'{code}: footprints and their + cells differ: {sorted(plus ^ covered)}'
    if code in BOOKS:
        bx, by = BOOKS[code]
        assert at(bx, by) in 'TMt', f'{code}: the guestbook at {bx},{by} is on {at(bx, by)!r}, not a table'
        it.put('Other', bx, by, 'devhouse-guestbook_0_0')

    # ---- the ways out, last: the stairs, and on the street floor the street -------------------------
    for ch, (fx, fy, arrive) in ways[i].items():
        if ch == '=':
            it.doorway(fx, host, front, n=1, fy=fy, mat='home-genkan_0_0')
            it.put('Over Floor', fx, fy, 'home-doormat_0_0')
            continue
        other = i + 1 if ch == 'u' else i - 1
        assert 0 <= other < len(labels), f'{code}: a stair to floor {other}'
        # you step off the far end of the flight: beside the other floor's stair back
        land = ways[other]['d' if ch == 'u' else 'u'][2]
        it.doorway(fx, room_key(city, other), land, n=1, fy=fy, inward=arrive[1] - (oy + fy),
                   mat=(STAIR_H if flat(fx, fy) else STAIR)[ch])
    it.walk -= {it.cell(fx, fy) for fx, fy in void}       # nobody walks the void: the boundary goes round it

    # the floor counted from the street: 1F is 1, the one under it -1
    marker = {'host': host, 'floor': i - ground + 1 if i >= ground else i - ground}
    if i == ground:
        marker['door'] = list(door)      # the street door, and only that: the stairs are not kept doors
    flags = {'lanternLight': True} if code == 'O4F' else {}      # the roof garden has a night
    return it.room(f'Devhouse {labels[i]} · {city}', npcs=cfg['rooms'].get(room_key(city, i), {}).get('npcs', []),
                   shopEnabled=False, devhouse=marker, **flags)


built = []
for city, (host, _, _, labels, ground) in CITIES.items():
    door, front = site(city)
    top = len(labels) - 1
    ways = [exits(city, i) for i in range(len(labels))]
    for i in range(len(labels)):
        want = {'u', 'd', '='} - ({'d'} if i == 0 else set()) - ({'u'} if i == top else set()) - ({'='} if i != ground else set())
        assert set(ways[i]) == want, f'{city} {labels[i]}: its exits are {sorted(ways[i])}'
        cfg['rooms'][room_key(city, i)] = build(city, i, ways, door, front)
        built.append(room_key(city, i))
    arrive = ways[ground]['='][2]
    rg.open_door(cfg['rooms'][host], door, room_key(city, ground), arrive)      # wired in place: a re-run changes nothing
    print(f'door   {host} {door} -> {room_key(city, ground)} {arrive}, back out on {front}; {len(labels)} floors')

rg.save_config(cfg)
print('built  the Devhouses. Now run config_to_tiled, then play.js lint, for:')
print(f"  {' '.join(sorted({host for host, *_ in CITIES.values()}))} {' '.join(built)}")
