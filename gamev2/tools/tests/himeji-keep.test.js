// Himeji Castle's keep (issue #520): a timber gate in the keep's stone base at Himeji (13,7) and (14,7) opens into a hall of
// its own (tools/generate_houses.py HIMEJI_KEEP, built by build_keep): dark timber under white plaster,
// weapon racks on the wall, two suits of armour and a model of the keep, and a stair in the back wall walked up
// to the lookout in the same room (#556), four windows over the castle town. All `himeji-keep-in-*` art from
// tools/generate_house_art.py in the house look. Nothing is sold. The room is found by its `shop` marker, never
// by its key.
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith, require }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const found = Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Himeji' && r.shop.door);
    const [KEY, hall] = found[0] || [];
    const VOID = 'office-void-autotile_center';
    const h = (k) => `himeji-keep-in-${k}_0_0`;
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    // the checker from the floor's first column; rows 5 and 11 have the same parity, and y - 5 is never negative
    const boards = (xys) => xys.map((xy) => {
        const [x, y] = xy.split(',').map(Number);
        return [xy, `izakaya-in-floor-${'ab'[(x - 5 + y - 5) % 2]}_0_0`];
    });
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };

    test('himeji keep: a gate in its base, both door cells under the main keep (#520)', () => {
        assert.strictEqual(found.length, 1, 'one room behind a door in Himeji, the keep');
        assert.deepStrictEqual(Object.keys(cfg.rooms).filter((k) => cfg.rooms[k].shop && cfg.rooms[k].shop.of === KEY), [],
            'no room up from it: the lookout is in the same room (#556)');
        assert.ok(read('tools/shopfronts.py').includes("'himeji-keep': dict(interior='himeji-keep'),"));
        assert.ok(/SHOP_BUILDERS = \{[^}]*'himeji-keep': build_keep/.test(read('tools/generate_houses.py')), 'one room of its own');
        const town = cfg.rooms.Himeji, solid = layer(town, 'Colliders');
        for (const xy of ['13,7', '14,7', '13,8', '14,8']) assert.ok(!(xy in solid), `${xy} is open`);
        const doors = town.transporters.filter((t) => t.targetRoom === KEY);
        assert.deepStrictEqual(doors.map((t) => [t.gridX, t.gridY, t.targetX, t.targetY, t.hidden]),
            [[13, 7, 9, 15, true], [14, 7, 9, 15, true]], 'both gate cells enter at the same mat');
        assert.deepStrictEqual(hall.shop, { host: 'Himeji', door: [13, 7], doors: [[13, 7], [14, 7]], type: 'himeji-keep' });
        assert.ok(!Object.values(cfg.rooms).some((r) => r.name === 'Lookout · Himeji'), 'no lookout room of its own');
        // Damian stands west of both approaches on his visit to the keep.
        const damian = town.npcs.find((n) => n.name === 'Damian').states['2025-11-13'];
        assert.ok(damian.present);
        assert.deepStrictEqual([damian.gridX, damian.gridY], [12, 8]);
    });

    test('himeji keep: one room - the hall, and over its back wall the lookout up the stair (#520, #556)', () => {
        assert.strictEqual(hall.name, 'Castle · Himeji');
        assert.deepStrictEqual([hall.worldWidth, hall.worldHeight], [20 * 64, 18 * 64]);
        assert.ok(hall.interior === true && hall.shopEnabled === false && !('shopMenu' in hall), 'nothing is sold');
        assert.ok(!('daylight' in hall) && !('lanternLight' in hall), 'lit at every hour');
        assert.deepStrictEqual(hall.npcs, []);
        assert.deepStrictEqual(hall.boundary, [[5, 3], [14, 3], [14, 8], [9, 8], [9, 9], [14, 9], [14, 16], [10, 16], [10, 17],
            [9, 17], [9, 16], [5, 16], [5, 9], [8, 9], [8, 8], [5, 8]]);
        assert.deepStrictEqual(hall.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 16, 'Himeji', 13, 8, true]], 'one way out, the mat');
        assert.deepStrictEqual(named(hall, 'Collidables'), [['5,9', h('wall-rack')], ['12,9', h('wall-rack')], ['7,9', h('wall')],
            ['9,9', h('wall')], ['10,9', h('wall')], ['11,9', h('wall')], ['6,11', h('armour')], ['12,11', h('armour')],
            ['9,11', h('model')], ['5,3', h('window-1')], ['7,3', h('window-2')], ['9,3', h('wall')], ['10,3', h('window-3')],
            ['12,3', h('window-4')]].sort());
        assert.deepStrictEqual(named(hall, 'Over Floor'), [['8,7', h('stair-down')], ['8,8', h('stair-up')], ['9,16', 'lobby-mat_0_0']]);
        assert.deepStrictEqual([named(hall, 'Other'), named(hall, 'Tops')], [[], []]);
        assert.deepStrictEqual(named(hall, 'Floor').filter(([, k]) => k !== VOID),
            [...boards([...cells(5, 13, 5, 7), ...cells(5, 13, 11, 15), '9,16']), ...cells(5, 13, 8, 8).map((xy) => [xy, h('edge')])].sort());
        const solid = [...cells(5, 13, 3, 4), ...cells(5, 13, 9, 10).filter((xy) => xy !== '8,9' && xy !== '8,10'), '6,12', '9,12', '12,12'];
        assert.strictEqual(solid.length, 37);
        assert.deepStrictEqual(Object.keys(layer(hall, 'Colliders')).sort(), solid.sort());
        assert.ok(!('deck' in hall), 'not a deck');
        for (const l of hall.layers) {
            if (l.name === 'Colliders') continue;
            for (const [xy, t] of Object.entries(l.tiles)) {
                const k = name(t);
                assert.ok(k === VOID || k.startsWith('izakaya-in-floor-') || k === 'lobby-mat_0_0' || k.startsWith('himeji-keep-in-'), `${l.name} ${xy}: ${k}`);
            }
        }
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === KEY) continue;
            assert.ok(!r.layers.some((l) => Object.values(l.tiles).some((t) => name(t).startsWith('himeji-keep-in-'))), k);
        }
    });

    test('himeji keep: walked in from Honmaru, up the stair and down with no fade, and out (#520, #556)', () => {
        const { world } = worldWith(false);
        const at = () => [world.here().room, world.here().x, world.here().y];
        for (const x of [13, 14]) {
            world.enter('Himeji', x, 9);
            assert.ok(world.step('n').moved);
            assert.deepStrictEqual(at(), ['Himeji', x, 8]);
            const inn = world.step('n');
            assert.strictEqual(inn.transported && inn.transported.to, KEY, 'in through the gate');
            assert.deepStrictEqual(at(), [KEY, 9, 15]);
            const out = world.step('s');
            assert.strictEqual(out.transported && out.transported.to, 'Himeji', 'out by the mat');
            assert.deepStrictEqual(at(), ['Himeji', 13, 8]);
            const on = world.step('s');
            assert.ok(on.moved && !on.transported);
            assert.deepStrictEqual(at(), ['Himeji', 13, 9]);
        }

        world.enter(KEY, 9, 15);
        for (let i = 0; i < 2; i++) assert.ok(world.step('n').moved, 'up the hall');
        assert.deepStrictEqual(at(), [KEY, 9, 13]);
        const model = world.step('n');
        assert.ok(!model.moved && model.interaction && model.interaction.kind === 'himeji-model', 'a held key stops at the model');

        // up the stair, through the floor and out of the hatch, onto the lookout: one room, every step walked
        world.enter(KEY, 8, 11);
        for (let y = 10; y >= 5; y--) {
            const r = world.step('n');
            assert.ok(r.moved && !r.transported, `up to 8,${y}`);
            assert.deepStrictEqual(at(), [KEY, 8, y]);
        }
        const view = world.step('n');
        assert.ok(!view.moved && view.interaction && view.interaction.kind === 'himeji-view', 'a held key stops at a window');
        for (let y = 6; y <= 15; y++) {
            const r = world.step('s');
            assert.ok(r.moved && !r.transported, `down to 8,${y}`);
            assert.deepStrictEqual(at(), [KEY, 8, y]);
        }
        assert.ok(!world.step('s').moved, 'the hall\'s front edge');
        // the stair holds you between the wall and the cut edge; the lookout's edge holds you beside the hatch
        for (const [x, y] of [[8, 8], [8, 9]]) {
            for (const d of ['e', 'w']) {
                world.enter(KEY, x, y);
                assert.ok(!world.step(d).moved, `${x},${y} ${d}: off the stair`);
            }
        }
        for (const x of [7, 9]) {
            world.enter(KEY, x, 7);
            assert.ok(!world.step('s').moved, `${x},7 s: off the lookout's edge`);
        }
        world.enter(KEY, 8, 7);
        assert.ok(world.step('s').moved && world.here().y === 8, 'down the hatch onto the stair');

        for (const [x, y, dir, kind] of [[7, 12, 'w', 'himeji-armour'], [11, 12, 'e', 'himeji-armour'],
            [5, 11, 'n', 'himeji-rack'], [13, 11, 'n', 'himeji-rack'], [5, 5, 'n', 'himeji-view'], [13, 5, 'n', 'himeji-view']]) {
            world.enter(KEY, x, y);
            const bump = world.step(dir);
            assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${x},${y} ${dir}: ${kind}`);
        }
        world.enter(KEY, 9, 5);
        const bay = world.step('n');
        assert.ok(!bay.moved && !bay.interaction, 'the plain bay says nothing');
        assert.strictEqual(JSON.stringify(world.lint(KEY).errors), '{}');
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
        for (const k of ['wall', 'stair-up', 'stair-down', 'edge']) {
            assert.strictEqual(I.match(h(k), hall), null, k);
            assert.strictEqual(I.match(h(k), hall, venues), null, k);
        }
        for (const l of ['Collidables', 'Over Floor']) {
            for (const [, k] of named(hall, l)) {
                const hit = I.match(k, hall, venues);
                assert.ok(!hit || (hit.group !== 'shop' && hit.group !== 'career'), `${k} is ${hit && hit.group}`);
            }
        }
    });

    test('himeji keep: its eleven sprites are drawn in the house look\'s colours (#520, #556)', () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, cells tall, colours at least, at most]
        const SPRITES = { wall: [1, 2, 6, 16], 'wall-rack': [2, 2, 8, 24], 'stair-up': [1, 3, 6, 16], edge: [1, 1, 3, 8], 'stair-down': [1, 1, 5, 16],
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
        // the stair's top cell is the lookout floor's cut edge outside the stairwell (half-size columns 4..27)
        const sides = (im) => {
            const out = [];
            for (let y = 0; y < 64; y++) for (const x0 of [0, 56]) out.push(im.data.slice((y * im.width + x0) * 4, (y * im.width + x0 + 8) * 4).toString('hex'));
            return out.join();
        };
        assert.strictEqual(sides(decoded['stair-up']), sides(decoded.edge), 'the stair cuts through the edge');
        const panes = [1, 2, 3, 4].map((n) => decoded[`window-${n}`].data.toString('hex'));
        assert.strictEqual(new Set(panes).size, 4, 'the four panes are four views');
    });
};
