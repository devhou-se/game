#!/usr/bin/env python3
"""generate_discount_stores.py — the Don Quijote interiors (issue #91).

Every `discount-store` facade in a host town gets its own shop floor, wired to
its door both ways, on the generate_konbinis.py pattern - only bigger and
louder, the way the real thing is (issue #430: overwhelming on purpose): the
facade's sign across a yellow back wall papered with posters, goods two rows
deep along aisles one cell wide, a spine down the middle that splits the shop
into two wings, racks to the ceiling, pallets and bargain wagons, sale banners
hung over the aisles, stickers on the floor, red patrol lamps, one checkout by
the door. All of it is drawn by tools/generate_discount_art.py. No rubbish bins
(issue #19; `play.js lint` would fail).

It is a store through the existing rules: the room is `interior: true` with a
`shopMenu` of `discount`, so src/utils/Interactions.js opens the checkout on
Shop.VENUES.discount's short list (titled DON QUIJOTE, one list for the chain)
and the goods are flavour; a purchase stamps the card. The room is `neonLight`:
the glow spots of its sign, posters, lamps and wagons (spriteMetadata `glow`)
pulse and flicker at every hour (src/DayNight.js).

The box and the plan are FIXED (so the town generators can wire their door
without running this first): every store is laid from PLAN and OVER. What is
seeded per store - by host room and door cell, so a rebuild reproduces it - is
whether the plan is mirrored and how its six shelf kinds are turned, so the
three shops are not the same picture.

Hosts and their generators:
  Osaka, Sapporo   generator-owned. generate_osaka.py / generate_sapporo.py
                   stamp the facade with its door open and add the transporter
                   themselves (door_transporter() below), so a regeneration
                   keeps the shop open. Run this after them for the interior.
  Market           a ported room with no generator: this script opens the door
                   surgically (lifts the one collider, adds the transporter)
                   and touches nothing else. It does the same, idempotently,
                   for the generated hosts.
A store is keyed DonTakote<Host>_<x>_<y> by its own door cell (issue #531). A
facade that is no longer on its host's map loses its room, the room's
tiled/*.tmj and its old door on the next run (roomgen.drop_stale, issue #243).

Run from gamev2/:  python3 tools/generate_discount_art.py     # once: signage (Pillow)
                   python3 tools/generate_discount_stores.py [Host ...]
Then:              python3 tools/config_to_tiled.py <each store room + its host>
                   node tools/play.js lint <each store room + its host>
"""
import random
import re
import sys

import interiors
import roomgen as rg
from interiors import Interior

ALL_HOSTS = ['Market', 'Osaka', 'Sapporo']
FACADE = 'discount-store_0_0'
DOOR_DX, DOOR_DY = 2, 7          # door cell relative to the facade's top-left

# ---- the fixed floor plan ---------------------------------------------------------
ROOM_W, ROOM_H = 27, 19
BW, BH = 21, 14                  # the store box: side margins, 2 wall rows, 10 floor rows, the mat
X0, Y0 = (ROOM_W - BW) // 2, (ROOM_H - BH) // 2
LEFT, RIGHT = X0 + 1, X0 + BW - 2            # floor columns (19 of them)
TOP, BOTTOM = Y0 + 2, Y0 + BH - 3            # floor rows (10 of them)
MID = (LEFT + RIGHT) // 2                    # the centre aisle, in line with the door
MAT_Y = Y0 + BH - 2
MAT = (MID - 1, MID, MID + 1)                # the door mat: three cells wide
ARRIVE = (MID, BOTTOM)                       # where you come in: just inside the mat

POPS = ['don-takote-pop-yen_0_0', 'don-takote-pop-sale_0_0']
FLOOR = 'don-takote-floor_0_0'
NAME, TITLE = 'Don Quijote', 'DON QUIJOTE'
CASHIER_AT = (1, 7)       # PLAN's cell behind the checkout's west half
CASHIER = ('xander', ('Irasshaimase! Point card?', 'Cheaper than yesterday. Probably.'))   # who is at the till (#540)

KINDS = 'shtbdp'      # gondolas: snacks, home, toys, beauty, drinks, party
SOLID = {'s': 'don-takote-goods-snacks_0_0', 'h': 'don-takote-goods-home_0_0', 't': 'don-takote-goods-toys_0_0',
         'b': 'don-takote-goods-beauty_0_0', 'd': 'don-takote-goods-drinks_0_0', 'p': 'don-takote-goods-party_0_0',
         'G': 'don-takote-goods-tower_0_0', 'P': 'don-takote-pallet_0_0', 'W': 'don-takote-wagon_0_0',
         'T': 'don-takote-till_0_0', 'L': 'don-takote-beacon_0_0', 'B': 'don-takote-baskets_0_0'}
