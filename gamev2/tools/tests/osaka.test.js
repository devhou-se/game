module.exports = ({ test, assert, game, realConfig }) => {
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
    // front, its stamp cell, its size and its door (the bottom row): every one is sealed until #398
    const FRONTS = [
        ['osaka-okonomiyaki-front', 18, 13, 3, 4, 19], ['osaka-crab-restaurant', 29, 12, 4, 5, 30],
        ['osaka-sign-tower-a', 45, 10, 3, 7, 46],
        ['osaka-oni-kushikatsu', 4, 33, 4, 5, 6], ['osaka-shogi-parlour', 9, 34, 3, 4, 10],
        ['osaka-gyoza-izakaya', 14, 33, 4, 5, 15], ['osaka-retro-arcade', 32, 33, 4, 5, 34],
        ['osaka-tachinomi', 40, 34, 3, 4, 41], ['osaka-dragon-ramen', 44, 33, 4, 5, 45],
    ];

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

    test('Osaka: the fronts stand on their rows with their doors sealed (#397)', () => {
        const { name, layer, colliders } = osaka();
        const coll = layer('Collidables');
        for (const [key, x, y, , h, door] of FRONTS) {
            assert.strictEqual(name(coll[`${x},${y}`]), `${key}_0_0`, `${key} at ${x},${y}`);
            const feet = y + h - 1;
            assert.strictEqual(feet, y < 30 ? 16 : 37, `${key}'s feet on the row of its block`);
            assert.ok(`${door},${feet}` in colliders, `${key}'s door ${door},${feet} is sealed`);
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
        assert.strictEqual(where('2025-11-03').Dylan, 'Osaka 14,18', '590 at the boat pier');
        assert.strictEqual(where('2025-11-07').Dylan, 'Osaka 31,18', '681 in Dotonbori, by the crab');
        assert.strictEqual(where('2025-11-02').Dylan, 'Osaka 39,19', '568 under the wheel');
        assert.strictEqual(where('2025-11-04').Dylan, 'Osaka 39,19', '615 under the wheel');
        assert.strictEqual(where('2025-11-05').Dylan, 'Osaka 14,6', '636 by the platform\'s vending machines');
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
        assert.deepStrictEqual([...ds.dotonbori.spots].sort(), ['the Don Takote discount store', 'the Dotonbori arch',
            'the Dotonbori boat pier', 'the Dotonbori ferris wheel', 'the crab sign']);
        assert.deepStrictEqual([...ds.shinsekai.spots].sort(), ['Tsutenkaku Tower', 'the Shinsekai gate']);
    });
};
