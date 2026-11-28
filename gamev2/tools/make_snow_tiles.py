#!/usr/bin/env python3
"""make_snow_tiles.py — recolour existing terrain/tree sprites into a winter
"snow" set (first drawn for a snowy village that is gone; Hokkaido uses it).

There is no snow art in the pack, so we derive it: each new sprite is an exact
colour swap of a GuttyKreum one (grass -> snow field, pond -> frozen ice,
evergreen -> snow-dusted pine), in the house look ("House look: GuttyKreum" in
docs/generators-and-checks.md). Each listed pack colour becomes one sheet
colour, mostly the `snow` ramp of tools/house_look.py; every other pixel stays
the pack's own, so the texture, the ink, the pond's rocks and the trunk are
kept, along with the edge/corner geometry, and the autotile pieces and prefabs
Just Work. The shrubs, which a plain swap would leave a white disc, get a lit
cap with a shaded crescent on the lower right joined by one dithered band.
Deterministic and idempotent: rewrites assets/sprites/{snow,ice,*-snow}.png
and registers every new key in config.json spriteMetadata + tileNames (the
game loads a tile only if it has a spriteMetadata entry).

generate_hokkaido.py's SNOW_FRINGE swaps the dirt and gravel fringes to the
same tones, and generate_sapporo_art.py / generate_asahikawa_art.py read
snow-autotile_center, so rerun them after this, in that order.

Run from gamev2/ BEFORE make_prefabs.py and the town generators:
    python3 tools/make_snow_tiles.py
"""
import glob, json, re
from PIL import Image

import house_look as hl

SRC = 'assets/sprites'


def swaps(pairs):
    """'678e57>ecfaff ...' -> {(r, g, b): (r, g, b)}: a pack colour and what it becomes."""
    return {hl.rgb(a)[:3]: hl.rgb(b)[:3] for a, b in (p.split('>') for p in pairs.split())}


SHADE, DRIFT, SOFT, LYING, LIT = ('%02x%02x%02x' % t[:3] for t in hl.RAMPS['snow'])
# fresh snow: the grass centre is lying snow, its tufts lit, its shadows the ramp's
SNOW = swaps(f'678e57>{LYING} 83af6f>{LIT} f3d890>{LIT} 506b6b>{SOFT} 334b53>{SHADE}')
# frozen pond: pale cyan ice, snow on the bank; the rocks and their ink are kept
ICE = swaps(f'425faa>bcd3de 8ec2fa>{LYING} 47485d>{SHADE}')
# snow-dusted evergreen: snow on the lit greens; the dark green, indigo, ink and trunk are kept
PINE = swaps(f'83af6f>{LYING} 93c297>{LIT} b1dfdc>{LIT} 508582>{DRIFT}')
# a tree's shadow cast on snow: a cold blue-grey (its alpha is kept)
SNOWSHADOW = swaps('2e2f54>949bb2')
# a shrub under snow: its leaves lit, the ring, rim and ink kept; CAP shades the crescent
SHRUB = swaps(f'83af6f>{LIT}')
CAP = (hl.rgb('83af6f')[:3], hl.rgb(SOFT)[:3], 3)       # the cap's pack colour, its shade, the crescent's depth


def recolor(src, dst, colours, cap=None):
    im = Image.open(f'{SRC}/{src}.png').convert('RGBA')
    px, (w, h) = im.load(), im.size
    if cap:
        # the cap's cells on the half-size grid: a cell is shaded where the cap ends
        # `depth` cells to its lower right, checkered one cell further in
        top, shade, depth = cap
        cells = {(x // 2, y // 2) for y in range(h) for x in range(w) if px[x, y][3] and px[x, y][:3] == top}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a:
                continue
            c = colours.get((r, g, b), (r, g, b))
            if cap and (x // 2, y // 2) in cells:
                cx, cy = x // 2, y // 2
                if (cx + depth, cy + depth) not in cells or \
                        ((cx + depth + 1, cy + depth + 1) not in cells and (cx + cy) % 2):
                    c = shade
            px[x, y] = c + (a,)
    im.save(f'{SRC}/{dst}.png')


# (dst_key, src_key, swaps, cap) — src provides the geometry + spriteMetadata
JOBS = []

# snow ground: every grass-autotile role -> snow-autotile role
for p in sorted(glob.glob(f'{SRC}/grass-autotile_*.png')):
    role = re.match(r'.*grass-autotile_(.+)\.png$', p).group(1)
    JOBS.append((f'snow-autotile_{role}', f'grass-autotile_{role}', SNOW, None))

# frozen pond: every pond-autotile role -> ice-pond-autotile role
for p in sorted(glob.glob(f'{SRC}/pond-autotile_*.png')):
    role = re.match(r'.*pond-autotile_(.+)\.png$', p).group(1)
    JOBS.append((f'ice-pond-autotile_{role}', f'pond-autotile_{role}', ICE, None))

# snowy trees / shrubs (prefab sprites)
JOBS += [
    ('tree-3-top-snow_0_0',           'tree-3-top_0_0',           PINE, None),
    ('tree-3-base-shadow-snow_0_0',   'tree-3-base-shadow_0_0',   SNOWSHADOW, None),
    ('shrub-large-circle-snow_0_0',   'shrub-large-circle_0_0',   SHRUB, CAP),
    ('shrub-small-circle-snow_0_0',   'shrub-small-circle_0_0',   SHRUB, CAP),
]

for dst, src, colours, cap in JOBS:
    recolor(src, dst, colours, cap)

# register each new key so the game will load it (copy the source's metadata:
# same dimensions -> same anchor). tileNames is the debug/label map.
cfg = json.load(open('config.json'))
sm = cfg['spriteMetadata']
tn = cfg.setdefault('tileNames', {})
for dst, src, _colours, _cap in JOBS:
    sm[dst] = dict(sm[src])
    tn[dst] = dst
json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)

print(f'recoloured {len(JOBS)} snow sprites; registered {len(JOBS)} spriteMetadata keys')