# the floor, fy 0 (against the back wall) to fy 9 (the row inside the door). A letter is a piece's first cell,
# `>` the second cell of a two-cell one, `|` the foot of a tower, `.` free. Goods are two rows deep, the
# aisles one cell wide, and column 9 is a spine from the wall to the front aisle: two wings, joined in front
PLAN = [
    'shbP>tdpsGhP>btdpsh',      # P> pallet   W> wagon   T> checkout
    '.........|.........',      # G| tower    L beacon   B baskets
    'sbW>t.ssP>phhd.W>bt',
    'dsshh.dpsGtbbs.shhp',
    '.........|.........',
    'pb.ddsthP>bthhsd.td',
    'ts.hW>sdtbssW>pb.dp',
    '.....L.......L.....',
    '.T>.W>.B...B.W>.P>.',
    '.................P>',
]
# what hangs over the free cells and lies on them: A> Y> the two banners, * a sticker (Over Floor). A banner is
# laid on Tops on the two cells behind its aisle cells, which must be goods: drawn in their lower half, it hangs
# over the aisle and hides no one
OVER = [
    '...................',
    '.A>...Y>..A>...Y>..',
    '.....*........*....',
    '...................',
    'Y>.*..A>...Y>.*..A>',
    '..*.............*..',
    '...................',
    'A>.*..Y>.A>.*.Y>...',
    '...*.....*.....*...',
    '....*....*....*....',
]
OVER_KEYS = {'A': ('Tops', 'don-takote-banner-sale_0_0'), 'Y': ('Tops', 'don-takote-banner-yasui_0_0'),
             '*': ('Over Floor', 'don-takote-sticker_0_0')}
# the back wall either side of the sign (fx 7-11): (fx, row under Y0, name). Posters are 2x2, cards 1x1
WALL = [(0, 0, 'poster-geki'), (2, 1, 'pop-yen'), (3, 0, 'poster-tokka'), (5, 0, 'poster-geki'),
        (12, 0, 'poster-tokka'), (14, 0, 'poster-geki'), (16, 1, 'pop-sale'), (17, 0, 'poster-tokka')]

KEYS = sorted(set(SOLID.values())) + POPS + [k for _, k in OVER_KEYS.values()] + [
    'don-takote-sign_0_0', 'don-takote-wall_0_0', 'don-takote-wall-top_0_0', 'don-takote-poster-geki_0_0',
    'don-takote-poster-tokka_0_0', FLOOR, 'office-void-autotile_center',
]


def room_key(host, door):
    """DonTakote<Host>_<x>_<y>: keyed by its own door cell, so no other store renames it (issue #531)."""
    return interiors.key_of('DonTakote', host, door)


def door_transporter(host, door):
    """The hidden transporter a town generator puts on its facade's open door."""
    return rg.transporter(door[0], door[1], room_key(host, door), *ARRIVE, hidden=True)


def find_stores(cfg, hosts):
    """Every discount-store door, per host, in stable (y, x) order."""
    stores = []
    for host in hosts:
        room = cfg['rooms'][host]
        found = rg.find_sprites(room, FACADE)
        for n, (x, y, _) in enumerate(found, start=1):
            door = (x + DOOR_DX, y + DOOR_DY)
            stores.append({'host': host, 'door': door, 'front': (door[0], door[1] + 1),
                           'key': room_key(host, door),
                           # the HUD shows this, never the room key; numbered only where a host has several
                           'name': interiors.named(cfg, NAME, host, n if len(found) > 1 else None)})
    return stores


def mirrored(rows):
    """A plan seen in a mirror: each row reversed, a two-cell piece still led by its letter."""
    return [re.sub(r'>(.)', r'\1>', row[::-1]) for row in rows]


