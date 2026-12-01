// Issue #371: Tanukikoji's souvenir shop (ShopSapporo_19_37) and drugstore (ShopSapporo_36_37) have floors of their own
// (tools/generate_houses.py OMIYAGE and DRUGSTORE, sprites from tools/generate_house_art.py) and lists of their
// own: SAPPORO OMIYAGE, three Hokkaido sweets, and the drugstore's three with Ukon Tonic.
module.exports = ({ test, assert, fs, path, GV2, game, shopWith }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const at = (r, n, x, y) => name(layer(r, n)[`${x},${y}`]);
    const ctx = require('vm').createContext({ window: {} });
    require('vm').runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'Interactions.js'), 'utf8') + '\nthis.Interactions = Interactions;', ctx);

    test('Tanukikoji shop floors: the souvenir shop and the drugstore are laid out as their own (#371)', () => {
        const s1 = cfg.rooms.ShopSapporo_19_37, s3 = cfg.rooms.ShopSapporo_36_37;
        // what stays: name, not a store, the marker and the way out
        for (const [r, title, menu, door] of [[s1, 'Souvenirs · Sapporo', 'omiyage', [19, 37]], [s3, 'Drugstore · Sapporo', 'drugstore', [36, 37]]]) {
            assert.strictEqual(r.name, title);
            assert.ok(r.interior === true && r.shopEnabled === false && r.shopMenu === menu, title);
            assert.deepStrictEqual(r.shop, { host: 'Sapporo', door, type: menu });
            assert.deepStrictEqual(r.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY]), [[9, 10, 'Sapporo', door[0], door[1] + 1]]);
            assert.strictEqual(at(r, 'Over Floor', 9, 10), 'lobby-mat_0_0');
        }
        // the souvenir shop: boards, its own wall, the sign over the open middle, racks, counter, crates and boxes
        for (let x = 6; x <= 12; x++) {
            assert.strictEqual(at(s1, 'Collidables', x, 4), 'omiyage-in-wall_0_0', `wall ${x}`);
            for (let y = 5; y <= 9; y++) assert.strictEqual(at(s1, 'Floor', x, y), 'home-wood-floor_0_0', `floor ${x},${y}`);
        }
        assert.strictEqual(at(s1, 'Floor', 9, 10), 'home-wood-floor_0_0');
        assert.strictEqual(at(s1, 'Other', 8, 4), 'omiyage-in-sign_0_0');
        const want1 = { '6,5': 'omiyage-in-rack_0_0', '11,5': 'omiyage-in-rack_0_0', '7,7': 'omiyage-in-counter_0_0',
            '10,7': 'omiyage-in-crates_0_0', '11,7': 'omiyage-in-boxes_0_0', '6,9': 'omiyage-in-boxes_0_0', '12,9': 'omiyage-in-crates_0_0' };
        assert.deepStrictEqual(Object.fromEntries(Object.entries(layer(s1, 'Collidables')).map(([k, t]) => [k, name(t)])
            .filter(([k]) => +k.split(',')[1] >= 5)), want1);
        for (const xy of ['8,5', '9,5', '10,5', '7,8', '8,8']) assert.ok(!(xy in layer(s1, 'Colliders')), `${xy} is free`);
        // (the void round the room is every interior's office-void)
        const all1 = s1.layers.flatMap((l) => Object.values(l.tiles || {}).map(name)).filter((k) => k !== 'office-void-autotile_center');
        assert.ok(!all1.some((k) => /^office-/.test(k)), 'no office furniture, wall or poster in the souvenir shop');
        // the drugstore: the konbini's pale chequer, the white wall, the sign, shelves, cabinet, counter, baskets
        for (let x = 6; x <= 12; x++) {
            assert.strictEqual(at(s3, 'Collidables', x, 4), 'office-wall-white_0_0', `wall ${x}`);
            for (let y = 5; y <= 9; y++) assert.strictEqual(at(s3, 'Floor', x, y), `konbini-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`, `floor ${x},${y}`);
        }
        assert.strictEqual(at(s3, 'Other', 8, 4), 'drugstore-in-sign_0_0');
        const want3 = { '6,5': 'drugstore-in-shelf-drinks_0_0', '7,5': 'drugstore-in-shelf-drinks_0_0', '8,5': 'drugstore-in-cabinet_0_0',
            '11,5': 'drugstore-in-shelf-aid_0_0', '12,5': 'drugstore-in-shelf-aid_0_0', '8,6': 'drugstore-in-counter_0_0',
            '6,9': 'drugstore-in-basket_0_0', '12,9': 'drugstore-in-basket_0_0' };
        assert.deepStrictEqual(Object.fromEntries(Object.entries(layer(s3, 'Collidables')).map(([k, t]) => [k, name(t)])
            .filter(([k]) => +k.split(',')[1] >= 5)), want3);
        for (const xy of ['8,7', '9,7', '10,7']) assert.ok(!(xy in layer(s3, 'Colliders')), `${xy} is free: the counter is served from it`);
        const all3 = s3.layers.flatMap((l) => Object.values(l.tiles || {}).map(name)).filter((k) => k !== 'office-void-autotile_center');
        assert.deepStrictEqual([...new Set(all3.filter((k) => /^office-/.test(k)))], ['office-wall-white_0_0']);
    });

    test('Tanukikoji shop lists: SAPPORO OMIYAGE is three Hokkaido sweets, the drugstore adds a tonic (#371)', () => {
        const items = Array.from(game('Shop.DEFAULT_ITEMS')), VENUES = game('Shop.VENUES');
        const sells = (v) => items.filter(VENUES[v].sells).map((i) => i.id);
        assert.strictEqual(VENUES.omiyage.title, 'SAPPORO OMIYAGE');
        assert.ok(VENUES.omiyage.title.length <= 'VENDING MACHINE'.length);
        assert.deepStrictEqual(sells('omiyage'), ['shiroi-biscuit', 'butter-sand', 'melon-jelly']);
        assert.deepStrictEqual(sells('drugstore'), ['zone-energy', 'green-tea', 'canned-coffee', 'ukon-tonic']);
        assert.deepStrictEqual(sells('souvenirs'), ['green-tea', 'ramune', 'melon-pan'], 'the other towns\' souvenir list is as it was');
        for (const id of ['shiroi-biscuit', 'butter-sand', 'melon-jelly', 'ukon-tonic']) {
            const home = id === 'ukon-tonic' ? 'drugstore' : 'omiyage';
            const others = Object.keys(VENUES).filter((v) => v !== home && sells(v).includes(id));
            assert.deepStrictEqual(others, [], `${id} is sold only at the ${home}`);
        }
    });

    test('Tanukikoji shop lists: a purchase at each counter is paid for and saved (#371)', () => {
        for (const [kind, id, price] of [['omiyage', 'shiroi-biscuit', 360], ['drugstore', 'ukon-tonic', 350]]) {
            const { shop, saved } = shopWith({ v: 4, money: 2000, items: {}, energy: 0 });
            Object.assign(shop, { visible: true, mode: 'buy', kind, qty: 1 });
            shop.refreshStock();
            shop.selected = shop.stock.findIndex((i) => i.id === id);
            assert.ok(shop.selected >= 0, `${kind} stocks ${id}`);
            shop.buy(false);
            assert.strictEqual(shop.money, 2000 - price, kind);
            assert.strictEqual(shop.items[id], 1, kind);
            assert.strictEqual(saved().money, 2000 - price, kind);
            assert.strictEqual(saved().items[id], 1, kind);
        }
    });

    test('Tanukikoji shop bumps: the counters open their lists, six pieces say a line, the sign and cabinet nothing (#371)', () => {
        for (const [key, room] of [['omiyage-in-counter_0_0', 'ShopSapporo_19_37'], ['drugstore-in-counter_0_0', 'ShopSapporo_36_37']]) {
            const r = cfg.rooms[room];
            const hit = ctx.Interactions.match(key, r, { [r.shopMenu]: {} });
            assert.deepStrictEqual({ ...hit }, { kind: r.shopMenu, group: 'shop', footprint: true }, key);
        }
        const r = cfg.rooms.ShopSapporo_19_37;
        for (const [key, kind] of [['omiyage-in-sign_0_0', 'omiyage-sign'], ['omiyage-in-rack_0_0', 'omiyage-rack'],
            ['omiyage-in-crates_0_0', 'omiyage-boxes'], ['omiyage-in-boxes_0_0', 'omiyage-boxes'], ['drugstore-in-shelf-drinks_0_0', 'tonics'],
            ['drugstore-in-shelf-aid_0_0', 'first-aid'], ['drugstore-in-basket_0_0', 'sale-basket']]) {
            const hit = ctx.Interactions.match(key, r, {});
            assert.ok(hit && hit.kind === kind && hit.group === 'flavour', key);
            assert.ok(typeof hit.say === 'string' && hit.say.length > 0 && hit.say.length <= 100, key);
        }
        for (const key of ['drugstore-in-sign_0_0', 'drugstore-in-cabinet_0_0']) assert.strictEqual(ctx.Interactions.match(key, r, {}), null, key);
    });

    test.slow('Tanukikoji shop art: the twelve sprites are in the house look (#371)', () => {
        const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
        // key: [cells wide, the most colours]
        const KIT = {
            'omiyage-in-wall_0_0': [1, 16], 'omiyage-in-sign_0_0': [3, 24], 'omiyage-in-rack_0_0': [2, 24],
            'omiyage-in-counter_0_0': [2, 24], 'omiyage-in-crates_0_0': [1, 16], 'omiyage-in-boxes_0_0': [1, 16],
            'drugstore-in-sign_0_0': [3, 24], 'drugstore-in-cabinet_0_0': [3, 24], 'drugstore-in-counter_0_0': [3, 24],
            'drugstore-in-shelf-drinks_0_0': [1, 16], 'drugstore-in-shelf-aid_0_0': [1, 16], 'drugstore-in-basket_0_0': [1, 16],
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
        const lit = new Set(['f2c66a', 'fbe6a4', 'f9c22e', 'f0943a', 'e8623a']);
        for (const [key, [cw, most]] of Object.entries(KIT)) {
            const { width: w, height: h, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
            assert.deepStrictEqual([w, h], [cw * 64, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }, key);
            assert.strictEqual(cfg.tileNames[key], key.replace(/_0_0$/, ''), key);
            const px = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const v = data.readUInt32BE(px(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(px(x + dx, y + dy)) === v), `${key}: (${x},${y}) is not a 2x2 block`);
            }
            const colours = new Set();
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: a half-clear pixel`);
                if (!data[i + 3]) continue;
                const c = hex(data, i);
                assert.ok(!lit.has(c), `${key}: ${c} is lit yellow`);
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                colours.add(c);
            }
            assert.ok(colours.size >= 8 && colours.size <= most, `${key}: ${colours.size} colours`);
            if (key === 'omiyage-in-wall_0_0') {
                for (let i = 3; i < data.length; i += 4) assert.strictEqual(data[i], 255, 'the wall tile fills its cell');
                continue;
            }
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[px(x, y) + 3] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (clear(x, y) || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) continue;
                assert.strictEqual(hex(data, px(x, y)), '172459', `${key}: (${x},${y}) is on the silhouette and not navy`);
            }
        }
    });
};
