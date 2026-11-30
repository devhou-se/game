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

An inner corner (north and west are terrain, north-west is not) has no piece
of its own in any family: the two neighbours' rims meet on the corner point,
and the cell is `center`.

Stdlib only, and no Pillow: a room generator must run without it. The seven
composed pieces are sprites like any other, drawn ahead by the art tool for
every family in THIN; a shape that needs one in any other family is an error
that says which cell and what to do.
"""

SIDES = (('n', 0, -1), ('e', 1, 0), ('s', 0, 1), ('w', -1, 0))
DRAWN = ('center', 'edge-n', 'edge-e', 'edge-s', 'edge-w', 'corner-nw', 'corner-ne', 'corner-sw', 'corner-se')
COMPOSED = ('strip-h', 'strip-v', 'end-n', 'end-e', 'end-s', 'end-w', 'single')
ROLE = {'': 'center', 'n': 'edge-n', 'e': 'edge-e', 's': 'edge-s', 'w': 'edge-w',
        'nw': 'corner-nw', 'ne': 'corner-ne', 'sw': 'corner-sw', 'es': 'corner-se',
        'ns': 'strip-h', 'ew': 'strip-v',
        'nes': 'end-e', 'nsw': 'end-w', 'new': 'end-n', 'esw': 'end-s', 'nesw': 'single'}

# THIN: the families whose seven composed pieces are drawn, so they can be painted any shape.
# A family that is not listed can be painted too, but only two cells wide or more (its nine
# drawn pieces): the rock rim of the pond families is larger than a quarter of a tile and does
# not compose, so water never gets a strip or an end. Water lies on its own layer and is solid;
# everything else is Floor.
THIN = ('dirt-snow',)
WATER = ('ice-pond', 'pond')


def role(open_sides):
    """The piece for a cell that is open on `open_sides` (any iterable of 'n', 'e', 's', 'w')."""
    return ROLE[''.join(s for s in 'nesw' if s in open_sides)]


def pieces(cells, joined=()):
    """{(x, y): role} for every cell of `cells`; `joined` cells count as the terrain and get none."""
    cells = set(cells)
    there = cells | set(joined)
    return {(x, y): role([s for s, dx, dy in SIDES if (x + dx, y + dy) not in there]) for x, y in cells}


def quadrants(role_name):
    """The drawn piece each quarter of a role is cut from: {'nw' | 'ne' | 'sw' | 'se': drawn role}.
    A quarter's piece is decided by the two sides it touches, which is all a drawn piece's quarter
    shows: both open is the outer corner, one open is that edge, neither is the centre."""
    open_sides = next(k for k, v in ROLE.items() if v == role_name)
    out = {}
    for q in ('nw', 'ne', 'sw', 'se'):
        v, h = q[0], q[1]
        out[q] = (f'corner-{q}' if v in open_sides and h in open_sides else f'edge-{v}' if v in open_sides
                  else f'edge-{h}' if h in open_sides else 'center')
    return out


def family(name):
    return f'{name}-autotile'


def key(name, role_name):
    return f'{family(name)}_{role_name}'
