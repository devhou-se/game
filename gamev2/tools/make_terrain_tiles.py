#!/usr/bin/env python3
"""make_terrain_tiles.py — the pieces a painted terrain needs beyond the nine that are drawn.

Every terrain family has nine drawn pieces. A cell can sit among its eight
neighbours in forty-seven ways (tools/terrain.py ROLES); this tool composes the
other thirty-eight, a 32px quarter at a time (terrain.quadrants), so that any
shape can be painted:

    strip-h / strip-v, end-n|e|s|w, single     a path one cell wide, its end, a lone cell:
                                               each quarter is the same quarter of the drawn
                                               piece with the right rim there
    inner-*, edge-*-inner-*, corner-*-inner-*  a concave corner: that quarter is the two edges
                                               that meet there, mitred on the diagonal, so the
                                               rim turns the corner round a notch of open ground

No pixel is drawn or mixed: each is a pixel of one of the family's nine pieces
at the same place. THIN families get all thirty-eight. CHUNKY ones (the ponds,
whose rock rim does not quarter) get the thirty-one that have an inner corner
and no strip, end or single; and their inner corner is not a mitre, which cuts
rocks into shards: the side bank runs on into the quarter, whole rocks, to the
gap between two of them.

Deterministic and idempotent: writes a PNG only when its pixels change, and
registers each in config.json spriteMetadata (as its family's centre is) and
tileNames. A family whose nine pieces are drawn but not registered yet (art
drawn ahead of its town's rebuild) is skipped until it is. Needs Pillow.

Run from gamev2/, after the art tools that draw the families (make_snow_tiles.py,
generate_hokkaido.py) and before the room generators:
    python3 tools/make_terrain_tiles.py
"""
import json
import os

from PIL import Image

import terrain

Q = {'nw': (0, 0), 'ne': (32, 0), 'sw': (0, 32), 'se': (32, 32)}


def compose(name, role):
    im = Image.new('RGBA', (64, 64))
    piece = lambda drawn: Image.open(f'assets/sprites/{terrain.key(name, drawn)}.png').convert('RGBA')
    for q, drawn in terrain.quadrants(role).items():
        x, y = Q[q]
        if drawn != 'inner':
            src = piece(drawn)
            assert src.size == (64, 64), (name, drawn, src.size)
            im.paste(src.crop((x, y, x + 32, y + 32)), (x, y))
            continue
        if name in terrain.CHUNKY:
            # a rock rim: a mitre cuts rocks into shards. Here the side bank simply runs on from the cell
            # above (or below), whole rocks at its full width, and stops at the gap between two rocks
            # nearest the level of the bank beside it; the rest of the quarter is open water
            side, centre = piece(f'edge-{q[1]}').load(), piece('center').load()
            cols = [c for c in range(x, x + 32) if any(side[c, r] != centre[c, r] for r in range(64))]
            rock = lambda r: sum(side[c, r] != centre[c, r] for c in cols)
            north = q[0] == 'n'
            cut = min(range(y + 14, y + 30) if north else range(y + 2, y + 18), key=lambda r: (rock(r), r if north else -r))
            px = im.load()
            for cy in range(y, y + 32):
                for cx in range(x, x + 32):
                    px[cx, cy] = side[cx, cy] if (cy < cut if north else cy >= cut) and cx in cols else centre[cx, cy]
            continue
        # an inner corner: the two edges that meet there, mitred on the diagonal out of the corner. Each
        # pixel is the edge whose rim it is nearer the far end of, so the neighbour's rim above (or below)
        # runs on down this cell's side, the one beside runs on along its top, and they turn the corner
        # round a little notch of the open ground both pieces show outside their rims
        v, h = piece(f'edge-{q[0]}').load(), piece(f'edge-{q[1]}').load()
        px = im.load()
        for j in range(32):
            for i in range(32):
                cx, cy = x + i, y + j
                dv = j if q[0] == 'n' else 31 - j         # how far in from the corner's row
                dh = i if q[1] == 'w' else 31 - i         # ...and from its column
                px[cx, cy] = h[cx, cy] if dv < dh else v[cx, cy]
    return im


def save(im, key):
    path = f'assets/sprites/{key}.png'
    if os.path.exists(path):
        old = Image.open(path).convert('RGBA')
        if old.size == im.size and old.tobytes() == im.tobytes():
            return False
    im.save(path)
    return True


def main():
    cfg = json.load(open('config.json'))
    for name in terrain.THIN + terrain.CHUNKY:
        roles = terrain.COMPOSED if name in terrain.THIN else terrain.CHUNKY_ROLES
        if terrain.key(name, 'center') not in cfg['spriteMetadata']:
            print(f'{terrain.family(name)}: not registered in config yet (drawn ahead of its town), skipped')
            continue
        redrawn = 0
        for role in roles:
            key = terrain.key(name, role)
            redrawn += save(compose(name, role), key)
            centre = terrain.key(name, 'center')
            cfg['spriteMetadata'][key] = dict(cfg['spriteMetadata'][centre])
            # labelled as its family's other pieces are: by the family, or (the snow tool's way) by its own key
            names = cfg.setdefault('tileNames', {})
            names[key] = key if names.get(centre) == centre else names.get(centre, terrain.family(name))
        print(f'{terrain.family(name)}: {len(roles)} composed pieces, {redrawn} redrawn')
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)


if __name__ == '__main__':
    main()
