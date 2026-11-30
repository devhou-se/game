#!/usr/bin/env python3
"""generate_devhouses.py — the six Devhouses, a room per floor (issues #69, #552).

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
scale, each stamped sealed by its town's generator:

  Shiogama  two floors in Sendai's south-east corner by the bay: 1F the
            bedrooms, the bath, a kitchen open to the room below it, two
            tatami rooms behind paper screens and the engawa; 2F two more
            bedrooms
  Kita      four floors at the east end of Shinjuku's promenade, one of them
            under the street: B1 the studio, 1F a bedroom, the courtyard room
            and the wet room, 2F a bedroom and the deck joined by a catwalk
            over the void above the courtyard, 3F the kitchen and a bedroom
  Kanazawa  a machiya in Nagamachi: 1F the living room, a tsuboniwa behind a
            fence, the bath, a Japanese room; 2F the bedrooms and the big
            tatami room with its tokonoma
  Fukuoka   one floor on the lawn north of the station plaza: the kitchen and
            living room, the bath, three bedrooms (the second open to the
            corridor), two WCs

Each floor is one interior on tools/interiors.py: rooms.Devhouse<City><label>,
named "Devhouse <label> · <City>" (a phone's HUD bar shows the part before the
dot: which floor you are on). A house lists its floor labels bottom to top
and says which is the street floor; a basement is `B1` (not `B1F`: "Devhouse
B1" is the most a phone's bar holds beside the countdown). The marker's
`floor` counts from the street: 1 there, -1 for the floor below it.

The floors are data, FLOORS below: a grid of characters per floor, a string
for its back wall and one for the row below it. A space in a floor row is no
floor at all, void (Kita 2F's drop over the courtyard), and in the back wall
no wall piece over it. Every floor has at most 60% of its laid cells to stand
on (tools/tests/devhouse.test.js): a new piece goes on the footprint, not on
a wider floor.

Stairs are hidden exits laid with a stair tile, the way a door mat is: `u`
leads to the floor above, `d` to the one below. Every stair cell has exactly
one free cell directly north or south of it, its ARRIVAL cell. Taking `u` on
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
        return (14, 10, 3, 4, 17) if i == 0 else (10, 5, 5, 4, 15)
    if city == 'Kita':
        return (6, 5, 10, 4, 15) if i == 0 else (12, 5, 4, 4, 15)
    if city == 'Kanazawa':
        return 9, 10, 5, 4, 17
    if city == 'Fukuoka':
        return 14, 8, 3, 4, 15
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
       '~': 'devhouse-shoji-h_0_0'}
# more than a cell: the capital is its top-left cell, `+` the rest of its footprint (w, h)
BIG = {'B': ('home-bed_0_0', 1, 2), 'F': ('futon', 1, 2), 'Y': ('devhouse-bunk_0_0', 1, 2),
       'J': ('devhouse-sofa_0_0', 1, 3), 'Q': ('lobby-sofa_0_0', 2, 1), 'T': ('devhouse-table-wide_0_0', 4, 1),
       'M': ('devhouse-table-tall_0_0', 1, 3), 'H': ('devhouse-table-small_0_0', 1, 2),
       'X': ('devhouse-counter_0_0', 2, 1), 'A': ('devhouse-bath_0_0', 1, 2), 'C': ('devhouse-clothes-rack_0_0', 1, 2),
       'N': ('home-table_0_0', 2, 1), 'O': ('home-tokonoma_0_0', 2, 2)}
# tall pieces walked behind: the foot on their row, drawn from the row above (key, width)
TALL = {'K': ('home-kitchen_0_0', 2), 'R': ('home-fridge_0_0', 1), 'D': ('home-tansu_0_0', 1),
        'V': ('home-tv_0_0', 1), 'S': ('home-bookshelf_0_0', 1)}
FUTONS = ['home-futon-blue_0_0', 'home-futon-rose_0_0']
CUSHIONS = ['home-zabuton-indigo_0_0', 'home-zabuton-red_0_0', 'home-zabuton-green_0_0']
FREE = '.z:'                            # what you can stand on: bare floor, a cushion, a stepping stone
WALLS = '|-#~!'                         # what a partition runs into
# partitions running north-south: `|` plaster, `!` a paper screen (#552) -> (its run, its end, its face where
# one running east-west, `-` or `~`, meets it)
RAILS = {'|': ('devhouse-wall-v_0_0', 'devhouse-wall-v-end_0_0', 'devhouse-wall-h_0_0'),
         '!': ('devhouse-shoji-v_0_0', 'devhouse-shoji-v-end_0_0', 'devhouse-shoji-h_0_0')}
# the back wall, a 1x2 piece a column
BACK = {'p': 'home-wall-sand_0_0', 'n': 'home-wall-window-sand_0_0', 'u': 'home-wall-fusuma_0_0',
        's': 'home-wall-shoji_0_0', 'L': 'devhouse-door_0_0', 'f': 'devhouse-fence_0_0'}
STAIR = {'u': 'devhouse-stairs-up_0_0', 'd': 'devhouse-stairs-down_0_0'}

# What the floor is laid with, where it is not boards: (kind, x0, y0, x1, y1), floor cells.
WET = [('tile', 8, 0, 9, 2)]            # Tokyo's wet rooms, at the head of the stair hall
ZONES = {
    'T3F': WET, 'T4F': WET, 'T5F': WET + [('tatami', 0, 0, 4, 6)], 'T6F': WET,
    'O1F': [('tile', 0, 0, 2, 2)],
    'O2F': [('tile', 0, 0, 2, 2), ('tatami', 0, 4, 2, 5), ('tatami', 0, 7, 2, 9)],
    'O3F': [('tile', 0, 0, 2, 2), ('tile', 7, 9, 8, 9), ('tatami', 4, 0, 8, 2), ('tatami', 0, 6, 2, 9)],
    'O4F': [('gravel', 0, 0, 8, 3), ('tatami', 0, 5, 4, 9)],
    'S1F': [('tile', 5, 0, 5, 1), ('tile', 7, 0, 9, 1), ('tatami', 0, 5, 3, 7), ('tatami', 5, 5, 7, 7)],
    'N1F': [('tile', 8, 0, 11, 1)], 'N3F': [('tile', 11, 0, 11, 4)],
    'K1F': [('gravel', 7, 0, 8, 2), ('tile', 7, 4, 8, 6), ('tile', 8, 8, 8, 9), ('tatami', 0, 6, 3, 9)],
    'K2F': [('tatami', 0, 7, 8, 9)],
    'F1F': [('tile', 0, 6, 4, 7), ('tile', 9, 0, 10, 1), ('tatami', 6, 0, 7, 2), ('tatami', 6, 5, 8, 7),
            ('tatami', 12, 0, 13, 7)],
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
 # Shiogama. 1F: three-bed room, WC, bath, the kitchen open to the room below it (cols 11-13); the hall;
 # the 8J room and the two-bed room on tatami behind paper screens; the stair; the engawa and the entrance
 'S1F': dict(wall='pnpppppnppppnp', front='         =    ', rows=[
    'BBB.|x|bhA|K+R',
    '+++.|.|..+|...',
    '---.-.--.--...',
    '..............',
    '~~.~~~.~~.#...',
    '....!B.B!.#...',
    'zN+z!+.+!.#.He',
    '....!...!.u.+e',
    '~.~~~~.~~.....',
    '.............g']),
 'S2F': dict(wall='pnppnppnpp', front='          ', rows=[   # the corridor, two two-bed rooms, the stair
    '..........',
    '-.----.--d',
    'B.B.!B.B|#',
    '+.+.!+.+|#',
    'l...!...|#']),
 # Kita. B1 the studio (under the entrance end); 1F bedroom, courtyard room, wet room and entrance;
 # 2F bedroom, the void with the flight to 3F off the catwalk, the deck room; 3F the DK, bedroom, shower
 'NB1': dict(wall='pppppp', front='    u ', rows=[
    'S.....',
    '.nnnn.',
    '.T+++.',
    '.ssss.',
    '......']),
 'N1F': dict(wall='pnpppnpppppp', front='        = u ', rows=[
    'K+DB|qp|Axbm',
    '...+|.t|+...',
    '....|..|--.#',
    'l...|..|...d',
    'p...........']),
 'N2F': dict(wall='pnppp   pnpp', front='            ', rows=[
    'K+DB|   pq.p',
    '...+| # .t..',
    '....| # ...#',
    'c...| u p..d',
    'l...........']),
 'N3F': dict(wall='pnpppnpppnpp', front='            ', rows=[
    'K+RX+....B|h',
    '......d..+|b',
    '.wHe..#.....',
    '.w+e..#..D|.',
    'p.........|x']),
 # Kanazawa. 1F: living and dining, the tsuboniwa (gravel, behind a fence), bath and washroom, the
 # Japanese room with its desk, the hall, WC, entrance. 2F: bedroom and hanging space, the stair hall,
 # the second bedroom with its desk, the big Japanese room with the tokonoma
 'K1F': dict(wall='pnppnppff', front='      =  ', rows=[
    'K+RQ+V|yi',
    '..wMe..:r',
    '..w+e.|:y',
    '..w+e.|--',
    'u.......A',
    '-----.|.+',
    't......mb',
    's...|..--',
    '....|...x',
    'l...|..gb']),
 'K2F': dict(wall='pnppnppnp', front='         ', rows=[
    'C.CB.B..D',
    '+.++.+...',
    '.........',
    '-.-------',
    'd...|.tBB',
    '......s++',
    '--.----O+',
    '.......++',
    '.zN+z....',
    'l.......D']),
 # Fukuoka, one floor, squared: kitchen and living-dining, the bath under it out to bedroom 1's wall;
 # bedroom 3 (bunk, library: the way from the living room to the corridor); two WCs; the corridor running
 # into bedroom 2 (futons, loft bed) with no wall; bedroom 1 and its veranda; the entrance
 'F1F': dict(wall='pnpppppnpppppn', front='          =   ', rows=[
    'K+RQ+|SY|xb|.p',
    '.......+|.x|.F',
    '..oMo|..|.-|.+',
    '..o+o|........',
    'V.o+o|-.-|.|.F',
    '-.---|B.B|.|.+',
    'A...m|+.+|.|.Y',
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


def exits(city, i):
    """Pass 1. The exits of a floor: {'u' / 'd' / '=': (fx, fy, the ROOM cell you arrive on beside it)}."""
    code = code_of(city, i)
    spec = FLOORS[code]
    fw, fh, ox, oy, _ = shell(city, i)
    rows = spec['rows'] + [spec['front']]
    assert len(spec['rows']) == fh and len(spec['wall']) == fw and all(len(r) == fw for r in rows), f'{code}: not {fw}x{fh}'
    at = lambda fx, fy: rows[fy][fx] if 0 <= fy < fh and 0 <= fx < fw else ' '
    found = {}
    for fy, row in enumerate(rows):
        for fx, ch in enumerate(row):
            if ch in 'ud=':
                beside = [(fx, y) for y in (fy - 1, fy + 1) if at(fx, y) in FREE]
                assert ch not in found and len(beside) == 1, f'{code}: {ch} at {fx},{fy} needs one free cell north or south: {beside}'
                found[ch] = (fx, fy, (ox + beside[0][0], oy + beside[0][1]))
            else:
                assert fy < fh or ch == ' ', f'{code}: {ch!r} on the row below the floor'
    return found


def build(city, i, ways, door, front):
    """Pass 2. The room of floor `i`: `ways` is exits() of every floor of the house,
    `door` and `front` its street door and the cell outside it, in the host."""
    host, _, _, labels, ground = CITIES[city]
    code = code_of(city, i)
    spec = FLOORS[code]
    rows = spec['rows']
    fw, fh, ox, oy, height = shell(city, i)
    it = Interior(fw, fh, ox=ox, oy=oy, w=20, h=height)
    at = lambda fx, fy: rows[fy][fx] if 0 <= fy < fh and 0 <= fx < fw else ' '
    void = {(fx, fy) for fy, row in enumerate(rows) for fx, ch in enumerate(row) if ch == ' '}

    # ---- the floor: boards, and what the plan lays elsewhere; none where it is void ---------------
    zone = {cell: kind for kind, x0, y0, x1, y1 in ZONES.get(code, ()) for cell in rg.rect(x0, y0, x1, y1)}

    def laid(fx, fy):
        kind = zone.get((fx, fy))
        if (fx, fy) in void:
            return VOID + '_center'
        if at(fx, fy) == ':':
            return 'devhouse-stepping-stone_0_0'
        if kind == 'tatami':        # two-cell mats, each row half a mat along from the last
            return f"home-tatami-green_{'w' if (fx + fy) % 2 == 0 else 'e'}"
        return f'devhouse-{kind}_0_0' if kind else 'home-wood-floor_0_0'
    it.floor(laid)

    # ---- the back wall, two rows of it (none over the void) -----------------------------------------
    it.back_wall([(fx, BACK[ch], 1) for fx, ch in enumerate(spec['wall']) if ch != ' '], 2)

    # ---- what stands on the floor -------------------------------------------------------------------
    covered, futons, cushions = set(), 0, 0
    for fy, row in enumerate(rows):
        for fx, ch in enumerate(row):
            if ch in RAILS:
                # a partition running north-south: where one running east-west meets it, it is that
                # wall's face; where it stops short of the next wall, its own end face
                run, end, face = RAILS[ch]
                if {'-', '~'} & {at(fx - 1, fy), at(fx + 1, fy)}:
                    it.prop(face, fx, fy)
                else:
                    it.prop(run if at(fx, fy + 1) in WALLS else end, fx, fy)
            elif ch in ONE:
                it.prop(ONE[ch], fx, fy)
            elif ch in BIG:
                key, w, h = BIG[ch]
                if key == 'futon':
                    key, futons = FUTONS[futons % 2], futons + 1
                it.prop(key, fx, fy, w, h)
                covered |= {(fx + dx, fy + dy) for dx in range(w) for dy in range(h)} - {(fx, fy)}
            elif ch in TALL:
                key, w = TALL[ch]
                it.stand(key, fx, fy, w)
                covered |= {(fx + dx, fy) for dx in range(1, w)}
            elif ch == 'z':
                it.put('Over Floor', fx, fy, CUSHIONS[cushions % 3])
                cushions += 1
            else:
                assert ch in FREE + 'ud+ ', f'{code}: {ch!r} at {fx},{fy} is not in the legend'
    plus = {(fx, fy) for fy, row in enumerate(rows) for fx, ch in enumerate(row) if ch == '+'}
    assert plus == covered, f'{code}: footprints and their + cells differ: {sorted(plus ^ covered)}'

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
        it.doorway(fx, room_key(city, other), land, n=1, fy=fy, inward=arrive[1] - (oy + fy), mat=STAIR[ch])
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
