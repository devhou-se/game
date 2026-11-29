"""tokyo.py — where the Tokyo districts meet (issue #505; part 3 of #484).

The six districts of the stitched `TokyoCity` (config `cities`,
src/systems/CityStitcher.js) are separate rooms; Shinjuku and Karuizawa have
generators, the other four are ported maps. This module holds what the
generators must agree on, where the districts sit and where they meet
(docs/tokyo-redesign.md is the plan). It builds nothing itself.

The districts in the city's own cells (the union's top-left is 0,0), which is
also how they sit in ../devhouse.world relative to each other:

    Karuizawa  48x40 at (0, 8)     the mountain resort, far west, most of it north of the avenue
    Shinjuku   37x46 at (48, 1)    the towers, directly west of Tokyo on Tokyo's rows
    Tokyo      59x46 at (82, 1)    the Imperial Palace
    Market     59x48 at (140, 0)   Asakusa, east of the palace
    Palace     59x22 at (140, 47)  Marunouchi, south of Market
    Park       59x44 at (140, 65)  south of Palace, until #506 moves it to (85, 42)

    Tokyo's south road (rows 41-43) carries on west as Shinjuku's avenue, to
    the Karuizawa gate at Shinjuku's west edge (x = 0, rows 41-42), which is
    Karuizawa's east edge (x = 47, rows 34-35): Karuizawa's row n is
    Shinjuku's row n + 7.
    Shinjuku's last three columns lie over Tokyo's first three (an overlap,
    not a seam): Shinjuku is last in cities.TokyoCity.rooms, so it owns them.
    Its columns 34-35 are Tokyo's west pavement and its column 36 Tokyo's
    west kerb; Tokyo's fence, gate lanterns and signal there drop out of the
    city, and Shinjuku draws the same street. Its promenade (rows 21-24) meets
    Tokyo's west zebra crossing there.
    Tokyo's own gate cells (x = 0, rows 41-42) are plain brick in its ported
    map; generate_shinjuku.py pins their seam transporters, nothing else.

Every seam cell carries a hidden transporter to a cell IN inside the
neighbour (past an overlap, the first cell beyond it), which is what
`?stitch=0` (and `play.js --stitch=0`) plays; stitched, the transporters are
dropped and you just walk.
"""
import roomgen as rg

AT = {'Karuizawa': (0, 8), 'Shinjuku': (48, 1), 'Tokyo': (82, 1), 'Market': (140, 0), 'Palace': (140, 47), 'Park': (140, 65)}   # city cells; #506 moves Park to (85, 42)
SIZE = {'Karuizawa': (48, 40), 'Shinjuku': (37, 46), 'Tokyo': (59, 46), 'Market': (59, 48), 'Palace': (59, 22), 'Park': (59, 44)}
ORIGIN = (-48, 0)             # the city's (0, 0) in ../devhouse.world cells
CITY, IN = 'TokyoCity', 3
AVENUE = (41, 42, 43)         # Shinjuku's and Tokyo's rows of the avenue (Shinjuku's row n is Tokyo's row n)
GATE = (41, 42)               # Shinjuku: the gate's rows at x = 0; also Tokyo's own gate cells at its x = 0
K_GATE = tuple(y + AT['Shinjuku'][1] - AT['Karuizawa'][1] for y in GATE)    # Karuizawa: 34-35, at x = 47
OVERLAP = AT['Shinjuku'][0] + SIZE['Shinjuku'][0] - AT['Tokyo'][0]          # 3: Shinjuku 34-36 are Tokyo 0-2


def seams(district):
    """The hidden seam transporters of a district (for ?stitch=0). Shinjuku: the avenue's three into
    Tokyo, then the gate's two into Karuizawa. Tokyo: its gate's two into Shinjuku. Karuizawa: its
    gate's two into Shinjuku."""
    t, sw = rg.transporter, SIZE['Shinjuku'][0]
    kw = SIZE['Karuizawa'][0]
    if district == 'Shinjuku':
        return ([t(sw - 1, y, 'Tokyo', OVERLAP, y, hidden=True) for y in AVENUE]
                + [t(0, y, 'Karuizawa', kw - 1 - IN, ky, hidden=True) for y, ky in zip(GATE, K_GATE)])
    if district == 'Tokyo':
        return [t(0, y, 'Shinjuku', sw - 1 - OVERLAP, y, hidden=True) for y in GATE]
    if district == 'Karuizawa':
        return [t(kw - 1, ky, 'Shinjuku', IN, y, hidden=True) for y, ky in zip(GATE, K_GATE)]
    raise KeyError(district)
