// The gassho farmhouse museum of Shirakawa-go (issue #517): the big house by the bridge opens at Shirakawago (19,10)
// into a room of its own (tools/generate_houses.py GASSHO, built by build_gassho) on the shop floor: a home's sunken
// hearth on a home's boards with four cushions round it, a wall of earth between smoke-dark posts with farm tools and a
// straw raincoat hung on it, a roped-off ladder standing under the loft's hatch, a rack of silkworm trays and rice
// bales, the `gassho-in-*` art from tools/generate_hokuriku_art.py in the house look. Nothing is sold. The second big
// house (door (20,27)) faces the south border's trees and stays shut, declared in tools/shopfronts.py SEALED. The room
// is found by its `shop` marker, never by its key.
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith, require }) => {
    const { spawnSync } = require('child_process');
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const found = Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Shirakawago');
    const [KEY, room] = found[0] || [];
    const VOID = 'office-void-autotile_center';
    const g = (k) => `gassho-in-${k}_0_0`;
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };
    const python = (snippet) => {
        const run = spawnSync('python3', ['-c', snippet], { cwd: GV2, encoding: 'utf8', timeout: 120000,
            env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        return JSON.parse(run.stdout.trim().split('\n').pop());
    };

    test('gassho farmhouse: the big house by the bridge has a door - its prefab, its shopfronts row and its cell in Shirakawa-go (#517)', () => {
        assert.strictEqual(found.length, 1, 'one shop room in Shirakawa-go, the farmhouse');
        const prefab = JSON.parse(read('tiled/prefabs/shirakawa-gassho.tmj'));
        const doors = prefab.layers.flatMap((l) => l.objects || [])
            .filter((o) => (o.properties || []).some((p) => p.name === 'kind' && p.value === 'door'));
        assert.deepStrictEqual(doors.map((o) => [o.x, o.y]), [[160, 288]], 'one door point, in cell (2, 4)');
        assert.ok(read('tools/shopfronts.py').includes("'shirakawa-gassho': dict(interior='gassho'),"));
        assert.ok(read('tools/roomgen.py').includes("'shirakawa-gassho_0_0': [(2, 4)]"));
        assert.ok(/SHOP_BUILDERS = \{[^}]*'gassho': build_gassho/.test(read('tools/generate_houses.py')), 'a room of its own');
        const town = cfg.rooms.Shirakawago, solid = layer(town, 'Colliders');
        for (const xy of ['19,10', '19,11']) assert.ok(!(xy in solid), `${xy} is open`);
        const door = town.transporters.find((t) => t.gridX === 19 && t.gridY === 10);
        assert.ok(door && door.hidden && door.targetRoom === KEY && door.targetX === 9 && door.targetY === 9, 'its door leads into the farmhouse');
        for (const xy of [...cells(17, 21, 6, 9), '17,10', '18,10', '20,10', '21,10']) assert.ok(xy in solid, `${xy} is solid`);
        const key = (xy) => xy.split(',').map(Number);
        assert.deepStrictEqual(town.transporters.map((t) => `${t.gridX},${t.gridY}`)
            .sort((a, b) => key(a)[0] - key(b)[0] || key(a)[1] - key(b)[1]),
        ['0,10', '0,11', '0,12', '19,10', '24,0', '25,0'], 'no other door');
    });

    test('gassho farmhouse: the second big house stays shut and SEALED says why (#517)', () => {
        const town = cfg.rooms.Shirakawago, solid = layer(town, 'Colliders');
        for (const xy of cells(18, 22, 23, 27)) {
            assert.ok(xy in solid, `${xy} is solid`);
            assert.ok(!town.transporters.some((t) => `${t.gridX},${t.gridY}` === xy), `${xy} has no door`);
        }
        const out = python([
            'import json',
            'import shopfronts as sf, blog_to_npc, roomgen as rg, generate_houses as gh',
            'cfg = rg.load_config()',
            'why = sf.SEALED.get(("Shirakawago", (20, 27)))',
            'fronts = gh.find_houses(cfg, "Shirakawago", "shop")',
            'print(json.dumps({"why": why, "audit": sf.audit("."),',
            '    "unsealed": sf.problems(cfg, sf.door_sprites(), sf.FRONTS, {}),',
            '    "reached": [20, 28] in [list(c) for c in blog_to_npc.reachable_cells(cfg, "Shirakawago")],',
            '    "fronts": [{"name": f.get("name"), "skipped": f.get("skipped")} for f in fronts]}))',
        ].join('\n'));
        assert.ok(out.why && out.why.includes('(20, 28)'), out.why);
        assert.deepStrictEqual(out.audit, []);
        assert.strictEqual(out.unsealed.length, 1, out.unsealed.join('\n'));
        for (const part of ['Shirakawago', 'shirakawa-gassho', '(20, 27)', 'declares the interior']) assert.ok(out.unsealed[0].includes(part), out.unsealed[0]);
        assert.strictEqual(out.reached, false, 'nobody can stand in front of its door');
        assert.strictEqual(out.fronts.length, 2);
        assert.deepStrictEqual(out.fronts[0], { name: 'Farmhouse · Shirakawa-go', skipped: null }, 'one that opens: no number');
        assert.ok(out.fronts[1].skipped && out.fronts[1].skipped.includes('(20, 28)'), out.fronts[1].skipped);
    });

    test("gassho farmhouse: a museum room - the hearth on boards, tools on the wall, the ladder under the loft's hatch (#517)", () => {
        assert.strictEqual(room.name, 'Farmhouse · Shirakawa-go');
        assert.ok(room.interior === true && room.shopEnabled === false && !('shopMenu' in room), 'nothing is sold');
        assert.ok(!room.lanternLight, 'no light of its own');
        assert.deepStrictEqual(room.npcs, []);
        assert.deepStrictEqual(room.shop, { host: 'Shirakawago', door: [19, 10], type: 'gassho' });
        assert.deepStrictEqual(room.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Shirakawago', 19, 11, true]]);
        assert.deepStrictEqual(named(room, 'Collidables'), [['6,3', g('wall')], ['10,3', g('wall')], ['12,3', g('wall')],
            ['7,3', g('wall-hatch')], ['8,3', g('wall-tools')], ['11,3', g('wall-mino')], ['6,4', g('trays')], ['7,4', g('ladder')],
            ['8,6', 'home-irori_0_0'], ['12,9', g('bales')]].sort());
        assert.deepStrictEqual(named(room, 'Over Floor'), [['9,5', 'home-zabuton-red_0_0'], ['7,6', 'home-zabuton-indigo_0_0'],
            ['10,6', 'home-zabuton-indigo_0_0'], ['9,8', 'home-zabuton-indigo_0_0'], ['9,10', 'home-doormat_0_0']].sort());
        assert.deepStrictEqual([named(room, 'Other'), named(room, 'Tops')], [[], []]);
        const floor = named(room, 'Floor').filter(([, k]) => k !== VOID);
        assert.deepStrictEqual(floor, [...cells(6, 12, 5, 9).map((xy) => [xy, xy === '9,9' ? 'home-agari_0_0' : 'home-wood-floor_0_0']),
            ['9,10', 'home-genkan_0_0']].sort());
        const solid = [...cells(6, 12, 3, 4), '6,5', '7,5', '8,6', '9,6', '8,7', '9,7', '12,9'];
        assert.strictEqual(solid.length, 21);
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), solid.sort());
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === KEY) continue;
            assert.ok(!r.layers.some((l) => Object.values(l.tiles).some((t) => name(t).startsWith('gassho-in-'))), k);
        }
    });

    test('gassho farmhouse: nothing is sold, and the hearth, the tools, the coat, the ladder, the trays and the bales say a line (#517)', () => {
        const I = interactions(), venues = game('Shop.VENUES');
        const kinds = { 'wall-tools': 'farm-tools', 'wall-mino': 'straw-coat', ladder: 'loft-ladder', trays: 'silkworm-trays', bales: 'rice-bales' };
        for (const [k, kind] of Object.entries(kinds)) {
            for (const v of [undefined, venues]) {
                const hit = I.match(g(k), room, v);
                assert.ok(hit && hit.kind === kind && hit.group === 'flavour' && hit.footprint === true, k);
                assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length >= 1 && hit.say.length <= 100, hit.say);
            }
        }
        assert.strictEqual(I.match('home-irori_0_0', room).kind, 'hearth');
        for (const k of ['wall', 'wall-hatch']) {
            assert.strictEqual(I.match(g(k), room), null, k);
            assert.strictEqual(I.match(g(k), room, venues), null, k);
        }
        for (const [, k] of named(room, 'Collidables')) {
            const hit = I.match(k, room, venues);
            assert.ok(!hit || hit.group !== 'shop', `${k} sells nothing`);
        }

        const { world } = worldWith(false);
        world.enter('Shirakawago', 19, 11);
        const inn = world.step('n');
        assert.strictEqual(inn.transported && inn.transported.to, KEY, 'in through the door');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 9]);
        assert.ok(world.step('n').moved, 'onto the cushion');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 8]);
        const seat = world.seatAt(9, 8);
        assert.ok(seat && seat.kind === 'cushion', 'the cushion is a seat');
        const fire = world.step('n');
        assert.ok(!fire.moved && fire.interaction && fire.interaction.kind === 'hearth', 'the hearth');
        for (const [x, y, d, kind] of [[8, 5, 'n', 'farm-tools'], [11, 5, 'n', 'straw-coat'], [7, 6, 'n', 'loft-ladder'],
            [6, 6, 'n', 'silkworm-trays'], [12, 8, 's', 'rice-bales']]) {
            world.enter(KEY, x, y);
            const bump = world.step(d);
            assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${x},${y}: ${kind}`);
        }
        world.enter(KEY, 9, 9);
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, 'Shirakawago', 'out by the mat');
        assert.deepStrictEqual([world.here().x, world.here().y], [19, 11]);
    });

    test('gassho farmhouse: the wall pieces join, and the ladder runs on into the hatch (#517)', () => {
        const png = require('./png');
        const load = (k) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', g(k) + '.png')));
        // a half-size pixel (x, y) of a pixel-doubled image, as 'rrggbbaa'
        const at = (im, x, y) => { const i = ((y * 2) * im.width + x * 2) * 4; return im.data.slice(i, i + 4).toString('hex'); };
        const rows = (im, x0, y0, y1) => { const out = []; for (let y = y0; y <= y1; y++) for (let x = 0; x < 32; x++) out.push(at(im, x0 + x, y)); return out.join(''); };
        const wall = load('wall'), hatch = load('wall-hatch'), mino = load('wall-mino'), tools = load('wall-tools'), ladder = load('ladder');
        for (const [what, im, x0] of [['mino', mino, 0], ['tools west', tools, 0], ['tools east', tools, 32]]) {
            assert.strictEqual(rows(im, x0, 0, 6), rows(wall, 0, 0, 6), `${what}: the beam joins`);
            assert.strictEqual(rows(im, x0, 38, 63), rows(wall, 0, 38, 63), `${what}: the wainscot joins`);
        }
        assert.strictEqual(rows(hatch, 0, 38, 63), rows(wall, 0, 38, 63), 'hatch: the wainscot joins');
        assert.notStrictEqual(rows(hatch, 0, 0, 37), rows(wall, 0, 0, 37), 'the hatch is drawn');
        const top = [];
        for (let x = 0; x < 32; x++) if (at(ladder, x, 0).endsWith('ff')) top.push(x);
        const runs = top.filter((x, i) => i === 0 || top[i - 1] !== x - 1).length;
        assert.strictEqual(runs, 2, `the ladder's top row is its two rails: ${top}`);
        const opening = at(hatch, 16, 10);
        for (const x of top) assert.notStrictEqual(at(hatch, x, 31), opening, `the hatch's row 31 at x ${x} carries the rail`);
    });
};
