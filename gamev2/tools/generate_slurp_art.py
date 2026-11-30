#!/usr/bin/env python3
"""generate_slurp_art.py — a bowl of ramen eaten at the counter (issue #445).

Twelve pictures src/Slurp.js lays over a ramen counter while the player eats,
none of them of anybody (the player can be any of the cast or a creator
character, so their part is only a lean):

  slurp-bowl-0 .. -3     32x24  a white bowl with a red band, seen from the
                                eater's side so the inside shows: full (gold
                                broth, noodles, a green, a pink and a brown
                                topping), two thirds, one third, empty. Its
                                foot is on the bottom edge
  slurp-noodles-0, -1    16x32  pale strands pulled taut from the bowl to the
                                mouth, a wiggle apart; drawn under the player
  slurp-fx-0, -1         48x48  steam over the bowl
  slurp-fx-2             48x48  chopsticks lifting a bundle of noodles
  slurp-fx-3, -4         48x48  flecks of broth, nearer then wider
  slurp-fx-5             48x48  two sparkles over the empty bowl

An fx frame stands on the bowl's foot, the bowl its bottom-centre 24x16, and
nothing is drawn there or below it: at a stall the eater's head is there.

The house look (docs/generators-and-checks.md, house_look.py): drawn at half
size and doubled, colours of the sheets' ramps only, opaque pixels only, a
1px ink edge on the bowl and the chopsticks. Each is registered in
config.json's spriteMetadata as a centred one-frame picture with no tile name
(they are not tiles, as generate_tower_deck_art.register_pictures does), and
config.json is rewritten only when something changed.

Run from gamev2/:
  python3 tools/generate_slurp_art.py [--preview OUT.png]
"""
import json
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house_look as hl  # noqa: E402

SPRITES = os.path.join('assets', 'sprites')
T = hl.tone
WHITE, BODY, BODY_LO, FOOT = T('cream', 3), T('steel', 5), T('steel', 4), T('steel', 3)
RED_HI, RED, RED_LO = T('red', 3), T('red', 2), T('red', 1)
BROTH, BROTH_LO, NOODLE, NOODLE_LO = T('gold', 2), T('gold', 1), T('gold', 3), T('cream', 2)
NEGI, CHASHU, NARUTO = T('green', 3), T('gold', 0), T('pink', 2)
STEAM, STEAM_LO = T('snow', 4), T('snow', 2)
STICK, STICK_LO = T('gold', 1), T('gold', 0)
COLOURS = {'W': WHITE, 'w': BODY, 'l': BODY_LO, 'f': FOOT, 'h': RED_HI, 'R': RED, 'r': RED_LO,
           'g': BROTH, 'y': BROTH_LO, 'n': NOODLE, 'G': NEGI, 'B': CHASHU, 'P': NARUTO,
           's': STEAM, 'S': STEAM_LO, 'c': NOODLE_LO}

# The bowl's inside, two rows a level: what is left in it, full to empty.
LEVELS = [
    ['WnGGnnBBnW', 'WgnnPPnnyW'],
    ['WgnGgngByW', 'WggnnggnyW'],
    ['WwwwwwwwwW', 'WgyggnggyW'],
    ['WwwwwwwwwW', 'WwwwgwwwlW'],
]
RIM = '.WWWWWWWW.'
FRONT = ['wWWWWWWWWl', 'hRRRRRRRRr', '.wwwwwwwl.', '..ffffff..']


def bowl(level):
    """The bowl at a level, 32x24: 24x18 of it, its foot on the bottom edge."""
    im = hl.canvas(16, 12)
    hl.stamp(im, hl.pixmap([RIM] + LEVELS[level] + FRONT, COLOURS), 3, 4)
    hl.outline(im)
    return hl.double(im)


