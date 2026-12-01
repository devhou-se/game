#!/usr/bin/env python3
"""shopfronts.py — every shopfront door has a declared interior, or a declared
reason it stays shut (issue #453).

A FRONT is a sprite in a town that carries a door and belongs to no other kind
of interior: the door sprite of a prefab (its lowest sprite on a door layer,
under a `kind=door` point of tiled/prefabs/*.tmj) or a row of
roomgen.SHOP_DOORS, less the sprites of every other roomgen.OWNED_DOORS row
(houses and towers, which generate_houses.py reports on by its own rules;
shrines, the pub, CoCo and the rest, which their generator opens). A front is
shut when no transporter stands on any of its door cells.

FRONTS below is the one table: sprite family -> one of
  dict(interior='<layout key>')   the shop floor generate_houses.py --shops
                                  builds behind it: a key of SHOP_LAYOUTS, or
                                  of SHOP_BUILDERS for a room of its own.
                                  `generic` is the plain SHOP floor, for the
                                  fronts that have it today only (#448)
  dict(shut='<reason>')           why its door stays solid: what the building
                                  is (a sign tower, no door drawn), or `no
                                  interior yet` and the issue that gives it
                                  one; LANDMARK is that for a landmark (#436)
An open front with no row is fine (a konbini, a station front: its own
generator or town opens it). A front with no door drawn, or placed without a
prefab door and without a SHOP_DOORS row, cannot be seen here: give it a row
by hand.

A landmark is a front like any other: it opens with an `interior` row as a
shop does. The ones still shut are listed in docs/landmarks-and-towns.md
"Sealed landmarks", and their rows here are `shut=LANDMARK`.

SEALED is the other table: (room, a front's first door cell) -> why, for a
copy of an opened front that cannot open (generate_houses.py skips its door,
say because nobody can stand in front of it). The audit passes that copy.

The audit fails on: a shut front with no row; a shut front whose row declares
an interior, unless SEALED accounts for that copy; an open front whose row says shut; a row naming no sprite; a row
that is not exactly one non-empty `interior` / `shut`, an `interior` row with
no SHOP_DOORS row, or a SHOP_DOORS row with no `interior` row; a row whose
sprite is another kind of interior's door (roomgen.OWNED_DOORS: its own
generator opens it, so the row is stale); a SEALED row whose front leads
somewhere, whose family is not declared an interior, or that names no front
in a room the world has, or that is not (room, (x, y)) -> a reason.
docs/generators-and-checks.md "Shopfronts" says how to add a building.

Run from gamev2/:
    python3 tools/shopfronts.py              # every front standing in the world, and the problems; writes nothing
    python3 tools/shopfronts.py --help       # this text
    python3 tools/check_generators.py shopfronts   # the same audit, as one of the checks
Exit 0 when there is no problem, 1 otherwise.
"""
import json
import os
import sys

import prefab as _prefab
import roomgen as rg

LANDMARK = 'no interior yet: a landmark, interior due in #436'
BACK_WALL = "no door drawn: the back wall of the next street's shops, which open on Susukino; the strip it faces cannot be walked to"