def build_interior(store):
    """One store: the fixed box, wall, sign, mat and arrival cell round PLAN, mirrored or not and its shelf
    kinds turned, both by the store's seed (host and door), so the three are not the same picture."""
    fw, fh = RIGHT - LEFT + 1, BOTTOM - TOP + 1
    for grid in (PLAN, OVER):
        assert len(grid) == fh and all(len(r) == fw for r in grid), 'a plan is 10 rows of 19'
    for fy, row in enumerate(PLAN):
        for fx, ch in enumerate(row):
            assert ch != '>' or row[fx - 1] in 'PWT', f'PLAN {fx},{fy}: `>` follows a two-cell piece'
            assert ch != '|' or PLAN[fy - 1][fx] == 'G', f'PLAN {fx},{fy}: `|` is under a tower'
            assert OVER[fy][fx] == '.' or ch == '.', f'OVER {fx},{fy}: hangs over a piece, not an aisle'
            assert OVER[fy][fx] not in 'AY>' or (fy and PLAN[fy - 1][fx] != '.'), f'OVER {fx},{fy}: a banner hangs from goods'
    rng = random.Random(interiors.seed_of(f"don:{store['host']}:{store['door']}"))
    flip = rng.random() < 0.5
    turn = rng.randrange(len(KINDS))
    plan, over = (mirrored(PLAN), mirrored(OVER)) if flip else (PLAN, OVER)
    plan = [row.translate(str.maketrans(KINDS, KINDS[turn:] + KINDS[:turn])) for row in plan]

    it = Interior(fw, fh, ox=LEFT, oy=TOP, w=ROOM_W, h=ROOM_H)
    it.floor(lambda fx, fy: FLOOR)
    for fx in range(fw):
        it.prop('don-takote-wall-top_0_0', fx, -2)
        it.prop('don-takote-wall_0_0', fx, -1)
    it.b.put('Other', MID - 2, Y0, 'don-takote-sign_0_0')
    for fx, row, name in WALL:
        w = 2 if name.startswith('poster') else 1
        it.b.put('Other', LEFT + (fw - fx - w if flip else fx), Y0 + row, f'don-takote-{name}_0_0')
    for fy, row in enumerate(plan):
        for fx, ch in enumerate(row):
            if ch in SOLID:
                it.prop(SOLID[ch], fx, fy, *rg.sprite_cells(SOLID[ch]))
            if over[fy][fx] in OVER_KEYS:
                layer, key = OVER_KEYS[over[fy][fx]]
                it.put(layer, fx, fy - (layer == 'Tops'), key)
    inside = it.doorway(MAT[0] - LEFT, store['host'], store['front'], n=len(MAT), mat=FLOOR)
    for i, x in enumerate(MAT):
        it.b.paver(x, MAT_Y, i)
    assert inside[1] == ARRIVE, 'the town generators wire their door to ARRIVE'
    # the cashier (issue #540): on the free cell behind the till (PLAN's CASHIER_AT, mirrored with the plan),
    # tending it, so a bump on them or on the till is their line and the list; the floor is one piece round them
    cx, cy = (fw - 1 - CASHIER_AT[0], CASHIER_AT[1]) if flip else CASHIER_AT
    assert plan[cy][cx] == '.' and plan[cy + 1][cx] in 'T>', f"{store['key']}: no free cell behind the till for the cashier"
    cashier = rg.make_npc('Cashier', CASHIER[0], *it.cell(cx, cy), list(CASHIER[1]), staff=True, stationary=True,
                          tends=it.cell(cx, cy + 1))
    # `interior` and no shopEnabled: a store (Interactions.js); its checkout sells the discount list under
    # its own title (Shop.VENUES.discount, Shop.titleFor), and its signs are lit at every hour (DayNight)
    room = it.room(store['name'], npcs=[cashier], shopTitle=TITLE, shopMenu='discount', neonLight=True)
    left = it.reached - {(cashier['gridX'], cashier['gridY'])}
    assert interiors.reachable(left, [(t['gridX'], t['gridY']) for t in it.exits]) == left, \
        f"{store['key']}: the cashier shuts off part of the floor"
    return room


def main(argv):
    hosts = rg.cli(__doc__, argv) or ALL_HOSTS   # --help: usage, nothing run
    assert all(h in ALL_HOSTS for h in hosts), f'unknown host; expected some of {ALL_HOSTS}'
    cfg = rg.load_config()
    for k in KEYS:                               # the signage is drawn, not sliced from a pack
        if k not in cfg['spriteMetadata']:
            assert not k.startswith('don-takote'), f'{k}: run tools/generate_discount_art.py first'
    rg.register_metadata(cfg, KEYS)
    built = []
    stores = find_stores(cfg, hosts)
    for store in stores:
        host = cfg['rooms'][store['host']]
        solid = {xy for L in host['layers'] if L.get('collision') for xy in L['tiles']}
        fx, fy = store['front']
        assert f'{fx},{fy}' not in solid, \
            f"{store['host']}: the cell in front of the door {store['front']} is blocked - shoppers could not leave"
        cfg['rooms'][store['key']] = build_interior(store)

        # open the facade's door and wire it in (a no-op where the town's own
        # generator already did - Osaka, Sapporo), replacing the door's transporter
        # where it already sits: a re-run must leave config.json byte-identical (issue #107)
        rg.open_door(host, store['door'], store['key'], ARRIVE)
        built.append(store['key'])
        print(f"built  {store['key']} ({store['name']}) - door {store['door']} in {store['host']}")
    # what an earlier run left for a store that is gone: its old door (its transporter dropped), and
    # the host's rooms that no facade claims any more (deleted; rg.save_config deletes their maps)
    for host in hosts:
        stale = [k for k in cfg['rooms'] if re.fullmatch(f'DonTakote{re.escape(host)}(\\d*|_\\d+_\\d+)', k) and k not in built]
        for line in rg.drop_stale(cfg, host, 'DonTakote', [s['door'] for s in stores if s['host'] == host], stale):
            print(line)
    rg.save_config(cfg)
    print(f'\n{len(built)} interiors written. Now run config_to_tiled, then play.js lint, for:')
    print('  ' + ' '.join(built + hosts))


if __name__ == '__main__':
    main(sys.argv[1:])
