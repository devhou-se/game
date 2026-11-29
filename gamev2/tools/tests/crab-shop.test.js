// The crab shop of Tanukikoji in Sapporo (issue #370): its own seafood over its own counter, in a room of its
// own (tools/generate_houses.py SHOP_LAYOUTS), drawn in the house look (tools/generate_house_art.py).
module.exports = ({ test, assert, fs, path, vm, GV2, game, realConfig, shopWith, require }) => {
    const SEAFOOD = ['kani-bento', 'sushi', 'ika-yaki', 'kaisen-don'];
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const room = cfg.rooms.ShopSapporo_26_37;
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (n) => ((room.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (n) => Object.entries(layer(n)).map(([xy, t]) => [xy, name(t)]);

    test('the crab shop sells four seafood foods and nothing else, and nowhere else sells them (#370)', () => {
        const venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        const kinds = Object.keys(game('Shop.EFFECT_KINDS'));
        const sold = items.filter(venues.crab.sells);
        assert.deepStrictEqual(sold.map((i) => i.id), SEAFOOD);
        for (const i of sold) {
            assert.ok(i.category === 'food' && i.price > 0 && i.energy > 0, i.id);
            const keys = Object.keys(i.effect);
            assert.ok(keys.includes('secs') && i.effect.secs > 0, i.id);
            assert.ok(keys.filter((k) => k !== 'secs').length && keys.every((k) => k === 'secs' || kinds.includes(k)), `${i.id}: ${keys}`);
        }
        for (const [id, v] of Object.entries(venues)) {
            if (id === 'crab') continue;
            assert.ok(!items.filter(v.sells).some((i) => SEAFOOD.includes(i.id)), `${id} sells seafood`);
        }
        assert.strictEqual(venues.crab.title, 'CRAB SHOP');
    });

    test("bought over the crab shop's counter, seafood is in the bag, saved, and eaten for its effect (#370)", () => {
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = realConfig();
        s.shop.scene.roomManager = { currentRoom: 'ShopSapporo_26_37', currentDistrict: () => 'ShopSapporo_26_37' };
        const buy = (id) => {
            Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'crab', selected: 0, qty: 1 });
            s.shop.refreshStock();
            s.shop.selected = s.shop.stock.findIndex((i) => i.id === id);
            s.shop.buy(false);
            return s.toasts.pop();
        };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'crab', selected: 0, qty: 1 });
        s.shop.refreshStock();
        assert.deepStrictEqual(s.shop.stock.map((i) => i.name), ['Crab Bento', 'Sushi', 'Grilled Squid', 'Kaisen Don']);
        const said = buy('kani-bento');
        assert.ok(/bought Crab Bento/.test(said) && !/stamp/.test(said), said);
        assert.strictEqual(s.shop.money, 2000 - 880);
        assert.strictEqual(s.shop.items['kani-bento'], 1);
        assert.strictEqual(s.saved().items['kani-bento'], 1);
        assert.deepStrictEqual({ ...s.saved().stamps }, {}, 'not a store: no stamp');
        s.shop.money = 0;
        assert.ok(/not enough yen/.test(buy('sushi')));
        assert.strictEqual(s.shop.items.sushi, undefined);
        // eat it: the food slot holds its effect, and it counts towards trying everything
        s.shop.scene.player = { sprite: { setTint() {}, clearTint() {}, setScale() {}, scale: 1 } };
        s.shop.scene.tweens = { add: () => ({ stop() {} }) };
        s.shop.scene.time = { delayedCall() {} };
        s.shop.use('kani-bento');
        assert.strictEqual(s.shop.items['kani-bento'], undefined);
        assert.strictEqual(s.shop.buff('fishLuck'), 2);
        assert.ok(s.shop.effects.food, 'the food slot');
        assert.strictEqual(s.shop.used['kani-bento'], 1);
    });

    test('ShopSapporo_26_37 is a crab shop: tanks, ice, a seafood counter that sells, a noren, the same door (#370)', () => {
        assert.strictEqual(room.name, 'Crab shop · Sapporo');
        assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'crab');
        assert.deepStrictEqual(room.shop, { host: 'Sapporo', door: [26, 37], type: 'crab' });
        assert.deepStrictEqual(room.boundary, [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Sapporo', 26, 38, true]]);
        const count = (key) => named('Collidables').filter(([, k]) => k === key).length;
        assert.deepStrictEqual([count('crabshop-tank_0_0'), count('crabshop-counter_0_0'), count('crabshop-ice_0_0'),
            count('crabshop-crates_0_0'), count('crabshop-wall_0_0')], [2, 1, 1, 2, 7]);
        assert.strictEqual(named('Collidables').length, 13, 'nothing else stands in the room');
        assert.deepStrictEqual(named('Collidables').filter(([, k]) => k === 'crabshop-counter_0_0').map(([xy]) => xy), ['7,7']);
        assert.deepStrictEqual(named('Other'), [['8,4', 'crabshop-noren_0_0']]);
        assert.deepStrictEqual(named('Tops'), []);
        // the crab shop's tiles on the 7x5 floor and the cell out, the void round it
        const walk = ['9,10'];
        for (let x = 6; x <= 12; x++) for (let y = 5; y <= 9; y++) walk.push(`${x},${y}`);
        assert.deepStrictEqual(named('Floor').filter(([, k]) => k === 'crabshop-floor_0_0').map(([xy]) => xy).sort(), walk.sort());
        assert.deepStrictEqual(named('Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'Interactions.js'), 'utf8') + '\nthis.Interactions = Interactions;', ctx);
        const hit = (key) => { const h = ctx.Interactions.match(key, room, { crab: {} }); return h && { kind: h.kind, group: h.group }; };
        assert.deepStrictEqual({ ...ctx.Interactions.match('crabshop-counter_0_0', room, { crab: {} }) }, { kind: 'crab', group: 'shop', footprint: true });
        assert.deepStrictEqual(hit('crabshop-tank_0_0'), { kind: 'crab-tank', group: 'flavour' });
        assert.deepStrictEqual(hit('crabshop-ice_0_0'), { kind: 'ice-display', group: 'flavour' });
    });

    test("the crab shop's sprites are drawn in the pack's colours (#370)", () => {
        const png = require('./png');
        const src = fs.readFileSync(path.join(GV2, 'tools', 'house_look.py'), 'utf8');
        const ramps = src.slice(src.indexOf('RAMPS = {'), src.indexOf('}.items()}'));
        const PALETTE = new Set([...ramps.matchAll(/'([0-9a-f ]{6,})'/g)].flatMap((m) => m[1].split(' ')).concat(['0a1627']));
        assert.ok(PALETTE.size > 30, 'the ramps were read');
        // key: [cells wide, cells high, stands (outlined), most colours]
        const SPRITES = { floor: [1, 1, false, 16], wall: [1, 1, false, 16], noren: [3, 1, false, 24], tank: [2, 1, true, 16],
            ice: [2, 1, true, 16], counter: [2, 1, true, 16], crates: [1, 1, true, 16] };
        for (const [what, [cw, ch, stands, most]] of Object.entries(SPRITES)) {
            const key = `crabshop-${what}_0_0`;
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `crabshop-${what}`);
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            const seen = new Map();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                assert.ok(PALETTE.has(c), `${key}: ${c} is not a house-look tone`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
                if (stands) {
                    const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                        const nx = x + dx, ny = y + dy;
                        return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                    });
                    assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
                }
            }
            const least = what === 'floor' || what === 'wall' ? 4 : 8;
            assert.ok(seen.size >= least && seen.size <= most, `${key}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
    });
};
