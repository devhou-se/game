"""roomgen.py — the room-building toolkit behind the town generators and the
/generate-room skill. Compose a room from autotiled floor terrains + prefabs
(tiled/prefabs/*.tmj, authored in the Tiled app), with the engine's collision
and depth conventions baked in.

Typical script:

    import roomgen as rg
    cfg = rg.load_config()
    b = rg.Builder(30, 22)                       # min 20x15 (camera viewport)
    b.fill('grass-autotile')                     # base ground everywhere
    b.autotile('gravel-autotile', rg.rect(3, 10, 26, 11))   # a path
    b.pond(5, 4, 10)                             # water, 2 rows tall
    b.stamp('house-blue', 8, 6)                  # prefab (door sealed)
    door = b.stamp('seven-eleven', 20, 6, seal=False)[0]    # open door cell
    cfg['rooms']['MyRoom'] = b.room('MyRoom', npcs=[], transporters=[...])
    rg.save_config(cfg)

Then: config_to_tiled.py MyRoom (and any room whose transporters you touched —
the game reads the .tmj!), then play.js lint MyRoom.
"""
import json, os, struct, sys
import chikagai as _chikagai
import prefab as _prefab
import terrain as _terrain

LAYER_NAMES = ['Floor', 'Over Floor', 'Water', 'Non-Collidables', 'Collidables', 'Other', 'Tops', 'Colliders']
FULL9 = {'center', 'edge-n', 'edge-e', 'edge-s', 'edge-w', 'corner-nw', 'corner-ne', 'corner-sw', 'corner-se'}

_cfg = None
_pal = None
_idx = None
_PF = {}


# The houses tools/generate_houses.py can open (issue #208): the sprite on
# Collidables that carries a house's front door -> the door cell, relative to
# that sprite's own top-left cell. The three townhouse prefabs (house-blue /
# -red / -black) end in a 3x1 `building-entrance`; a machiya is one 5x5 sprite;
# a Hokkaido house (Asahikawa's riverbank, issue #219) is one 3x4 sprite.
HOUSE_DOORS = {
    'building-entrance-1_0_0': (1, 0), 'building-entrance-2_0_0': (1, 0), 'building-entrance-3_0_0': (1, 0),
    'machiya-black_0_0': (2, 4), 'machiya-red_0_0': (2, 4), 'machiya-blue_0_0': (2, 4),
    'hokkaido-house-red_0_0': (1, 3), 'hokkaido-house-blue_0_0': (1, 3),
}
HOUSE_PREFIX = 'House'      # rooms.House<Town>_<x>_<y>, the interiors generate_houses.py owns
# The towers the same generator gives a lobby (issue #216): the one sprite a
# high-rise, an office tower or a block of flats is -> its door cells, relative
# to the sprite's top-left cell (the bottom row, as building() in
# make_prefabs.py puts them; the glass tower's doors are a pair; the last row
# is Sapporo's two office blocks, issue #219). A landmark tower (Tokyo Tower,
# the TV tower, a castle) is not in here, but for San Franbourne's pyramid,
# which is offices (issue #502); Fukuoka Tower has a table of its own,
# DECK_DOORS.
TOWER_DOORS = {
    'highrise-yellow_0_0': [(1, 7)], 'highrise-blue_0_0': [(2, 10)], 'highrise-glass_0_0': [(1, 9), (2, 9)],
    'highrise-apartment_0_0': [(2, 7)], 'midrise-apartment_0_0': [(2, 5)],
    'sapporo-office-brick_0_0': [(2, 6)], 'sapporo-office-glass_0_0': [(2, 5)],
    'susukino-neon-corner_0_0': [(2, 6)],       # Susukino's tenant building (issue #219, stage 4)
    'sfb-pyramid_0_0': [(1, 11), (2, 11)],      # San Franbourne's pyramid, an office block (issue #502)
}
LOBBY_PREFIX = 'Lobby'      # rooms.Lobby<Town>_<x>_<y>
# rooms.Office<Town>_<x>_<y>, the floor up the tower of Lobby<Town>_<x>_<y> (issue #464): reached by the lift only, so
# no town door and no OWNED_DOORS row.
OFFICE_PREFIX = 'Office'
# The shrine halls tools/generate_shrines.py can open (issue #212): the hall's
# sprite on Collidables -> its door cells, relative to the sprite's top-left
# cell (the top step of the `shrine` / `shrine-red` prefab; Dazaifu's own hall).
SHRINE_DOORS = {'shrine-building_0_0': [(1, 4)], 'dazaifu-hall_0_0': [(3, 4)]}
SHRINE_PREFIX = 'Shrine'    # rooms.Shrine<Town>_<x>_<y> (its door cell), the worship halls generate_shrines.py owns
# The shopfronts the same generator gives a small shop floor (issue #219, stage 3,
# `generate_houses.py --shops`): the sprite -> its door cells. Tanukikoji's three,
# Susukino's karaoke bar (stage 4), Asahikawa's (stage B): three of Heiwa-dori's
# shops and one ramen front, and the ramen alley's other two fronts (issue #524), and Heiwa-dori's bookshop (issue #478), and Kyu-Karuizawa Ginza's bakery, jam shop and lounge
# (issue #261), and Osaka's crab house, kushikatsu counter, stand bar and dragon
# ramen shop (issue #398), Shinsekai's shooting gallery (issue #474), its
# okonomiyaki house (issue #472), its shogi parlour (issue #473), its gyoza izakaya (issue #471), the retro arcade (#470), Kanazawa's Higashi Chaya teahouses (issue #475) and its whisky bar (issue #477), and the two Nakamise halls of Asakusa, whose door is a sprite of its own in a wall of pack tiles (issue #479), and Zuihoden, Date Masamune's mausoleum in Sendai, a landmark opened into a worship room of its own (issue #515), and Tsutenkaku in Osaka, whose two cells behind the archway open into its lift lobby (issue #519), Toyama's two landmarks, the port observation tower and the Glass Art Museum (a pair of doors; issue #516), Hikone's keep on Lake Biwa, a gate in its stone base (a pair of doors; issue #523), and its black-ramen shop (issue #524), and Tokyo Tower in Park, the two middle cells of its waist open into Foot Town (issue #500), and two
# landmarks with a pair of doors (issue #502): San Franbourne's spire, the arts centre, and Asahikawa Station's hall,
# where no train stops (its cells are its prefab's door points), and Okayama's keep, a pair of doors up steps from its
# landing into its keep, a display floor with the lookout up its stair in the same room (issues #521, #556), and Sapporo's two landmarks, the Akarenga into a history
# hall and the Clock Tower into the clock's hall (issue #518; their cells are their prefabs' door points). A front with no row here keeps a solid door cell,
# and tools/shopfronts.py (FRONTS) says why; every row here has an `interior` row there.
SHOP_DOORS = {'tanukikoji-shop-souvenir_0_0': [(1, 3)], 'tanukikoji-shop-crab_0_0': [(1, 3)],
              'tanukikoji-shop-drug_0_0': [(1, 3)], 'susukino-karaoke_0_0': [(1, 4)],
              'heiwa-shop-sake_0_0': [(1, 3)], 'heiwa-shop-bakery_0_0': [(1, 3)],
              'heiwa-shop-woodcraft_0_0': [(3, 2)], 'ramen-shoyu-front_0_0': [(3, 3)],
              'ramen-narrow-front_0_0': [(1, 3)], 'ramen-miso-front_0_0': [(1, 3)],
              'heiwa-shop-books_0_0': [(2, 2)],
              'karuizawa-shop-bakery_0_0': [(1, 3)], 'karuizawa-shop-jam_0_0': [(1, 3)],
              'karuizawa-shop-lounge_0_0': [(1, 3)],
              'osaka-crab-restaurant_0_0': [(1, 4)], 'osaka-oni-kushikatsu_0_0': [(2, 4)],
              'osaka-tachinomi_0_0': [(1, 3)], 'osaka-dragon-ramen_0_0': [(1, 4)],
              'kanazawa-chaya-a_0_0': [(1, 3)], 'kanazawa-chaya-b_0_0': [(1, 3)],
              'osaka-shooting-gallery_0_0': [(2, 3)],
              'osaka-okonomiyaki-front_0_0': [(1, 3)],
              'osaka-shogi-parlour_0_0': [(1, 3)],
              'kanazawa-whisky-bar_0_0': [(1, 3)],
              'osaka-gyoza-izakaya_0_0': [(1, 4)],
              'osaka-retro-arcade_0_0': [(2, 4)],
              'nakamise-door_0_0': [(0, 0)],
              'sfb-spire_0_0': [(1, 10), (2, 10)], 'asahikawa-station-front_0_0': [(4, 4), (5, 4)],
              'sendai-zuihoden_0_0': [(3, 4)],
              'sapporo-akarenga_0_0': [(3, 5)], 'sapporo-clock-tower_0_0': [(2, 7)],
              'himeji-keep_0_0': [(5, 7), (6, 7)],
              'okayama-keep_0_0': [(3, 6), (4, 6)],
              'toyama-port-tower_0_0': [(1, 6)], 'toyama-glass-museum_0_0': [(2, 5), (3, 5)],
              'toyama-ramen_0_0': [(1, 3)],
              'shirakawa-gassho_0_0': [(2, 4)],
              'nara-daibutsuden_0_0': [(5, 7), (6, 7)],
              'osaka-tsutenkaku_0_0': [(3, 11), (4, 11)],
              'tokyo-tower_0_0': [(3, 12), (4, 12)],
              'biwa-hikone-keep_0_0': [(2, 5), (3, 5)]}
