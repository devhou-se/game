#!/usr/bin/env python3
"""check_generators.py — a generator re-run on an unchanged world must leave
what is committed as it is: config.json for the room generators (issue #107),
the Tiled maps for config_to_tiled.py, and the sprites and prefabs for the
art tools (issue #186), and the picture of the overworld for make_worldmap.py
(issue #270). Text is compared byte for byte, a PNG by its decoded pixels
(issue #230).

The generated rooms also collect edits their generator did not make: the blog
pipeline's NPC states, a shop door wired by another generator, a surgical fix
through /adjust-game. A generator that does not know about such an edit drops
it the next time it runs. This runs every room generator on its own, in a
scratch copy of the project (the real config.json is never written), and
fails if the copy's config.json changed — naming the rooms and cells, so the
edit can be folded back into the generator (or kept by it, the way NPCs are).

The same holds one step on: `config_to_tiled` re-seeds every room that has a
tiled/<room>.tmj and fails if a map changed (a config edit whose map was not
re-seeded, or a map edited by hand), if a tiled/*.tmj has no room, or if a
room has no map (unmatched_maps, issue #243: a removed building's map left
behind, a new room never seeded), and each art / prefab tool must rebuild
the committed assets/sprites and tiled/prefabs. Whatever a tool writes under
OUTPUTS is compared, so a room generator that touched a sprite fails too.

make_worldmap.py is the one tool whose output follows the rest: it draws
assets/map/world-map.png from the maps, the sprites and ../devhouse.world. So
its DRIFT means something visible outside moved and the map was not rebuilt
(or a merge kept one side's picture), and the fix is to re-run it with --pil
and commit assets/map. The check runs it with --pil (ARGS): the rooms drawn by
`node tools/play.js render` on every machine, never by Tiled's tmxrasterizer,
whose picture is another one. It needs node as well as Pillow.

A PNG is the same when it decodes to the same picture (same_picture): the
bytes of the file also depend on the zlib that Pillow was built with, so the
same pixels are written as a different file from one machine to the next.
What Pillow draws can differ between versions too (a curve or a slanted line
a pixel off), and that is drift like any other: the summary names the Pillow
that ran, and docs/generators-and-checks.md the versions known to rebuild
the committed art.

One entry is read, not run: `shopfronts` holds the committed world to
tools/shopfronts.py (issue #453), the table that gives every shopfront door
an interior or a reason it stays shut, and fails on a shut front door the
table does not account for (docs/generators-and-checks.md, "Shopfronts").
`check_generators.py shopfronts` runs only that, and copies nothing.

Run from gamev2/:  python3 tools/check_generators.py [generator ...]
                   python3 tools/check_generators.py generate_osaka config_to_tiled

Exit 0 when every generator reproduces the committed world, 1 otherwise.
The room generators and config_to_tiled need no Pillow. The art tools do:
without it they are listed as skipped, not as ok — run the check with a
python3 that has Pillow to cover them. None needs a system font: the tools that
set Japanese text use the game's own fonts in fonts/ (#346), so the glyphs, which
decide the pixels, are the same on every machine. A new room
generator belongs in GENERATORS, a new art tool in ART_TOOLS.
"""
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile

import shopfronts

