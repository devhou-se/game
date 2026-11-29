// The Nakamise stall halls of Asakusa (issue #479): two buildings on the temple approach that had no door, opened
// through tools/shopfronts.py with a door sprite of their own in their wall of shrine-walls tiles, each into a shop
// floor of its own kind (tools/generate_houses.py NAKAMISE) drawn in tools/generate_house_art.py.
module.exports = ({ test, assert, fs, path, vm, GV2, realConfig, shopWith, require }) => {
    const { spawnSync } = require('child_process');
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const tiles = (room, n) => ((room.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (room, n) => Object.entries(tiles(room, n)).map(([xy, t]) => [xy, name(t)]);
    const DOORS = { ShopMarket_22_37: 22, ShopMarket_33_37: 33 };
    const interactions = () => {
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'Interactions.js'), 'utf8') + '\nthis.Interactions = Interactions;', ctx);
        return ctx.Interactions;
    };

    test('Nakamise: the two halls open into a stall room each, the same room (#479)', () => {
        const shops = Object.keys(cfg.rooms).filter((k) => (cfg.rooms[k].shop || {}).host === 'Market').sort();
        assert.deepStrictEqual(shops, ['ShopMarket_22_37', 'ShopMarket_33_37']);
        for (const [key, x] of Object.entries(DOORS)) {
            const room = cfg.rooms[key];
            assert.strictEqual(room.name, `Nakamise · Asakusa ${x === 22 ? 1 : 2}`);
            assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'souvenirs', key);
            assert.deepStrictEqual(room.shop, { host: 'Market', door: [x, 37], type: 'souvenirs' });
            assert.deepStrictEqual(room.boundary, [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
            assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
                [[9, 10, 'Market', x, 38, true]]);
            const want = [];
            for (let c = 6; c <= 12; c++) want.push([`${c},4`, 'nakamise-in-wall_0_0']);
            want.push(['6,5', 'nakamise-in-stall-fans_0_0'], ['11,5', 'nakamise-in-stall-cats_0_0'], ['7,7', 'nakamise-in-counter_0_0'],
                ['11,7', 'nakamise-in-senbei_0_0'], ['6,9', 'nakamise-in-senbei_0_0'], ['12,9', 'nakamise-in-senbei_0_0']);
            assert.deepStrictEqual(named(room, 'Collidables').sort(), want.sort(), key);
            assert.deepStrictEqual(named(room, 'Other'), [['8,4', 'nakamise-in-sign_0_0']]);
            assert.deepStrictEqual(named(room, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
            const walk = ['9,10'];
            for (let c = 6; c <= 12; c++) for (let r = 5; r <= 9; r++) walk.push(`${c},${r}`);
            assert.deepStrictEqual(named(room, 'Floor').filter(([, k]) => k === 'nakamise-in-floor_0_0').map(([xy]) => xy).sort(), walk.sort());
        }
        assert.deepStrictEqual(cfg.rooms.ShopMarket_22_37.layers, cfg.rooms.ShopMarket_33_37.layers, 'both halls get the same room');
    });

    test('Nakamise: the street wall carries the door sprite, open into its room; the temple keeps its doors (#479)', () => {
        const m = cfg.rooms.Market;
        const coll = tiles(m, 'Collidables');
        const doors = Object.keys(coll).filter((xy) => name(coll[xy]) === 'nakamise-door_0_0').sort();
        assert.deepStrictEqual(doors, ['22,37', '33,37']);
        const colliders = tiles(m, 'Colliders');
        for (const x of [22, 33]) {
            assert.strictEqual(tiles(m, 'Non-Collidables')[`${x},37`], undefined, 'the lattice is taken off the door');
            assert.strictEqual(name(coll[`${x - 1},37`]), 'shrine-walls_4_1');
            assert.strictEqual(name(coll[`${x + 1},37`]), 'shrine-walls_7_1');
            assert.ok(colliders[`${x - 1},37`] !== undefined && colliders[`${x + 1},37`] !== undefined, 'the wall either side stays solid');
            assert.strictEqual(colliders[`${x},37`], undefined, 'no collider on the door');
            const t = m.transporters.filter((t) => t.gridX === x && t.gridY === 37);
            assert.deepStrictEqual(t.map((t) => [t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
                [[x === 22 ? 'ShopMarket_22_37' : 'ShopMarket_33_37', 9, 9, true]]);
        }
        const leaves = m.transporters.filter((t) => name(coll[`${t.gridX},${t.gridY}`]) === 'shrine-walls_2_2');
        assert.ok(leaves.length >= 2 && leaves.every((t) => t.targetRoom === 'TempleMarket1'), JSON.stringify(leaves));
    });

    test('Nakamise: the counter sells the souvenirs list, the stalls and jars say a line (#479)', () => {
        const I = interactions();
        const room = cfg.rooms.ShopMarket_22_37;
        assert.deepStrictEqual({ ...I.match('nakamise-in-counter_0_0', room, { souvenirs: {} }) }, { kind: 'souvenirs', group: 'shop', footprint: true });
        assert.strictEqual(I.match('nakamise-in-counter_0_0', cfg.rooms.Market, { souvenirs: {} }), null);
        for (const [key, kind] of [['nakamise-in-stall-fans_0_0', 'nakamise-fans'], ['nakamise-in-stall-cats_0_0', 'nakamise-cats'],
            ['nakamise-in-senbei_0_0', 'nakamise-senbei']]) {
            const h = I.match(key, room, {});
            assert.ok(h && h.kind === kind && h.group === 'flavour', key);
            assert.ok(h.say === h.say.toLowerCase() && h.say.length <= 100, h.say);
        }
        for (const key of ['nakamise-in-wall_0_0', 'nakamise-in-sign_0_0', 'nakamise-in-floor_0_0', 'nakamise-door_0_0']) {
            assert.strictEqual(I.match(key, room, {}), null, key);
        }
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = realConfig();
        s.shop.scene.roomManager = { currentRoom: 'ShopMarket_22_37', currentDistrict: () => 'ShopMarket_22_37' };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'souvenirs', selected: 0, qty: 1 });
        s.shop.refreshStock();
        s.shop.selected = s.shop.stock.findIndex((i) => i.id === 'ramune');
        assert.ok(s.shop.selected >= 0, 'Ramune is on the list');
        s.shop.buy(false);
        const said = s.toasts.pop();
        assert.ok(/bought Ramune/.test(said) && !/stamp/.test(said), said);
        assert.ok(s.shop.money < 2000);
        assert.strictEqual(s.saved().items.ramune, 1);
        assert.deepStrictEqual({ ...s.saved().stamps }, {}, 'not a store: no stamp');
    });

    test("Nakamise: the sprites are drawn in the pack's colours, the door in its wall's (#479)", () => {
        const png = require('./png');
        const src = fs.readFileSync(path.join(GV2, 'tools', 'house_look.py'), 'utf8');
        const ramps = src.slice(src.indexOf('RAMPS = {'), src.indexOf('}.items()}'));
        const PALETTE = new Set([...ramps.matchAll(/'([0-9a-f ]{6,})'/g)].flatMap((m) => m[1].split(' ')).concat(['0a1627']));
        assert.ok(PALETTE.size > 30, 'the ramps were read');
        const read = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
        const pixel = (im) => (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
        const wall = read('shrine-walls_6_1');
        const wallAt = pixel(wall);
        const WALL = new Set();
        for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) WALL.add(wallAt(x, y)[0]);
        // key: [cells wide, cells high, stands (outlined), clear pixels allowed]
        const SPRITES = { 'door': [1, 1, false, false], 'in-floor': [1, 1, false, false], 'in-wall': [1, 1, false, false],
            'in-sign': [3, 1, false, true], 'in-stall-fans': [2, 1, true, true], 'in-stall-cats': [2, 1, true, true],
            'in-counter': [2, 1, true, true], 'in-senbei': [1, 1, true, true] };
        for (const [what, [cw, ch, stands, clear]] of Object.entries(SPRITES)) {
            const key = `nakamise-${what}_0_0`;
            const im = read(key);
            const at = pixel(im);
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `nakamise-${what}`);
            const seen = new Set();
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                assert.ok(clear || a === 255, `${key} ${x},${y}: clear`);
                if (a !== 255) continue;
                const ok = what === 'door' ? PALETTE.has(c) || WALL.has(c) : PALETTE.has(c);
                assert.ok(ok, `${key}: ${c} is not a house-look tone`);
                seen.add(c);
                if (stands) {
                    const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                        const nx = x + dx, ny = y + dy;
                        return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                    });
                    assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
                }
            }
            assert.ok(seen.size >= 3 && seen.size <= 24, `${key}: ${seen.size} colours`);
        }
        const door = read('nakamise-door_0_0');
        const doorAt = pixel(door);
        for (const y of [...Array(10).keys(), 58, 59, 60, 61, 62, 63]) {
            for (let x = 0; x < 64; x++) {
                assert.deepStrictEqual(doorAt(x, y), wallAt(x, y), `the door's beam and sill run through the wall's: ${x},${y}`);
            }
        }
    });

    test('Nakamise: the tables declare the door and its floor, and the audit passes (#479)', () => {
        const snippet = ['import json, shopfronts as sf, roomgen as rg, generate_houses as gh',
            'print(json.dumps({"front": sf.FRONTS.get("nakamise-door"), "doors": rg.SHOP_DOORS.get("nakamise-door_0_0"),',
            '    "layout": "nakamise" in gh.SHOP_LAYOUTS, "type": gh.SHOP_TYPES.get("nakamise-door"), "audit": sf.audit(".")}))'].join('\n');
        const run = spawnSync('python3', ['-c', snippet], { cwd: GV2, encoding: 'utf8', timeout: 120000,
            env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        assert.deepStrictEqual(out.front, { interior: 'nakamise' });
        assert.deepStrictEqual(out.doors, [[0, 0]]);
        assert.ok(out.layout);
        assert.deepStrictEqual(out.type, ['Nakamise', 'souvenirs', 'office-shelf-snacks_0_0']);
        assert.deepStrictEqual(out.audit, []);
    });
};