def noodles(frame):
    """Three strands top to bottom in the middle of 16x32, wiggling every few rows."""
    im = hl.canvas(8, 16)
    px = im.load()
    for y in range(16):
        wig = ((y + 2 * frame) // 3) % 2
        px[2 + wig, y] = NOODLE
        px[4, y] = NOODLE_LO if (y + frame) % 4 else NOODLE
        px[5 - wig, y] = NOODLE
    return hl.double(im)


def fx_canvas():
    return hl.canvas(24, 24)


# the steam: two wisps, the second a wiggle and a row up on
WISPS = [[
    '..s.....s.',
    '.s.....s..',
    '.s......s.',
    '..s......s',
    '..S.....S.',
    '.S.....S..',
], [
    '.s......s.',
    '..s......s',
    '..s.....s.',
    '.s.....s..',
    '.S......S.',
    '..S......S',
]]


def steam(frame):
    im = fx_canvas()
    hl.stamp(im, hl.pixmap(WISPS[frame], COLOURS), 7, 8 - frame)
    return hl.double(im)


def lift():
    """The chopsticks, from the upper right, holding a bundle of noodles over the bowl."""
    im = fx_canvas()
    sticks = fx_canvas()
    p = sticks.load()
    for i in range(7):
        p[17 - i, 2 + i] = STICK
        p[19 - i, 3 + i] = STICK_LO
    hl.outline(sticks)
    for x, top in ((10, 9), (11, 10), (12, 10), (13, 9)):
        for y in range(top, 15):
            if (x + y) % 3:
                im.putpixel((x, y), NOODLE if x % 2 else NOODLE_LO)
    hl.stamp(im, sticks, 0, 0)
    hl.stamp(im, hl.pixmap(['.s', 's.', 's.', '.S'], COLOURS), 6, 9)
    return hl.double(im)


# flecks of broth beside the bowl: (x, y) of each, left and right
FLECKS = [
    [(4, 13), (5, 16), (3, 18), (19, 12), (18, 15), (20, 18)],
    [(2, 10), (3, 14), (1, 17), (21, 9), (20, 13), (22, 16)],
]


def flecks(frame):
    im = fx_canvas()
    for i, (x, y) in enumerate(FLECKS[frame]):
        im.putpixel((x, y), BROTH if i % 2 else NOODLE)
    return hl.double(im)


SPARKLE = ['..s..', '..s..', 'ssnss', '..s..', '..s..']


def sparkle():
    im = fx_canvas()
    star = hl.pixmap(SPARKLE, COLOURS)
    hl.stamp(im, star, 6, 7)
    hl.stamp(im, star, 13, 3)
    return hl.double(im)


def pictures():
    out = {f'slurp-bowl-{i}': bowl(i) for i in range(4)}
    out.update({f'slurp-noodles-{i}': noodles(i) for i in range(2)})
    out.update({'slurp-fx-0': steam(0), 'slurp-fx-1': steam(1), 'slurp-fx-2': lift(),
                'slurp-fx-3': flecks(0), 'slurp-fx-4': flecks(1), 'slurp-fx-5': sparkle()})
    return out


def register(keys):
    """Put the pictures in config.json's spriteMetadata, writing it only when that changes it."""
    text = open('config.json').read()
    cfg = json.loads(text)
    meta = {'frameCount': 1, 'anchorX': 0.5, 'anchorY': 0.5}
    if all(cfg['spriteMetadata'].get(k) == meta for k in keys):
        return
    for k in keys:
        cfg['spriteMetadata'][k] = dict(meta)
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)


def preview(ims, path):
    """Each frame of the timeline over a stall and over the bar, where Seats.js stands the bowl, 3x."""
    scenes = []
    for key, size, seat_dy, bowl_dy in (('susukino-ramen-stall-a_0_0', (192, 192), 128, -4),
                                         ('izakaya-in-bar_0_0', (128, 192), 64, -40)):
        base = hl.canvas(*size)
        src = Image.open(os.path.join(SPRITES, key + '.png')).convert('RGBA')
        base.alpha_composite(src.crop((0, 0, min(src.width, size[0]), min(src.height, size[1]))))
        scenes.append((base, seat_dy + bowl_dy))
    frames = [(0, None, 0), (0, None, 2), (0, 0, 3), (1, 1, 4), (2, None, 3), (3, None, 5)]
    sheet = Image.new('RGBA', (len(frames) * 200, 400), (90, 96, 104, 255))
    for n, (b, nd, f) in enumerate(frames):
        for row, (base, y) in enumerate(scenes):
            im = base.copy()
            x = 96 if base.width == 192 else 64
            if nd is not None:
                im.alpha_composite(ims[f'slurp-noodles-{nd}'], (x - 8, y - 12))
            bw = ims[f'slurp-bowl-{b}']
            im.alpha_composite(bw, (x - bw.width // 2, y - bw.height))
            fx = ims[f'slurp-fx-{f}']
            im.alpha_composite(fx, (x - 24, y - 48))
            sheet.alpha_composite(im, (n * 200, row * 200))
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(path)
    print('wrote', path)


def main():
    ims = pictures()
    for key, im in ims.items():
        im.save(os.path.join(SPRITES, key + '.png'))
    print('wrote', len(ims), 'slurp pictures')
    register(list(ims))
    if '--preview' in sys.argv:
        preview(ims, sys.argv[sys.argv.index('--preview') + 1])


if __name__ == '__main__':
    main()
