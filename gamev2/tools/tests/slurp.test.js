// A bowl of ramen slurped at the counter (#445): the timeline (src/Slurp.js), its pictures
// (tools/generate_slurp_art.py), the order in Shop.js and where the bowl is eaten (Seats.mealSeat).
module.exports = ({ test, assert, fs, path, GV2, game, require, shopWith, worldWith }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));

    test('slurp: the timeline is about 2.7s, leans in and sits back, and the bowl only goes down (#445)', () => {
        const S = game('Slurp'), steps = Array.from(S.STEPS);
        assert.strictEqual(S.TOTAL, steps.reduce((sum, s) => sum + s.ms, 0));
        assert.ok(S.TOTAL >= 2500 && S.TOTAL <= 3500, `${S.TOTAL} ms`);
        assert.strictEqual(steps[0].lean, 0, 'served before the lean');
        const last = steps[steps.length - 1];
        assert.ok(last.lean === 0 && last.noodles == null && last.fx == null, 'it ends on the empty bowl alone');
        assert.strictEqual(steps[0].bowl, 0);
        assert.strictEqual(last.bowl, 3);
        steps.forEach((s, i) => assert.ok(!i || s.bowl >= steps[i - 1].bowl, `step ${i}: the bowl fills up again`));
        assert.ok(steps.some((s) => s.lean === 1 && s.dip > 0), 'it dips to the bowl');
        assert.strictEqual(S.at(0), steps[0]);
        let end = 0;
        steps.forEach((s, i) => {
            assert.strictEqual(S.at(end), s, `the start of step ${i}`);
            end += s.ms;
            assert.strictEqual(S.at(end - 1), s, `the end of step ${i}`);
        });
        assert.strictEqual(S.at(S.TOTAL - 1), last);
        assert.strictEqual(S.at(S.TOTAL), null);
        assert.strictEqual(S.at(S.TOTAL + 500), null);
    });

    test('slurp: every picture the timeline names is drawn at its size in the house look, and registered (#445)', () => {
        const png = require('./png');
        const ramps = fs.readFileSync(path.join(GV2, 'tools', 'house_look.py'), 'utf8');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(['0a1627']));
        const steps = Array.from(game('Slurp.STEPS'));
        const keys = new Set();
        for (const s of steps) {
            keys.add(`slurp-bowl-${s.bowl}`);
            if (s.noodles != null) keys.add(`slurp-noodles-${s.noodles}`);
            if (s.fx != null) keys.add(`slurp-fx-${s.fx}`);
        }
        assert.strictEqual(keys.size, 12);
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('slurp-')).sort(), [...keys].sort());
        const SIZE = { bowl: [32, 24], noodles: [16, 32], fx: [48, 48] };
        const bowls = [];
        for (const k of keys) {
            assert.deepStrictEqual(cfg.spriteMetadata[k], { frameCount: 1, anchorX: 0.5, anchorY: 0.5 }, k);
            assert.ok(!(k in cfg.tileNames), `${k} is not a tile`);
            const kind = k.split('-')[1];
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            assert.deepStrictEqual([im.width, im.height], SIZE[kind], k);
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${k} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${k} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                opaque++;
                assert.ok(PALETTE.has(c), `${k}: ${c} is not a house-look tone`);
                // the bowl is the bottom-centre 24x16 of an fx frame, and the eater's head is there at a stall
                if (kind === 'fx') assert.ok(!(x >= 12 && x < 36 && y >= 32), `${k} ${x},${y}: over the bowl`);
            }
            assert.ok(opaque > 0, `${k} is empty`);
            if (kind === 'bowl') bowls.push(im.data.toString('hex'));
        }
        assert.strictEqual(new Set(bowls).size, 4, 'the four bowls differ');
    });

    test('slurp: the three bowls are slurped, nothing else eaten in is (#445)', () => {
        const items = Array.from(game('Shop.DEFAULT_ITEMS')), slurps = game('Shop.slurps');
        assert.deepStrictEqual(items.filter(slurps).map((i) => i.id), ['miso-ramen', 'shoyu-ramen', 'tonkotsu-ramen']);
        for (const id of ['katsu-curry', 'kaisen-don', 'onigiri']) {
            const item = items.find((i) => i.id === id);
            if (item) assert.strictEqual(slurps(item), false, id);
        }
        assert.strictEqual(slurps(null), false);
    });

    test('slurp: a bowl ordered closes the list and is slurped; money, energy and the effect are as a gulp leaves them (#445)', () => {
        // order one thing at a venue with scene.slurp `slurp` ('none': no Slurp at all)
        const order = (slurp, kind, id) => {
            const s = shopWith({ v: 4, money: 5000, items: {}, energy: 0 });
            const shop = s.shop, tweens = [], started = [];
            shop.objs = [];
            shop.scene.player = { sprite: { setTint() {}, clearTint() {}, setScale() {}, scale: 1 } };
            shop.scene.tweens = { add: (t) => { tweens.push(t); return { stop() {} }; } };
            shop.scene.time = { delayedCall() {} };
            if (slurp !== 'none') {
                shop.scene.slurp = { active: false, start(at) { started.push(at); this.active = slurp; return slurp; } };
            }
            shop.bumped = { x: 7, y: 7 };
            Object.assign(shop, { visible: true, mode: 'buy', kind, selected: 0, qty: 1 });
            shop.refreshStock();
            shop.selected = shop.stock.findIndex((i) => i.id === id);
            shop.buy(false);
            const blob = s.saved();
            delete blob.effects.food.until;
            return { shop, tweens, started, toasts: s.toasts, blob,
                state: plain([shop.money, shop.energy, shop.used, Object.keys(shop.effects), shop.effects.food.id, s.toasts]) };
        };
        const slurped = order(true, 'ramenya', 'shoyu-ramen');
        assert.deepStrictEqual(slurped.started, [{ x: 7, y: 7 }], 'started at the bumped cell');
        assert.strictEqual(slurped.tweens.length, 0, 'no gulp');
        assert.strictEqual(slurped.shop.visible, false, 'the list is out of the way');
        const gulped = order(false, 'ramenya', 'shoyu-ramen');
        assert.deepStrictEqual(gulped.started, [{ x: 7, y: 7 }]);
        assert.strictEqual(gulped.tweens.length, 1, 'with no seat, the gulp');
        assert.strictEqual(gulped.shop.visible, true, 'and the list stays');
        const none = order('none', 'ramenya', 'shoyu-ramen');
        assert.strictEqual(none.tweens.length, 1);
        for (const other of [gulped, none]) {
            assert.deepStrictEqual(other.state, slurped.state);
            assert.deepStrictEqual(plain(other.blob), plain(slurped.blob));
        }
        assert.strictEqual(slurped.shop.energy, 100);
        assert.strictEqual(slurped.shop.money, 5000 - 900);
        const curry = order(true, 'curry', 'katsu-curry');
        assert.deepStrictEqual(curry.started, [], 'a curry is never slurped');
        assert.strictEqual(curry.tweens.length, 1);
        assert.strictEqual(curry.shop.visible, true);
    });

    test('slurp: a bowl is eaten on the stool you are on, or on the stool of the counter you bumped (#445)', () => {
        const { world, run } = worldWith(false);
        const mealSeat = run('Seats.mealSeat');
        const seatsIn = (room, pattern) => {
            world.enter(room, 0, 0);
            world.seats = null;
            world.seatAt(0, 0);
            return [...world.seats].filter(([, c]) => c.solid && pattern.test(c.key)).map(([xy, c]) => [xy.split(',').map(Number), c]);
        };
        const where = (from, at) => { const m = mealSeat(world.seats, { x: from[0], y: from[1] }, at && { x: at[0], y: at[1] }); return m && [m.x, m.y]; };

        // a Susukino stall: from its stool; from under an outer column, bumping it
        const [[[sx, sy], stall]] = seatsIn('Sapporo', /^susukino-ramen-stall-[ab]_/);
        assert.deepStrictEqual([sx, sy], [stall.x + 1, stall.y + 2], 'the middle stool');
        assert.deepStrictEqual(where([sx, sy], [sx, sy - 1]), [sx, sy]);
        assert.deepStrictEqual(where([sx, sy], null), [sx, sy]);
        assert.deepStrictEqual(where([stall.x, stall.y + 3], [stall.x, stall.y + 2]), [sx, sy]);
        assert.deepStrictEqual(where([stall.x + 2, stall.y + 3], [stall.x + 2, stall.y + 2]), [sx, sy]);
        assert.strictEqual(where([stall.x, stall.y + 3], null), null, 'standing, with nothing bumped');
        // a Fukuoka yatai, from its side
        const [[[yx, yy], yatai]] = seatsIn('Fukuoka', /^yatai-ramen_/);
        assert.deepStrictEqual(where([yatai.x - 1, yatai.y + 1], [yatai.x, yatai.y + 1]), [yx, yy]);
        // a ramen bar, from its stool
        for (const room of ['ShopAsahikawa_5_13', 'ShopOsaka_45_37']) {
            assert.ok(seatsIn(room, /^ramenya-in-stool_/).length, room);
            assert.deepStrictEqual(where([6, 8], [6, 7]), [6, 8], room);
            assert.deepStrictEqual(where([9, 9], [9, 8]), [9, 8], `${room}: bumping a stool`);
        }
        // a konbini counter has no stool
        const konbini = Object.keys(cfg.rooms).find((k) => k.startsWith('Konbini'));
        world.enter(konbini, 0, 0);
        world.seats = null;
        world.seatAt(0, 0);
        const counter = world.room.layers.flatMap((l) => Object.entries(l.tiles || {})).find(([, k]) => /^konbini-counter/.test(k));
        assert.ok(counter, konbini);
        const [cx, cy] = counter[0].split(',').map(Number);
        assert.strictEqual(where([cx, cy + 3], [cx, cy + 2]), null, `${konbini}: no stool`);

        // every ramen counter's seat says where its bowl stands, on the counter to its north
        for (const [room, pattern] of [['Sapporo', /^susukino-ramen-stall-[ab]_/], ['Fukuoka', /^yatai-ramen_/],
            ['ShopAsahikawa_5_13', /^ramenya-in-stool_/], ['ShopOsaka_45_37', /^ramenya-in-stool_/]]) {
            for (const [xy, c] of seatsIn(room, pattern)) {
                const eat = c.pose.eat;
                assert.ok(eat && typeof eat.lean === 'number' && eat.lean < 0 && typeof eat.bowl === 'number' && eat.bowl < 0, `${room} ${xy}`);
            }
        }
    });
};