# Every tool that builds rooms into config.json. Each must be a no-op here on
# its own: a town generator runs its own fence / track passes (Builder.finish)
# and keeps what it does not own (NPCs, signage, another generator's door).
GENERATORS = [
    'generate_osaka',
    'generate_sapporo', 'generate_route12', 'generate_asahikawa', 'generate_sendai',
    'generate_fukuoka',
    'generate_airports', 'generate_sanfranbourne',
    'generate_konbinis', 'generate_discount_stores', 'generate_stations',
    'generate_izakaya', 'generate_houses', 'generate_shrines', 'generate_palace', 'generate_chikagai',
    'generate_temple', 'generate_pagodas', 'generate_devhouses',
    'generate_pub', 'generate_distillery', 'generate_coco', 'generate_mall', 'generate_tower_deck', 'generate_flinders',
    'generate_mos',
]
GENERATORS += ['generate_kanazawa', 'generate_shirakawago', 'generate_toyama']     # Hokuriku (issue #68)
GENERATORS += ['generate_himeji']            # Kansai: Himeji, stitched to Osaka (issue #255; generate_osaka is above)
GENERATORS += ['generate_okayama']           # ...and Okayama, west of Himeji (issue #267)
GENERATORS += ['generate_nara']              # ...and Nara, east of Osaka (issue #268)
GENERATORS += ['generate_lakebiwa']          # ...and Lake Biwa, north of Nara (issue #380)
GENERATORS += ['generate_karuizawa']         # Karuizawa, out of Shinjuku's west gate (issues #260, #505)
GENERATORS += ['generate_shinjuku']          # Shinjuku west of the palace, and the seams of the ported districts (issues #94, #505, #506, #507)
# config `districts` from tools/districts.py: last, it reads where the landmarks of every room stand (issue #219)
GENERATORS += ['districts']
# config_to_tiled.py, run over every room that has a committed tiled/*.tmj
TILED = 'config_to_tiled'
# Tools that draw sprites / prefabs (and register them in config.json). They
# need Pillow; the extract_* ones read the source sheets in ../art-source, and
# generate_cast the character creator's tables (src/CharacterCreator.js).
ART_TOOLS = [
    'make_prefabs', 'generate_hokkaido', 'generate_sendai_art', 'generate_tsutenkaku',
    'generate_discount_art', 'generate_cooler_art', 'make_snow_tiles', 'make_terrain_tiles',
    'make_road_tiles', 'make_bridge_tiles', 'generate_ads', 'generate_cast', 'extract_city',
    'extract_dotonbori', 'extract_shrine', 'extract_street', 'extract_train',
    'extract_train_interior', 'extract_station', 'generate_station_art',
    'generate_fukuoka_art', 'extract_house_interior', 'generate_house_art', 'generate_shrine_art', 'generate_palace_art',
    'generate_temple_art', 'generate_pagoda_art',
    'make_japan_map',
    'generate_sanfranbourne_art',
]
ART_TOOLS += ['generate_hokuriku_art']
ART_TOOLS += ['generate_kansai_art']         # Himeji's castle and garden, the Kansai fingerpost (issue #255)
ART_TOOLS += ['generate_lakebiwa_art']       # Lake Biwa's own art, in the house look (issue #380)
ART_TOOLS += ['generate_sapporo_art']        # Sapporo's own art (issue #219)
ART_TOOLS += ['generate_chikagai_art']       # the underground arcades and their street entrances
ART_TOOLS += ['generate_konbini_art']        # the 7-Eleven interiors' kit (issue #221)
ART_TOOLS += ['generate_seven_eleven_art']   # the 7-Eleven on the street, a placeholder (issue #89)
ART_TOOLS += ['generate_family_mart_art']    # the Family Mart on the street and its pole sign (issue #374)
ART_TOOLS += ['generate_office_art']         # the office kit of the shop floors and Don Quijote (till, plants, shelves, counter, cartons, wall, floors) in the house look (issues #301, #415)
ART_TOOLS += ['generate_pub_art']            # the Sendai pub's interior, and the frame its neighbours share (issue #217)
ART_TOOLS += ['generate_distillery_art']     # the distillery's tasting bar in Sendai (issue #217)
ART_TOOLS += ['generate_mall_art']           # Canal City's atrium in Fukuoka (issue #217)
ART_TOOLS += ['generate_flinders_art']       # the concourse of the station with the clocks in San Franbourne (issue #246)
ART_TOOLS += ['generate_devhouse_art']       # the two Devhouses and what stands in them (issue #69)
ART_TOOLS += ['generate_tower_deck_art']     # Fukuoka Tower's observation deck and the lift's view (issue #242)
ART_TOOLS += ['generate_wheel_art']          # Osaka: the gondola you board and the view from the wheel (issue #242)
ART_TOOLS += ['generate_tsutenkaku_deck_art']   # Osaka: Tsutenkaku's lift lobby entrance, its Golden Deck and the view from it (issue #519)
ART_TOOLS += ['generate_tokyo_tower_deck_art']   # Tokyo: Tokyo Tower's entrance, its Main Deck and the view from it (issue #500)
ART_TOOLS += ['generate_tokyo_art']          # Tokyo Tower and Tokyo Station, placeholders until the real art (issue #70)
ART_TOOLS += ['generate_karuizawa_art']      # Karuizawa's own art: the fingerpost, the Ginza's three shopfronts and their insides, the larches, Shiraito Falls and the corn stall (issues #260, #261, #262, #562)
ART_TOOLS += ['generate_asahikawa_art']      # Asahikawa's own art (issue #219, stage B)
ART_TOOLS += ['generate_izakaya_art']        # the Izakaya's interior in Tokyo, in the house look (issue #286)
ART_TOOLS += ['generate_osaka_art']          # Osaka's own art (issue #219, stage E): registers the ground families (#396) and the fronts and props it places, with LOOK_UP (#397)
ART_TOOLS += ['generate_sendai_town_art']    # Sendai's own town pieces and ground families (issues #219, #393)
ART_TOOLS += ['generate_fukuoka_town_art']   # Fukuoka's own town pieces and ground families (issues #219, #362)
ART_TOOLS += ['generate_coco_art']           # the CoCo Ichibanya front and interior (issue #376)
ART_TOOLS += ['generate_mos_art']            # MOS Burger in Osaka: the front and its interior kit (issue #377)
ART_TOOLS += ['generate_slurp_art']          # a bowl of ramen slurped at the counter: the bowl, noodles, steam and flecks (issue #445)
ART_TOOLS += ['generate_ramen_bar_art']      # the ramen bars' kit: range, prep table, noren, counter, stool (issue #443)
# make_worldmap.py: assets/map/world-map.png and .json, the overworld drawn from the committed maps and
# sprites. Last: it makes no art of its own, it shows what the tools above made (issue #270)
WORLDMAP = 'make_worldmap'
ART_TOOLS += [WORLDMAP]
# what a tool is run with. --pil: the map as play.js draws it on any machine, the one that is committed;
# without it the tool uses Tiled's tmxrasterizer where the app is installed, and that is another picture
ARGS = {WORLDMAP: ['--pil']}
# not a tool that is run: the committed world read against tools/shopfronts.py, every shut front door
# accounted for (issue #453)
SHOPFRONTS = 'shopfronts'
CHECKS = GENERATORS + [TILED, SHOPFRONTS] + ART_TOOLS
# what a tool reads and may write, relative to gamev2/ — copied to the scratch
# project once (plus config.json), compared and put back after every run
OUTPUTS = ['tiled', 'assets/sprites', 'assets/ads', 'assets/map']
# (src: generate_cast reads the character creator's tables, and make_worldmap's play.js loads the game's
# own code; fonts: generate_station_art, generate_ads and extract_city set their text in the game's own pixel fonts)
INPUTS = ['tools', 'src', 'fonts'] + OUTPUTS


