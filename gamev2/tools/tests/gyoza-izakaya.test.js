// Shinsekai's gyoza izakaya in Osaka (issue #471): tools/generate_houses.py's IZAKAYA layout, built by build_shop
// behind the osaka-gyoza-izakaya front (tools/shopfronts.py `interior='izakaya'`): a counter the width of the room
// that is the till (Interactions.js' venue rule, the room's shopMenu 'gyoza'), five izakaya stools at it, and behind
// it a grill, a shelf and a noren, drawn in the house look by tools/generate_house_art.py. The room is found by its
// marker (its door on the front), not its key, which moves as Osaka's other fronts open.
module.exports = ({ test, assert, fs, path, GV2, game, load, worldWith }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.fromEntries(Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]));
    const placed = (r) => new Set(r.layers.filter((l) => l.name !== 'Colliders').flatMap((l) => Object.values(l.tiles).map(name)));
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const VOID = 'office-void-autotile_center';
    const KEYS = Object.keys(cfg.rooms).filter((k) => {
        const s = cfg.rooms[k].shop;
        return s && s.host === 'Osaka' && String(s.door) === '15,37';
    });
    const KEY = KEYS[0], room = cfg.rooms[KEY];
    const COUNTERS = ['gyoza-in-counter-a_0_0', 'gyoza-in-counter-b_0_0'];
    // key: [cells wide, the fewest and the most colours]
    const KIT = {
        'gyoza-in-wall_0_0': [1, 4, 16], 'gyoza-in-menu_0_0': [3, 8, 24], 'gyoza-in-noren_0_0': [2, 8, 24],
        'gyoza-in-grill_0_0': [2, 8, 24], 'gyoza-in-shelf_0_0': [3, 8, 24], 'gyoza-in-counter-a_0_0': [2, 8, 24],
        'gyoza-in-counter-b_0_0': [3, 8, 24],
    };

    test('gyoza izakaya: a counter the width of the room, five stools, a grill and a noren behind it (#471)', () => {
        assert.strictEqual(KEYS.length, 1, 'one room behind the gyoza izakaya\'s door');
        const coll = {};
        for (let x = 6; x <= 12; x++) coll[`${x},4`] = 'gyoza-in-wall_0_0';
        Object.assign(coll, { '6,5': 'gyoza-in-grill_0_0', '8,5': 'gyoza-in-shelf_0_0', '6,6': 'gyoza-in-counter-a_0_0',
            '11,6': 'gyoza-in-counter-a_0_0', '8,6': 'gyoza-in-counter-b_0_0', '12,9': 'osaka-beer-crates_0_0' });
        for (let x = 7; x <= 11; x++) coll[`${x},7`] = 'izakaya-stool_0_0';
        assert.deepStrictEqual(named(room, 'Collidables'), coll);
        assert.deepStrictEqual(named(room, 'Other'), { '8,4': 'gyoza-in-menu_0_0', '11,4': 'gyoza-in-noren_0_0' });
        assert.deepStrictEqual(named(room, 'Tops'), {});
        assert.deepStrictEqual(named(room, 'Over Floor'), { '9,10': 'lobby-mat_0_0' });
        const floor = Object.entries(named(room, 'Floor')).filter(([, k]) => k !== VOID);
        assert.strictEqual(floor.length, 36, 'seven by five and the doorway');
        for (const [xy, k] of floor) {
            const [x, y] = xy.split(',').map(Number);
            assert.strictEqual(k, `izakaya-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`, xy);
        }
        const solid = [];
        for (let y = 4; y <= 6; y++) for (let x = 6; x <= 12; x++) solid.push(`${x},${y}`);
        for (let x = 7; x <= 11; x++) solid.push(`${x},7`);
        solid.push('12,9');
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), solid.sort());
        assert.deepStrictEqual(room.boundary, [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters, [{ gridX: 9, gridY: 10, hidden: true, targetRoom: 'Osaka', targetX: 15, targetY: 38 }]);
        assert.strictEqual(room.name, 'Gyoza izakaya · Osaka');
        assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'gyoza' && !room.lanternLight);
        assert.deepStrictEqual(room.shop, { host: 'Osaka', door: [15, 37], type: 'gyoza' });
        const used = [...placed(room)];
        assert.ok(!used.some((k) => /^(office-|crabshop-|karaoke-in-|omiyage-in-|drugstore-in-|home-)/.test(k) && k !== VOID), used.join(' '));
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k !== KEY) assert.ok(![...placed(r)].some((t) => t.startsWith('gyoza-in-')), `${k} has a gyoza-in sprite`);
        }
        const osaka = cfg.rooms.Osaka;
        assert.ok(!('15,37' in layer(osaka, 'Colliders')), 'the door is open');
        const door = osaka.transporters.filter((t) => t.gridX === 15 && t.gridY === 37);
        assert.deepStrictEqual(door.map((t) => [t.hidden, t.targetRoom, t.targetX, t.targetY]), [[true, KEY, 9, 9]]);
    });

    test('gyoza izakaya: the counter is the till, the stools are seats, and you walk in, sit, order and walk out (#471)', () => {
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const I = game('Interactions'), venues = game('Shop.VENUES'), S = game('Seats');
        const items = Array.from(game('Shop.DEFAULT_ITEMS'));
        for (const k of COUNTERS) {
            assert.deepStrictEqual(plain(I.match(k, room, venues)), { kind: 'gyoza', group: 'shop', footprint: true }, k);
            assert.strictEqual(I.match(k, cfg.rooms.Osaka, venues), null, `${k} in the street`);
        }
        for (const k of placed(room)) if (!COUNTERS.includes(k)) assert.strictEqual(I.match(k, room, venues), null, k);
        assert.strictEqual(S.match('izakaya-stool_0_0').kind, 'stool');
        const solid = (x, y) => `${x},${y}` in layer(room, 'Colliders');
        for (let x = 7; x <= 11; x++) assert.ok(solid(x, 7) && !solid(x, 8), `a seat at ${x},7, free floor below it`);
        assert.deepStrictEqual(items.filter(venues.gyoza.sells).map((i) => i.id).sort(), ['edamame', 'highball', 'karaage', 'nama-beer']);
        assert.strictEqual(game('Shop.titleFor')('gyoza', room), 'GYOZA IZAKAYA');
        assert.ok(!venues.gyoza.buys && !venues.gyoza.grills, 'it buys no fish and grills none');

        const { world } = worldWith(false);
        const at = () => [world.here().room, world.here().x, world.here().y];
        const order = (r, why) => {
            assert.deepStrictEqual(plain([r.moved, r.interaction && r.interaction.kind, r.interaction && r.interaction.group]), [false, 'gyoza', 'shop'], why);
            assert.ok(/^Cook says a line; opens the GYOZA IZAKAYA shop: /.test(world.describe(r.interaction)), world.describe(r.interaction));
        };
        world.enter('Osaka', 15, 38);
        const inn = world.step('n');
        assert.strictEqual(inn.transported && inn.transported.to, KEY);
        assert.deepStrictEqual(at(), [KEY, 9, 9]);
        assert.ok(world.interactions().length && world.interactions().every((i) => i.kind === 'gyoza'), 'only the counter to bump');
        assert.ok(world.step('n').moved);
        assert.deepStrictEqual(at(), [KEY, 9, 8]);
        const sit = world.step('n');
        assert.ok(sit.moved && sit.seat && sit.seat.kind === 'stool', 'onto the stool');
        assert.deepStrictEqual(at(), [KEY, 9, 7]);
        order(world.step('n'), 'from the stool');
        world.enter(KEY, 6, 8);
        assert.ok(world.step('n').moved);
        assert.deepStrictEqual(at(), [KEY, 6, 7]);
        order(world.step('n'), 'on foot at the west end');
        const hop = world.step('e');
        assert.ok(hop.moved && hop.seat && hop.seat.kind === 'stool', 'along onto the end stool');
        assert.deepStrictEqual(at(), [KEY, 7, 7]);
        world.enter(KEY, 9, 9);
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, 'Osaka');
        assert.deepStrictEqual(at(), ['Osaka', 15, 38]);
        const lint = world.lint(KEY);
        assert.deepStrictEqual(plain([lint.errors, lint.warns]), [{}, {}], 'lint');
        assert.deepStrictEqual(plain(world.lint('Osaka').errors), {}, 'Osaka lint');
    });

    test('gyoza izakaya: its seven sprites are in the house look, and the counter is one piece (#471)', () => {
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
        const lit = new Set(['f3d890', 'f2c66a', 'fbe6a4', 'f9c22e', 'f0943a', 'e8623a']);
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('gyoza-in-')).sort(), Object.keys(KIT).sort());
        const read = {};
        for (const [key, [cw, fewest, most]] of Object.entries(KIT)) {
            const im = read[key] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
            const { width: w, height: h, data } = im;
            assert.deepStrictEqual([w, h], [cw * 64, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }, key);
            assert.strictEqual(cfg.tileNames[key], key.replace(/_0_0$/, ''), key);
            assert.ok(cfg.tilePalette.includes(key), `${key} is in the palette`);
            const px = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const v = data.readUInt32BE(px(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(px(x + dx, y + dy)) === v), `${key}: (${x},${y}) is not a 2x2 block`);
            }
            const count = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: a half-clear pixel`);
                if (!data[i + 3]) continue;
                const c = hex(data, i);
                assert.ok(!lit.has(c), `${key}: ${c} is lit yellow`);
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                count.set(c, (count.get(c) || 0) + 1);
                opaque++;
            }
            assert.ok(count.size >= fewest && count.size <= most, `${key}: ${count.size} colours`);
            for (const [c, n] of count) assert.ok(n <= opaque / 2, `${key}: ${c} is over half the sprite`);
            if (key === 'gyoza-in-wall_0_0') {
                assert.strictEqual(opaque, w * h, 'the wall tile fills its cell');
                continue;
            }
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[px(x, y) + 3] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (clear(x, y) || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) continue;
                assert.strictEqual(hex(data, px(x, y)), '0a1627', `${key}: (${x},${y}) is on the silhouette and not ink`);
            }
        }
        // the counter's two lengths end on the same column, so A B A joins with no ink between them
        const column = ({ width: w, height: h, data }, x) => Array.from({ length: h }, (_, y) => {
            const i = (y * w + x) * 4;
            return data[i + 3] ? hex(data, i) : null;
        });
        const ends = COUNTERS.flatMap((k) => [column(read[k], 0), column(read[k], read[k].width - 1)]);
        for (const c of ends) {
            assert.deepStrictEqual(c, ends[0], 'the four end columns are one column');
            const on = c.map((v, y) => (v ? y : -1)).filter((y) => y >= 0);
            assert.strictEqual(on.length, on[on.length - 1] - on[0] + 1, 'one opaque run');
            const [a, z] = [on[0], on[on.length - 1]];
            assert.deepStrictEqual(on.filter((y) => c[y] === '0a1627'), [a, a + 1, z - 1, z], 'ink only at its two ends (a pixel, doubled)');
        }
    });
};
