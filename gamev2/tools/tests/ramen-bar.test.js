// The five ramen bars (issues #367, #441, #443 and #524): Asahikawa's three on its ramen alley (ShopAsahikawa_5_13, _7_13,
// _9_13), Toyama's black-ramen shop (ShopToyama_28_14) and ShopOsaka_45_37 are tools/generate_houses.py's RAMEN layout, built
// by build_shop. The kit is tools/generate_ramen_bar_art.py's (#443): the range, the prep table, the
// kitchen pass under its noren (a length of the Izakaya's wall), the counter and the stools; with them a home's
// fridge, the Izakaya's wall and casks and the crab shop's tile. The counter is the till (Interactions.js' venue
// rule, the room's shopMenu 'ramenya'), reached only from one of its six stools.
module.exports = ({ test, assert, fs, path, GV2, game, load, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.fromEntries(Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]));
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const VOID = 'office-void-autotile_center';
    const ROOMS = { ShopAsahikawa_5_13: ['Ramen · Asahikawa 1', 'Asahikawa', [5, 13]], ShopAsahikawa_7_13: ['Ramen · Asahikawa 2', 'Asahikawa', [7, 13]],
        ShopAsahikawa_9_13: ['Ramen · Asahikawa 3', 'Asahikawa', [9, 13]], ShopToyama_28_14: ['Ramen · Toyama', 'Toyama', [28, 14]],
        ShopOsaka_45_37: ['Ramen · Osaka', 'Osaka', [45, 37]] };

    test('ramen bar: the five ramen shops are one bar - a kitchen behind the bar, six stools, one open row (#441)', () => {
        const coll = {};
        for (const x of [6, 7, 11, 12]) coll[`${x},3`] = 'izakaya-in-wall_0_0';
        Object.assign(coll, { '8,3': 'ramenya-in-wall-noren_0_0', '6,4': 'ramenya-in-range_0_0', '10,4': 'ramenya-in-prep_0_0',
            '12,4': 'home-fridge_0_0', '12,6': 'izakaya-in-casks_0_0', '6,7': 'ramenya-in-counter_0_0' });
        for (let x = 6; x <= 11; x++) coll[`${x},8`] = 'ramenya-in-stool_0_0';
        const solid = [];
        for (let y = 3; y <= 7; y++) for (let x = 6; x <= 12; x++) solid.push(`${x},${y}`);
        for (let x = 6; x <= 11; x++) solid.push(`${x},8`);
        for (const [key, [title, host, [dx, dy]]] of Object.entries(ROOMS)) {
            const r = cfg.rooms[key];
            assert.deepStrictEqual(named(r, 'Collidables'), coll, key);
            assert.deepStrictEqual(named(r, 'Over Floor'), { '9,10': 'lobby-mat_0_0' }, key);
            assert.deepStrictEqual([named(r, 'Other'), named(r, 'Tops')], [{}, {}], key);
            const floor = Object.entries(named(r, 'Floor')).filter(([, k]) => k !== VOID);
            assert.strictEqual(floor.length, 36, `${key}: seven by five and the doorway`);
            for (const [xy, k] of floor) {
                const [x, y] = xy.split(',').map(Number);
                const want = y < 7 ? 'crabshop-floor_0_0' : `izakaya-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`;
                assert.strictEqual(k, want, `${key} ${xy}`);
            }
            assert.ok(named(r, 'Floor')['9,10'].startsWith('izakaya-in-floor-'), `${key}: boards in the doorway`);
            assert.deepStrictEqual(Object.keys(layer(r, 'Colliders')).sort(), [...solid].sort(), key);
            assert.deepStrictEqual(r.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]], key);
            const used = r.layers.filter((l) => l.name !== 'Colliders').flatMap((l) => Object.values(l.tiles).map(name));
            assert.ok(!used.some((k) => k.startsWith('office-') && k !== VOID), `${key}: nothing of the konbini's left`);
            assert.strictEqual(r.name, title);
            assert.ok(r.interior === true && r.shopEnabled === false && r.shopMenu === 'ramenya' && !r.lanternLight, key);
            assert.deepStrictEqual(r.shop, { host, door: [dx, dy], type: 'ramenya' });
            assert.deepStrictEqual(r.transporters, [{ gridX: 9, gridY: 10, hidden: true, targetRoom: host, targetX: dx, targetY: dy + 1 }]);
        }
        const [first, ...rest] = Object.keys(ROOMS);
        for (const key of rest) assert.deepStrictEqual(cfg.rooms[key].layers, cfg.rooms[first].layers, `${key}: the bars are the same room`);
    });

    test('ramen bar: the counter is the till, and reached only from a stool facing it (#441, #443)', () => {
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const I = game('Interactions'), venues = game('Shop.VENUES'), S = game('Seats');
        for (const key of Object.keys(ROOMS)) {
            const r = cfg.rooms[key], solid = (x, y) => `${x},${y}` in layer(r, 'Colliders');
            assert.deepStrictEqual(plain(I.match('ramenya-in-counter_0_0', r, venues)), { kind: 'ramenya', group: 'shop', footprint: true }, key);
            const placed = new Set(r.layers.filter((l) => l.name !== 'Colliders').flatMap((l) => Object.values(l.tiles).map(name)));
            for (const k of placed) if (k !== 'ramenya-in-counter_0_0') assert.strictEqual(I.match(k, r, venues), null, `${key}: ${k}`);
            const seat = S.match('ramenya-in-stool_0_0');
            assert.deepStrictEqual(plain([seat.kind, seat.pose.face, seat.pose.dy]), ['stool', 'up', -10], 'the stool faces the bar');
            for (let x = 6; x <= 11; x++) {
                assert.ok(solid(x, 7), `${key}: the bar at ${x},7`);
                assert.strictEqual(named(r, 'Collidables')[`${x},8`], 'ramenya-in-stool_0_0', `${key}: a stool at ${x},8`);
                assert.ok(solid(x, 8) && !solid(x, 9), `${key}: a seat at ${x},8, free floor behind it`);
            }
            // nothing beside the bar or the kitchen is free floor: the casks close its east end, the aisle is shut
            assert.ok(solid(12, 7) && !solid(12, 8), `${key}: the casks close the bar; the corner below is floor`);
            for (let y = 3; y <= 7; y++) for (let x = 6; x <= 12; x++) assert.ok(solid(x, y), `${key}: ${x},${y} behind the bar`);
        }
    });

    test('ramen bar: you walk in off ramen alley, sit at the bar, order a shoyu ramen and walk out again (#441)', () => {
        const { world } = worldWith(false);
        world.enter('Asahikawa', 5, 15);
        assert.ok(!world.step('n').transported, 'up to the door');
        const inn = world.step('n');
        assert.strictEqual(inn.transported && inn.transported.to, 'ShopAsahikawa_5_13');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 9]);
        assert.deepStrictEqual(plain(world.interactions().map((i) => i.kind)), ['ramenya'], 'the bar is the one thing to bump');
        const sit = world.step('n');
        assert.ok(sit.moved && sit.seat && sit.seat.kind === 'stool', 'onto the stool');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 8]);
        const bump = world.step('n');
        assert.deepStrictEqual(plain([bump.moved, bump.interaction.kind, bump.interaction.group]), [false, 'ramenya', 'shop']);
        assert.ok(/^Cook says a line; opens the RAMEN SHOP shop: Shoyu Ramen ¥/.test(world.describe(bump.interaction)), world.describe(bump.interaction));
        assert.ok(world.step('s').moved, 'off the stool');
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, 'Asahikawa');
        assert.deepStrictEqual([world.here().x, world.here().y], [5, 14]);
        for (const key of Object.keys(ROOMS)) {
            const lint = world.lint(key);
            assert.deepStrictEqual(plain([lint.errors, lint.warns]), [{}, {}], `${key}: lint`);
        }
        for (const host of ['Asahikawa', 'Toyama', 'Osaka']) assert.deepStrictEqual(plain(world.lint(host).errors), {}, `${host}: lint`);
        // every bar's door: one step north from the front cell is inside at (9,9), one step south from there is back out
        for (const [key, [, host, [dx, dy]]] of Object.entries(ROOMS)) {
            world.enter(host, dx, dy + 1);
            const into = world.step('n');
            assert.strictEqual(into.transported && into.transported.to, key, `${host} (${dx},${dy}): into the bar`);
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [key, 9, 9], key);
            const back = world.step('s');
            assert.strictEqual(back.transported && back.transported.to, host, `${key}: out again`);
            assert.deepStrictEqual([world.here().x, world.here().y], [dx, dy + 1], `${key}: onto its front cell`);
        }
    });

    test("ramen bar: the last three ramen fronts open - the alley's narrow and miso shops and Toyama's black-ramen shop (#524)", () => {
        const fronts = fs.readFileSync(path.join(GV2, 'tools', 'shopfronts.py'), 'utf8');
        for (const family of ['ramen-shoyu-front', 'ramen-narrow-front', 'ramen-miso-front', 'toyama-ramen']) {
            const row = fronts.split('\n').find((l) => l.trim().startsWith(`'${family}':`));
            assert.ok(row && row.includes("dict(interior='ramenya')") && !row.includes('#458'), `${family}: ${row}`);
        }
        // the door cell of each front is open, with a hidden door into its bar; the rest of its foot row is solid
        const FOOT = { ShopAsahikawa_7_13: [[6, 13]], ShopAsahikawa_9_13: [[8, 13], [10, 13]], ShopToyama_28_14: [[27, 14], [29, 14], [30, 14]] };
        for (const [key, shut] of Object.entries(FOOT)) {
            const [, host, [dx, dy]] = ROOMS[key], town = cfg.rooms[host];
            const at = (x, y) => town.transporters.filter((t) => t.gridX === x && t.gridY === y);
            assert.ok(!(`${dx},${dy}` in layer(town, 'Colliders')), `${key}: its door is open`);
            assert.deepStrictEqual(at(dx, dy), [{ gridX: dx, gridY: dy, hidden: true, targetRoom: key, targetX: 9, targetY: 9 }], key);
            for (const [x, y] of shut) {
                assert.ok(`${x},${y}` in layer(town, 'Colliders'), `${key}: ${x},${y} of its front is solid`);
                assert.deepStrictEqual(at(x, y), [], `${key}: no door at ${x},${y}`);
            }
        }
        // the blog stand of the black-ramen shop is beside its door front, never on it
        const doors = new Set(cfg.rooms.Toyama.transporters.flatMap((t) => [`${t.gridX},${t.gridY}`, `${t.gridX},${t.gridY + 1}`]));
        assert.ok(!doors.has('29,15'), "Toyama's blog stand (29,15) is a door or a door's front");
    });

    test('ramen bar: the kit is drawn in the house look: doubled pixels, sheet colours, a small palette, inked silhouettes (#443)', () => {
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
        // piece -> [cells wide, cells tall, standing (inked round, its bottom rows clear)]
        const PIECES = { range: [4, 2, true], prep: [2, 2, true], 'wall-noren': [3, 2, false], counter: [6, 1, true], stool: [1, 1, true] };
        for (const [piece, [cw, ch, standing]] of Object.entries(PIECES)) {
            const key = `ramenya-in-${piece}_0_0`;
            const { width: w, height: h, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([w, h], [64 * cw, 64 * ch], key);
            const r4 = (v) => Math.round(v * 10000) / 10000;
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: r4(1 / (2 * cw)), anchorY: r4(1 / (2 * ch)) }, key);
            assert.strictEqual(cfg.tileNames[key], `ramenya-in-${piece}`, key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const v = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === v), `${key}: (${x},${y}) is not a 2x2 block`);
            }
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: alpha ${data[i + 3]}`);
                if (data[i + 3] === 255) { opaque++; counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1); }
            }
            assert.deepStrictEqual([...counts.keys()].filter((col) => !sheets.has(col)), [], `${key}: colours in no GuttyKreum sheet`);
            const [lo, hi] = piece === 'stool' ? [8, 16] : [8, 24];
            assert.ok(counts.size >= lo && counts.size <= hi, `${key}: ${counts.size} colours`);
            for (const [col, n] of counts) assert.ok(n * 2 <= opaque, `${key}: ${col} covers ${n} of ${opaque} pixels`);
            if (!standing) continue;
            const clear = (x, y) => x < 0 || y < 0 || x >= w || y >= h || data[at(x, y) + 3] === 0;
            for (let x = 0; x < w; x++) assert.ok(clear(x, h - 1) && clear(x, h - 2), `${key}: its bottom two rows are clear`);
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (!clear(x, y) && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) {
                    const c = hex(data, at(x, y));
                    if (piece === 'range' && y < 64 && (c === 'fafcfd' || c === 'dae2e4')) continue;    // the steam is not inked
                    assert.strictEqual(c, '0a1627', `${key}: (${x},${y}) is on the silhouette and not ink`);
                }
            }
        }
        const check = fs.readFileSync(path.join(GV2, 'tools', 'check_generators.py'), 'utf8');
        assert.ok(check.includes("'generate_ramen_bar_art'") && check.indexOf("'generate_ramen_bar_art'") < check.indexOf('ART_TOOLS += [WORLDMAP]'),
            'check_generators.py runs the art tool, before the world map');
    });

    test('ramen bar: every ramen counter in the world has a stool you can sit on - the stalls, the yatai, the five bars (#497)', () => {
        const { world } = worldWith(false);
        const COUNTERS = { Sapporo: /^susukino-ramen-stall-[ab]_/, Fukuoka: /^yatai-ramen_/,
            ...Object.fromEntries(Object.keys(ROOMS).map((room) => [room, /^ramenya-in-stool_/])) };
        for (const [room, pattern] of Object.entries(COUNTERS)) {
            world.enter(room, 0, 0);
            world.seats = null;
            world.seatAt(0, 0);
            const seats = [...world.seats].filter(([, seat]) => seat.solid && pattern.test(seat.key));
            assert.ok(seats.length, `${room}: no seat at a ramen counter`);
            for (const [c, seat] of seats) {
                assert.strictEqual(seat.kind, 'stool', `${room} ${c}`);
                const [x, y] = c.split(',').map(Number);
                assert.ok([[0, 1], [0, -1], [1, 0], [-1, 0]].some(([dx, dy]) => world.canSit(x + dx, y + dy, x, y)), `${room} ${c}: nobody can sit there`);
            }
        }
    });
};
