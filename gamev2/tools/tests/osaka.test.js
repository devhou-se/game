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
    // front, its stamp cell, its size and its door (the bottom row): sealed, but for the eight with a shop room (#398, #471, #472, #473, #474)
    const FRONTS = [
        ['osaka-okonomiyaki-front', 18, 13, 3, 4, 19], ['osaka-crab-restaurant', 29, 12, 4, 5, 30],
        ['osaka-oni-kushikatsu', 4, 33, 4, 5, 6], ['osaka-shogi-parlour', 9, 34, 3, 4, 10],
        ['osaka-gyoza-izakaya', 14, 33, 4, 5, 15], ['osaka-retro-arcade', 32, 33, 4, 5, 34],
        ['osaka-tachinomi', 40, 34, 3, 4, 41], ['osaka-dragon-ramen', 44, 33, 4, 5, 45],
        ['osaka-shooting-gallery', 37, 34, 3, 4, 39],
    ];
    // the eight fronts you can walk into: the room, its front, its door, its name, what its till sells and the till
    // (each room is keyed by its front's door cell, #487, so opening another front renames none of them)
    const SHOPS = {
        ShopOsaka_19_16: ['osaka-okonomiyaki-front', 19, 16, 'Okonomiyaki · Osaka', 'okonomiyaki', 'okonomiyaki-in-counter-till_0_0'],
        ShopOsaka_30_16: ['osaka-crab-restaurant', 30, 16, 'Crab house · Osaka', 'crab', 'crabshop-counter_0_0'],
        ShopOsaka_6_37: ['osaka-oni-kushikatsu', 6, 37, 'Kushikatsu · Osaka', 'kushikatsu', 'office-counter2_0_0'],
        ShopOsaka_10_37: ['osaka-shogi-parlour', 10, 37, 'Shogi parlour · Osaka', 'shogi', 'shogi-in-desk_0_0'],
        ShopOsaka_15_37: ['osaka-gyoza-izakaya', 15, 37, 'Gyoza izakaya · Osaka', 'gyoza', 'gyoza-in-counter-b_0_0'],
        ShopOsaka_39_37: ['osaka-shooting-gallery', 39, 37, 'Shooting gallery · Osaka', 'shateki', 'shateki-in-counter_0_0'],
        ShopOsaka_41_37: ['osaka-tachinomi', 41, 37, 'Stand bar · Osaka', 'standbar', 'office-counter2_0_0'],
        ShopOsaka_45_37: ['osaka-dragon-ramen', 45, 37, 'Ramen · Osaka', 'ramenya', 'ramenya-in-counter_0_0'],
    };
    // and the fifth you walk into, Shinsekai's retro arcade (#470), which sells nothing: its room found by its marker
    const ARCADE = ['osaka-retro-arcade', 34, 37];
    const arcadeKey = (cfg) => Object.keys(cfg.rooms).find((k) => {
        const m = cfg.rooms[k].shop;
        return m && m.host === 'Osaka' && m.door[0] === ARCADE[1] && m.door[1] === ARCADE[2];
    });
    const OPEN = [...Object.values(SHOPS), ARCADE].map(([, x, y]) => `${x},${y}`);
    // and Tsutenkaku's lift lobby (#519), found by its door: the back of the tower's archway, +(3,11) of where it stands
    const towerKey = (cfg) => {
        const tiles = cfg.rooms.Osaka.layers.find((l) => l.name === 'Collidables').tiles;
        const at = (xy) => (typeof tiles[xy] === 'number' ? cfg.tilePalette[tiles[xy]] : tiles[xy]);
        const [x, y] = Object.keys(tiles).find((xy) => at(xy) === 'osaka-tsutenkaku_0_0').split(',').map(Number);
        return Object.keys(cfg.rooms).find((k) => {
            const m = cfg.rooms[k].shop;
            return m && m.host === 'Osaka' && m.door[0] === x + 3 && m.door[1] === y + 11;
        });
    };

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

    test('Osaka: the fronts stand on their rows, their doors sealed but the seven shops\' (#397, #398, #472, #473, #474)', () => {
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
        assert.deepStrictEqual([...ds.dotonbori.spots].sort(), ['the Don Quijote discount store', 'the Dotonbori arch',
            'the Dotonbori boat pier', 'the Dotonbori ferris wheel', 'the crab sign']);
        assert.deepStrictEqual([...ds.shinsekai.spots].sort(), ['Tsutenkaku Tower', 'the Shinsekai gate']);
    });

    test('Osaka: eight fronts are shops you walk into - the okonomiyaki house, the crab house, the kushikatsu counter, the shogi parlour, the gyoza izakaya, the shooting gallery, the stand bar and the ramen shop (#398, #471, #472, #473, #474)', () => {
        const { name, colliders } = osaka();
        const cfg = JSON.parse(JSON.stringify(realConfig()));      // out of the game's realm
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const Interactions = game('Interactions'), venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        const keys = (re) => Object.keys(cfg.rooms).filter((k) => re.test(k)).sort();
        const arcade = arcadeKey(cfg);
        assert.ok(arcade, 'the arcade has a room');
        const tower = towerKey(cfg);
        assert.ok(tower, 'Tsutenkaku has a lobby');
        assert.deepStrictEqual(keys(/^ShopOsaka/), [...Object.keys(SHOPS), arcade, tower].sort());
        assert.deepStrictEqual(keys(/^(House|Lobby|Konbini|Shrine)Osaka/), ['KonbiniOsaka_12_32', 'LobbyOsaka_5_17'], 'one lobby, no house (#396), and the Family Mart (#374)');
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
        assert.strictEqual(game('Shop.titleFor')('kushikatsu', cfg.rooms.ShopOsaka_6_37), 'KUSHIKATSU');
        assert.ok(!venues.kushikatsu.buys && !venues.kushikatsu.grills, 'it buys no fish and grills none');
        // the ramen shop is the bar you sit at (#367, #441): six stools under it
        const r6 = cfg.rooms.ShopOsaka_45_37, coll = (r6.layers.find((l) => l.name === 'Collidables') || {}).tiles || {};
        const stools = Object.keys(coll).filter((xy) => name(coll[xy]) === 'ramenya-in-stool_0_0').sort();
        assert.deepStrictEqual(stools, ['10,8', '11,8', '6,8', '7,8', '8,8', '9,8']);
        // walking it: from the station's door front through the gate to each door, in and out, stitched and not
        for (const stitch of [true, false]) {
            const { world } = worldWith(stitch);
            const rm = world.roomManager, tag = stitch ? 'stitched' : '?stitch=0';
            const here = () => [world.here().room, world.here().x, world.here().y];
            world.enter('Osaka', 24, 10);
            for (const [key, [, x, y]] of [...Object.entries(SHOPS), [arcade, ARCADE]]) {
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
        for (const [front, x, y] of [...Object.values(SHOPS), ARCADE]) {
            const [, fx, fy] = FRONTS.find(([k]) => k === front);
            assert.ok(doors.includes(`'${front}_0_0': [(${x - fx}, ${y - fy})]`), `roomgen.SHOP_DOORS has no ${front}`);
            assert.ok(types.includes(`'${front}': ('`), `generate_houses.SHOP_TYPES has no ${front}`);
        }
        for (const [front] of FRONTS.filter(([k]) => ![...Object.values(SHOPS), ARCADE].some(([f]) => f === k))) {
            assert.ok(!doors.includes(`'${front}_0_0'`) && !types.includes(`'${front}'`), `${front} keeps a sealed door`);
        }
    });

    test('Osaka: the okonomiyaki house is a teppan counter with three stools, the customer\'s side open (#472)', () => {
        const cfg = JSON.parse(JSON.stringify(realConfig()));      // out of the game's realm
        const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
        const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
        const named = (r, n) => Object.fromEntries(Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]));
        const r = cfg.rooms.ShopOsaka_19_16, K = (s) => `okonomiyaki-in-${s}_0_0`;
        const cells = (x0, x1, y) => Array.from({ length: x1 - x0 + 1 }, (_, i) => `${x0 + i},${y}`);
        const sorted = (o) => Object.fromEntries(Object.entries(o).sort(([a], [b]) => a.localeCompare(b)));
        const want = Object.fromEntries(cells(6, 12, 4).map((xy) => [xy, K('wall')]));
        Object.assign(want, { '6,5': K('dresser'), '11,5': K('dresser'), '8,5': K('range'),
            '6,6': K('counter-sauce'), '8,6': K('counter-teppan'), '11,6': K('counter-till'),
            '8,7': 'izakaya-stool_0_0', '9,7': 'izakaya-stool_0_0', '10,7': 'izakaya-stool_0_0', '12,9': 'osaka-beer-crates_0_0' });
        assert.deepStrictEqual(sorted(named(r, 'Collidables')), sorted(want));
        assert.deepStrictEqual(sorted(named(r, 'Other')), sorted({ '6,4': K('sign'), '8,4': K('hood'), '11,4': K('menu') }));
        assert.deepStrictEqual(named(r, 'Tops'), {});
        assert.deepStrictEqual(named(r, 'Over Floor'), { '9,10': 'lobby-mat_0_0' });
        const floor = named(r, 'Floor');
        const boards = [...[5, 6, 7, 8, 9].flatMap((y) => cells(6, 12, y)), '9,10'];
        for (const xy of boards) assert.strictEqual(floor[xy], 'home-wood-floor_0_0', xy);
        assert.ok(Object.entries(floor).every(([xy, k]) => boards.includes(xy) || k === 'office-void-autotile_center'), 'the void elsewhere');
        const solid = [...cells(6, 12, 4), ...cells(6, 12, 5), ...cells(6, 12, 6), '8,7', '9,7', '10,7', '12,9'].sort();
        assert.deepStrictEqual(Object.keys(layer(r, 'Colliders')).sort(), solid, 'the counter and all behind it solid, the customer\'s side free');
        assert.deepStrictEqual(r.boundary, [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(r.transporters, [{ gridX: 9, gridY: 10, hidden: true, targetRoom: 'Osaka', targetX: 19, targetY: 17 }]);
        const placed = (room) => room.layers.flatMap((l) => Object.values(l.tiles || {}).map(name));
        assert.deepStrictEqual(placed(r).filter((k) => /^(office-|crabshop-|karaoke-in-|omiyage-in-|drugstore-in-)/.test(k) && k !== 'office-void-autotile_center'), [], 'no other shop\'s kit');
        for (const k of Object.keys(SHOPS).filter((k) => k !== 'ShopOsaka_19_16')) assert.ok(!placed(cfg.rooms[k]).some((p) => p.startsWith('okonomiyaki-in-')), k);
        // the whole counter is the till; nothing else in the room opens anything
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const Interactions = game('Interactions'), venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        for (const piece of ['counter-sauce', 'counter-teppan', 'counter-till']) {
            assert.deepStrictEqual({ ...Interactions.match(K(piece), r, venues) }, { kind: 'okonomiyaki', group: 'shop', footprint: true }, piece);
            assert.strictEqual(Interactions.match(K(piece), cfg.rooms.Osaka, venues), null, `${piece} outside the room`);
        }
        for (const k of [...['wall', 'sign', 'hood', 'menu', 'range', 'dresser'].map(K), 'izakaya-stool_0_0', 'osaka-beer-crates_0_0']) {
            assert.strictEqual(Interactions.match(k, r, venues), null, k);
        }
        assert.deepStrictEqual(items.filter((i) => venues.okonomiyaki.sells(i)).map((i) => i.id).sort(), ['edamame', 'highball', 'nama-beer', 'ramune']);
        assert.strictEqual(game('Shop.titleFor')('okonomiyaki', r), 'OKONOMIYAKI');
        assert.ok(!venues.okonomiyaki.buys && !venues.okonomiyaki.grills, 'it buys no fish and grills none');
        // played: up onto the middle stool and order; at either end of the counter on foot
        const { world } = worldWith(false);
        world.enter('ShopOsaka_19_16', 9, 9);
        let s = world.step('n');
        assert.ok(s.moved && world.here().y === 8);
        s = world.step('n');
        assert.ok(s.moved && world.here().y === 7 && s.seat && s.seat.kind === 'stool', 'onto the stool');
        s = world.step('n');
        assert.strictEqual(s.moved, false);
        assert.ok(/^Server says a line; opens the OKONOMIYAKI shop: /.test(world.describe(s.interaction)), world.describe(s.interaction));
        for (const x of [6, 12]) {
            world.enter('ShopOsaka_19_16', x, 7);
            const b = world.step('n');
            assert.ok(!b.moved && /^Server says a line; opens the OKONOMIYAKI shop: /.test(world.describe(b.interaction)), `on foot at ${x},7`);
        }
    });

    test('Osaka: the okonomiyaki house\'s nine sprites are in the house look, and the counter is one piece (#472)', () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const cfg = realConfig();
        const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
        // key: [cells wide, the most colours]
        const KIT = {
            wall: [1, 16], sign: [2, 16], hood: [3, 24], menu: [2, 16], range: [3, 24], dresser: [2, 16],
            'counter-sauce': [2, 24], 'counter-teppan': [3, 24], 'counter-till': [2, 24],
        };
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
        const read = {};
        for (const [piece, [cw, most]] of Object.entries(KIT)) {
            const key = `okonomiyaki-in-${piece}_0_0`;
            const im = read[piece] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
            const { width: w, height: h, data } = im;
            assert.deepStrictEqual([w, h], [cw * 64, 64], key);
            assert.deepStrictEqual({ ...cfg.spriteMetadata[key] }, { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }, key);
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
            assert.ok(count.size >= (piece === 'wall' ? 4 : 8) && count.size <= most, `${key}: ${count.size} colours`);
            for (const [c, n] of count) assert.ok(n <= opaque / 2, `${key}: ${c} is over half the sprite`);
            if (piece === 'wall') {
                for (let i = 3; i < data.length; i += 4) assert.strictEqual(data[i], 255, 'the wall tile fills its cell');
                continue;
            }
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[px(x, y) + 3] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (clear(x, y) || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) continue;
                assert.strictEqual(hex(data, px(x, y)), '0a1627', `${key}: (${x},${y}) is on the silhouette and not ink`);
            }
        }
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('okonomiyaki-in-')).sort(),
            Object.keys(KIT).map((p) => `okonomiyaki-in-${p}_0_0`).sort());
        // the three counter lengths meet with no outline between them: their end columns are alike, one run inked only at its ends
        const column = ({ width: w, height: h, data }, x) => Array.from({ length: h }, (_, y) => {
            const i = (y * w + x) * 4;
            return data[i + 3] ? hex(data, i) : null;
        });
        const counters = ['counter-sauce', 'counter-teppan', 'counter-till'].map((p) => read[p]);
        for (const end of ['first', 'last']) {
            const cols = counters.map((im) => column(im, end === 'first' ? 0 : im.width - 1));
            for (const c of cols) assert.deepStrictEqual(c, cols[0], `the ${end} columns differ`);
            const run = cols[0].map((c, y) => [c, y]).filter(([c]) => c);
            const ys = run.map(([, y]) => y);
            assert.strictEqual(ys[ys.length - 1] - ys[0] + 1, ys.length, `the ${end} column is one run`);
            assert.ok(run.every(([c], i) => (c === '0a1627') === (i < 2 || i >= run.length - 2)), `the ${end} column is inked only at its ends`);     // one doubled pixel each
        }
    });
};
