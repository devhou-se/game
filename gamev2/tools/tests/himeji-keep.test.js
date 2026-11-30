// Himeji Castle's keep (issue #520): a timber gate in the keep's stone base at Himeji (13,7) and (14,7) opens into a hall of
// its own (tools/generate_houses.py HIMEJI_KEEP, built by build_himeji_keep): dark timber under white plaster,
// weapon racks on the wall, two suits of armour and a model of the keep, and a stair in the back wall up to the
// lookout (HIMEJI_KEEP_TOP), four windows over the castle town. All `himeji-keep-in-*` art from
// tools/generate_house_art.py in the house look. Nothing is sold. The rooms are found by their `shop` markers,
// never by their keys.
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith, require }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const found = Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Himeji' && r.shop.door);
    const [KEY, hall] = found[0] || [];
    const ups = Object.entries(cfg.rooms).filter(([, r]) => r.shop && KEY && r.shop.of === KEY);
    const [UP, lookout] = ups[0] || [];
    const VOID = 'office-void-autotile_center';
    const h = (k) => `himeji-keep-in-${k}_0_0`;
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    const boards = (xs, ys, ox, extra) => [...cells(...xs, ...ys), extra].map((xy) => {
        const [x, y] = xy.split(',').map(Number);
        return [xy, `izakaya-in-floor-${'ab'[(x - ox + y - 5) % 2]}_0_0`];
    }).sort();
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };

    test('himeji keep: a gate in its base, both door cells under the main keep (#520)', () => {
        assert.strictEqual(found.length, 1, 'one room behind a door in Himeji, the keep\'s hall');
        assert.strictEqual(ups.length, 1, 'one room up from it, the lookout');
        assert.ok(read('tools/shopfronts.py').includes("'himeji-keep': dict(interior='himeji-keep'),"));
        assert.ok(/SHOP_BUILDERS = \{[^}]*'himeji-keep': build_himeji_keep/.test(read('tools/generate_houses.py')), 'two rooms of its own');
        const town = cfg.rooms.Himeji, solid = layer(town, 'Colliders');
        for (const xy of ['13,7', '14,7', '13,8', '14,8']) assert.ok(!(xy in solid), `${xy} is open`);
        const doors = town.transporters.filter((t) => t.targetRoom === KEY);
        assert.deepStrictEqual(doors.map((t) => [t.gridX, t.gridY, t.targetX, t.targetY, t.hidden]),
            [[13, 7, 9, 9, true], [14, 7, 9, 9, true]], 'both gate cells enter at the same mat');
        assert.deepStrictEqual(hall.shop, { host: 'Himeji', door: [13, 7], doors: [[13, 7], [14, 7]], type: 'himeji-keep' });
        assert.deepStrictEqual(lookout.shop, { host: 'Himeji', of: KEY, type: 'himeji-keep' });
        assert.strictEqual(UP, KEY + 'Up');
        // Damian stands west of both approaches on his visit to the keep.
        const damian = town.npcs.find((n) => n.name === 'Damian').states['2025-11-13'];
        assert.ok(damian.present);
        assert.deepStrictEqual([damian.gridX, damian.gridY], [12, 8]);
    });

    test('himeji keep: a display hall - two racks, two suits of armour, the model, the stair (#520)', () => {
        assert.strictEqual(hall.name, 'Castle · Himeji');
        assert.ok(hall.interior === true && hall.shopEnabled === false && !('shopMenu' in hall), 'nothing is sold');
        assert.ok(!hall.daylight && !hall.lanternLight, 'a lit hall');
        assert.deepStrictEqual(hall.npcs, []);
        assert.deepStrictEqual(hall.boundary, [[5, 3], [14, 3], [14, 10], [10, 10], [10, 11], [9, 11], [9, 10], [5, 10]]);
        assert.deepStrictEqual(hall.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Himeji', 13, 8, true], [8, 4, UP, 8, 7, true]]);
        assert.deepStrictEqual(named(hall, 'Collidables'), [['5,3', h('wall-rack')], ['12,3', h('wall-rack')], ['7,3', h('wall')],
            ['9,3', h('wall')], ['10,3', h('wall')], ['11,3', h('wall')], ['8,3', h('stair-up')], ['6,5', h('armour')],
            ['12,5', h('armour')], ['9,5', h('model')]].sort());
        assert.deepStrictEqual(named(hall, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        assert.deepStrictEqual([named(hall, 'Other'), named(hall, 'Tops')], [[], []]);
        assert.deepStrictEqual(named(hall, 'Floor').filter(([, k]) => k !== VOID), boards([5, 13], [5, 9], 5, '9,10'));
        const solid = [...cells(5, 13, 3, 4).filter((xy) => xy !== '8,4'), '6,6', '9,6', '12,6'];
        assert.strictEqual(solid.length, 20);
        assert.deepStrictEqual(Object.keys(layer(hall, 'Colliders')).sort(), solid.sort());
    });

    test('himeji keep: the lookout is four windows over the castle town (#520)', () => {
        assert.strictEqual(lookout.name, 'Lookout · Himeji');
        assert.ok(lookout.interior === true && lookout.daylight === true && lookout.shopEnabled === false && !('shopMenu' in lookout));
        assert.deepStrictEqual(lookout.npcs, []);
        assert.deepStrictEqual(lookout.boundary, [[6, 3], [14, 3], [14, 8], [9, 8], [9, 9], [8, 9], [8, 8], [6, 8]]);
        assert.deepStrictEqual(lookout.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[8, 8, KEY, 8, 5, true]]);
        assert.deepStrictEqual(named(lookout, 'Collidables'), [['6,3', h('window-1')], ['8,3', h('window-2')],
            ['10,3', h('window-3')], ['12,3', h('window-4')]].sort());
        assert.deepStrictEqual(named(lookout, 'Over Floor'), [['8,8', h('stair-down')]]);
        assert.deepStrictEqual([named(lookout, 'Other'), named(lookout, 'Tops')], [[], []]);
        assert.deepStrictEqual(named(lookout, 'Floor').filter(([, k]) => k !== VOID), boards([6, 13], [5, 7], 6, '8,8'));
        assert.deepStrictEqual(Object.keys(layer(lookout, 'Colliders')).sort(), cells(6, 13, 3, 4).sort());
        for (const r of [hall, lookout]) {
            assert.ok(!('deck' in r), `${r.name} is not a deck`);
            for (const l of r.layers) {
                if (l.name === 'Colliders') continue;
                for (const [xy, t] of Object.entries(l.tiles)) {
                    const k = name(t);
                    assert.ok(k === VOID || k.startsWith('izakaya-in-floor-') || k === 'lobby-mat_0_0' || k.startsWith('himeji-keep-in-'), `${r.name} ${l.name} ${xy}: ${k}`);
                }
            }
        }
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === KEY || k === UP) continue;
            assert.ok(!r.layers.some((l) => Object.values(l.tiles).some((t) => name(t).startsWith('himeji-keep-in-'))), k);
        }
    });

    test('himeji keep: walked in from Honmaru, up the stair and back, and a held key never rides back (#520)', () => {
        const { world } = worldWith(false);
        const at = () => [world.here().room, world.here().x, world.here().y];
        for (const x of [13, 14]) {
            world.enter('Himeji', x, 9);
            assert.ok(world.step('n').moved);
            assert.deepStrictEqual(at(), ['Himeji', x, 8]);
            const inn = world.step('n');
            assert.strictEqual(inn.transported && inn.transported.to, KEY, 'in through the gate');
            assert.deepStrictEqual(at(), [KEY, 9, 9]);
            const out = world.step('s');
            assert.strictEqual(out.transported && out.transported.to, 'Himeji', 'out by the mat');
            assert.deepStrictEqual(at(), ['Himeji', 13, 8]);
            const on = world.step('s');
            assert.ok(on.moved && !on.transported);
            assert.deepStrictEqual(at(), ['Himeji', 13, 9]);
        }

        world.enter(KEY, 9, 9);
        for (let i = 0; i < 2; i++) assert.ok(world.step('n').moved, 'up the hall');
        assert.deepStrictEqual(at(), [KEY, 9, 7]);
        const model = world.step('n');
        assert.ok(!model.moved && model.interaction && model.interaction.kind === 'himeji-model', 'a held key stops at the model');

        world.enter(KEY, 8, 5);
        const up = world.step('n');
        assert.strictEqual(up.transported && up.transported.to, UP, 'up the stair');
        assert.deepStrictEqual(at(), [UP, 8, 7]);
        for (let i = 0; i < 2; i++) { const r = world.step('n'); assert.ok(r.moved && !r.transported); }
        assert.deepStrictEqual(at(), [UP, 8, 5]);
        const view = world.step('n');
        assert.ok(!view.moved && view.interaction && view.interaction.kind === 'himeji-view', 'a held key stops at a window');

        world.enter(UP, 8, 7);
        const down = world.step('s');
        assert.strictEqual(down.transported && down.transported.to, KEY, 'down the hatch');
        assert.deepStrictEqual(at(), [KEY, 8, 5]);
        for (let i = 0; i < 4; i++) {
            const r = world.step('s');
            assert.ok(r.moved && !r.transported, `down the hall, step ${i + 1}`);
        }
        assert.deepStrictEqual(at(), [KEY, 8, 9]);
        assert.ok(!world.step('s').moved, 'the hall\'s front edge');

        for (const [x, y, dir, kind] of [[7, 6, 'w', 'himeji-armour'], [11, 6, 'e', 'himeji-armour'],
            [5, 5, 'n', 'himeji-rack'], [13, 5, 'n', 'himeji-rack']]) {
            world.enter(KEY, x, y);
            const bump = world.step(dir);
            assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${x},${y} ${dir}: ${kind}`);
        }
        for (const k of [KEY, UP]) { assert.strictEqual(JSON.stringify(world.lint(k).errors), '{}', k); }
    });

    test('himeji keep: four things say a line, nothing is a till or the job (#520)', () => {
        const I = interactions(), venues = game('Shop.VENUES');
        const want = { 'wall-rack': 'himeji-rack', armour: 'himeji-armour', model: 'himeji-model',
            'window-1': 'himeji-view', 'window-2': 'himeji-view', 'window-3': 'himeji-view', 'window-4': 'himeji-view' };
        for (const [k, kind] of Object.entries(want)) {
            for (const v of [undefined, venues]) {
                const hit = I.match(h(k), hall, v);
                assert.ok(hit && hit.kind === kind && hit.group === 'flavour' && hit.footprint === true, k);
                assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length >= 1 && hit.say.length <= 100, hit.say);
            }
        }
        for (const k of ['wall', 'stair-up', 'stair-down']) {
            assert.strictEqual(I.match(h(k), hall), null, k);
            assert.strictEqual(I.match(h(k), hall, venues), null, k);
        }
        for (const r of [hall, lookout]) {
            for (const l of ['Collidables', 'Over Floor']) {
                for (const [, k] of named(r, l)) {
                    const hit = I.match(k, r, venues);
                    assert.ok(!hit || (hit.group !== 'shop' && hit.group !== 'career'), `${r.name}: ${k} is ${hit && hit.group}`);
                }
            }
        }
    });

    test('himeji keep: its ten sprites are drawn in the house look\'s colours (#520)', () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, cells tall, colours at least, at most]
        const SPRITES = { wall: [1, 2, 6, 16], 'wall-rack': [2, 2, 8, 24], 'stair-up': [1, 2, 6, 16], 'stair-down': [1, 1, 5, 16],
            armour: [1, 2, 8, 16], model: [1, 2, 8, 16], 'window-1': [2, 2, 8, 24], 'window-2': [2, 2, 8, 24],
            'window-3': [2, 2, 8, 24], 'window-4': [2, 2, 8, 24] };
        const FREE = ['armour', 'model'];
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('himeji-keep-in-')).sort(),
            Object.keys(SPRITES).map(h).sort());
        const decoded = {};
        for (const [what, [cw, ch, least, most]] of Object.entries(SPRITES)) {
            const key = h(what);
            const im = decoded[what] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `himeji-keep-in-${what}`);
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            const seen = new Map();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                assert.ok(PALETTE.has(c) && c !== 'f3d890', `${key}: ${c} is not a house-look tone, or is lit yellow`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
                if (!FREE.includes(what)) continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (!FREE.includes(what)) assert.strictEqual(opaque, im.width * im.height, `${key} fills its cells`);
            assert.ok(seen.size >= least && seen.size <= most, `${key}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
        // the wall, the rack and the stair join: the same beam and plaster over half-size rows 0..23 of a cell
        const top = (what) => {
            const im = decoded[what], out = [];
            for (let y = 0; y < 48; y++) out.push(im.data.slice(y * im.width * 4, (y * im.width + 64) * 4).toString('hex'));
            return out.join();
        };
        assert.strictEqual(top('wall-rack'), top('wall'), 'the rack joins the wall');
        assert.strictEqual(top('stair-up'), top('wall'), 'the stair joins the wall');
        const panes = [1, 2, 3, 4].map((n) => decoded[`window-${n}`].data.toString('hex'));
        assert.strictEqual(new Set(panes).size, 4, 'the four panes are four views');
    });
};
