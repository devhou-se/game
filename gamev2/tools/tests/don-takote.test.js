// The Don Quijote stores (issues #373, #430): every store is one loud sales floor (tools/generate_discount_stores.py,
// drawn by tools/generate_discount_art.py) lit by its own signs at every hour (`neonLight`), with the chain's short
// list over its checkout; a purchase is saved and stamped. The room and sprite keys keep the parody name the
// store had until #442; the name a player reads is Don Quijote.
module.exports = ({ test, assert, fs, path, vm, GV2, ctx, game, load, shopWith }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const config = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const keysIn = (room) => room.layers.flatMap((L) => Object.values(L.tiles).map((i) => config.tilePalette[i]));
    const layerKeys = (room, name) => Object.values((room.layers.find((L) => L.name === name) || { tiles: {} }).tiles).map((i) => config.tilePalette[i]);
    const interactions = () => {
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');   // once: other tests load it too
        return game('Interactions');
    };
    const STORES = ['DonTakoteMarket_48_29', 'DonTakoteOsaka_15_16', 'DonTakoteSapporo_18_18'];
    const HOSTS = { DonTakoteMarket_48_29: 'Market', DonTakoteOsaka_15_16: 'Osaka', DonTakoteSapporo_18_18: 'Sapporo' };
    const GOODS = ['snacks', 'home', 'toys', 'beauty', 'drinks', 'party'].map((k) => `don-takote-goods-${k}_0_0`);
    const SPRITES = {
        'don-takote-floor_0_0': [64, 64], 'don-takote-goods-snacks_0_0': [64, 64], 'don-takote-goods-home_0_0': [64, 64],
        'don-takote-goods-toys_0_0': [64, 64], 'don-takote-pallet_0_0': [128, 64], 'don-takote-wagon_0_0': [128, 64],
        'don-takote-till_0_0': [128, 64], 'don-takote-baskets_0_0': [64, 64],
        // issue #430
        'don-takote-goods-beauty_0_0': [64, 64], 'don-takote-goods-drinks_0_0': [64, 64], 'don-takote-goods-party_0_0': [64, 64],
        'don-takote-goods-tower_0_0': [64, 128], 'don-takote-poster-geki_0_0': [128, 128], 'don-takote-poster-tokka_0_0': [128, 128],
        'don-takote-banner-sale_0_0': [128, 64], 'don-takote-banner-yasui_0_0': [128, 64], 'don-takote-sticker_0_0': [64, 64],
        'don-takote-beacon_0_0': [64, 64],
    };

    test('don quijote: the discount list is four everyday goods and Dagashi, sold nowhere else (#373)', () => {
        const VENUES = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        assert.deepStrictEqual(items.filter(VENUES.discount.sells).map(i => i.id),
            ['green-tea', 'canned-coffee', 'melon-pan', 'dagashi', 'fishing-rod', 'bicycle']);
        const dagashi = items.find(i => i.id === 'dagashi');
        assert.deepStrictEqual(Object.keys(VENUES).filter(v => VENUES[v].sells(dagashi)), ['discount']);
        assert.strictEqual(dagashi.icon.shape, 'sweets');
        assert.ok(VENUES.discount.buys, 'it still buys fish');
        const titleFor = game('Shop.titleFor');
        for (const key of STORES) {
            assert.strictEqual(titleFor('discount', config.rooms[key]), 'DON QUIJOTE', key);
            assert.strictEqual(titleFor('counter', config.rooms[key]), 'DON QUIJOTE', key);
        }
    });

    test('don quijote: in every store the checkout opens the discount list, the rest is flavour or nothing (#373, #430)', () => {
        const VENUES = game('Shop.VENUES'), I = interactions();
        const flavour = {
            'don-takote-wagon_0_0': 'bargain-wagon', 'don-takote-pallet_0_0': 'pallet', 'don-takote-goods-tower_0_0': 'stacked-goods',
            'don-takote-beacon_0_0': 'patrol-lamp', ...Object.fromEntries(GOODS.map((k) => [k, 'stacked-goods'])),
        };
        const nothing = ['don-takote-baskets_0_0', 'don-takote-floor_0_0', 'don-takote-banner-sale_0_0', 'don-takote-banner-yasui_0_0',
            'don-takote-sticker_0_0', 'don-takote-poster-geki_0_0', 'don-takote-poster-tokka_0_0'];
        for (const store of STORES) {
            const room = config.rooms[store], hit = I.match('don-takote-till_0_0', room, VENUES);
            assert.deepStrictEqual([hit.group, hit.kind], ['shop', 'discount'], store);
            for (const [key, kind] of Object.entries(flavour)) {
                const h = I.match(key, room, VENUES);
                assert.deepStrictEqual([h.group, h.kind], ['flavour', kind], key);
                assert.ok(h.say && h.say.length <= 100, `${key}: ${h.say}`);
            }
            for (const key of nothing) assert.strictEqual(I.match(key, room, VENUES), null, `${store}: ${key}`);
        }
    });

    test('don quijote: a Dagashi bought at the checkout is saved and stamps the card (#373)', () => {
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = config;
        s.shop.scene.roomManager = { currentRoom: 'DonTakoteSapporo_18_18', currentDistrict: () => 'DonTakoteSapporo_18_18' };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'discount', selected: 0, qty: 1 });
        s.shop.refreshStock();
        assert.deepStrictEqual(s.shop.stock.map(i => i.id), ['green-tea', 'canned-coffee', 'melon-pan', 'dagashi', 'fishing-rod', 'bicycle']);
        s.shop.selected = s.shop.stock.findIndex(i => i.id === 'dagashi');
        s.shop.buy(false);
        const toast = s.toasts.pop();
        assert.ok(/stamp 1 on your card$/.test(toast), toast);
        assert.strictEqual(s.saved().money, 1880);
        assert.strictEqual(s.saved().items.dagashi, 1);
        assert.strictEqual(s.saved().stamps.DonTakoteSapporo_18_18, 1);
    });

    test('don quijote: every store is one loud floor on the fixed box, mirrored or turned by its seed (#430)', () => {
        const pictures = new Set();
        for (const store of STORES) {
            const room = config.rooms[store], host = HOSTS[store];
            assert.deepStrictEqual([room.shopMenu, room.shopTitle, room.interior, room.neonLight, room.shopEnabled],
                ['discount', 'DON QUIJOTE', true, true, undefined], store);
            assert.ok(room.name.startsWith('Don Quijote · '), room.name);
            assert.deepStrictEqual(room.boundary, [[4, 4], [23, 4], [23, 14], [15, 14], [15, 15], [12, 15], [12, 14], [4, 14]]);
            const door = config.rooms[host].transporters.find((t) => t.targetRoom === store);
            assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom]), [12, 13, 14].map((x) => [x, 14, host]), store);
            assert.ok(door && door.targetX === 13 && door.targetY === 13, `${store}: its host's door leads to the mat`);
            const keys = keysIn(room), count = (k) => keys.filter((x) => x === k).length;
            // no konbini furniture (the dark void round the floor is every store's)
            assert.deepStrictEqual(keys.filter((k) => k.startsWith('office-') && k !== 'office-void-autotile_center'), [], store);
            assert.deepStrictEqual(['till', 'wagon', 'pallet', 'goods-tower', 'beacon'].map((k) => count(`don-takote-${k}_0_0`)), [1, 6, 6, 2, 2], store);
            assert.deepStrictEqual([layerKeys(room, 'Tops').filter((k) => k.startsWith('don-takote-banner-')).length,
                layerKeys(room, 'Over Floor').filter((k) => k === 'don-takote-sticker_0_0').length,
                keys.filter((k) => k.startsWith('don-takote-poster-')).length], [12, 14, 6], store);
            assert.ok(keys.filter((k) => GOODS.includes(k)).length >= 60, store);
            assert.deepStrictEqual(GOODS.filter((k) => !keys.includes(k)), [], `${store}: all six kinds of shelf`);
            // a warren: at most 90 of the 190 floor cells (x 4-22, y 4-13) are free. A sticker lies on a free cell; a
            // banner is laid on two cells of goods and hangs over the free aisle below them, so it hides no one
            const solid = new Set(room.layers.filter((L) => L.collision).flatMap((L) => Object.keys(L.tiles)));
            let free = 0;
            for (let y = 4; y <= 13; y++) for (let x = 4; x <= 22; x++) if (!solid.has(`${x},${y}`)) free++;
            assert.ok(free <= 90, `${store}: ${free} free floor cells`);
            for (const L of room.layers.filter((l) => l.name === 'Tops' || l.name === 'Over Floor')) {
                for (const [xy, t] of Object.entries(L.tiles)) {
                    const k = config.tilePalette[t], [x, y] = xy.split(',').map(Number);
                    if (k === 'don-takote-sticker_0_0') assert.ok(!solid.has(xy), `${store}: a sticker on a solid cell ${xy}`);
                    if (!k.startsWith('don-takote-banner-')) continue;
                    for (const dx of [0, 1]) {
                        assert.ok(solid.has(`${x + dx},${y}`), `${store}: ${k} at ${x + dx},${y} is not on goods`);
                        assert.ok(!solid.has(`${x + dx},${y + 1}`), `${store}: ${k} at ${x + dx},${y} hangs over no aisle`);
                    }
                }
            }
            pictures.add(JSON.stringify(room.layers.find((L) => L.name === 'Collidables').tiles));
        }
        assert.strictEqual(pictures.size, STORES.length, 'no two stores are the same picture');
    });

    test('don quijote: a neonLight interior is lit at every hour, and every store has halos that pulse (#430)', () => {
        const src = (f) => fs.readFileSync(path.join(GV2, 'src', f), 'utf8');
        if (!game('typeof DayNight !== "undefined"')) vm.runInContext(src('DayNight.js'), ctx, { filename: 'DayNight.js' });
        if (!game('typeof Glows !== "undefined"')) vm.runInContext(src('utils/Glows.js'), ctx, { filename: 'Glows.js' });
        const D = game('DayNight'), G = game('Glows'), periods = ['dawn', 'day', 'dusk', 'night'];
        assert.deepStrictEqual(periods.map((p) => D.gradeFor({ interior: true, neonLight: true }, p)), periods.map(() => D.NEON));
        assert.strictEqual(D.NEON.lights, true);
        assert.deepStrictEqual(periods.map((p) => D.gradeFor({ interior: true, neonLight: true, daylight: true }, p)), periods.map((p) => D.GRADES[p] || null));
        assert.deepStrictEqual(periods.map((p) => D.gradeFor({ neonLight: true }, p)), periods.map((p) => D.GRADES[p] || null));
        for (const store of STORES) {
            const halos = keysIn(config.rooms[store]).flatMap((k) => G.place(0, 0, 64, G.spotsFor(k, config.spriteMetadata[k])));
            const animated = halos.filter((h) => G.animated(h));
            assert.ok(halos.length >= 12 && animated.length >= 8, `${store}: ${halos.length} halos, ${animated.length} moving`);
            assert.deepStrictEqual(halos.filter((h) => h.pulse && h.pulse.period < 500), [], `${store}: no pulse faster than two a second`);
        }
    });

    test('don quijote: the sales floor sprites are in the sheets\' colours, at their sizes (#373, #430)', () => {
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
            const poster = key.startsWith('don-takote-poster-'), sticker = key === 'don-takote-sticker_0_0';
            assert.deepStrictEqual([meta.anchorX, meta.anchorY, meta.depthBias], [32 / w, 32 / h, poster ? 1 : undefined], key);
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
            assert.deepStrictEqual([im.width, im.height], [w, h], key);
            const counts = new Map(), stringsAt = new Set();
            let opaque = 0;
            for (let i = 0; i < im.data.length; i += 4) {
                const a = im.data[i + 3];
                assert.ok(a === 0 || a === 255, `${key}: half-clear pixel`);
                if (!a) continue;
                // a banner is the lower half of the goods cell behind an aisle: above y 36, only its two strings
                if (key.startsWith('don-takote-banner-') && Math.floor(i / 4 / w) < 36) stringsAt.add(`${(i / 4) % w}`);
                const c = hex(im.data, i);
                assert.ok(known.has(c), `${key}: ${c} is not a sheet colour`);
                counts.set(c, (counts.get(c) || 0) + 1);
                opaque++;
            }
            if (key === 'don-takote-floor_0_0') {
                assert.strictEqual(opaque, w * h, 'the floor tile is fully opaque');
                continue;
            }
            assert.ok(stringsAt.size <= 12, `${key}: drawn above y 36 in ${stringsAt.size} columns, more than two strings`);
            const [lo, hi] = poster ? [8, 24] : sticker ? [3, 8] : [8, 16];
            assert.ok(counts.size >= lo && counts.size <= hi, `${key}: ${counts.size} colours`);
            assert.ok(Math.max(...counts.values()) <= opaque / 2, `${key}: one colour covers over half`);
            assert.ok(sticker || counts.has('0a1627'), `${key}: no ink outline`);
        }
    });

    test('don quijote: the store goes by its real name and its penguin (#442)', () => {
        for (const store of STORES) {
            assert.ok(config.rooms[store].name.startsWith('Don Quijote · '), config.rooms[store].name);
            assert.strictEqual(config.rooms[store].shopTitle, 'DON QUIJOTE', store);
        }
        assert.strictEqual(game('Shop.titleFor')('discount'), 'DON QUIJOTE');
        const text = JSON.stringify(config);
        assert.ok(!/D[ao]n Takote/i.test(text) && !text.includes('タコーテ'), 'the old name is gone from config');
        for (const host of ['Market', 'Osaka', 'Sapporo']) {
            const lists = Object.values(config.districts[host] || {}).filter((d) => (d.spots || []).includes('the Don Quijote discount store'));
            assert.strictEqual(lists.length, 1, `${host}: one district holds the store's spot`);
        }
        // the sign is a picture: its text is read from the tool that draws it
        const tool = fs.readFileSync(path.join(GV2, 'tools', 'extract_city.py'), 'utf8');
        assert.ok(tool.includes("text='ドン・キホーテ'") && tool.includes("sub='驚安の殿堂'"), 'the sign reads ドン・キホーテ over 驚安の殿堂');
        // where the mascot stands on the facade: a blue penguin, not a red octopus
        const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'discount-store_0_0.png')));
        const count = (cs) => {
            let n = 0;
            for (let y = 34; y <= 80; y++) for (let x = 16; x <= 60; x++) {
                const i = (y * im.width + x) * 4;
                if (im.data[i + 3] === 255 && cs.includes(im.data.slice(i, i + 3).toString('hex'))) n++;
            }
            return n;
        };
        assert.ok(count(['5a86de', '425faa', '314b8e']) > count(['e78d7b', 'd16b56', 'aa4d31', '8a3a22']), 'the mascot is blue');
        assert.ok(count(['fafcfd']) > 0, 'the mascot has a white face');
    });
};
