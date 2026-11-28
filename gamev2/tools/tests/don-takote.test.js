// Sapporo's Don Takote (issue #373): a sales floor of its own (tools/generate_discount_stores.py, drawn by
// tools/generate_discount_art.py) and its own short list over the checkout; a purchase is saved and stamped.
// Market's and Osaka's stores keep the konbini floor.
module.exports = ({ test, assert, fs, path, GV2, game, load, shopWith }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const config = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const keysIn = (room) => room.layers.flatMap((L) => Object.values(L.tiles).map((i) => config.tilePalette[i]));
    const interactions = () => {
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');   // once: other tests load it too
        return game('Interactions');
    };
    const SPRITES = {
        'don-takote-floor_0_0': [64, 64], 'don-takote-goods-snacks_0_0': [64, 64], 'don-takote-goods-home_0_0': [64, 64],
        'don-takote-goods-toys_0_0': [64, 64], 'don-takote-pallet_0_0': [128, 64], 'don-takote-wagon_0_0': [128, 64],
        'don-takote-till_0_0': [128, 64], 'don-takote-baskets_0_0': [64, 64],
    };

    test('don takote sapporo: the discount list is four everyday goods and Dagashi, sold nowhere else (#373)', () => {
        const VENUES = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        assert.deepStrictEqual(items.filter(VENUES.discount.sells).map(i => i.id),
            ['green-tea', 'canned-coffee', 'melon-pan', 'dagashi', 'fishing-rod']);
        const dagashi = items.find(i => i.id === 'dagashi');
        assert.deepStrictEqual(Object.keys(VENUES).filter(v => VENUES[v].sells(dagashi)), ['discount']);
        assert.strictEqual(dagashi.icon.shape, 'sweets');
        assert.ok(VENUES.discount.buys, 'it still buys fish');
        const room = config.rooms.DonTakoteSapporo, titleFor = game('Shop.titleFor');
        assert.strictEqual(titleFor('discount', room), 'DON TAKOTE');
        assert.strictEqual(titleFor('counter', room), 'DON TAKOTE');
    });

    test('don takote sapporo: the checkout opens the discount list, the goods are flavour (#373)', () => {
        const VENUES = game('Shop.VENUES'), I = interactions(), room = config.rooms.DonTakoteSapporo;
        const hit = I.match('don-takote-till_0_0', room, VENUES);
        assert.deepStrictEqual([hit.group, hit.kind], ['shop', 'discount']);
        const flavour = {
            'don-takote-goods-snacks_0_0': 'stacked-goods', 'don-takote-goods-home_0_0': 'stacked-goods',
            'don-takote-goods-toys_0_0': 'stacked-goods', 'don-takote-wagon_0_0': 'bargain-wagon', 'don-takote-pallet_0_0': 'pallet',
        };
        for (const [key, kind] of Object.entries(flavour)) {
            const h = I.match(key, room, VENUES);
            assert.deepStrictEqual([h.group, h.kind], ['flavour', kind], key);
            assert.ok(h.say && h.say.length <= 100, `${key}: ${h.say}`);
        }
        assert.strictEqual(I.match('don-takote-baskets_0_0', room, VENUES), null);
        assert.strictEqual(I.match('don-takote-floor_0_0', room, VENUES), null);
        assert.strictEqual(I.match('office-counter2_0_0', config.rooms.DonTakoteOsaka, VENUES).kind, 'counter');
    });

    test('don takote sapporo: a Dagashi bought at the checkout is saved and stamps the card (#373)', () => {
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = config;
        s.shop.scene.roomManager = { currentRoom: 'DonTakoteSapporo', currentDistrict: () => 'DonTakoteSapporo' };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'discount', selected: 0, qty: 1 });
        s.shop.refreshStock();
        assert.deepStrictEqual(s.shop.stock.map(i => i.id), ['green-tea', 'canned-coffee', 'melon-pan', 'dagashi', 'fishing-rod']);
        s.shop.selected = s.shop.stock.findIndex(i => i.id === 'dagashi');
        s.shop.buy(false);
        const toast = s.toasts.pop();
        assert.ok(/stamp 1 on your card$/.test(toast), toast);
        assert.strictEqual(s.saved().money, 1880);
        assert.strictEqual(s.saved().items.dagashi, 1);
        assert.strictEqual(s.saved().stamps.DonTakoteSapporo, 1);
    });

    test('don takote sapporo: its own floor on the fixed plan; Market and Osaka keep the konbini floor (#373)', () => {
        const room = config.rooms.DonTakoteSapporo;
        assert.deepStrictEqual([room.shopMenu, room.shopTitle, room.interior, room.shopEnabled], ['discount', 'DON TAKOTE', true, undefined]);
        assert.deepStrictEqual(room.boundary, [[4, 4], [23, 4], [23, 14], [15, 14], [15, 15], [12, 15], [12, 14], [4, 14]]);
        assert.deepStrictEqual(room.transporters.map(t => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY]),
            [12, 13, 14].map(x => [x, 14, 'Sapporo', 18, 19]));
        const keys = keysIn(room), count = (k) => keys.filter(x => x === k).length;
        // no konbini furniture (the dark void round the floor is every store's)
        assert.deepStrictEqual(keys.filter(k => k.startsWith('office-') && k !== 'office-void-autotile_center'), []);
        assert.strictEqual(count('don-takote-till_0_0'), 1);
        assert.strictEqual(count('don-takote-wagon_0_0'), 4);
        assert.ok(keys.filter(k => k.startsWith('don-takote-goods-')).length >= 40);
        for (const host of ['Market', 'Osaka']) {
            const other = config.rooms[`DonTakote${host}`], ks = keysIn(other);
            assert.strictEqual(other.shopMenu, undefined, host);
            assert.ok(!ks.includes('don-takote-floor_0_0') && ks.includes('office-counter2_0_0'), host);
        }
    });

    test('don takote sapporo: the sales floor sprites are in the sheets\' colours, at their sizes (#373)', () => {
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
        for (const [key, [w, h]] of Object.entries(SPRITES)) {
            const meta = config.spriteMetadata[key];
            assert.deepStrictEqual([meta.anchorX, meta.anchorY, meta.depthBias], [32 / w, 32 / h, undefined], key);
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
            assert.deepStrictEqual([im.width, im.height], [w, h], key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < im.data.length; i += 4) {
                const a = im.data[i + 3];
                assert.ok(a === 0 || a === 255, `${key}: half-clear pixel`);
                if (!a) continue;
                const c = hex(im.data, i);
                assert.ok(known.has(c), `${key}: ${c} is not a sheet colour`);
                counts.set(c, (counts.get(c) || 0) + 1);
                opaque++;
            }
            if (key === 'don-takote-floor_0_0') {
                assert.strictEqual(opaque, w * h, 'the floor tile is fully opaque');
                continue;
            }
            assert.ok(counts.size >= 8 && counts.size <= 16, `${key}: ${counts.size} colours`);
            assert.ok(Math.max(...counts.values()) <= opaque / 2, `${key}: one colour covers over half`);
            assert.ok(counts.has('0a1627'), `${key}: no ink outline`);
        }
    });
};
