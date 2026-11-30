"""terrain.py — paint a terrain, get the right piece on every cell.

A terrain is a ground you paint by name ('dirt-snow', 'ice-pond', 'gravel'): its
art is the family `<name>-autotile`, nine drawn pieces (center, four edges, four
outer corners) and seven more that tools/make_terrain_tiles.py composes from
them (below). Nobody places a piece: a generator, or a person, says which cells
are the terrain and `pieces()` works out each cell's piece from its four
neighbours — the edge along open ground, the corner where two edges meet, the
strip where a path is one cell wide, the rounded end where it stops.

    Builder.paint('dirt-snow', cells)                 roomgen: laid at Builder.finish()
    terrain.pieces(cells, open=...) -> {cell: role}   the rule itself, no files touched

A cell is "open" on a side when its neighbour there is not the terrain. The
role names the open sides, as the drawn pieces always have (edge-n faces north,
corner-nw is the blob's top-left):

    no side          center
    one side         edge-n / edge-e / edge-s / edge-w
    two that meet    corner-nw / corner-ne / corner-sw / corner-se
    two opposite     strip-h (open north and south) / strip-v (open east and west)
    three            end-n / end-e / end-s / end-w (the side the rounded end faces)
    four             single

`joined` are cells that are NOT this terrain but that it runs on into with no
rim: the next district over a seam (cells outside the room), a road it meets
square, another terrain on the same ground. They count as the terrain for the
neighbours and get no piece themselves.

Any of these but a strip, an end or a single can also have an INNER corner: the
two sides that meet there are terrain and the cell diagonally across is not
(the angle of an L, the three cells round a bend). The rim turns the corner
inside the cell, a little notch of open ground in that corner, and the role
says so: `inner-nw` (a centre with one), `inner-nw-se`, `edge-n-inner-sw`,
`corner-nw-inner-se`. That makes forty-seven roles in all, every way a cell can
sit among its eight neighbours.

A road is a terrain too, with pieces of its own: `road_pieces()` at the foot of
this file, painted as 'road'.

Stdlib only, and no Pillow: a room generator must run without it. The seven
composed pieces are sprites like any other, drawn ahead by the art tool for
every family in THIN; a shape that needs one in a CHUNKY family is an error
that says which cell and what to do.
"""

SIDES = (('n', 0, -1), ('e', 1, 0), ('s', 0, 1), ('w', -1, 0))
DRAWN = ('center', 'edge-n', 'edge-e', 'edge-s', 'edge-w', 'corner-nw', 'corner-ne', 'corner-sw', 'corner-se')
THIN_ROLES = ('strip-h', 'strip-v', 'end-n', 'end-e', 'end-s', 'end-w', 'single')
CORNERS = ('nw', 'ne', 'sw', 'se')
DIAGONAL = {'nw': (-1, -1), 'ne': (1, -1), 'sw': (-1, 1), 'se': (1, 1)}
ROLE = {'': 'center', 'n': 'edge-n', 'e': 'edge-e', 's': 'edge-s', 'w': 'edge-w',
        'nw': 'corner-nw', 'ne': 'corner-ne', 'sw': 'corner-sw', 'es': 'corner-se',
        'ns': 'strip-h', 'ew': 'strip-v',
        'nes': 'end-e', 'nsw': 'end-w', 'new': 'end-n', 'esw': 'end-s', 'nesw': 'single'}

# Every `<name>-autotile` family is in exactly one of these (tools/tests/terrain.test.js holds it):
#
# THIN     its nine drawn pieces compose (looked at, family by family): the other thirty-eight
#          are drawn, inner corners and all, and it can be painted any shape.
# CHUNKY   nine drawn pieces whose strips and ends do NOT compose: the pond families' rim is rocks
#          larger than a quarter of a tile, and an end or a lone cell comes out as rubble. Their
#          inner corners do mitre. Painted two cells wide or more; a thinner shape is an error.
# FILL     not a terrain with an edge: one tile that fills a floor (the office floors), or four
#          corner pieces that make one 2x2 patch (flowering grass). Not painted.
THIN = (
    'arcade-brick', 'brown-brick', 'chaya-stone', 'dirt-outside', 'dirt-snow',
    'flat-grey-brick', 'fukuoka-beach', 'fukuoka-canal-paving', 'fukuoka-riverwalk', 'fukuoka-station-plaza',
    'garden-path', 'grass', 'gravel', 'gravel-snow', 'grey-brick',
    'heiwa-paving', 'light-concrete', 'osaka-boardwalk', 'osaka-retro-paving', 'ramen-alley',
    'sand', 'sendai-arcade-floor', 'sendai-boardwalk', 'sendai-brick-yard', 'sendai-jozenji',
    'sendai-plaza', 'sendai-samurai-lane', 'snow', 'snow-path', 'susukino-asphalt',
)
CHUNKY = ('ice-pond', 'pond')
FILL = ('flowering-grass', 'office-floor', 'office-void', 'office-warm')
WATER = ('ice-pond', 'pond')                      # laid on the Water layer, and solid


