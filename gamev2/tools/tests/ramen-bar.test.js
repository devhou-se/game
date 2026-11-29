// The two ramen bars (issues #367 and #441): ShopAsahikawa4 and ShopOsaka8 are tools/generate_houses.py's RAMEN
// layout, built by build_shop from the kit already in the game: the Izakaya's wall, bar, casks and stools, a home's
// kitchen and fridge, Asahikawa's stock pots and the crab shop's tile. The bar is the till (Interactions.js' venue
// rule, the room's shopMenu 'ramenya'), reached only from one of its six stools.
module.exports = ({ test, assert, fs, path, GV2, game, load, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.fromEntries(Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]));
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const VOID = 'office-void-autotile_center';
    const ROOMS = { ShopAsahikawa4: ['Ramen · Asahikawa', 'Asahikawa', [5, 13]], ShopOsaka8: ['Ramen · Osaka', 'Osaka', [45, 37]] };

    test('ramen bar: the two ramen shops are one bar - a kitchen behind the bar, six stools, one open row (#441)', () => {
        const coll = {};
        for (let x = 6; x <= 12; x++) coll[`${x},3`] = 'izakaya-in-wall_0_0';
        Object.assign(coll, { '6,4': 'home-kitchen_0_0', '10,4': 'home-kitchen_0_0', '8,4': 'ramen-stockpot_0_0',
            '9,4': 'ramen-stockpot_0_0', '12,4': 'home-fridge_0_0', '12,6': 'izakaya-in-casks_0_0', '6,7': 'izakaya-in-bar_0_0' });
        for (let x = 6; x <= 11; x++) coll[`${x},8`] = 'izakaya-stool_0_0';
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
        const [asahikawa, osaka] = Object.keys(ROOMS);
        assert.deepStrictEqual(cfg.rooms[asahikawa].layers, cfg.rooms[osaka].layers, 'the two bars are the same room');
    });

    test('ramen bar: the bar is the till, and reached only from a stool (#441)', () => {
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const I = game('Interactions'), venues = game('Shop.VENUES'), S = game('Seats');
        for (const key of Object.keys(ROOMS)) {
            const r = cfg.rooms[key], solid = (x, y) => `${x},${y}` in layer(r, 'Colliders');
            assert.deepStrictEqual(plain(I.match('izakaya-in-bar_0_0', r, venues)), { kind: 'ramenya', group: 'shop', footprint: true }, key);
            const placed = new Set(r.layers.filter((l) => l.name !== 'Colliders').flatMap((l) => Object.values(l.tiles).map(name)));
            for (const k of placed) if (k !== 'izakaya-in-bar_0_0') assert.strictEqual(I.match(k, r, venues), null, `${key}: ${k}`);
            assert.strictEqual(S.match('izakaya-stool_0_0').kind, 'stool');
            for (let x = 6; x <= 11; x++) {
                assert.ok(solid(x, 7), `${key}: the bar at ${x},7`);
                assert.strictEqual(named(r, 'Collidables')[`${x},8`], 'izakaya-stool_0_0', `${key}: a stool at ${x},8`);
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
        assert.strictEqual(inn.transported && inn.transported.to, 'ShopAsahikawa4');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 9]);
        assert.deepStrictEqual(plain(world.interactions().map((i) => i.kind)), ['ramenya'], 'the bar is the one thing to bump');
        const sit = world.step('n');
        assert.ok(sit.moved && sit.seat && sit.seat.kind === 'stool', 'onto the stool');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 8]);
        const bump = world.step('n');
        assert.deepStrictEqual(plain([bump.moved, bump.interaction.kind, bump.interaction.group]), [false, 'ramenya', 'shop']);
        assert.ok(/^opens the RAMEN SHOP shop: Shoyu Ramen ¥/.test(world.describe(bump.interaction)), world.describe(bump.interaction));
        assert.ok(world.step('s').moved, 'off the stool');
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, 'Asahikawa');
        assert.deepStrictEqual([world.here().x, world.here().y], [5, 14]);
        for (const key of Object.keys(ROOMS)) {
            const lint = world.lint(key);
            assert.deepStrictEqual(plain([lint.errors, lint.warns]), [{}, {}], `${key}: lint`);
        }
        for (const host of ['Asahikawa', 'Osaka']) assert.deepStrictEqual(plain(world.lint(host).errors), {}, `${host}: lint`);
    });
    test('ramen bar: every ramen counter in the world has a stool you can sit on - the stalls, the yatai, the two bars (#497)', () => {
        const { world } = worldWith(false);
        const COUNTERS = { Sapporo: /^susukino-ramen-stall-[ab]_/, Fukuoka: /^yatai-ramen_/,
            ...Object.fromEntries(Object.keys(ROOMS).map((room) => [room, /^izakaya-stool_/])) };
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