def pillow_version():
    """The Pillow this python3 has, as '13.0.0'; None without it."""
    try:
        import PIL
        return PIL.__version__
    except ImportError:
        return None


def have_pillow():
    return pillow_version() is not None


def skips(names, pillow):
    """{tool: why it cannot be checked here} for the art tools among `names`:
    all of them without Pillow, none with it."""
    return {} if pillow else {n: 'needs Pillow' for n in names if n in ART_TOOLS}


def tiled_rooms(root='.'):
    """Rooms of config.json that have a committed tiled/<room>.tmj."""
    rooms = json.load(open(os.path.join(root, 'config.json')))['rooms']
    return [r for r in rooms if os.path.exists(os.path.join(root, 'tiled', r.lower() + '.tmj'))]


def unmatched_maps(root='.'):
    """Where config.json's rooms and the top level of tiled/ are out of step:
    ['tiled/x.tmj has no room in config.json: delete it', ...] for each map
    whose name is no room's key in lower case, then ['room X has no
    tiled/x.tmj: run config_to_tiled.py X', ...] for each room without a map.
    tiled/prefabs/ is not looked at."""
    rooms = json.load(open(os.path.join(root, 'config.json')))['rooms']
    tiled = os.path.join(root, 'tiled')
    maps = sorted(f[:-4] for f in os.listdir(tiled) if f.endswith('.tmj') and os.path.isfile(os.path.join(tiled, f)))
    keys = {r.lower() for r in rooms}
    return [f'tiled/{m}.tmj has no room in config.json: delete it' for m in maps if m not in keys] + \
           [f'room {r} has no tiled/{r.lower()}.tmj: run config_to_tiled.py {r}' for r in rooms if r.lower() not in maps]


def files_under(base, rel):
    """Paths (relative to base) of every file under base/rel."""
    out = set()
    for d, dirs, names in os.walk(os.path.join(base, rel)):
        dirs[:] = [x for x in dirs if x != '__pycache__']
        out.update(os.path.relpath(os.path.join(d, n), base) for n in names)
    return out


def same_picture(a, b):
    """Whether two PNG files decode to the same picture: the same size and the
    same RGBA pixels. The file's bytes are not compared — they depend on the
    zlib Pillow was built with (issue #230). False for anything that is not a
    PNG Pillow can read, and without Pillow."""
    if not (a.lower().endswith('.png') and b.lower().endswith('.png')):
        return False
    try:
        from PIL import Image
        with Image.open(a) as ia, Image.open(b) as ib:
            return ia.size == ib.size and ia.convert('RGBA').tobytes() == ib.convert('RGBA').tobytes()
    except Exception:       # no Pillow, or not a picture it can read: not known to be the same
        return False