FRONTS = {
    # Sapporo: Tanukikoji's three, Susukino's karaoke bar, the two landmarks that open (#518), the TV Tower
    'tanukikoji-shop-souvenir': dict(interior='omiyage'),
    'tanukikoji-shop-crab': dict(interior='crab'),
    'tanukikoji-shop-drug': dict(interior='drugstore'),
    'susukino-karaoke': dict(interior='bar'),
    'sapporo-akarenga': dict(interior='akarenga'),        # a history hall (issue #518)
    'sapporo-clock-tower': dict(interior='tokeidai'),     # the clock's hall (issue #518)
    # no door point in its prefab, so the audit cannot see it
    'sapporo-tv-tower': dict(shut=LANDMARK),
    # no door drawn: the back of the next street's shops, whose fronts are Susukino's (issue #479)
    'tanukikoji-south-row-a': dict(shut=BACK_WALL),
    'tanukikoji-south-row-b': dict(shut=BACK_WALL),
    # Asahikawa: Heiwa-dori and the ramen alley
    'heiwa-shop-sake': dict(interior='generic'),
    'heiwa-shop-bakery': dict(interior='generic'),
    'heiwa-shop-woodcraft': dict(interior='generic'),
    'heiwa-shop-books': dict(interior='books'),
    'ramen-shoyu-front': dict(interior='ramenya'),
    'ramen-narrow-front': dict(interior='ramenya'),
    'ramen-miso-front': dict(interior='ramenya'),
    # the station hall: a concourse with no platform (#502); no train stops, its day trip is retired (#446)
    'asahikawa-station-front': dict(interior='concourse'),
    # no door drawn: the zoo's ticket booth beside its gate (issue #479)
    'zoo-ticket-booth': dict(shut='no door drawn: a ticket window, served through the glass'),
    # Sendai
    'sendai-zuihoden': dict(interior='zuihoden'),
    # Karuizawa: Kyu-Karuizawa Ginza, each the inside of its own front (issue #562)
    'karuizawa-shop-bakery': dict(interior='boulangerie'),
    'karuizawa-shop-jam': dict(interior='jamshop'),
    'karuizawa-shop-lounge': dict(interior='lounge'),
    # Kanazawa
    'kanazawa-chaya-a': dict(interior='chaya-gunjo'),
    'kanazawa-chaya-b': dict(interior='chaya-bengara'),
    'kanazawa-whisky-bar': dict(interior='whisky'),
    # Toyama
    'toyama-ramen': dict(interior='ramenya'),
    'toyama-glass-museum': dict(interior='glass-museum'),
    'toyama-port-tower': dict(interior='port-tower'),
    # Shirakawa-go: the big house by the bridge is a farmhouse museum (#517); its second copy cannot open, see SEALED
    'shirakawa-gassho': dict(interior='gassho'),
    # no door point in its prefab, so the audit cannot see it
    'shirakawa-gassho-small': dict(shut=LANDMARK),
    # Tokyo: Asakusa's two Nakamise stall halls (the door is the sprite; issue #479)
    'nakamise-door': dict(interior='nakamise'),
    # Osaka
    'osaka-crab-restaurant': dict(interior='crab'),
    'osaka-dragon-ramen': dict(interior='ramenya'),
    'osaka-oni-kushikatsu': dict(interior='generic'),
    'osaka-tachinomi': dict(interior='generic'),
    'osaka-okonomiyaki-front': dict(interior='okonomiyaki'),
    'osaka-shooting-gallery': dict(interior='shateki'),
    'osaka-shogi-parlour': dict(interior='shogi'),
    'osaka-gyoza-izakaya': dict(interior='izakaya'),
    'osaka-retro-arcade': dict(interior='arcade'),
    'osaka-tsutenkaku': dict(interior='tsutenkaku'),      # its lift lobby (issue #519)
    'osaka-gacha-row': dict(shut='no entrance: capsule machines standing on the pavement'),
    'osaka-gacha-single': dict(shut='no entrance: capsule machines standing on the pavement'),
    'osaka-sign-tower-a': dict(shut='a sign tower, not a shop (drawn, not placed)'),
    # Tokyo: Tokyo Tower, Foot Town and its lift up to the Main Deck (issue #500)
    'tokyo-tower': dict(interior='tokyo-tower'),
    # Nara: the Great Buddha Hall, a pair of doors at the head of its steps (issue #522)
    'nara-daibutsuden': dict(interior='daibutsuden'),
    # Himeji: the pair of doors in the keep's stone base (issue #520)
    'himeji-keep': dict(interior='himeji-keep'),
    # Lake Biwa: Hikone's keep, a gate in its stone base (issue #523)
    'biwa-hikone-keep': dict(interior='hikone-keep'),
    # Okayama: the keep, a pair of doors up steps from its landing (issue #521)
    'okayama-keep': dict(interior='okayama-keep'),
    # San Franbourne: the spire is the arts centre's foyer (#502); the pyramid is a tower (roomgen.TOWER_DOORS,
    # its lobby and offices), so it has no row
    'sfb-spire': dict(interior='foyer'),
}

