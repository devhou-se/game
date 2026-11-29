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
    Sapporo's east edge meets Asahikawa's west edge on a street: Minami-Odori's
    east end is a junction box (Sapporo 54..55, rows 28-33) that turns north
    beside the TV Tower's plaza and leaves on rows 28-30, which run on into
    Asahikawa as a three-row road to the foot of the path up to its bridge.
    North of the river Asahikawa's ramen alley (rows 14-15) runs west over the
    seam as a lane of the Clock Tower block's setts, into its square past the
    red-brick office's front; a shovelled heap stands either side of its mouth.
    Elsewhere each district closes its own edge column with a ploughed snowbank,
    open snow inside it; hedges are kept only where the frozen river and
    Kita-Odori end against the seam (Sapporo rows 17-22) and either side of it
    on the street's north kerb. Both rail fences (rows 2 and 6) run straight
    through. South of Asahikawa the city is a snow wood (the backdrop),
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
S_ROAD = (28, 29, 30)                    # Sapporo: the rows of the street east, at x = 55
A_ROAD = tuple(y + AT['Sapporo'][1] - AT['Asahikawa'][1] for y in S_ROAD)   # Asahikawa: 28-30, at x = 0
S_LANE = (14, 15)                        # Sapporo: the rows of the Clock Tower block's lane, at x = 55
A_LANE = tuple(y + AT['Sapporo'][1] - AT['Asahikawa'][1] for y in S_LANE)   # Asahikawa: the ramen alley, at x = 0
RAIL = (3, 4, 5)                         # the rail corridor's rows in both: gravel, track, gravel
# a seam transporter lands this many cells inside the district it leads into: Sapporo's three are the
# plaza's east strip (column 53; column 52 is the TV Tower's base)
IN = {'Sapporo': 2, 'Asahikawa': 3}
# ...and the lane's: Asahikawa's (2..3, 14) are the shoyu counter's crates and stockpot, so past them
IN_LANE = {'Sapporo': 2, 'Asahikawa': 4}


def seams(district):
    """The hidden seam transporters of a district (for ?stitch=0): the street's three, then the lane's two."""
    sw, t = SIZE['Sapporo'][0], rg.transporter
    out = []
    for s_rows, a_rows, inside in ((S_ROAD, A_ROAD, IN), (S_LANE, A_LANE, IN_LANE)):
        if district == 'Sapporo':
            out += [t(sw - 1, sy, 'Asahikawa', inside['Asahikawa'], ay, hidden=True) for sy, ay in zip(s_rows, a_rows)]
        else:
            out += [t(0, ay, 'Sapporo', sw - 1 - inside['Sapporo'], sy, hidden=True) for sy, ay in zip(s_rows, a_rows)]
    return out