def same_bytes(a, b):
    """Whether two files hold the same bytes. Read every time: filecmp caches a
    comparison by size and mtime, so a file put back within the same clock tick
    could still be reported changed (#389)."""
    with open(a, 'rb') as fa, open(b, 'rb') as fb:
        return fa.read() == fb.read()


def restore(root, work):
    """Differences under OUTPUTS between the scratch project and the committed
    one, as ['tiled/x.tmj changed', ...] — and the scratch copy put back the
    way it was, so the next tool starts from the committed files. A PNG whose
    bytes differ and whose pixels do not is put back and not reported."""
    out = []
    for rel in OUTPUTS:
        a, b = files_under(root, rel), files_under(work, rel)
        for f in sorted(a | b):
            src, dst = os.path.join(root, f), os.path.join(work, f)
            if f not in a:
                out.append(f'{f} ADDED')
                os.remove(dst)
            elif f not in b or not same_bytes(src, dst):
                if f not in b:
                    out.append(f'{f} REMOVED')
                elif not same_picture(src, dst):
                    out.append(f'{f} changed')
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
    return out


def describe(before, after, limit=8):
    """Human-readable differences between two configs: rooms added / removed,
    and per room the keys and layer cells that changed."""
    out = []
    pal = after.get('tilePalette', [])
    name = lambda i: pal[i] if isinstance(i, int) and 0 <= i < len(pal) else i
    for key in sorted(set(before) | set(after)):
        if key != 'rooms' and before.get(key) != after.get(key):
            out.append(f'top-level `{key}` changed')
    ra, rb = before.get('rooms', {}), after.get('rooms', {})
    for room in sorted(set(ra) | set(rb)):
        a, b = ra.get(room), rb.get(room)
        if a == b:
            continue
        if a is None or b is None:
            out.append(f'room {room} ' + ('ADDED' if a is None else 'REMOVED'))
            continue
        for key in sorted(set(a) | set(b)):
            if a.get(key) == b.get(key):
                continue
            if key != 'layers':
                out.append(f'{room}.{key} changed')
                continue
            la = {l['name']: l.get('tiles', {}) for l in a['layers']}
            lb = {l['name']: l.get('tiles', {}) for l in b['layers']}
            for layer in sorted(set(la) | set(lb)):
                ta, tb = la.get(layer, {}), lb.get(layer, {})
                cells = sorted((c for c in set(ta) | set(tb) if ta.get(c) != tb.get(c)),
                               key=lambda c: [int(v) for v in c.split(',')][::-1])
                if cells:
                    shown = ', '.join(f'({c}) {name(ta.get(c))} -> {name(tb.get(c))}' for c in cells[:limit])
                    more = f', +{len(cells) - limit} more' if len(cells) > limit else ''
                    out.append(f'{room} layer {layer}: {len(cells)} cell(s) — committed -> regenerated: {shown}{more}')
            if [(l['name'], l.get('z'), l.get('collision')) for l in a['layers']] != \
               [(l['name'], l.get('z'), l.get('collision')) for l in b['layers']]:
                out.append(f'{room}.layers order / properties changed')
    return out or ['formatting only (same data, different bytes)']


