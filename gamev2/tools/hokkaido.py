"""hokkaido.py — where Sapporo, Route 12 and Asahikawa meet (issue #444; part 1 of #439).

Sapporo, Route 12 and Asahikawa are three rooms the game stitches into ONE
walkable room, `HokkaidoCity` (config `cities`, src/systems/CityStitcher.js —
the mechanism Tokyo's, Hokuriku's and Kansai's districts use). Each has its own
generator; this module holds what they must agree on, where the districts meet.
It builds nothing itself.

The districts in the city's own cells (the union's top-left is 0,0), which is
also how they sit in ../devhouse.world relative to each other:

    Sapporo    56x51 at (0, 0)    the city, on the left
    Route12    28x38 at (56, 0)   the road between them: a path through a snow wood
    Asahikawa  42x32 at (84, 0)   the river town, on the right

    The tops are level and the rail corridor is the same rows in all three
    (fence 2, gravel 3-5, track 4, fence 6): one line from Sapporo's west edge
    to Asahikawa's east edge, so the passing train crosses the whole city.
    Sapporo's east edge meets Route 12's west edge where Minami-Odori ends
    (rows 31-33): the road is capped at the city limit and the route's path
    starts there. Route 12's east edge meets Asahikawa's west edge on the
    trodden path (rows 28-29), which runs on to Asahibashi. South of Route 12
    and Asahikawa the city is a snow wood (the backdrop), with Susukino's tram
    street carried on through it to the city's east edge.

Every seam cell carries a hidden transporter to a cell inside the neighbour,
which is what `?stitch=0` (and `play.js --stitch=0`) plays; stitched, the
transporters are dropped and you just walk. Walking is the only way to
Asahikawa: its day-trip train is retired (issue #446).
"""
import roomgen as rg

AT = {'Sapporo': (0, 0), 'Route12': (56, 0), 'Asahikawa': (84, 0)}        # city cells; world cell = AT + (4, -59)
SIZE = {'Sapporo': (56, 51), 'Route12': (28, 38), 'Asahikawa': (42, 32)}
CITY = 'HokkaidoCity'
ROAD = (31, 32, 33)                      # the rows of Minami-Odori's end: Sapporo x = 55, Route 12 x = 0
PATH = (28, 29)                          # the rows of the trodden path: Route 12 x = 27, Asahikawa x = 0
RAIL = (3, 4, 5)                         # the rail corridor's rows in all three: gravel, track, gravel
IN = 3                                   # a seam transporter lands this many cells inside the district it leads into
JOINS = [('Sapporo', 'Route12', ROAD), ('Route12', 'Asahikawa', PATH)]   # (west district, east district, rows)


def seams(district):
    """The hidden seam transporters of a district (for ?stitch=0), west edge first."""
    out = []
    for west, east, rows in JOINS:
        edge = SIZE[west][0] - 1
        if district == east:
            out += [rg.transporter(0, y, west, edge - IN, y, hidden=True) for y in rows]
    for west, east, rows in JOINS:
        edge = SIZE[west][0] - 1
        if district == west:
            out += [rg.transporter(edge, y, east, IN, y, hidden=True) for y in rows]
    return out