# A copy of an opened front that cannot open: (room, its first door cell) -> why. generate_houses.py skips
# such a door by its own rules and prints why on every run; this row is what accounts for it here.
SEALED = {
    ('Shirakawago', (20, 27)): 'nobody can stand in front of its door: (20, 28) is a tree of the south border; '
                               'the house is looked at from the path (#517)',
}

# the door sprites of every other kind of interior: their own generator opens them, or says why not
OTHER_KINDS = {key for prefix, (_, sprites) in rg.OWNED_DOORS.items() if prefix != rg.SHOP_PREFIX for key in sprites}


def interior(family):
    """The layout key `family`'s row declares; an AssertionError naming it when it
    has no row or is declared shut (generate_houses.py stops instead of guessing)."""
    row = FRONTS.get(family)
    assert row is not None, f'{family} has no row in tools/shopfronts.py FRONTS'
    assert 'interior' in row, f"{family} is declared shut in tools/shopfronts.py: {row.get('shut')}"
    return row['interior']


def door_sprites():
    """{sprite key: [(dx, dy), ...]}: every sprite that carries a door, and its door
    cells relative to the sprite's top-left cell. From each committed prefab with a
    `kind=door` point (its lowest sprite on a door layer), then roomgen.SHOP_DOORS."""
    found = {}

    def add(key, cells, where):
        cells = sorted(cells)
        assert found.setdefault(key, cells) == cells, f'{where}: {key} has doors {cells}, elsewhere {found[key]}'

    for f in sorted(os.listdir(_prefab.PREFAB_DIR)):
        if not f.endswith('.tmj'):
            continue
        pf = _prefab.load_prefab(f[:-4])
        on_door_layer = [s for s in pf['sprites'] if s[0] in rg.DOOR_LAYERS]
        if not pf['doors'] or not on_door_layer:
            continue
        _, sx, sy, key = max(on_door_layer, key=lambda s: s[2])
        add(key, [(x - sx, y - sy) for x, y in pf['doors']], f'tiled/prefabs/{f}')
    for key, cells in rg.SHOP_DOORS.items():
        add(key, [tuple(c) for c in cells], 'roomgen.SHOP_DOORS')
    return found


def survey(cfg, doors):
    """Every front standing in a room of `cfg`, in room order then (y, x):
    [dict(room, family, origin, doors, leads)], `leads` the rooms the
    transporters on its door cells lead into."""
    pal = cfg['tilePalette']
    fronts = {k: v for k, v in doors.items() if k not in OTHER_KINDS}
    out = []
    for name, room in cfg['rooms'].items():
        found = []
        for layer in room.get('layers', []):
            if layer['name'] not in rg.DOOR_LAYERS:
                continue
            for xy, idx in layer.get('tiles', {}).items():
                key = pal[idx] if isinstance(idx, int) and 0 <= idx < len(pal) else None
                if key in fronts:
                    x, y = map(int, xy.split(','))
                    found.append((y, x, key))
        to = {(t['gridX'], t['gridY']): t['targetRoom'] for t in room.get('transporters', [])}
        for y, x, key in sorted(found):
            cells = [(x + dx, y + dy) for dx, dy in fronts[key]]
            out.append(dict(room=name, family=key.rsplit('_', 2)[0], origin=(x, y), doors=cells,
                            leads=[to[c] for c in cells if c in to]))
    return out


def problems(cfg, doors, fronts=None, sealed=None):
    """A line for each front of `cfg` the table `fronts` (FRONTS) does not account
    for, for each row that names no sprite, and for each row of `sealed` (SEALED)
    that is stale. Reads no file."""
    fronts = FRONTS if fronts is None else fronts
    sealed = SEALED if sealed is None else sealed
    out, matched = [], set()
    for f in survey(cfg, doors):
        row = fronts.get(f['family'], {})
        at = f"{f['room']}: {f['family']} at {f['origin']}, door {f['doors'][0]}"
        where = (f['room'], f['doors'][0])
        why = sealed.get(where)
        if why is not None:
            matched.add(where)
            if f['leads']:
                out.append(f"{at} has a SEALED row to take out: it leads into {f['leads'][0]}")
            elif 'interior' not in row:
                out.append(f"{at} has a SEALED row to take out: its family is not opened")
            continue
        if not f['leads'] and not row:
            out.append(f'{at} is shut and has no row: give it an interior or say why it stays shut in tools/shopfronts.py')
        elif not f['leads'] and 'interior' in row:
            out.append(f"{at} is shut but declares the interior {row['interior']!r}: "
                       f"run generate_houses.py --shops {f['room']}")
        elif f['leads'] and 'shut' in row:
            out.append(f"{at} is declared shut but it leads into {f['leads'][0]}: change its row")
    out += [f'{room}: SEALED names door {door}, where no front stands: take the row out'
            for room, door in sealed if room in cfg['rooms'] and (room, door) not in matched]
    pal = set(cfg['tilePalette'])
    out += [f'{family}: no sprite {family}_0_0 in the tilePalette (a typo?)'
            for family in fronts if f'{family}_0_0' not in pal]
    return out