SHOP_PREFIX = 'Shop'        # rooms.Shop<Town>_<x>_<y>
# The palace's audience hall (issue #215, tools/generate_palace.py): the foot of
# each end tower of the palace building (`pagoda-floor`, under its `pagoda-roof`)
# -> its door cell. A pagoda elsewhere is the same sprite and is not a palace:
# only a door that leads into a room carrying the `palace` marker counts.
PALACE_DOORS = {'pagoda-floor_0_0': [(1, 2)]}
PALACE_PREFIX = 'PalaceHall'    # rooms.PalaceHall<Host><n>
# The street entrances of a town's underground arcade (tools/generate_chikagai.py):
# the entrance's sprite -> its pair of door cells (the foot of its steps).
CHIKAGAI_DOORS = {f'{_chikagai.ENTRANCE}_0_0': _chikagai.ENTRANCE_DOORS}
CHIKAGAI_PREFIX = 'Chikagai'    # rooms.Chikagai<Town>
# A temple's main hall (issue #213, tools/generate_temple.py): the leaf of the
# double door in the front of a hall laid from `shrine-walls` tiles -> that cell
# itself. Asakusa's Senso-ji is the first; the same tile elsewhere is not a
# temple door unless it leads into a room carrying the `temple` marker.
TEMPLE_DOORS = {'shrine-walls_2_2': [(0, 0)]}
TEMPLE_PREFIX = 'Temple'        # rooms.Temple<Host><n>
# The pub in Sendai (issue #217, tools/generate_pub.py): the one sprite the
# building is -> its door cell, in the middle of its front row.
PUB_DOORS = {'sendai-pub_0_0': [(2, 4)]}
PUB_PREFIX = 'Pub'                    # rooms.Pub<Host><n>
# The Nikka distillery's tasting bar in Sendai (issue #217, tools/generate_distillery.py):
# the kiln, the one building of the distillery on the map -> the door in its front.
DISTILLERY_DOORS = {'sendai-kiln_0_0': [(2, 5)]}
DISTILLERY_PREFIX = 'Distillery'      # rooms.Distillery<Host><n>
# CoCo Ichibanya in Osaka (issue #376, tools/generate_coco.py): the curry house's
# one sprite -> the door on the middle of its bottom row.
COCO_DOORS = {'coco-ichibanya_0_0': [(1, 3)]}
COCO_PREFIX = 'Coco'                  # rooms.Coco<Host><n>
# Canal City's atrium in Fukuoka (issue #217, tools/generate_mall.py): the mall's
# one sprite -> the two leaves of the door under its arch.
MALL_DOORS = {'canal-city_0_0': [(3, 5), (4, 5)]}
MALL_PREFIX = 'Mall'                  # rooms.Mall<Host><n>
# The station with the clocks in San Franbourne (issue #246, tools/generate_flinders.py):
# the station's one sprite -> the two door cells under its clocks.
FLINDERS_DOORS = {'sfb-clocks-station_0_0': [(5, 6), (6, 6)]}
FLINDERS_PREFIX = 'Flinders'          # rooms.Flinders<Host><n>
# Observation decks (tools/generate_tower_deck.py): Fukuoka Tower's sprite holds
# one entrance at its foot (#242, #541). Tsutenkaku's lift sprite holds two
# entrances on its lower row in the tower's lobby (#519), as Tokyo Tower's (#500).
DECK_DOORS = {'fukuoka-tower_0_0': [(2, 11)],
              'tsutenkaku-in-lift_0_0': [(0, 1), (1, 1)],
              'tokyo-tower-in-lift_0_0': [(0, 1), (1, 1)]}
