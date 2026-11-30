"""tokyo.py — where the Tokyo districts meet (issues #505, #506 and #507; parts 3 to 5 of #484).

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
    Palace     59x23 at (140, 47)  Marunouchi, south of Market
    Park       59x44 at (85, 42)   Shiba Park, directly south of Tokyo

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

    Park's top five rows lie over Tokyo's last five (Park's row n is Tokyo's
    row n + 41, its column n Tokyo's n + 3), and its last four columns over
    Market's and Palace's first four (Park's column 55 is their column 0,
    its row 5 Palace's row 0). Park is fourth in cities.TokyoCity.rooms,
    after Tokyo, Market and Palace, so it owns them: its north road is the
    avenue in front of the palace, with the palace crossing (Park 26-28,
    rows 0-2) and its signal, and its east road the avenue beside
    Marunouchi, where Marunouchi's south street (Palace rows 18-20, Park's
    23-25) ends in a T. Tokyo's fence, zebra and signal there, and a lantern
    each of Market and Palace, drop out of the city. Park and Palace are
    ported maps: generate_shinjuku.py pins their seams too.
    Tokyo's side of the palace crossing (#507): Tokyo's fence is open on the
    three cells under its zebra (29-31, row 45, Park's row 4), and they lead
    to Park's row 3, the pavement at the zebra's foot. Not row 4 or 5: Park
    (26, 4..6) is the 7-Eleven's wall.

Every seam cell carries a hidden transporter to a cell IN inside the
neighbour (past an overlap, the first cell beyond it), which is what
`?stitch=0` (and `play.js --stitch=0`) plays; stitched, the transporters are
dropped and you just walk.
"""
import roomgen as rg

AT = {'Karuizawa': (0, 8), 'Shinjuku': (48, 1), 'Tokyo': (82, 1), 'Market': (140, 0), 'Palace': (140, 47), 'Park': (85, 42)}   # city cells
SIZE = {'Karuizawa': (48, 40), 'Shinjuku': (37, 46), 'Tokyo': (59, 46), 'Market': (59, 48), 'Palace': (59, 23), 'Park': (59, 44)}
ORIGIN = (-48, 0)             # the city's (0, 0) in ../devhouse.world cells
CITY, IN = 'TokyoCity', 3
AVENUE = (41, 42, 43)         # Shinjuku's and Tokyo's rows of the avenue (Shinjuku's row n is Tokyo's row n)
GATE = (41, 42)               # Shinjuku: the gate's rows at x = 0; also Tokyo's own gate cells at its x = 0
K_GATE = tuple(y + AT['Shinjuku'][1] - AT['Karuizawa'][1] for y in GATE)    # Karuizawa: 34-35, at x = 47
OVERLAP = AT['Shinjuku'][0] + SIZE['Shinjuku'][0] - AT['Tokyo'][0]          # 3: Shinjuku 34-36 are Tokyo 0-2
CROSSING = (26, 27, 28)       # Park: the palace crossing's columns on its row 0 (Tokyo's 29-31)
STREET = (18, 19, 20)         # Palace: the rows of Marunouchi's south street (Park's 23-25)


def seams(district):
    """The hidden seam transporters of a district (for ?stitch=0). Shinjuku: the avenue's three into
    Tokyo, then the gate's two into Karuizawa. Tokyo: its gate's two into Shinjuku, then the palace crossing's three into Park. Karuizawa: its
    gate's two into Shinjuku. Park: the palace crossing's three into Tokyo, then Marunouchi's south
    street's three into Palace. Palace: the south street's three into Park."""
    t, sw = rg.transporter, SIZE['Shinjuku'][0]
    kw, pw = SIZE['Karuizawa'][0], SIZE['Park'][0]
    dx, dy = AT['Park'][0] - AT['Tokyo'][0], AT['Park'][1] - AT['Tokyo'][1]       # (3, 41)
    px, py = AT['Palace'][0] - AT['Park'][0], AT['Palace'][1] - AT['Park'][1]     # (55, 5)
    if district == 'Shinjuku':
        return ([t(sw - 1, y, 'Tokyo', OVERLAP, y, hidden=True) for y in AVENUE]
                + [t(0, y, 'Karuizawa', kw - 1 - IN, ky, hidden=True) for y, ky in zip(GATE, K_GATE)])
    if district == 'Tokyo':
        return ([t(0, y, 'Shinjuku', sw - 1 - OVERLAP, y, hidden=True) for y in GATE]
                + [t(x + dx, SIZE['Tokyo'][1] - 1, 'Park', x, IN, hidden=True) for x in CROSSING])
    if district == 'Karuizawa':
        return [t(kw - 1, ky, 'Shinjuku', IN, y, hidden=True) for y, ky in zip(GATE, K_GATE)]
    if district == 'Park':
        return ([t(x, 0, 'Tokyo', x + dx, dy - 1, hidden=True) for x in CROSSING]
                + [t(pw - 1, y + py, 'Palace', pw - px, y, hidden=True) for y in STREET])
    if district == 'Palace':
        return [t(0, y, 'Park', px - 1, y + py, hidden=True) for y in STREET]
    raise KeyError(district)
