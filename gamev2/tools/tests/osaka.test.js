module.exports = ({ test, assert, fs, path, GV2, game, load, realConfig, worldWith }) => {
    // Osaka on the ground of #396 with its own fronts, the Shinsekai gate and the house-look Tsutenkaku (#397)
    const osaka = () => {
        const cfg = realConfig();
        const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
        const layer = (n) => (cfg.rooms.Osaka.layers.find((l) => l.name === n) || {}).tiles || {};
        const floor = layer('Floor'), colliders = layer('Colliders');
        const open = (xy, taken = []) => xy in floor && !(xy in colliders) && !taken.includes(xy);
        // is `to` reached from `from` walking only on rows y0..y1, off the road and the `taken` cells?
        const reach = (from, to, y0, y1, taken = []) => {
            const seen = new Set([from]), todo = [from];
            while (todo.length) {
                const [x, y] = todo.pop().split(',').map(Number);
                for (const n of [`${x + 1},${y}`, `${x - 1},${y}`, `${x},${y + 1}`, `${x},${y - 1}`]) {
                    const ny = Number(n.split(',')[1]);
                    if (ny >= y0 && ny <= y1 && open(n, taken) && !name(floor[n]).startsWith('road-') && !seen.has(n)) {
                        seen.add(n); todo.push(n);
                    }
                }
            }
            return seen.has(to);
        };
        return { cfg, name, layer, floor, colliders, open, reach };
    };
    // front, its stamp cell, its size and its door (the bottom row): sealed, but for the five with a shop room (#398, #474)
    const FRONTS = [
        ['osaka-okonomiyaki-front', 18, 13, 3, 4, 19], ['osaka-crab-restaurant', 29, 12, 4, 5, 30],
        ['osaka-oni-kushikatsu', 4, 33, 4, 5, 6], ['osaka-shogi-parlour', 9, 34, 3, 4, 10],
        ['osaka-gyoza-izakaya', 14, 33, 4, 5, 15], ['osaka-retro-arcade', 32, 33, 4, 5, 34],
        ['osaka-tachinomi', 40, 34, 3, 4, 41], ['osaka-dragon-ramen', 44, 33, 4, 5, 45],
        ['osaka-shooting-gallery', 37, 34, 3, 4, 39],
    ];
    // the five fronts you can walk into: the room, its front, its door, its name, what its till sells and the till
    const SHOPS = {
        ShopOsaka1: ['osaka-crab-restaurant', 30, 16, 'Crab house · Osaka', 'crab', 'crabshop-counter_0_0'],
        ShopOsaka2: ['osaka-oni-kushikatsu', 6, 37, 'Kushikatsu · Osaka', 'kushikatsu', 'office-counter2_0_0'],
        ShopOsaka3: ['osaka-shooting-gallery', 39, 37, 'Shooting gallery · Osaka', 'shateki', 'shateki-in-counter_0_0'],
        ShopOsaka4: ['osaka-tachinomi', 41, 37, 'Stand bar · Osaka', 'standbar', 'office-counter2_0_0'],
        ShopOsaka5: ['osaka-dragon-ramen', 45, 37, 'Ramen · Osaka', 'ramenya', 'izakaya-in-bar_0_0'],
    };
    const OPEN = Object.values(SHOPS).map(([, x, y]) => `${x},${y}`);

    test('Osaka: no road but the avenue, no sakura, no house or pruned piece, and the house-look Tsutenkaku (#397)', () => {
        const { cfg, name, layer } = osaka();
        const placed = [];
        for (const l of cfg.rooms.Osaka.layers) for (const [xy, t] of Object.entries(l.tiles || {})) placed.push([xy, name(t)]);
        const offAvenue = placed.filter(([xy, k]) => /^(road-|crossing-)/.test(k) && ![25, 26, 27].includes(Number(xy.split(',')[1])));
        assert.deepStrictEqual(offAvenue, [], 'road and crossing tiles only on the avenue, rows 25-27');
        assert.strictEqual(placed.filter(([, k]) => k === 'traffic-light_0_0').length, 2, 'the crossing\'s two signals');
        const banned = placed.filter(([, k]) => /^sakura|^house-|^highrise-(apartment|glass)|^osaka-(wheel-mall|takoyaki-stand)/.test(k));
        assert.deepStrictEqual(banned, [], 'nothing pruned from Osaka is placed');
        assert.deepStrictEqual(placed.filter(([, k]) => k === 'tsutenkaku_0_0'), [], 'the placeholder is not placed');
        assert.strictEqual(name(layer('Collidables')['21,29']), 'osaka-tsutenkaku_0_0');
        assert.strictEqual(cfg.game.lookUp.sprites['osaka-tsutenkaku'], 0, 'you can look up at it');
    });

    test('Osaka: the fronts stand on their rows, their doors sealed but the five shops\' (#397, #398, #474)', () => {
        const { name, layer, colliders } = osaka();
        const coll = layer('Collidables');
        for (const [key, x, y, , h, door] of FRONTS) {
            assert.strictEqual(name(coll[`${x},${y}`]), `${key}_0_0`, `${key} at ${x},${y}`);
            const feet = y + h - 1;
            assert.strictEqual(feet, y < 30 ? 16 : 37, `${key}'s feet on the row of its block`);
            assert.strictEqual(`${door},${feet}` in colliders, !OPEN.includes(`${door},${feet}`), `${key}'s door ${door},${feet}`);
        }
        assert.strictEqual(name(coll['22,25']), 'osaka-shinsekai-arch_0_0', 'the Shinsekai gate at the foot of the crossing');
        assert.strictEqual(name(coll['11,17']), 'osaka-boat-pier_0_0', 'the boat pier on the west boardwalk');
    });

    test('Osaka: the canal rail runs along row 19 with gaps at the pier, the deck and under the wheel (#397)', () => {
        const { name, layer, open, reach } = osaka();
        const rail = layer('Collidables');
        const railed = [];
        for (let x = 0; x < 50; x++) if (/^osaka-canal-rail(-post)?_0_0$/.test(name(rail[`${x},19`]))) railed.push(x);
        const runs = [[2, 10], [14, 20], [29, 31], [45, 47]].flatMap(([a, b]) => Array.from({ length: b - a + 1 }, (_, i) => a + i));
        assert.deepStrictEqual(railed, runs, 'the rail\'s columns');
        assert.ok(open('13,19'), 'the pier\'s gangway gate is open');
        for (let x = 32; x <= 44; x++) assert.ok(open(`${x},19`), `${x},19 under the wheel is open`);
        // the two posts that can stand at 29,17 (the crab sign's label) and 31,18 (Dotonbori's) do not shut the way east
        assert.ok(reach('28,18', '39,19', 17, 19, ['29,17', '31,18']), 'the wheel\'s ground is reached along the boardwalk');
    });

    test('Osaka: nothing walkable behind the tower, and no front hides the player deeper than its roof (#397)', () => {
        const { colliders, open } = osaka();
        for (let x = 22; x <= 27; x++) for (let y = 30; y <= 37; y++) assert.ok(`${x},${y}` in colliders, `${x},${y} behind the tower is solid`);
        for (let x = 23; x <= 25; x++) assert.ok(open(`${x},28`), `the gateway ${x},28 is open`);
        for (const [key, x, y, w, h] of FRONTS) {
            for (let dx = 0; dx < w; dx++) for (let dy = 2; dy < h; dy++) {
                if (OPEN.includes(`${x + dx},${y + dy}`)) continue;     // a shop's door (#398)
                assert.ok(`${x + dx},${y + dy}` in colliders, `${key}: ${x + dx},${y + dy} below its two-row roof is solid`);
            }
        }
    });

    test('Osaka: the way west behind the pier\'s sign reaches the Devhouse and the office block (#397)', () => {
        const { open, reach } = osaka();
        for (let x = 11; x <= 13; x++) assert.ok(open(`${x},17`), `${x},17 behind the pier's sign is open`);
        assert.ok(reach('24,17', '10,17', 9, 19), 'the Devhouse door front');
        assert.ok(reach('24,17', '5,18', 9, 19), 'the office block\'s door front');
    });

    test('Osaka: the dated posts stand where the fronts left room (#397)', () => {
        const { cfg, colliders } = osaka();
        const where = (date) => Object.fromEntries(game('Trips.membersByRoom')(cfg, date, {})
            .flatMap((g) => g.members.map((m) => [m.name, `${g.room} ${m.x},${m.y}`])));
        // Dylan's five Lake Biwa posts stood in on Osaka's streets until #382 moved them to the lake
        for (const date of ['2025-11-02', '2025-11-03', '2025-11-04', '2025-11-05', '2025-11-07']) {
            assert.ok(!where(date).Dylan.startsWith('Osaka '), `${date}: Dylan has left Osaka for the lake`);
        }
        for (const npc of cfg.rooms.Osaka.npcs) {
            for (const [date, s] of Object.entries(npc.states || {})) {
                if (s.gridX !== undefined) assert.ok(!(`${s.gridX},${s.gridY}` in colliders), `${npc.name} ${date} on a collider`);
            }
        }
    });

    test('Osaka: the districts follow the paving and hold their labels (#397)', () => {
        const { cfg } = osaka();
        const ds = Object.fromEntries(JSON.parse(JSON.stringify(cfg.districts.Osaka)).map((d) => [d.key, d]));   // out of the game's realm
        assert.deepStrictEqual(Object.keys(ds).sort(), ['dotonbori', 'shinsekai']);
        assert.deepStrictEqual([ds.dotonbori.bounds, ds.dotonbori.stand], [[2, 9, 47, 28], [31, 18]]);
        assert.deepStrictEqual([ds.shinsekai.bounds, ds.shinsekai.stand], [[2, 29, 47, 44], [20, 40]]);
        assert.deepStrictEqual([...ds.dotonbori.spots].sort(), ['the Dan Takote discount store', 'the Dotonbori arch',
            'the Dotonbori boat pier', 'the Dotonbori ferris wheel', 'the crab sign']);
        assert.deepStrictEqual([...ds.shinsekai.spots].sort(), ['Tsutenkaku Tower', 'the Shinsekai gate']);
    });

    test('Osaka: five fronts are shops you walk into - the crab house, the kushikatsu counter, the shooting gallery, the stand bar and the ramen shop (#398, #474)', () => {
        const { name, colliders } = osaka();
        const cfg = JSON.parse(JSON.stringify(realConfig()));      // out of the game's realm
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const Interactions = game('Interactions'), venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        const keys = (re) => Object.keys(cfg.rooms).filter((k) => re.test(k)).sort();
        assert.deepStrictEqual(keys(/^ShopOsaka/), Object.keys(SHOPS));
        assert.deepStrictEqual(keys(/^(House|Lobby|Konbini|Shrine)Osaka/), ['KonbiniOsaka1', 'LobbyOsaka1'], 'one lobby, no house (#396), and the Family Mart (#374)');
        const stood = new Set(cfg.rooms.Osaka.npcs.flatMap((n) => [n, ...Object.values(n.states || {})].map((st) => `${st.gridX},${st.gridY}`)));
        for (const [key, [, x, y, title, menu, till]] of Object.entries(SHOPS)) {
            const r = cfg.rooms[key], d = cfg.rooms.Osaka.transporters.find((t) => t.gridX === x && t.gridY === y);
            assert.ok(d && d.targetRoom === key && d.hidden && !(`${x},${y}` in colliders), `${key}: its door at ${x},${y}`);
            assert.deepStrictEqual(r.transporters.map((t) => [t.targetRoom, t.targetX, t.targetY]), [['Osaka', x, y + 1]], key);
            assert.deepStrictEqual([d.targetX, d.targetY], [r.transporters[0].gridX, r.transporters[0].gridY - 1], `${key}: you land one above the way out`);
            assert.ok(!stood.has(`${x},${y}`) && !stood.has(`${x},${y + 1}`), `${key}: somebody stands in its doorway`);
            assert.strictEqual(r.name, title);
            assert.ok(r.interior === true && r.shopEnabled === false && r.shopMenu === menu, key);
            assert.deepStrictEqual(JSON.parse(JSON.stringify(r.shop)), { host: 'Osaka', door: [x, y], type: menu });
            assert.deepStrictEqual({ ...Interactions.match(till, r, venues) }, { kind: menu, group: 'shop', footprint: true }, `${key}: a bump on the till opens its list`);
        }
        // the kushikatsu counter is the one new list: fried things and what is drunk with them, all in the catalogue already
        const sells = (kind) => items.filter((i) => venues[kind].sells(i)).map((i) => i.id).sort();
        assert.deepStrictEqual(sells('kushikatsu'), ['edamame', 'highball', 'karaage', 'nama-beer']);
        assert.strictEqual(game('Shop.titleFor')('kushikatsu', cfg.rooms.ShopOsaka2), 'KUSHIKATSU');
        assert.ok(!venues.kushikatsu.buys && !venues.kushikatsu.grills, 'it buys no fish and grills none');
        // the ramen shop is the bar you sit at (#367, #441): six stools under it
        const r5 = cfg.rooms.ShopOsaka5, coll = (r5.layers.find((l) => l.name === 'Collidables') || {}).tiles || {};
        const stools = Object.keys(coll).filter((xy) => name(coll[xy]) === 'izakaya-stool_0_0').sort();
        assert.deepStrictEqual(stools, ['10,8', '11,8', '6,8', '7,8', '8,8', '9,8']);
        // walking it: from the station's door front through the gate to each door, in and out, stitched and not
        for (const stitch of [true, false]) {
            const { world } = worldWith(stitch);
            const rm = world.roomManager, tag = stitch ? 'stitched' : '?stitch=0';
            const here = () => [world.here().room, world.here().x, world.here().y];
            world.enter('Osaka', 24, 10);
            for (const [key, [, x, y]] of Object.entries(SHOPS)) {
                const to = rm.resolve('Osaka', x, y + 1);
                const route = world.path(to.x, to.y);
                assert.ok(route, `${tag}: no way on foot to ${key}'s door from ${here()}`);
                for (const dir of route) assert.ok(world.step(dir).moved, `${tag}: blocked on the way to ${key}`);
                assert.deepStrictEqual(here(), ['Osaka', x, y + 1], tag);
                const into = world.step('n');
                assert.ok(into.moved && into.transported, `${tag}: ${key}'s door does not take you in`);
                assert.deepStrictEqual(here(), [key, 9, 9], tag);
                const out = world.step('s');
                assert.ok(out.moved && out.transported, `${tag}: ${key}'s mat does not take you out`);
                assert.deepStrictEqual(here(), ['Osaka', x, y + 1], tag);
            }
        }
        // the two tables the shop generator opens the doors from, and the fronts that stay shut have no row
        const doors = fs.readFileSync(path.join(GV2, 'tools', 'roomgen.py'), 'utf8'), types = fs.readFileSync(path.join(GV2, 'tools', 'generate_houses.py'), 'utf8');
        for (const [front, x, y] of Object.values(SHOPS)) {
            const [, fx, fy] = FRONTS.find(([k]) => k === front);
            assert.ok(doors.includes(`'${front}_0_0': [(${x - fx}, ${y - fy})]`), `roomgen.SHOP_DOORS has no ${front}`);
            assert.ok(types.includes(`'${front}': ('`), `generate_houses.SHOP_TYPES has no ${front}`);
        }
        for (const [front] of FRONTS.filter(([k]) => !Object.values(SHOPS).some(([f]) => f === k))) {
            assert.ok(!doors.includes(`'${front}_0_0'`) && !types.includes(`'${front}'`), `${front} keeps a sealed door`);
        }
    });
};