DECK_PREFIX = 'Deck'                  # rooms.Deck<Host><n>
# MOS Burger in Osaka (issue #377, tools/generate_mos.py): the front's one sprite
# -> the glass door in the middle of its bottom row.
MOS_DOORS = {'mos-front_0_0': [(1, 3)]}
MOS_PREFIX = 'Mos'                    # rooms.Mos<Host><n>
# A pagoda (issue #214, tools/generate_pagodas.py): the sprite its ground floor
# is -> its door cells. `pagoda-floor` is the five-storey pagoda's foot and has
# one door; `red-pagoda-small-base` is the whole foot of a small red pagoda and
# its door is two cells wide. The palace's end towers are `pagoda-floor` too
# (PALACE_DOORS): which of the two a door is, is said by the room it leads into.
PAGODA_DOORS = {'pagoda-floor_0_0': [(1, 2)], 'red-pagoda-small-base_0_0': [(0, 2), (1, 2)]}
PAGODA_PREFIX = 'Pagoda'        # rooms.Pagoda<Host>_<x>_<y>
# The trips' own houses (issues #69, #552, tools/generate_devhouses.py): each is one
# sprite -> its street door, on the sprite's bottom row. Only the ground floor's
# room carries a `door` in its marker: the stairs between floors lead into rooms
# of the same prefix and are nobody's kept door.
DEVHOUSE_DOORS = {'devhouse-tokyo_0_0': [(3, 7)], 'devhouse-osaka_0_0': [(1, 6)],
                  'devhouse-shiogama_0_0': [(3, 4)], 'devhouse-kita_0_0': [(1, 4)],
                  'devhouse-kanazawa_0_0': [(1, 4)], 'devhouse-fukuoka_0_0': [(3, 2)]}
DEVHOUSE_PREFIX = 'Devhouse'    # rooms.Devhouse<City><n>F
# Every kind of interior whose door a town generator neither builds nor knows
# about, and save_config therefore keeps through a town rebuild (keep_house_doors):
# room-key prefix -> (the key on the interior that says its generator owns it, its door sprites).
# A new kind is one more row here, and a `{host, door}` marker on its rooms.
OWNED_DOORS = {HOUSE_PREFIX: ('house', {k: [v] for k, v in HOUSE_DOORS.items()}),
               LOBBY_PREFIX: ('lobby', TOWER_DOORS),
               SHOP_PREFIX: ('shop', SHOP_DOORS),
               SHRINE_PREFIX: ('shrine', SHRINE_DOORS),
               PALACE_PREFIX: ('palace', PALACE_DOORS),
               CHIKAGAI_PREFIX: ('chikagai', CHIKAGAI_DOORS),
               TEMPLE_PREFIX: ('temple', TEMPLE_DOORS),
               PAGODA_PREFIX: ('pagoda', PAGODA_DOORS),
               DEVHOUSE_PREFIX: ('devhouse', DEVHOUSE_DOORS),
               PUB_PREFIX: ('pub', PUB_DOORS),
               DISTILLERY_PREFIX: ('distillery', DISTILLERY_DOORS),
               COCO_PREFIX: ('coco', COCO_DOORS),
               MALL_PREFIX: ('mall', MALL_DOORS),
               FLINDERS_PREFIX: ('flinders', FLINDERS_DOORS),
               DECK_PREFIX: ('deck', DECK_DOORS),
               MOS_PREFIX: ('mos', MOS_DOORS)}
DOOR_LAYERS = ('Collidables', 'Over Floor')   # where a door sprite is laid (a tower's foot is on Over Floor)
_house_doors = {}           # room -> its transporters as loaded, when any leads into an OWNED_DOORS interior
_rooms_loaded = set()       # the room keys load_config read: save_config deletes the map of each it no longer saves


def owned_door(cfg, t):
    """The door sprites of the kind of interior transporter `t` leads into, if
    its generator owns that interior (a house, a lobby or a worship hall that exists)."""
    for prefix, (marker, sprites) in OWNED_DOORS.items():
        owner = cfg['rooms'].get(t['targetRoom'], {}).get(marker) if t['targetRoom'].startswith(prefix) else None
        # ...and still counts this cell among its doors (one of a tower's pair may have been shut)
        if owner and [t['gridX'], t['gridY']] in (owner.get('doors') or [owner.get('door')]):
            return sprites
    return None