def table_problems(fronts=None, sealed=None):
    """A line for each row of `fronts` (FRONTS) of the wrong shape, for each
    front opened into a shop floor (roomgen.SHOP_DOORS) that is not declared one,
    for each row whose sprite another generator opens (OTHER_KINDS), and for each
    row of `sealed` (SEALED) that is not (room, (x, y)) -> a non-empty reason."""
    fronts = FRONTS if fronts is None else fronts
    sealed = SEALED if sealed is None else sealed
    out = []
    for where, why in sealed.items():
        if not (isinstance(where, tuple) and len(where) == 2 and isinstance(where[0], str)
                and isinstance(where[1], tuple) and len(where[1]) == 2 and all(isinstance(v, int) for v in where[1])
                and isinstance(why, str) and why.strip()):
            out.append(f'SEALED {where!r}: a row is (room, (x, y)) -> a non-empty reason, not {why!r}')
    for family, row in fronts.items():
        if not (isinstance(row, dict) and len(row) == 1 and set(row) <= {'interior', 'shut'}
                and isinstance(next(iter(row.values())), str) and next(iter(row.values())).strip()):
            out.append(f'{family}: a row is exactly one non-empty interior=... or shut=..., not {row!r}')
    shops = {k.rsplit('_', 2)[0] for k in rg.SHOP_DOORS}
    declared = {family for family, row in fronts.items() if isinstance(row, dict) and 'interior' in row}
    out += [f'{family}: declares an interior but has no roomgen.SHOP_DOORS row' for family in sorted(declared - shops)]
    out += [f'{family}: has a roomgen.SHOP_DOORS row but no interior row' for family in sorted(shops - declared)]
    out += [f"{family}: has a row, but its door is another kind of interior's (roomgen.OWNED_DOORS): take the row out"
            for family in fronts if f'{family}_0_0' in OTHER_KINDS]
    return out


def audit(root='.'):
    """Every problem of FRONTS against the committed world under `root` (a gamev2 directory)."""
    cfg = json.load(open(os.path.join(root, 'config.json')))
    return table_problems() + problems(cfg, door_sprites())


def main(argv):
    rg.cli(__doc__, argv)
    if argv:
        print(f"unexpected argument(s) {' '.join(argv)}; see --help", file=sys.stderr)
        return 2
    cfg = json.load(open('config.json'))
    doors = door_sprites()
    standing = survey(cfg, doors)
    for f in standing:
        row = FRONTS.get(f['family'], {})
        state = (f"open -> {f['leads'][0]} ({row.get('interior', '-')})" if f['leads'] else
                 f"shut: {SEALED.get((f['room'], f['doors'][0])) or row.get('shut', '(no row)')}")
        print(f"{f['room']:<14} {f['family']:<26} door {f['doors'][0]}  {state}")
    stands = {f['family'] for f in standing}
    has_door = {k.rsplit('_', 2)[0] for k in doors}
    for family, row in FRONTS.items():
        if family not in stands:
            why = 'no door drawn' if family not in has_door else 'stands nowhere'
            print(f"{'-':<14} {family:<26} {why}  {row.get('shut') or row.get('interior')}")
    found = table_problems() + problems(cfg, doors)
    for line in found:
        print(f'PROBLEM {line}')
    print(f"{sum(bool(f['leads']) for f in standing)} front(s) open, {sum(not f['leads'] for f in standing)} shut, "
          f'{len(found)} problem(s)')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