def role(open_sides, inner=()):
    """The piece for a cell open on `open_sides` ('n', 'e', 's', 'w') with inner corners at `inner`
    ('nw', 'ne', 'sw', 'se'): only the corners whose two sides are both closed can be inner."""
    base = ROLE[''.join(s for s in 'nesw' if s in open_sides)]
    notch = '-'.join(q for q in CORNERS if q in inner and q[0] not in open_sides and q[1] not in open_sides)
    return base if not notch else f'inner-{notch}' if base == 'center' else f'{base}-inner-{notch}'


def split(role_name):
    """A role as (its base role, its inner corners): 'edge-n-inner-sw' -> ('edge-n', ('sw',))."""
    base, _, notch = role_name.partition('inner-')
    return (base.rstrip('-') or 'center'), tuple(notch.split('-')) if notch else ()


def _roles():
    out = []
    for open_sides, base in ROLE.items():
        free = [q for q in CORNERS if q[0] not in open_sides and q[1] not in open_sides]
        for bits in range(1 << len(free)):
            out.append(role(open_sides, [q for i, q in enumerate(free) if bits >> i & 1]))
    return tuple(out)


ROLES = _roles()                                      # all forty-seven
COMPOSED = tuple(r for r in ROLES if r not in DRAWN)  # the thirty-eight nobody draws
CHUNKY_ROLES = tuple(r for r in COMPOSED if r.split('-inner-')[0] not in THIN_ROLES)   # the thirty-one a pond can have


def pieces(cells, joined=()):
    """{(x, y): role} for every cell of `cells`; `joined` cells count as the terrain and get none."""
    cells = set(cells)
    there = cells | set(joined)
    out = {}
    for x, y in cells:
        open_sides = [s for s, dx, dy in SIDES if (x + dx, y + dy) not in there]
        out[(x, y)] = role(open_sides, [q for q, (dx, dy) in DIAGONAL.items() if (x + dx, y + dy) not in there])
    return out


def quadrants(role_name):
    """What each quarter of a role is cut from: {'nw' | 'ne' | 'sw' | 'se': a drawn role, or 'inner'}.
    A quarter's piece is decided by the two sides it touches, which is all a drawn piece's quarter
    shows: both open is the outer corner, one open is that edge, neither is the centre - or, when
    the cell diagonally across is open ground, an inner corner, which no piece draws:
    tools/make_terrain_tiles.py mitres it from the two edges that meet there."""
    base, notch = split(role_name)
    open_sides = next(k for k, v in ROLE.items() if v == base)
    out = {}
    for q in CORNERS:
        v, h = q[0], q[1]
        out[q] = ('inner' if q in notch else f'corner-{q}' if v in open_sides and h in open_sides
                  else f'edge-{v}' if v in open_sides else f'edge-{h}' if h in open_sides else 'center')
    return out


def family(name):
    return f'{name}-autotile'


def key(name, role_name):
    return f'{family(name)}_{role_name}'


# ---- roads ---------------------------------------------------------------------------------
# A road is painted like any terrain ('road'), but its pieces are its own: a kerb along each
# open side, a mitred corner where two kerbs meet (a bend, or the cap of a road that ends), a
# lane line down the middle of a three-cell road, and bare asphalt where two roads cross.
ROAD = {'n': 'edge-top', 'e': 'edge-right', 's': 'edge-bottom', 'w': 'edge-left',
        'nw': 'corner-nw', 'ne': 'corner-ne', 'sw': 'corner-sw', 'es': 'corner-se'}


def road_pieces(cells, joined=()):
    """{(x, y): piece} for a painted road ('edge-top', 'div-horizontal', 'plain', ...; the tile is
    `road-<piece>_0_0`). `joined` cells count as road and get no piece: the road runs on under them
    with no kerb and no cap (the next district, a tram street it meets, the tiles of a join).

    A cell with an open side is that kerb, or the corner of two. A cell with none is the lane
    line when the road is exactly three cells across there (one road cell to each side, then
    open ground): `div-horizontal` on a road that runs east-west, `div-vertical` north-south.
    Everything else inside is `plain`: the box where roads cross, and all of it at a T, where
    the far side keeps its kerb. A road one cell wide has no piece: that is an error."""
    cells = set(cells)
    joined = set(joined)
    there = cells | joined

    def reach(x, y, dx, dy):
        """Road cells from (x, y) to open ground that way; a joined cell is the last one counted."""
        n = 0
        while (x + dx * (n + 1), y + dy * (n + 1)) in cells:
            n += 1
        return n + ((x + dx * (n + 1), y + dy * (n + 1)) in joined)

    out = {}
    for x, y in cells:
        open_sides = ''.join(s for s, dx, dy in SIDES if (x + dx, y + dy) not in there)
        if open_sides:
            if open_sides not in ROAD:
                raise ValueError(f'the road at ({x}, {y}) is one cell wide (open {open_sides}): paint it two or more')
            out[(x, y)] = ROAD[open_sides]
            continue
        across = reach(x, y, 0, -1) == 1 and reach(x, y, 0, 1) == 1      # three cells north to south
        along = reach(x, y, -1, 0) == 1 and reach(x, y, 1, 0) == 1       # three cells west to east
        out[(x, y)] = 'div-horizontal' if across and not along else 'div-vertical' if along and not across else 'plain'
    return out