def house_door_at(room, x, y, sprites=None):
    """Whether (x, y) of `room` is the front door of a house that stands there
    (or, given another kind's `sprites` - a lobby's, a shrine's - a door of one of those)."""
    sprites = sprites or OWNED_DOORS[HOUSE_PREFIX][1]
    for layer in room.get('layers', []):
        if layer['name'] not in DOOR_LAYERS:
            continue
        for key, cells in sprites.items():
            for dx, dy in cells:
                idx = layer['tiles'].get(f'{x - dx},{y - dy}')
                if idx is not None and _pal[idx] == key:
                    return True
    return False


def cli(doc, argv, flags=()):
    """The command line of a generator that takes town names: the names in `argv`.

    `-h` / `--help` anywhere prints `doc` (the tool's own docstring, which
    says how to run it) and exits 0; an option that is not one of `flags`
    exits 2 and names it. Either way before anything is loaded or written:
    `generate_houses.py --help` used to be read as "no town named" and
    rebuilt every town (issue #220), and a mistyped `--dryrun` did too.
    Call it before load_config().
    """
    if '-h' in argv or '--help' in argv:
        print(doc.strip())
        sys.exit(0)
    unknown = [a for a in argv if a.startswith('-') and a not in flags]
    if unknown:
        print(f"unknown option {' '.join(unknown)}; options: {' '.join(('--help',) + tuple(flags))}", file=sys.stderr)
        sys.exit(2)
    return [a for a in argv if not a.startswith('-')]


def load_config(path='config.json'):
    """The config at `path`, and what save_config needs to know of it as it was
    loaded: the doors into the OWNED_DOORS interiors (keep_house_doors) and the
    room keys (a room that is loaded and not saved loses its Tiled map)."""
    global _cfg, _pal, _idx
    _cfg = json.load(open(path))
    _pal = _cfg['tilePalette']
    _idx = {k: i for i, k in enumerate(_pal)}
    _rooms_loaded.clear()
    _rooms_loaded.update(_cfg['rooms'])
    _house_doors.clear()
    for key, room in _cfg['rooms'].items():
        ts = room.get('transporters', [])
        if any(owned_door(_cfg, t) for t in ts):
            _house_doors[key] = json.loads(json.dumps(ts))
    return _cfg


def keep_house_doors(cfg):
    """Put back the house doors a rebuild dropped (issue #208).

    A town generator rebuilds its room from scratch and stamps every house
    sealed; the doors into the house interiors are wired afterwards by
    generate_houses.py, which is run per town and long after the town's own
    generator was written. Rather than have every town generator know about
    them (the way each keeps its 7-Eleven door with kept_door), save_config
    restores them: a transporter the room had on load that led into a
    `House...` room which still exists is put back, with its doorway
    unsealed, when the rebuilt room has no transporter on that cell and the
    house still stands there (house_door_at - a house the generator moved or
    removed stays sealed until generate_houses.py is run for the town). The
    list keeps the order it was loaded in (kept_order), so a town generator
    re-run on an unchanged world still leaves config.json byte-identical.
    The doors into a tower's lobby (issue #216) and into a shrine's worship
    hall (issue #212, generate_shrines.py) are kept the same way, and so is
    every kind of interior in OWNED_DOORS."""
    for key, before in _house_doors.items():
        room = cfg['rooms'].get(key)
        if room is None:
            continue
        ts = room.setdefault('transporters', [])
        taken = {(t['gridX'], t['gridY']) for t in ts}
        back = [t for t in before
                if owned_door(cfg, t) and (t['gridX'], t['gridY']) not in taken
                and house_door_at(room, t['gridX'], t['gridY'], owned_door(cfg, t))]
        if not back:
            continue
        for layer in room['layers']:
            if layer['name'] == 'Colliders':
                for t in back:
                    layer['tiles'].pop(f"{t['gridX']},{t['gridY']}", None)
        room['transporters'] = kept_order({'transporters': before}, ts + back)


def save_config(cfg=None, path='config.json'):
    """Write `cfg` to `path`, the house doors a rebuild dropped put back
    (keep_house_doors), and delete the Tiled map of every room that was loaded
    and is not saved (issue #243): tiled/<room>.tmj beside `path`, each one
    printed as `deleted  tiled/<room>.tmj`. A generator that drops the room of
    a building that is gone therefore leaves no map behind, and one that never
    saves (--dry-run) deletes nothing. Nothing is deleted through a symlinked
    tiled/ (a scratch project that links the committed maps): the map is
    printed as `kept` instead."""
    cfg = cfg or _cfg
    keep_house_doors(cfg)
    open(path, 'w').write(json.dumps(cfg, indent=2, sort_keys=True))
    tiled = os.path.join(os.path.dirname(path), 'tiled')
    live = {key.lower() for key in cfg['rooms']}
    for name in sorted({key.lower() for key in _rooms_loaded if key not in cfg['rooms']} - live):
        file = os.path.join(tiled, name + '.tmj')
        if not os.path.isfile(file):
            continue
        if os.path.islink(tiled):
            print(f'kept     tiled/{name}.tmj (tiled is a symlink)')
        else:
            os.remove(file)
            print(f'deleted  tiled/{name}.tmj')


def pidx(key):
    if key not in _idx:
        _pal.append(key); _idx[key] = len(_pal) - 1
    return _idx[key]


