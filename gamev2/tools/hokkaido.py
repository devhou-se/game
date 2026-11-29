"""hokkaido.py — where Sapporo and Asahikawa meet (issue #444; part 1 of #439).

Sapporo and Asahikawa are two rooms the game stitches into ONE walkable room,
`HokkaidoCity` (config `cities`, src/systems/CityStitcher.js — the mechanism
Tokyo's, Hokuriku's and Kansai's districts use). Each has its own generator;
this module holds what they must agree on, where the districts meet. It builds
nothing itself.

The districts in the city's own cells (the union's top-left is 0,0), which is
also how they sit in ../devhouse.world relative to each other:

    Sapporo    56x51 at (0, 0)    the city, on the left
    Asahikawa  42x32 at (56, 0)   the river town, touching Sapporo's east edge, tops level

    The rail corridor is the same rows in both (fence 2, gravel 3-5, track 4,
    fence 6): one line from Sapporo's west edge to Asahikawa's east edge, so the
    passing train crosses both towns.
    Sapporo's east edge meets Asahikawa's west edge: Asahikawa's trodden path
    (rows 28-29) runs through both hedges to the end of Minami-Odori, beside the
    TV Tower's plaza. South of Asahikawa the city is a snow wood (the backdrop),
    with Susukino's tram street carried on through it to the city's east edge.

Every seam cell carries a hidden transporter to a cell inside the neighbour,
which is what `?stitch=0` (and `play.js --stitch=0`) plays; stitched, the
transporters are dropped and you just walk. Walking is the only way to
Asahikawa: its day-trip train is retired (issue #446).
"""
import roomgen as rg

AT = {'Sapporo': (0, 0), 'Asahikawa': (56, 0)}        # city cells; world cell = AT + (4, -59)
SIZE = {'Sapporo': (56, 51), 'Asahikawa': (42, 32)}
CITY = 'HokkaidoCity'
S_PATH = (28, 29)                        # Sapporo: the rows of the path east, at x = 55
A_PATH = tuple(y + AT['Sapporo'][1] - AT['Asahikawa'][1] for y in S_PATH)   # Asahikawa: 28-29, at x = 0
RAIL = (3, 4, 5)                         # the rail corridor's rows in both: gravel, track, gravel
# a seam transporter lands this many cells inside the district it leads into: Sapporo's two are the
# plaza's east strip (column 53; column 52 is the TV Tower's base)
IN = {'Sapporo': 2, 'Asahikawa': 3}


def seams(district):
    """The hidden seam transporters of a district (for ?stitch=0)."""
    sw, t = SIZE['Sapporo'][0], rg.transporter
    if district == 'Sapporo':
        return [t(sw - 1, sy, 'Asahikawa', IN['Asahikawa'], ay, hidden=True) for sy, ay in zip(S_PATH, A_PATH)]
    return [t(0, ay, 'Sapporo', sw - 1 - IN['Sapporo'], sy, hidden=True) for sy, ay in zip(S_PATH, A_PATH)]
