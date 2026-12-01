// Kyu-Karuizawa Ginza's three shops (issue #562): the bakery, the jam and souvenir shop and the cocktail lounge each
// open into the inside of their own front (tools/generate_houses.py BOULANGERIE, JAMSHOP, LOUNGE, built by build_shop;
// art in tools/generate_karuizawa_art.py): their own wall, floor, counter (the till) and furniture, things that say a
// line, and in the lounge two armchairs that are seats, two stools, and a fire and lanterns that glow at night.
module.exports = (helpers) => {
    const { test, assert, fs, path, vm, GV2, game, load, worldWith } = helpers;
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    const k = (n) => `karuizawa-${n}_0_0`;
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };
    const wall = cells(6, 12, 3, 4);
    // each room: key, door x, name, list, front, layout, staff [name, sprite, cell], what stands where, what is solid
    const ROOMS = {
        bakery: {
            key: 'ShopKaruizawa_18_32', x: 18, name: 'Bakery · Karuizawa', menu: 'bakery', front: 'karuizawa-shop-bakery', layout: 'boulangerie',
            staff: ['Baker', 'sam', [7, 5]],
            things: [['6,3', k('bakery-in-wall-shelves')], ['9,3', k('bakery-in-wall')], ['10,3', k('bakery-in-wall-oven')],
                ['12,3', k('bakery-in-wall')], ['6,6', k('bakery-in-counter')], ['10,7', k('bakery-in-breads')], ['6,9', k('bakery-in-trays')]],
            tops: [],
            floor: () => k('bakery-in-floor'),
            solid: [...wall, ...cells(6, 8, 5, 6), ...cells(10, 11, 7, 7), '6,9'],
        },
        jam: {
            key: 'ShopKaruizawa_22_32', x: 22, name: 'Souvenirs · Karuizawa', menu: 'souvenirs', front: 'karuizawa-shop-jam', layout: 'jamshop',
            staff: ['Shopkeeper', 'khoi', [11, 6]],
            things: [...[6, 8, 10, 12].map((x) => [`${x},3`, k('jam-in-wall-a')]), ...[7, 9, 11].map((x) => [`${x},3`, k('jam-in-wall-b')]),
                ['7,6', k('jam-in-table')], ['10,7', k('jam-in-counter')], ['6,8', k('jam-in-postcards')], ['12,9', k('jam-in-apples')]],
            tops: [],
            floor: () => 'home-wood-floor_0_0',
            solid: [...wall, ...cells(7, 8, 6, 6), ...cells(10, 11, 7, 7), '6,9', '12,9'],
        },
        lounge: {
            key: 'ShopKaruizawa_26_32', x: 26, name: 'Lounge · Karuizawa', menu: 'lounge', front: 'karuizawa-shop-lounge', layout: 'lounge',
            staff: ['Bartender', 'xander', [11, 5]],
            things: [['6,3', k('lounge-in-wall-fireplace')], ['9,3', k('lounge-in-wall')], ['10,3', k('lounge-in-wall-backbar')],
                ['6,6', k('lounge-in-armchair')], ['8,6', k('lounge-in-armchair')], ['7,6', k('lounge-in-table')],
                ['10,6', k('lounge-in-counter')], ['10,7', 'whisky-in-stool_0_0'], ['11,7', 'whisky-in-stool_0_0'],
                ['6,9', 'whisky-in-cask_0_0'], ['12,9', 'whisky-in-cask_0_0']],
            tops: [['10,4', k('lounge-in-lantern')], ['12,4', k('lounge-in-lantern')]],
            floor: (x, y) => (x <= 8 && y <= 7 ? k('lounge-in-rug') : `izakaya-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`),
            solid: [...wall, ...cells(10, 12, 5, 6), ...cells(6, 8, 6, 6), ...cells(10, 11, 7, 7), '6,9', '12,9'],
        },
    };
    const room = (r) => cfg.rooms[r.key];

    test('karuizawa shops: each front has a layout of its own, built by build_shop (#562)', () => {
        const fronts = read('tools/shopfronts.py'), houses = read('tools/generate_houses.py');
        for (const r of Object.values(ROOMS)) {
            assert.ok(fronts.includes(`'${r.front}': dict(interior='${r.layout}'),`), r.front);
            assert.ok(new RegExp(`'${r.layout}': [A-Z]+`).test(houses.slice(houses.indexOf('SHOP_LAYOUTS = {'))), r.layout);
            assert.ok(!new RegExp(`SHOP_BUILDERS = \\{[^}]*'${r.layout}'`).test(houses), `${r.layout}: build_shop builds it`);
        }
    });

    test('karuizawa shops: the three rooms, their walls, furniture, floors, solid cells and staff (#562)', () => {
        for (const [what, r] of Object.entries(ROOMS)) {
            const rm = room(r);
            assert.ok(rm, r.key);
            assert.strictEqual(rm.name, r.name);
            assert.ok(rm.interior === true && rm.shopEnabled === false && rm.shopMenu === r.menu, what);
            assert.deepStrictEqual(rm.shop, { host: 'Karuizawa', door: [r.x, 32], type: r.menu });
            assert.deepStrictEqual(rm.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
            assert.deepStrictEqual(rm.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
                [[9, 10, 'Karuizawa', r.x, 33, true]]);
            assert.deepStrictEqual(named(rm, 'Collidables'), [...r.things].sort(), `${what}: Collidables`);
            assert.deepStrictEqual(named(rm, 'Tops'), [...r.tops].sort(), `${what}: Tops`);
            assert.deepStrictEqual(named(rm, 'Other'), [], `${what}: Other`);
            assert.deepStrictEqual(named(rm, 'Over Floor'), [['9,10', 'lobby-mat_0_0']], `${what}: Over Floor`);
            const floor = named(rm, 'Floor').filter(([, t]) => t !== 'office-void-autotile_center');
            assert.deepStrictEqual(floor, [...cells(6, 12, 5, 9), '9,10'].map((xy) => [xy, r.floor(...xy.split(',').map(Number))]).sort(), `${what}: Floor`);
            assert.deepStrictEqual(Object.keys(layer(rm, 'Colliders')).sort(), [...r.solid].sort(), `${what}: Colliders`);
            assert.ok(!Object.values(rm.layers).some((l) => Object.values(l.tiles).some((t) => name(t).startsWith('office-') && name(t) !== 'office-void-autotile_center')),
                `${what}: something of the plain shop floor is left`);
            const [who, sprite, [sx, sy]] = r.staff;
            assert.deepStrictEqual(rm.npcs.map((n) => [n.name, n.sprite, n.gridX, n.gridY, n.tends, n.staff, n.stationary]),
                [[who, `${sprite}_front`, sx, sy, [sx, sy + 1], true, true]], what);
            assert.strictEqual(rm.lanternLight === true, what === 'lounge', `${what}: lanternLight`);
        }
    });

    test('karuizawa shops: the counters open their lists, the rest say a line or nothing, the armchair and stools are seats (#562)', () => {
        const I = interactions(), venues = game('Shop.VENUES');
        for (const [what, r] of Object.entries(ROOMS)) {
            const counter = k(`${what}-in-counter`);
            assert.deepStrictEqual({ ...I.match(counter, room(r), venues) }, { kind: r.menu, group: 'shop', footprint: true }, counter);
            assert.strictEqual(I.match(counter, cfg.rooms.Karuizawa, venues), null, `${counter}: only where there is a list`);
        }
        const lines = {
            'bakery-in-wall-oven': 'bakery-oven', 'bakery-in-breads': 'bakery-breads', 'bakery-in-trays': 'bakery-trays',
            'jam-in-wall-a': 'jam-shelves', 'jam-in-wall-b': 'jam-shelves', 'jam-in-table': 'jam-tasting', 'jam-in-apples': 'jam-apples',
            'jam-in-postcards': 'jam-postcards', 'lounge-in-wall-fireplace': 'lounge-fire', 'lounge-in-table': 'lounge-table',
        };
        const says = new Set();
        for (const [n, kind] of Object.entries(lines)) {
            const hit = I.match(k(n), room(ROOMS[n.split('-')[0]]), venues);
            assert.ok(hit && hit.kind === kind && hit.group === 'flavour' && hit.footprint === true, n);
            assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length >= 1 && hit.say.length <= 100, hit.say);
            says.add(hit.kind);
        }
        assert.strictEqual(says.size, 9, 'nine lines');
        for (const n of ['bakery-in-wall', 'bakery-in-wall-shelves', 'bakery-in-floor', 'lounge-in-wall', 'lounge-in-wall-backbar',
            'lounge-in-rug', 'lounge-in-lantern', 'lounge-in-armchair']) {
            assert.strictEqual(I.match(k(n), room(ROOMS[n.split('-')[0]]), venues), null, n);
        }
        const chair = game('Seats').match(k('lounge-in-armchair'));
        assert.deepStrictEqual([chair.kind, chair.pose.face], ['armchair', 'down']);
        const lounge = room(ROOMS.lounge), solid = layer(lounge, 'Colliders');
        for (const [xy, n] of named(lounge, 'Collidables')) {
            const [x, y] = xy.split(',').map(Number);
            if (n === 'whisky-in-stool_0_0') {
                assert.ok(name(layer(lounge, 'Collidables')[`10,${y - 1}`]) === k('lounge-in-counter') && x >= 10 && x <= 12, `${xy}: the bar above it`);
                assert.ok(!(`${x},${y + 1}` in solid), `${xy}: free floor below it`);
            } else if (n === k('lounge-in-armchair')) {
                for (const yy of [y - 1, y + 1]) assert.ok(!(`${x},${yy}` in solid), `${xy}: free floor at ${x},${yy}`);
            }
        }
    });

    test('karuizawa shops: walked in from the street, every free cell is reached, each counter sells and the lounge sells from a stool (#562)', () => {
        const { world } = worldWith(false);
        for (const [what, r] of Object.entries(ROOMS)) {
            const rm = room(r);
            world.enter('Karuizawa', r.x, 33);
            const inn = world.step('n');
            assert.strictEqual(inn.transported && inn.transported.to, r.key, `${what}: the door does not open`);
            const floor = layer(rm, 'Floor'), solid = layer(rm, 'Colliders');
            const taken = new Set(rm.npcs.map((n) => `${n.gridX},${n.gridY}`));
            const free = cells(6, 12, 5, 9).filter((c) => !(c in solid) && !taken.has(c) && floor[c] !== undefined);
            const reached = world.reachable();
            for (const c of free) assert.ok(reached.has(c), `${what}: ${c} cannot be walked to`);
            // a bump from below on the counter's first cell is its list, said by whoever tends it
            const [cx, cy] = named(rm, 'Collidables').find(([, n]) => n === k(`${what}-in-counter`))[0].split(',').map(Number);
            const below = [cx, cy + 1];
            if (what !== 'lounge') {
                const steps = world.path(...below);
                assert.ok(steps, `${what}: no way to the counter`);
                for (const s of steps) world.step(s);
                const hit = world.step('n').interaction;
                assert.strictEqual(hit && `${hit.group}/${hit.kind}`, `shop/${r.menu}`, `${what}: the counter`);
                assert.ok(hit.staff && hit.staff.name === r.staff[0], `${what}: ${r.staff[0]} tends it`);
            } else {
                // in the lounge: up onto a stool, then north is the bar
                for (const s of world.path(10, 8)) world.step(s);
                const sit = world.step('n');
                assert.ok(sit.moved && sit.seat, 'onto the stool');
                const hit = world.step('n').interaction;
                assert.strictEqual(hit && `${hit.group}/${hit.kind}`, 'shop/lounge', 'the bar, from a stool');
                // and the bar's east end is stood at
                world.enter(r.key, 12, 7);
                const end = world.step('n').interaction;
                assert.strictEqual(end && `${end.group}/${end.kind}`, 'shop/lounge', 'the bar, from its east end');
            }
            // and out again by the mat onto the street
            world.enter(r.key, 9, 9);
            const out = world.step('s');
            assert.strictEqual(out.transported && out.transported.to, 'Karuizawa', `${what}: the way out`);
            assert.deepStrictEqual([world.here().x, world.here().y], [r.x, 33]);
        }
    });

    test('karuizawa shops: at night only the lounge dims, and its fire, lanterns and back-bar glow (#562)', () => {
        for (const [n, file] of [['DayNight', 'DayNight.js'], ['Glows', 'utils/Glows.js']]) {
            if (game(`typeof ${n}`) === 'undefined') load(file);
        }
        const DN = game('DayNight'), G = game('Glows');
        assert.deepStrictEqual(plain(DN.gradeFor(room(ROOMS.lounge), 'night')), plain(DN.LANTERN_NIGHT));
        assert.strictEqual(DN.gradeFor(room(ROOMS.lounge), 'day'), null);
        for (const r of [ROOMS.bakery, ROOMS.jam]) assert.strictEqual(DN.gradeFor(room(r), 'night'), null, r.key);
        for (const n of ['lounge-in-wall-fireplace', 'lounge-in-lantern', 'lounge-in-wall-backbar']) {
            const spots = G.spotsFor(k(n), cfg.spriteMetadata[k(n)]);
            assert.strictEqual(spots.length, 1, n);
            assert.ok(Number.isInteger(spots[0].color) && spots[0].r <= 2.5, n);
        }
    });

    test("karuizawa shops: the 21 sprites are drawn in the GuttyKreum sheets' colours, filled or inked (#562)", () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
        const known = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) known.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        // key: [cells wide, cells tall, fills its cells]
        const SPRITES = {
            'bakery-in-floor': [1, 1, true], 'bakery-in-wall': [1, 2, true], 'bakery-in-wall-shelves': [3, 2, true],
            'bakery-in-wall-oven': [2, 2, true], 'bakery-in-counter': [3, 1], 'bakery-in-breads': [2, 1], 'bakery-in-trays': [1, 1],
            'jam-in-wall-a': [1, 2, true], 'jam-in-wall-b': [1, 2, true], 'jam-in-counter': [2, 1], 'jam-in-table': [2, 1],
            'jam-in-apples': [1, 1], 'jam-in-postcards': [1, 2],
            'lounge-in-wall': [1, 2, true], 'lounge-in-wall-fireplace': [3, 2, true], 'lounge-in-wall-backbar': [3, 2, true],
            'lounge-in-counter': [3, 1], 'lounge-in-armchair': [1, 1], 'lounge-in-table': [1, 1], 'lounge-in-rug': [1, 1, true],
            'lounge-in-lantern': [1, 2],
        };
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((s) => /^karuizawa-(bakery|jam|lounge)-in-/.test(s)).sort(),
            Object.keys(SPRITES).map(k).sort());
        for (const [n, [cw, ch, fill]] of Object.entries(SPRITES)) {
            const key = k(n), meta = cfg.spriteMetadata[key];
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual([meta.frameCount, meta.anchorX, meta.anchorY], [1, 1 / (2 * cw), 1 / (2 * ch)], key);
            assert.strictEqual(cfg.tileNames[key], `karuizawa-${n}`);
            const at = (x, y) => (y * im.width + x) * 4;
            const seen = new Map();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const i = at(x, y), a = im.data[i + 3];
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                assert.strictEqual(im.data.readUInt32BE(i), im.data.readUInt32BE(at(x & ~1, y & ~1)), `${key} ${x},${y}: not pixel-doubled`);
                if (fill) assert.strictEqual(a, 255, `${key} ${x},${y}: clear in a fill`);
                if (!a) continue;
                const c = hex(im.data, i);
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
                if (fill) continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && im.data[at(nx, ny) + 3] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            assert.ok(seen.size <= 32, `${key}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) * 2 <= opaque, `${key}: one colour over half of it`);
            for (const c of ['f6dc8c', 'fff4d6', 'f9c22e', 'f0a843', 'ffd27a']) assert.ok(!seen.has(c), `${key} is lit: ${c}`);
        }
    });
};
