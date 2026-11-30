// Sapporo's two landmarks open (issue #518): the Akarenga's door at Sapporo (5,16) into a history hall (a red runner
// up to a roped-off stair, two portraits, a map case, a model of the hall) and the Clock Tower's at (39,18) into the
// clock's hall (the movement behind glass, a window onto the pendulum, two exhibit boards, four benches). Both are
// SHOP_LAYOUTS rows built by build_shop (tools/generate_houses.py AKARENGA, TOKEIDAI) that sell nothing, their
// `akarenga-in-*` / `tokeidai-in-*` art drawn by tools/generate_house_art.py in the house look. The rooms are found by
// their `shop` marker, never by their keys.
module.exports = ({ test, assert, fs, path, vm, GV2, worldWith, require }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const byDoor = (door) => Object.entries(cfg.rooms).find(([, r]) => r.shop && r.shop.host === 'Sapporo' && String(r.shop.door) === door) || [];
    const [HALL, hall] = byDoor('5,16');
    const [TOWER, tower] = byDoor('39,18');
    const VOID = 'office-void-autotile_center';
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    const BOUNDARY = [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]];
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };
    const nowhereElse = (prefix, key) => {
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === key) continue;
            assert.ok(!r.layers.some((l) => Object.values(l.tiles).some((t) => name(t).startsWith(prefix))), `${k} holds ${prefix}`);
        }
    };

    test('sapporo landmarks: both doors open - their prefabs, their rows and their cells in Sapporo (#518)', () => {
        assert.ok(HALL && TOWER, 'a room behind each door');
        for (const [file, at] of [['sapporo-akarenga', [224, 352]], ['sapporo-clock-tower', [160, 480]]]) {
            const prefab = JSON.parse(read(`tiled/prefabs/${file}.tmj`));
            const doors = prefab.layers.flatMap((l) => l.objects || [])
                .filter((o) => (o.properties || []).some((p) => p.name === 'kind' && p.value === 'door'));
            assert.deepStrictEqual(doors.map((o) => [o.x, o.y]), [at], `${file}: one door point`);
        }
        const roomgen = read('tools/roomgen.py'), fronts = read('tools/shopfronts.py'), houses = read('tools/generate_houses.py');
        assert.ok(roomgen.includes("'sapporo-akarenga_0_0': [(3, 5)], 'sapporo-clock-tower_0_0': [(2, 7)]"));
        assert.ok(fronts.includes("'sapporo-akarenga': dict(interior='akarenga'),"));
        assert.ok(fronts.includes("'sapporo-clock-tower': dict(interior='tokeidai'),"));
        assert.ok(!/'sapporo-(akarenga|clock-tower)': dict\(shut=/.test(fronts), 'neither is shut');
        assert.ok(/SHOP_LAYOUTS = \{[^}]*'akarenga': AKARENGA[^}]*'tokeidai': TOKEIDAI/.test(houses));
        const town = cfg.rooms.Sapporo, solid = layer(town, 'Colliders');
        for (const xy of ['5,16', '5,17', '39,18', '39,19']) assert.ok(!(xy in solid), `${xy} is open`);
        for (const xy of ['4,16', '6,16', '38,18', '40,18']) assert.ok(xy in solid, `${xy} is solid`);
        for (const [x, y, key] of [[5, 16, HALL], [39, 18, TOWER]]) {
            const doors = town.transporters.filter((t) => t.gridX === x && t.gridY === y);
            assert.deepStrictEqual(doors.map((t) => [!!t.hidden, t.targetRoom, t.targetX, t.targetY]), [[true, key, 9, 9]], `${x},${y}`);
        }
        // the blog spot stands beside the Clock Tower's door, not in front of it
        assert.ok(read('tools/blog_to_npc.py').includes("('sapporo-clock-tower_', 'the Sapporo Clock Tower', (1, 8)),"));
        const doorCells = new Set(town.transporters.map((t) => `${t.gridX},${t.gridY}`));
        assert.ok(!doorCells.has('38,19') && !doorCells.has('38,18'), '(38,19) is neither a door nor in front of one');
    });

    test("sapporo landmarks: the Akarenga's hall - a runner up to the stair, portraits, the map case and the model (#518)", () => {
        assert.strictEqual(hall.name, 'Akarenga · Sapporo');
        assert.ok(hall.interior === true && hall.shopEnabled === false && !('shopMenu' in hall), 'nothing is sold');
        assert.deepStrictEqual(hall.npcs, []);
        assert.deepStrictEqual(hall.shop, { host: 'Sapporo', door: [5, 16], type: 'akarenga' });
        assert.deepStrictEqual(hall.boundary, BOUNDARY);
        assert.deepStrictEqual(hall.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Sapporo', 5, 17, true]]);
        const a = (k) => `akarenga-in-${k}_0_0`;
        assert.deepStrictEqual(named(hall, 'Collidables'), [['6,3', a('wall')], ['12,3', a('wall')], ['7,3', a('wall-portrait-a')],
            ['8,3', a('wall-stair')], ['11,3', a('wall-portrait-b')], ['7,7', a('case')], ['11,6', a('model')],
            ['6,9', 'lobby-plant_0_0'], ['12,9', 'lobby-plant_0_0']].sort());
        assert.deepStrictEqual(named(hall, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        assert.deepStrictEqual([named(hall, 'Other'), named(hall, 'Tops')], [[], []]);
        const floor = named(hall, 'Floor').filter(([, k]) => k !== VOID);
        assert.deepStrictEqual(floor, [...cells(6, 12, 5, 9), '9,10']
            .map((xy) => [xy, xy.startsWith('9,') ? a('carpet') : 'home-wood-floor_0_0']).sort());
        const solid = [...cells(6, 12, 3, 4), '7,7', '8,7', '11,7', '6,9', '12,9'];
        assert.deepStrictEqual(Object.keys(layer(hall, 'Colliders')).sort(), solid.sort());
        nowhereElse('akarenga-in-', HALL);
    });

    test("sapporo landmarks: the Clock Tower's hall - the movement, the pendulum's window, two boards and four benches (#518)", () => {
        assert.strictEqual(tower.name, 'Clock Tower · Sapporo');
        assert.ok(tower.interior === true && tower.shopEnabled === false && !('shopMenu' in tower), 'nothing is sold');
        assert.deepStrictEqual(tower.npcs, []);
        assert.deepStrictEqual(tower.shop, { host: 'Sapporo', door: [39, 18], type: 'tokeidai' });
        assert.deepStrictEqual(tower.boundary, BOUNDARY);
        assert.deepStrictEqual(tower.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Sapporo', 39, 19, true]]);
        const t = (k) => `tokeidai-in-${k}_0_0`, bench = 'station-bench-back_0_0';
        assert.deepStrictEqual(named(tower, 'Collidables'), [['6,3', t('wall-board-a')], ['7,3', t('wall')], ['8,3', t('wall-works')],
            ['11,3', t('wall-window')], ['12,3', t('wall-board-b')], ['7,6', bench], ['10,6', bench], ['7,8', bench], ['10,8', bench]].sort());
        const floor = named(tower, 'Floor').filter(([, k]) => k !== VOID);
        assert.deepStrictEqual(floor, [...cells(6, 12, 5, 9), '9,10'].map((xy) => [xy, 'home-wood-floor_0_0']).sort());
        const solid = [...cells(6, 12, 3, 4), '7,7', '8,7', '10,7', '11,7', '7,9', '8,9', '10,9', '11,9'];
        assert.deepStrictEqual(Object.keys(layer(tower, 'Colliders')).sort(), solid.sort());
        const { world } = worldWith(false);
        world.enter(TOWER, 9, 9);
        for (const [x, y] of [[7, 6], [8, 6], [10, 6], [11, 6], [7, 8], [8, 8], [10, 8], [11, 8]]) {
            const seat = world.seatAt(x, y);
            assert.ok(seat && seat.kind === 'bench' && !seat.solid, `${x},${y} is a bench's seat`);
        }
        nowhereElse('tokeidai-in-', TOWER);
    });

    test('sapporo landmarks: walked in and out, and the pieces say their lines (#518)', () => {
        const I = interactions();
        const KINDS = { 'akarenga-in-wall-stair': 'akarenga-stair', 'akarenga-in-wall-portrait-a': 'akarenga-portrait',
            'akarenga-in-wall-portrait-b': 'akarenga-portrait', 'akarenga-in-case': 'akarenga-case', 'akarenga-in-model': 'akarenga-model',
            'tokeidai-in-wall-works': 'tokeidai-works', 'tokeidai-in-wall-window': 'tokeidai-pendulum',
            'tokeidai-in-wall-board-a': 'tokeidai-board', 'tokeidai-in-wall-board-b': 'tokeidai-board' };
        for (const [k, kind] of Object.entries(KINDS)) {
            const hit = I.match(`${k}_0_0`, k.startsWith('akarenga') ? hall : tower);
            assert.ok(hit && hit.kind === kind && hit.group === 'flavour' && hit.footprint === true, k);
            assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length >= 1 && hit.say.length <= 100, hit.say);
        }
        for (const k of ['akarenga-in-wall_0_0', 'akarenga-in-carpet_0_0', 'tokeidai-in-wall_0_0', 'station-bench-back_0_0']) {
            assert.strictEqual(I.match(k, hall), null, k);
        }
        for (const r of [hall, tower]) {
            for (const [, k] of named(r, 'Collidables')) {
                const hit = I.match(k, r);
                assert.ok(!hit || (hit.group !== 'shop' && hit.group !== 'career'), `${k} sells nothing`);
            }
        }

        const { world } = worldWith(true);
        const walk = (x, y, key, line, bumps) => {
            world.enter('Sapporo', x, y + 1);
            const inn = world.step('n');
            assert.strictEqual(inn.transported && inn.transported.to, key, `in through ${x},${y}`);
            assert.deepStrictEqual([world.player.gridX, world.player.gridY], [9, 9]);
            for (let i = 0; i < 4; i++) assert.ok(world.step('n').moved, 'up the hall');
            const end = world.step('n');
            assert.ok(!end.moved && end.interaction && end.interaction.kind === line, `${key}: ${line}`);
            for (const [bx, by, kind] of bumps) {
                world.enter(key, bx, by);
                const bump = world.step('n');
                assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${bx},${by}: ${kind}`);
            }
            world.enter(key, 9, 9);
            const out = world.step('s');
            assert.strictEqual(out.transported && out.transported.to, 'Sapporo', 'out by the mat');
            assert.deepStrictEqual([world.state().x, world.state().y], [x, y + 1]);
        };
        walk(5, 16, HALL, 'akarenga-stair',
            [[7, 5, 'akarenga-portrait'], [11, 5, 'akarenga-portrait'], [7, 8, 'akarenga-case'], [11, 8, 'akarenga-model']]);
        walk(39, 18, TOWER, 'tokeidai-works',
            [[11, 5, 'tokeidai-pendulum'], [6, 5, 'tokeidai-board'], [12, 5, 'tokeidai-board']]);
        for (const key of [HALL, TOWER]) {
            const lint = world.lint(key);
            assert.strictEqual(JSON.stringify([lint.errors, lint.warns]), '[{},{}]', key);
        }
    });

    test("sapporo landmarks: the twelve sprites are drawn in the house look's colours (#518)", () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627', '4b6396']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, cells tall, most colours]
        const SPRITES = {
            'akarenga-in-wall': [1, 2, 16], 'akarenga-in-wall-portrait-a': [1, 2, 24], 'akarenga-in-wall-portrait-b': [1, 2, 24],
            'akarenga-in-wall-stair': [3, 2, 24], 'akarenga-in-carpet': [1, 1, 8], 'akarenga-in-case': [2, 1, 24],
            'akarenga-in-model': [1, 2, 24], 'tokeidai-in-wall': [1, 2, 16], 'tokeidai-in-wall-works': [3, 2, 24],
            'tokeidai-in-wall-window': [1, 2, 24], 'tokeidai-in-wall-board-a': [1, 2, 24], 'tokeidai-in-wall-board-b': [1, 2, 24] };
        const OUTLINED = ['akarenga-in-case', 'akarenga-in-model'];
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => /^(akarenga|tokeidai)-in-/.test(k)).sort(),
            Object.keys(SPRITES).map((w) => `${w}_0_0`).sort());
        const decoded = {};
        for (const [what, [cw, ch, most]] of Object.entries(SPRITES)) {
            const key = `${what}_0_0`;
            const im = decoded[what] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], what.replace(/-[ab]$/, ''));
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            const seen = new Map();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                assert.ok(PALETTE.has(c), `${key}: ${c} is not a house-look tone`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
                if (!OUTLINED.includes(what)) continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (!OUTLINED.includes(what)) assert.strictEqual(opaque, im.width * im.height, `${key} fills its cells`);
            assert.ok(seen.size <= most, `${key}: ${seen.size} colours`);
            assert.ok((seen.get('f3d890') || 0) < opaque * 0.03, `${key}: too much lit gold`);
            if (what !== 'akarenga-in-carpet') assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
        // each town's wall pieces join their plain wall: the same cornice; and but for the stair, which runs to the
        // floor, the same skirting. The two portraits differ, and so do the two boards
        const band = (what, y0, y1) => {
            const im = decoded[what], out = [];
            for (let y = y0 * 2; y < y1 * 2; y++) for (let x = 0; x < 64; x++) out.push(im.data.readUInt32BE((y * im.width + x) * 4));
            return out.join();
        };
        for (const [town, pieces] of [['akarenga', ['wall-portrait-a', 'wall-portrait-b', 'wall-stair']],
            ['tokeidai', ['wall-works', 'wall-window', 'wall-board-a', 'wall-board-b']]]) {
            for (const p of pieces) {
                const what = `${town}-in-${p}`;
                assert.strictEqual(band(what, 0, 4), band(`${town}-in-wall`, 0, 4), `${what}: the cornice joins`);
                if (p !== 'wall-stair') assert.strictEqual(band(what, 61, 64), band(`${town}-in-wall`, 61, 64), `${what}: the skirting joins`);
            }
        }
        assert.ok(!decoded['akarenga-in-wall-portrait-a'].data.equals(decoded['akarenga-in-wall-portrait-b'].data), 'two portraits');
        assert.ok(!decoded['tokeidai-in-wall-board-a'].data.equals(decoded['tokeidai-in-wall-board-b'].data), 'two boards');
    });
};