def rect(x0, y0, x1, y1):
    return [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def block(w, h, y0=0):
    """The (dx, dy) offsets of a `w` x `h` footprint, for Builder.place(solid=...);
    `y0` leaves the rows above it open (a sprite walked behind)."""
    return [(dx, dy) for dx in range(w) for dy in range(y0, h)]


def png_size(key):
    """(width, height) of assets/sprites/<key>.png in pixels, from its header."""
    with open(f'assets/sprites/{key}.png', 'rb') as f:
        f.read(16)
        return struct.unpack('>II', f.read(8))


_cells = {}


def sprite_cells(key):
    """(w, h) of a sprite in cells, rounded: b.prop(key, x, y, *rg.sprite_cells(key))
    makes the whole sprite solid."""
    if key not in _cells:
        w, h = png_size(key)
        _cells[key] = (max(1, round(w / 64)), max(1, round(h / 64)))
    return _cells[key]


def register_metadata(cfg, keys):
    """Every tile key needs a spriteMetadata entry or its texture never loads: add one
    for each of `keys` that has none. Anchor = half a cell over the sprite's own size
    (top-left-cell alignment)."""
    sm = cfg['spriteMetadata']
    for k in keys:
        if k in sm:
            continue
        w, h = png_size(k)
        sm[k] = {'anchorX': round(32 / w, 4), 'anchorY': round(32 / h, 4), 'frameCount': 1}


def find_sprites(room, keys, layers=None):
    """[(x, y, key)] for every tile of `room` whose palette key is in `keys` (on the
    layers named in `layers`; all of them by default), in (y, x, key) order - the order
    the interior generators number a town's stores and halls in."""
    keys = (keys,) if isinstance(keys, str) else keys
    found = []
    for layer in room['layers']:
        if layers is not None and layer['name'] not in layers:
            continue
        for xy, idx in layer.get('tiles', {}).items():
            if _pal[idx] in keys:
                x, y = map(int, xy.split(','))
                found.append((x, y, _pal[idx]))
    return sorted(found, key=lambda f: (f[1], f[0], f[2]))


PICKET_LEFT, PICKET_MID, PICKET_RIGHT = ('fence-garden-outside_2_5',
                                         'fence-garden-outside_3_5',
                                         'fence-garden-outside_4_5')


def picket_fences(layers):
    """Rewrite every horizontal run of fence-barriers_* tiles (what
    Builder.fence() lays: crowd-barrier pieces that read as junk when cycled)
    into the fence-garden-outside picket set - left end, middle pieces, right
    end. Colliders are untouched (the cells are already solid).

    layers is {layer name: {'x,y': palette index}}. Returns {layer name: cells
    re-fenced}. Shared by Builder.finish() and tools/fix_fences.py."""
    done = {}
    for name, tiles in layers.items():
        cells = sorted(tuple(map(int, xy.split(','))) for xy, idx in tiles.items()
                       if _pal[idx].startswith('fence-barriers'))
        if not cells:
            continue
        cellset = set(cells)
        for (x, y) in cells:
            has_l, has_r = (x - 1, y) in cellset, (x + 1, y) in cellset
            piece = PICKET_MID if (has_l and has_r) else PICKET_LEFT if not has_l else PICKET_RIGHT
            tiles[f'{x},{y}'] = pidx(piece)
        done[name] = len(cells)
    return done


def seal_tracks(layers, keep_open=()):
    """Put a gk_blank collider on every train-track cell. keep_open cells (a
    station room's `board` cells) stay walkable, and so does a track cell whose
    Floor tile is a road (`road-*`): that is a level crossing.

    layers is {layer name: {'x,y': palette index}} and must hold 'Colliders'.
    Returns (cells sealed, cells kept open). Shared by Builder.finish() and
    tools/seal_tracks.py."""
    keep_open = {tuple(c) for c in keep_open}
    track_cells = set()
    for name, tiles in layers.items():
        for xy, idx in tiles.items():
            cell = tuple(map(int, xy.split(',')))
            if _pal[idx].startswith('train-track'):
                track_cells.add(cell)
            elif name == 'Floor' and _pal[idx].startswith('road-'):
                keep_open.add(cell)                 # a road over the track is a level crossing
    added = 0
    for (x, y) in sorted(track_cells - keep_open):
        key = f'{x},{y}'
        if key not in layers['Colliders']:
            layers['Colliders'][key] = pidx('gk_blank')
            added += 1
    return added, len(keep_open)


def kept_door(prev, cell, prefix):
    """The transporter a previous build of a room has on `cell`, if it leads
    into an interior another generator owns (a room named `prefix`...,
    e.g. 'Konbini' for generate_konbinis.py) that still exists - else None.

    A town generator rebuilds its room from scratch, so without this a re-run
    would drop the shop door that the interior's generator wired afterwards.
    prev is the room as it is in config.json before the rebuild ({} if new)."""
    for t in prev.get('transporters', []):
        if (t['gridX'], t['gridY']) == tuple(cell) and t['targetRoom'].startswith(prefix) \
                and t['targetRoom'] in _cfg['rooms']:
            return t
    return None


def kept_order(prev, transporters):
    """`transporters` in the order the previous build of the room lists them
    (anything new goes last, in the order given). The same doors in another
    order are the same room, but not the same bytes: generate_konbinis.py
    appends the door it wires, so a generator that put a kept door anywhere
    else would reorder the list on its next run (issue #107)."""
    where = {(t['gridX'], t['gridY'], t['targetRoom']): i
             for i, t in enumerate(prev.get('transporters', []))}
    return sorted(transporters,
                  key=lambda t: where.get((t['gridX'], t['gridY'], t['targetRoom']), len(where)))


class Builder:
    def __init__(self, w, h):
        assert w >= 20 and h >= 15, 'room must be at least 20x15 cells (1280x960 camera viewport)'
        self.W, self.H = w, h
        self.L = {n: {} for n in LAYER_NAMES}
        self.painted = {}               # terrain name -> (cells, joined), laid at finish()

    def put(self, layer, x, y, key, replace=False):
        """One tile per cell per layer. A big sprite lives only on its top-left
        cell, so putting a second prop there would drop the first and leave its
        colliders behind: off the Floor that is an error unless replace=True."""
        assert 0 <= x < self.W and 0 <= y < self.H, (layer, x, y, key)
        cell, new = f'{x},{y}', pidx(key)
        old = self.L[layer].get(cell)
        if old is not None and old != new and layer != 'Floor' and not replace:
            raise ValueError(f'{layer} {cell}: {key} would replace {_pal[old]} '
                             f'(move one of them, or pass replace=True)')
        self.L[layer][cell] = new

    def solid(self, x, y, w=1, h=1):
        """A collider on (x, y), or on every cell of the `w` x `h` rect whose top-left it is."""
        for dx in range(w):
            for dy in range(h):
                self.put('Colliders', x + dx, y + dy, 'gk_blank')

    def place(self, layer, x, y, key, solid=()):
        """A sprite on (x, y) of `layer`, and a collider on each (dx, dy) of `solid`
        from it: for a footprint that is not the sprite's own box (block() makes the offsets)."""
        self.put(layer, x, y, key)
        for dx, dy in solid:
            self.solid(x + dx, y + dy)

    def prop(self, key, x, y, w=1, h=1, layer='Collidables'):
        """A sprite on its top-left cell (x, y), its footprint `w` x `h` solid. The footprint is
        always given: sprite_cells(key) is the sprite's own size, and art may be wider than what blocks."""
        self.put(layer, x, y, key)
        self.solid(x, y, w, h)

    def stand(self, key, x, foot, w=1, h=2, layer='Collidables'):
        """A piece `h` rows tall that is walked behind (a pillar, a rack, a lamp): drawn from
        row `foot - h + 1`, only its `foot` row solid, over `w` cells."""
        self.put(layer, x, foot - h + 1, key)
        self.solid(x, foot, w, 1)

    def railing_row(self, y, taken, fam='station-railing'):
        """Tube railing in every gap of row `y`: each run of columns not in `taken`
        gets post / mid pieces and an end, every one solid on its own cell."""
        x = 0
        while x < self.W:
            if x in taken:
                x += 1
                continue
            run = [x]
            while run[-1] + 1 < self.W and run[-1] + 1 not in taken:
                run.append(run[-1] + 1)
            for i, rx in enumerate(run):
                piece = 'end' if i == len(run) - 1 else 'post' if i % 2 == 0 else 'mid'
                self.place('Collidables', rx, y, f'{fam}-{piece}_0_0', [(0, 0)])
            x = run[-1] + 1

    def stamp(self, name, x, y, seal=True):
        """Place a prefab (tiled/prefabs/<name>.tmj) with its top-left at (x,y).
        Returns the prefab's door cells in world coords. seal=False keeps
        doorways open so a hidden transporter can be wired onto them."""
        if name not in _PF:
            _PF[name] = _prefab.load_prefab(name)
        return _prefab.stamp(_PF[name], x, y, self.put, self.solid, seal_doors=seal)

    def fill(self, fam):
        for x in range(self.W):
            for y in range(self.H):
                self.put('Floor', x, y, f'{fam}_center')

    def autotile(self, fam, cells, roles=FULL9):
        """The older way to lay a terrain, kept for the generators not yet moved to paint():
        the same rule (tools/terrain.py) laid at once, but a cell that needs a piece outside
        `roles` - a strip, an end - is laid as `center`, so keep regions chunky. Inner
        corners get their notch."""
        for (x, y), role in _terrain.pieces(cells).items():
            base = _terrain.split(role)[0]
            if base not in roles:
                role = 'center'
            elif not os.path.exists(f'assets/sprites/{fam}_{role}.png'):
                role = base                          # a family with no composed pieces yet: no notch
            self.put('Floor', x, y, f'{fam}_{role}')

    def paint(self, name, cells, joined=(), ford=()):
        """Paint a terrain (tools/terrain.py): say which cells are `name` ('dirt-snow',
        'ice-pond', 'road', ...) and every piece is worked out at finish() - edges, corners, the
        strip of a one-cell path, the rounded end where it stops; a road's kerbs, lane line,
        corners and the bare box where two cross. Painting the same terrain
        again adds to it. `joined` are cells it runs on into with no rim: across a seam
        (outside the room), or a road or another ground it meets square. Water is laid on
        the Water layer and made solid, but for the cells of `ford`: a bridge's deck lies
        over those and they are walked on."""
        cells = [tuple(c) for c in cells]
        assert name == 'road' or name in _terrain.THIN or name in _terrain.CHUNKY, f'{name} is not a terrain that can be painted (tools/terrain.py)'
        assert all(0 <= x < self.W and 0 <= y < self.H for x, y in cells), f'{name}: painted outside the room'
        got = self.painted.setdefault(name, (set(), set(), set()))
        got[0].update(cells); got[1].update(tuple(c) for c in joined); got[2].update(tuple(c) for c in ford)

    def lay_painted(self):
        """Lay every painted terrain's pieces (called by finish(); in the order first painted)."""
        for name, (cells, joined, ford) in self.painted.items():
            if name == 'road':
                for (x, y), piece in sorted(_terrain.road_pieces(cells, joined).items()):
                    self.put('Floor', x, y, f'road-{piece}_0_0')
                continue
            layer = 'Water' if name in _terrain.WATER else 'Floor'
            for (x, y), role in sorted(_terrain.pieces(cells, joined).items()):
                if _terrain.split(role)[0] in _terrain.THIN_ROLES and name not in _terrain.THIN:
                    raise ValueError(f'{name} at ({x}, {y}) needs the piece {role}: its rim does not compose '
                                     f'(terrain.CHUNKY), so paint it two cells wide or more')
                self.put(layer, x, y, _terrain.key(name, role), replace=True)
                if layer == 'Water' and (x, y) not in ford:
                    self.solid(x, y)
        self.painted = {}

    def pond(self, x0, y0, x1, fam='pond-autotile'):
        """A pond exactly two rows tall (the pond set has no edge-w piece).
        Solid water, rock-rimmed. Pass fam='ice-pond-autotile' for a frozen
        pond (same geometry, recoloured — see tools/make_snow_tiles.py)."""
        top = [('corner-nw', x0)] + [('edge-n', x) for x in range(x0+1, x1)] + [('corner-ne', x1)]
        bot = [('corner-sw', x0)] + [('edge-s', x) for x in range(x0+1, x1)] + [('corner-se', x1)]
        for role, x in top: self.put('Water', x, y0, f'{fam}_{role}'); self.solid(x, y0)
        for role, x in bot: self.put('Water', x, y0+1, f'{fam}_{role}'); self.solid(x, y0+1)

    def flowers(self, x, y):
        """2x2 flowering-grass patch (only the 4 corner pieces exist)."""
        self.put('Floor', x, y, 'flowering-grass-autotile_corner-nw')
        self.put('Floor', x+1, y, 'flowering-grass-autotile_corner-ne')
        self.put('Floor', x, y+1, 'flowering-grass-autotile_corner-sw')
        self.put('Floor', x+1, y+1, 'flowering-grass-autotile_corner-se')

    def plants(self, x, y, v=0):
        self.put('Over Floor', x, y, f'ground-plants-1_{["0_0","0_1","1_0","1_1"][v % 4]}')

    def paver(self, x, y, v=0):
        self.put('Over Floor', x, y, ['pavers_1_0','pavers_2_0','pavers_1_2','pavers_2_1','pavers_0_2','pavers_2_2'][v % 6])

    def fence(self, x, y, v=0, replace=False):
        self.put('Collidables', x, y, ['fence-barriers_2_0','fence-barriers_0_2','fence-barriers_1_2','fence-barriers_0_3'][v % 4], replace)
        self.solid(x, y)

    def stairs(self, x, y):
        self.put('Over Floor', x, y, 'castle-stairs_0_0')

    def wall_stone(self, x, y):
        """Stone wall segment, 1x2 tall, solid (castle-wall-siding)."""
        self.put('Collidables', x, y, 'castle-wall-siding_0_0'); self.solid(x, y); self.solid(x, y + 1)

    def wall_panel(self, x, y):
        """Blue panelled wall segment, 1x2 tall, solid (blue-wall-short)."""
        self.put('Collidables', x, y, 'blue-wall-short_0_0'); self.solid(x, y); self.solid(x, y + 1)

    def counter(self, x, y):
        """2x2 solid display cabinet / counter (blue-shrine-platform-base)."""
        self.put('Collidables', x, y, 'blue-shrine-platform-base_0_0')
        for dx in (0, 1):
            for dy in (0, 1): self.solid(x + dx, y + dy)

    def finish(self):
        """The two passes every outdoor generated room needs before room():
        real picket fences for the fence() runs and solid train tracks - the
        same code tools/fix_fences.py and tools/seal_tracks.py run on a named
        room. Call it last, once everything is placed; a town generator that
        does is complete on its own and a re-run of it on an unchanged world
        leaves config.json byte-identical (tools/check_generators.py)."""
        self.lay_painted()
        picket_fences(self.L)
        seal_tracks(self.L)

    def validate(self):
        missing = [_pal[i] for lay in self.L.values() for i in lay.values()
                   if not os.path.exists(f'assets/sprites/{_pal[i]}.png')]
        assert not missing, f'missing sprites: {sorted(set(missing))[:8]}'

    def room(self, name, npcs=None, transporters=None):
        self.validate()
        return {'name': name, 'worldWidth': self.W * 64, 'worldHeight': self.H * 64,
                'boundary': [[0, 0], [self.W, 0], [self.W, self.H], [0, self.H]],
                'layers': [
                    {'name': 'Floor', 'z': 0, 'collision': False, 'tiles': self.L['Floor']},
                    {'name': 'Over Floor', 'z': 1, 'collision': False, 'tiles': self.L['Over Floor']},
                    {'name': 'Water', 'z': 1, 'collision': False, 'tiles': self.L['Water']},
                    {'name': 'Non-Collidables', 'z': 4, 'collision': False, 'tiles': self.L['Non-Collidables']},
                    {'name': 'Collidables', 'z': 5, 'collision': False, 'tiles': self.L['Collidables']},
                    {'name': 'Other', 'z': 6, 'collision': False, 'tiles': self.L['Other']},
                    {'name': 'Tops', 'z': 7, 'collision': False, 'tiles': self.L['Tops']},
                    {'name': 'Colliders', 'z': 5, 'collision': True, 'tiles': self.L['Colliders']},
                ],
                'npcs': npcs or [], 'objects': [], 'transporters': transporters or []}


def make_npc(name, sprite_base, x, y, dialogue, states=None, staff=False, stationary=False,
             tends=None, sprite=None, depth_rows=0):
    """NPC dict for Builder.room(); sprite_base e.g. 'dylan' (needs
    <base>_front/_back/_side sprites in spriteMetadata). states is an optional
    {'YYYY-MM-DD': {field updates...}} history — the game applies every state
    dated on-or-before the current game date, in order (tools/npc_state.py
    manages these from the CLI). staff=True marks somebody who is not the cast
    (a receptionist, a clerk: Trips.isCast), and is given no states.
    tends=(x, y) is a cell of the counter or desk a staff NPC serves at: a bump
    on them is a bump on it, and they may stand on a closed cell (issue #540).
    sprite (a whole key, one frame: 'konbini-clerk_0_0') replaces <base>_front
    and the directional sprites; depth_rows sorts them that many rows nearer."""
    npc = {'name': name, 'sprite': sprite or f'{sprite_base}_front', 'gridX': x, 'gridY': y,
           'gridOffsetX': 0, 'gridOffsetY': 0, 'dialogue': dialogue}
    if not sprite:
        npc['directionalSprites'] = {'up': f'{sprite_base}_back', 'down': f'{sprite_base}_front',
                                     'left': '', 'right': f'{sprite_base}_side'}
        npc['autoFlip'] = {'horizontal': True, 'vertical': False}
    if states: npc['states'] = states
    if staff: npc['staff'] = True
    if stationary: npc['stationary'] = True
    if tends: npc['tends'] = [tends[0], tends[1]]
    if depth_rows: npc['depthRows'] = depth_rows
    return npc


def with_staff(kept, staff):
    """A room's `npcs` with its staff replaced by `staff`, for a generator that keeps the
    people already there (the cast a blog placement put in)."""
    return [n for n in kept if not n.get('staff')] + staff


def transporter(x, y, target_room, tx, ty, hidden=False):
    return {'gridX': x, 'gridY': y, 'targetRoom': target_room,
            'targetX': tx, 'targetY': ty, 'hidden': hidden}


# ---- the door in the host room that leads into an interior ---------------------------
def pin(items, item):
    """Put `item` (a transporter, a signage spot: anything with gridX / gridY) into
    `items` on its cell: it replaces the entry already on that cell where that entry
    sits, any later entry on the cell is deleted, and it is appended only when the cell
    had none. So a re-run on an unchanged world leaves the list, and config.json,
    byte-identical (issue #107). Returns `item`."""
    at = [i for i, t in enumerate(items) if (t['gridX'], t['gridY']) == (item['gridX'], item['gridY'])]
    if at:
        items[at[0]] = item
        for i in reversed(at[1:]):
            del items[i]
    else:
        items.append(item)
    return item


def sprite_doors(cfg, host, table):
    """The doors of every building of `table` (sprite -> its door cells, as
    PUB_DOORS) that stands in room `host`: sorted [(door cell, the cell in
    front of it)]. For the interiors whose building is one sprite (issue #217)."""
    return sorted(((x + dx, y + dy), (x + dx, y + dy + 1))
                  for x, y, key in find_sprites(cfg['rooms'][host], tuple(table), DOOR_LAYERS)
                  for dx, dy in table[key])


def open_door(host_room, cell, target, arrive):
    """Open the door on `cell` of `host_room` into the room `target`: the doorway's
    collider comes off and a hidden transporter to `arrive` is pinned onto it (pin).
    Nothing else in the host is touched. Returns the transporter."""
    for layer in host_room['layers']:
        if layer['name'] == 'Colliders':
            layer['tiles'].pop(f'{cell[0]},{cell[1]}', None)
    return pin(host_room.setdefault('transporters', []),
               transporter(cell[0], cell[1], target, arrive[0], arrive[1], hidden=True))


def shut_door(host_room, cell, prefix):
    """Shut the door on `cell` of `host_room` that leads into a room named
    `prefix`...: its transporter is dropped, and the doorway is sealed with a
    collider only if it is still there - a building of that kind (the
    prefix's OWNED_DOORS sprites) still has its door on the cell, and no other
    kind's transporter is left on it. So a house that must stay sealed, or the
    unopened door of a tower's pair, is sealed; a cell whose building is gone
    (open ground now, or outside a resized room), a doorway another kind uses
    and a prefix with no OWNED_DOORS row (a konbini) are left as they are
    (issue #243). It never removes a collider."""
    x, y = cell
    host_room['transporters'] = [t for t in host_room.get('transporters', [])
                                 if not ((t['gridX'], t['gridY']) == (x, y) and t['targetRoom'].startswith(prefix))]
    sprites = OWNED_DOORS[prefix][1] if prefix in OWNED_DOORS else None
    if not sprites or not house_door_at(host_room, x, y, sprites):
        return
    if any((t['gridX'], t['gridY']) == (x, y) for t in host_room['transporters']):
        return
    for layer in host_room['layers']:
        if layer['name'] == 'Colliders':
            layer['tiles'][f'{x},{y}'] = pidx('gk_blank')


def drop_stale(cfg, host, prefix, opened, stale):
    """What a generator that keys its rooms per town (`prefix`<host>_<x>_<y>,
    from the door cell: konbinis, discount stores, worship halls, issue #531;
    find_houses' houses, lobbies, shops and pagodas, issue #487) runs once it has
    built `host`'s rooms, to clean up after a building that is gone
    (issue #243). A room that goes is the removed building's own: no other room
    renumbers. Every door of `host`
    that leads into a `prefix`... room from a cell that is not in `opened` (the
    door cells this run opened) is shut (shut_door): the old door of a removed
    building, also when renumbering has left it pointing into a room that is
    still built. Every room in `stale` (the
    keys of the host's rooms this run did not build) is deleted; save_config then
    deletes its Tiled map. Returns the report lines, one per door and per room."""
    room = cfg['rooms'][host]
    opened = {tuple(c) for c in opened}
    lines, shut = [], set()
    for t in list(room.get('transporters', [])):
        cell = (t['gridX'], t['gridY'])
        if t['targetRoom'].startswith(prefix) and cell not in opened and cell not in shut:
            shut_door(room, cell, prefix)
            shut.add(cell)
            lines.append(f"shut     {host} door {cell} - it led into {t['targetRoom']}; no {prefix} door is there now")
    for key in list(stale):
        npcs = [n.get('name', '?') for n in cfg['rooms'][key].get('npcs', [])]
        del cfg['rooms'][key]
        lines.append(f'removed  {key} - nothing in {host} claims it any more'
                     + (f", and its NPCs went with it: {', '.join(npcs)}" if npcs else ''))
    return lines