def check(names, root='.'):
    """Run each generator in a scratch copy of `root` (a gamev2 directory).
    Returns {generator: [difference, ...]} for the ones that are not a no-op."""
    failures = {}
    if SHOPFRONTS in names:
        found = shopfronts.audit(root)
        if found:
            failures[SHOPFRONTS] = found
        names = [n for n in names if n != SHOPFRONTS]
        if not names:
            return failures
    committed = open(os.path.join(root, 'config.json')).read()
    with tempfile.TemporaryDirectory(prefix='check_generators_') as top:
        # the scratch project sits one level down so that ../art-source (the
        # sheets the extract_* tools cut sprites from) resolves beside it
        work = os.path.join(top, 'gamev2')
        source_art = os.path.abspath(os.path.join(root, '..', 'art-source'))
        if os.path.isdir(source_art):
            os.symlink(source_art, os.path.join(top, 'art-source'))
        # ...and so that ../devhouse.world does, where make_worldmap reads each room's place (a copy: a tool
        # that wrote to it would otherwise write to the real one)
        world = os.path.join(root, '..', 'devhouse.world')
        if os.path.isfile(world):
            shutil.copyfile(world, os.path.join(top, 'devhouse.world'))
        for rel in INPUTS:
            src, dst = os.path.join(root, rel), os.path.join(work, rel)
            if os.path.isdir(src):
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__'))
            else:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
        scratch = os.path.join(work, 'config.json')
        for name in names:
            open(scratch, 'w').write(committed)
            args = tiled_rooms(work) if name == TILED else ARGS.get(name, [])
            # TMPDIR: what a tool leaves in the temporary folder (play.js keeps a session file there) goes
            # with the scratch project
            run = subprocess.run([sys.executable, f'tools/{name}.py'] + args, cwd=work, env={**os.environ, 'TMPDIR': top},
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            files = restore(root, work)     # also after a crash: it may have written some
            # a map without a room, a room without a map: no re-seed shows either
            unmatched = unmatched_maps(root) if name == TILED else []
            if run.returncode != 0:
                last = (run.stdout.strip().splitlines() or ['no output'])[-1]
                failures[name] = [f'exited {run.returncode}: {last}'] + unmatched
                continue
            regenerated = open(scratch).read()
            if unmatched:
                failures[name] = unmatched
            if regenerated != committed:
                failures[name] = failures.get(name, []) + describe(json.loads(committed), json.loads(regenerated))
            if files:
                more = [f'+{len(files) - 12} more file(s)'] if len(files) > 12 else []
                failures[name] = failures.get(name, []) + files[:12] + more
    return failures


def check_shared(names, jobs):
    """check(names), the tools shared out over `jobs` processes, each with a scratch project of its own."""
    jobs = max(1, min(jobs, len(names)))
    if jobs == 1:
        return check(names)
    failures = {}
    with concurrent.futures.ProcessPoolExecutor(jobs) as pool:
        for found in pool.map(check, [names[i::jobs] for i in range(jobs)]):
            failures.update(found)
    return failures


def main(argv):
    jobs = [int(a[7:]) for a in argv if a.startswith('--jobs=')]
    argv = [a for a in argv if not a.startswith('--jobs=')]
    names = [a[:-3] if a.endswith('.py') else a for a in argv] or CHECKS
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        print(f'unknown generator(s) {unknown}; expected some of {CHECKS}')
        return 2
    pillow = have_pillow()
    skipped = skips(names, pillow)
    failures = check_shared([n for n in names if n not in skipped], jobs[-1] if jobs else min(os.cpu_count() or 1, 8))
    what = lambda n: ('the Tiled maps' if n == TILED else 'the world map' if n == WORLDMAP else
                      'the sprites and prefabs' if n in ART_TOOLS else 'config.json')
    for name in names:
        if name in skipped:
            print(f'skip  {name}.py {skipped[name]} - NOT checked')
        elif name == SHOPFRONTS:
            print('ok    shopfronts.py accounts for every shut front door' if name not in failures else
                  'SHUT  shopfronts.py does not account for a front door:')
            for line in failures.get(name, []):
                print(f'        {line}')
        elif name not in failures:
            print(f'ok    {name}.py reproduces {what(name)}')
        else:
            crashed = failures[name][0].startswith('exited ')
            print(f'FAIL  {name}.py did not finish:' if crashed else
                  f'DRIFT {name}.py would change {what(name)}:')
            for line in failures[name]:
                print(f'        {line}')
    if SHOPFRONTS in failures:
        print('\nGive the front its row in tools/shopfronts.py FRONTS: its interior, or why it stays shut.\n'
              'See docs/generators-and-checks.md, "Shopfronts".')
    if any(n != SHOPFRONTS for n in failures):
        print('\nA generator no longer rebuilds the committed world. Fold the difference into the\n'
              'generator (or have it keep what it does not own) - do not re-run it over the room.\n'
              'For a Tiled map: python3 tools/config_to_tiled.py <Room> after the config edit.')
        if WORLDMAP in failures and not failures[WORLDMAP][0].startswith('exited '):
            print('For the world map, when the other checks are ok: python3 tools/make_worldmap.py --pil, and\n'
                  'commit assets/map. Something visible outside moved, or a merge kept one side\'s picture.')
        if any(n in ART_TOOLS and n != WORLDMAP for n in failures):
            print(f'The art tools ran on Pillow {pillow_version()}. A sprite drawn a pixel off by another Pillow\n'
                  'shows as drift too: docs/generators-and-checks.md lists the versions that rebuild the art.')
    if skipped:
        print(f'\n{len(skipped)} art tool(s) not checked: this python3 has no Pillow. '
              'Run the check with one that does.')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
