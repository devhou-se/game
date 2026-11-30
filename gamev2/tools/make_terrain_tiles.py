#!/usr/bin/env python3
"""make_terrain_tiles.py — the seven pieces a painted terrain needs beyond the nine that are drawn.

Every terrain family has nine drawn pieces: enough for any shape at least two
cells wide. A path one cell wide, or the end of one, needs a rim on two
opposite sides or on three, which no drawn piece has. This tool composes those
pieces for every family in tools/terrain.py THIN, a quarter at a time: each
32px quarter of the new piece is the same quarter of the drawn piece that has
the right rim there (terrain.quadrants), which is how the families' source
sheets are built to be used. No pixel is drawn or mixed.

    <family>_strip-h / strip-v              open on two opposite sides
    <family>_end-n / end-e / end-s / end-w  open on three: the rounded end
    <family>_single                         open on four

Deterministic and idempotent: writes a PNG only when its pixels change, and
registers each in config.json spriteMetadata (as its family's centre is) and
tileNames. Needs Pillow.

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
    for q, drawn in terrain.quadrants(role).items():
        x, y = Q[q]
        src = Image.open(f'assets/sprites/{terrain.key(name, drawn)}.png').convert('RGBA')
        assert src.size == (64, 64), (name, drawn, src.size)
        im.paste(src.crop((x, y, x + 32, y + 32)), (x, y))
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
    for name in terrain.THIN:
        redrawn = 0
        for role in terrain.COMPOSED:
            key = terrain.key(name, role)
            redrawn += save(compose(name, role), key)
            cfg['spriteMetadata'][key] = dict(cfg['spriteMetadata'][terrain.key(name, 'center')])
            cfg.setdefault('tileNames', {})[key] = terrain.family(name)
        print(f'{terrain.family(name)}: {len(terrain.COMPOSED)} composed pieces, {redrawn} redrawn')
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)


if __name__ == '__main__':
    main()
