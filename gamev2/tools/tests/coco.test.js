// CoCo Ichibanya in Osaka (issue #376): tools/generate_coco.py, tools/generate_coco_art.py,
// Shop.VENUES.curry. The checks it shares with the pub and the distillery are tools/tests/interiors.js.
module.exports = (helpers) => {
    const { test, assert, fs, path, GV2, game } = helpers;
    const HOST = 'Osaka', KEY = 'CocoOsaka1', NAME = 'CoCo Ichi · Osaka';
    const I = require('./interiors')(helpers, { HOST, KEY, NAME, MARK: 'coco', SPRITE: 'coco-ichibanya_0_0', DOORS: [[1, 3]], PREFIX: 'coco-in-', BEHIND: 0 });
    const { cfg, tiles, plain, K } = I;
    const keyAt = (c, room, layer, x, y) => {
        const id = tiles(room, layer)[K(x, y)];
        return id === undefined ? null : (typeof id === 'number' ? c.tilePalette[id] : id);
    };

    test('CoCo Ichibanya stands in Osaka\'s station row east of the arch, its door open into CocoOsaka1 and the rest of it shut (#376)', () => {
        const c = cfg(), host = c.rooms[HOST], solid = tiles(host, 'Colliders');
        const { doors, mats } = I.doorsOpen(c);
        assert.deepStrictEqual(I.outside(c).sprite, [30, 6]);
        assert.deepStrictEqual(doors, [[31, 9]]);
        assert.strictEqual(mats.length, 2, 'a doorway two cells wide');
        for (let x = 30; x <= 32; x++) for (let y = 6; y <= 9; y++) assert.strictEqual(K(x, y) in solid, !(x === 31 && y === 9), `${x},${y}`);
        // its back is the station row's fence there: the fence stops either side of it, and closes at 29 and 33
        assert.deepStrictEqual([30, 31, 32].map((x) => keyAt(c, host, 'Collidables', x, 6)), ['coco-ichibanya_0_0', null, null]);
        for (const x of [29, 33]) assert.ok(/fence/.test(keyAt(c, host, 'Collidables', x, 6) || ''), `the fence at ${x},6`);
        // nobody is put on the door or in front of it on any date
        const cells = [K(31, 9), K(31, 10)];
        const inWay = host.npcs.flatMap((n) => [['base', n], ...Object.entries(n.states || {})]
            .filter(([, s]) => cells.includes(K(s.gridX, s.gridY))).map(([date]) => `${n.name} ${date}`));
        assert.deepStrictEqual(inWay, []);
        const room = c.rooms[KEY];
        assert.deepStrictEqual([room.interior, room.shopEnabled, room.shopMenu, !!room.lanternLight, room.worldWidth / 64, room.worldHeight / 64],
            [true, false, 'curry', false, 20, 15]);
        assert.deepStrictEqual(Object.keys(c.rooms).filter((k) => /^Coco/.test(k)), [KEY]);
    });

    test('the room is "CoCo Ichi · Osaka": its short form counts down on a phone, and the map says it is in Osaka (#376)', () => {
        const c = cfg();
        assert.strictEqual(c.rooms[KEY].name, NAME);
        assert.ok(!Object.entries(c.rooms).some(([k, r]) => k !== KEY && r.name === NAME));
        const brief = game('hudBrief')(NAME.replace(' · ', ' | '));
        assert.strictEqual(brief, 'CoCo Ichi');
        assert.ok(brief.length <= 11);
    });

    test('CoCo Ichibanya is a counter you sit at: a stool on every counter cell, no counter cell with floor in front, two tables for four (#376)', () => {
        const c = cfg(), room = c.rooms[KEY], solid = tiles(room, 'Colliders');
        const counters = I.at(room, c, 'counter').sort((a, b) => a[0] - b[0]);
        assert.deepStrictEqual(counters, [[6, 3], [8, 3], [10, 3], [12, 3]]);
        const stool = (x, y) => keyAt(c, room, 'Collidables', x, y) === 'izakaya-stool_0_0';
        for (let x = 6; x <= 13; x++) {
            assert.ok(K(x, 3) in solid, `counter ${x},3`);
            assert.ok(stool(x, 4) && K(x, 4) in solid, `a stool in front of ${x},3`);
            assert.ok(!(K(x, 5) in solid), `floor behind the stool at ${x},4`);
            // the counter's other sides are the wall and the side walls, never free floor
            for (const [nx, ny] of [[x, 2], [x - 1, 3], [x + 1, 3]]) assert.ok(K(nx, ny) in solid || !I.floor(room).some(([fx, fy]) => fx === nx && fy === ny), `${nx},${ny} beside the counter`);
        }
        const tables = I.at(room, c, 'table').sort((a, b) => a[0] - b[0]);
        assert.deepStrictEqual(tables, [[7, 7], [11, 7]]);
        for (const [tx, ty] of tables) for (const x of [tx, tx + 1]) {
            assert.ok(K(x, ty) in solid);
            assert.ok(stool(x, ty - 1) && stool(x, ty + 1), `stools north and south of ${x},${ty}`);
        }
        // the back wall: the menu, then the kitchen pass
        assert.deepStrictEqual([I.one(room, c, 'wall-menu'), I.one(room, c, 'wall-pass')], [[7, 1], [9, 1]]);
        // the floor is the room's own tiles, and every free cell can be walked to
        const floor = tiles(room, 'Floor');
        for (const [x, y] of I.floor(room).filter(([, y]) => y >= 3)) assert.ok(/^coco-in-floor-[ab]_/.test(c.tilePalette[floor[K(x, y)]]), `floor ${x},${y}`);
        const { seen, open } = I.reach(c);
        assert.deepStrictEqual([...open].filter((k) => !(k in solid) && !seen.has(k)), []);
        const used = new Set(room.layers.flatMap((l) => Object.values(l.tiles)).map((id) => c.tilePalette[id]));
        assert.ok(![...used].some((k) => /bin/.test(k)), 'no bins');
    });

    test('you walk in off Osaka\'s station row, sit at the counter, order a curry and walk out again (#376)', () => {
        const { world, config } = helpers.worldWith(false);
        world.enter(HOST, 31, 11);
        assert.ok(!world.step('n').transported, 'up to the door');
        const inn = world.step('n');
        assert.strictEqual(inn.transported && inn.transported.to, KEY);
        const start = world.here();
        assert.deepStrictEqual([start.x, start.y], [9, 9]);
        // the counter is the one thing to bump, and the only way to it is from a stool
        assert.deepStrictEqual(plain(world.interactions().map((i) => i.kind)), Array(4).fill('curry'), 'four lengths of counter');
        for (const dir of world.path(9, 5)) world.step(dir);
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 5]);
        const sit = world.step('n');
        assert.ok(sit.moved && sit.seat && sit.seat.kind === 'stool', 'onto the stool');
        const bump = world.step('n');
        assert.deepStrictEqual(plain([bump.moved, bump.interaction.kind, bump.interaction.group]), [false, 'curry', 'shop']);
        assert.ok(/^Cook says a line; opens the COCO ICHIBANYA shop: Katsu Curry ¥1,?050, Cheese Curry ¥900, Level 6 Curry ¥950$/.test(world.describe(bump.interaction)), world.describe(bump.interaction));
        // off the stool and out by the mat: back in front of the door
        assert.ok(world.step('s').moved);
        for (const dir of world.path(start.x, start.y)) world.step(dir);
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, HOST);
        assert.deepStrictEqual([world.here().x, world.here().y], [31, 10]);
        const lint = world.lint(KEY), town = world.lint(HOST);
        assert.deepStrictEqual(plain([lint.errors, lint.warns, town.errors]), [{}, {}, {}], 'lint');
        assert.ok(config.rooms[KEY]);
    });

    test('the counter is the curry venue; nothing else in the room opens anything (#376)', () => {
        const Rules = game('Interactions');
        const room = { interior: true, shopEnabled: false, shopMenu: 'curry' };
        const hit = (key) => plain(Rules.match(key, room, game('Shop.VENUES')));
        assert.deepStrictEqual(hit('coco-in-counter_0_0'), { kind: 'curry', group: 'shop', footprint: true });
        for (const piece of ['table', 'wall', 'wall-menu', 'wall-pass', 'floor-a', 'floor-b']) assert.strictEqual(hit(`coco-in-${piece}_0_0`), null, piece);
        assert.strictEqual(hit('coco-ichibanya_0_0'), null);
        const c = cfg();
        assert.strictEqual(game('Shop.titleFor')('curry', c.rooms[KEY]), 'COCO ICHIBANYA');
        assert.strictEqual(game('Stamps').placeFor('curry', KEY, c.rooms[KEY]), null);
    });

    test('the CoCo generator and its art tool are checked, own the door through roomgen, and rebuild the same room from a sealed front (#376)', () => {
        I.plumbing({ generator: 'generate_coco', art: 'generate_coco_art', sprites: 7, after: 'izakaya-stool_0_0',
            owned: "COCO_PREFIX: ('coco', COCO_DOORS)", table: "COCO_DOORS = {'coco-ichibanya_0_0': [(1, 3)]}" });
        assert.ok(/rg\.COCO_DOORS/.test(I.tool('generate_coco.py')), 'the generator has no door sprites of its own');
        assert.ok(!/CocoOsaka|coco-in-|COCO_DOORS/.test(I.tool('generate_osaka.py')), 'the town generator knows nothing of the door');
        const prefabs = I.tool('make_prefabs.py');
        assert.ok(/'coco-ichibanya': dict\(w=3, h=4/.test(prefabs), 'the prefab is solid to its roof, not building()');
    });

    test('CoCo Ichibanya\'s front and kit are drawn in the house look: their sizes, doubled pixels, sheet colours only (#376)', () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
        const sheets = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheets.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        const SIZES = { 'coco-ichibanya': [3, 4], 'coco-in-floor-a': [1, 1], 'coco-in-floor-b': [1, 1], 'coco-in-wall': [1, 2],
            'coco-in-wall-menu': [2, 2], 'coco-in-wall-pass': [4, 2], 'coco-in-counter': [2, 1], 'coco-in-table': [2, 1] };
        const c = cfg();
        for (const [name, [cw, ch]] of Object.entries(SIZES)) {
            const key = `${name}_0_0`;
            const { width: w, height: h, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([w, h], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(I.size(c, key), [cw, ch], `${key}: its anchor`);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const v = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === v), `${key}: (${x},${y}) is not a 2x2 block`);
            }
            const colours = new Set();
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: alpha ${data[i + 3]}`);
                if (data[i + 3] === 255) colours.add(hex(data, i));
            }
            assert.deepStrictEqual([...colours].filter((col) => !sheets.has(col)), [], `${key}: colours in no GuttyKreum sheet`);
        }
        const check = I.tool('check_generators.py');
        assert.ok(check.indexOf("'generate_coco_art'") < check.indexOf('ART_TOOLS += [WORLDMAP]'), 'before the world map');
    });
};
