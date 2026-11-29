// The bicycle (issue #438): bought once at a konbini counter or a Dan Takote, got on and off from Items,
// ridden outdoors only, every step faster while on it (src/Bicycle.js, Shop.toggleRide, Shop.movementModifier).
module.exports = ({ test, assert, fs, path, GV2, game, shopWith }) => {
    const plain = (o) => JSON.parse(JSON.stringify(o));
    const bicycle = () => Array.from(game('Shop.DEFAULT_ITEMS')).find(i => i.id === 'bicycle');

    test('bicycle: a gear row bought once, ridden on the pack sprite, sold at the counter and the discount store', () => {
        const item = bicycle();
        assert.ok(item, 'the catalogue has a bicycle');
        assert.strictEqual(game('Shop.categoryOf')(item), 'gear');
        assert.strictEqual(item.permanent, true);
        assert.strictEqual(item.price, 4800);
        assert.strictEqual(item.ride.speed, 1.5);
        assert.ok(fs.existsSync(path.join(GV2, 'assets', 'sprites', item.ride.sprite + '.png')), item.ride.sprite);
        const VENUES = game('Shop.VENUES');
        assert.deepStrictEqual(Object.keys(VENUES).filter(v => VENUES[v].sells(item)), ['counter', 'discount']);
        assert.ok(!game('Shop.DEFAULT_ITEMS').some(i => i.id !== 'bicycle' && i.ride), 'one bicycle for now');
    });

    test('bicycle: mounted only when riding, outdoors, not seated, shown and not on a train', () => {
        const isMounted = game('Bicycle.isMounted');
        const on = { riding: 'bicycle', interior: false, seated: false, visible: true, onTrain: false };
        assert.strictEqual(isMounted(on), true);
        assert.strictEqual(isMounted({ ...on, riding: null }), false, 'not riding');
        assert.strictEqual(isMounted({ ...on, interior: true }), false, 'indoors');
        assert.strictEqual(isMounted({ ...on, seated: true }), false, 'on a seat');
        assert.strictEqual(isMounted({ ...on, visible: false }), false, 'on a streetcar');
        assert.strictEqual(isMounted({ ...on, onTrain: true }), false, 'on a train');
        const indoors = game('Bicycle.indoors');
        const scene = (room, rooms) => ({ roomManager: { currentRoom: room }, config: { rooms } });
        assert.strictEqual(indoors(scene('Konbini', { Konbini: { interior: true } })), true);
        assert.strictEqual(indoors(scene('Kanazawa', { Kanazawa: {} })), false);
        assert.strictEqual(indoors(scene('Tokyo', {})), false, 'a stitched city has no config room');
        assert.strictEqual(indoors({}), false, 'no room manager');
    });

    test('bicycle: the side view for left and right, drawn views for down and up', () => {
        const view = game('Bicycle.view'), LEAD = game('Bicycle.LEAD'), ride = bicycle().ride;
        assert.deepStrictEqual(plain(view(ride, 'right')), { key: 'bicycle-blue_0_0', flipX: false, dx: LEAD, over: false });
        assert.deepStrictEqual(plain(view(ride, 'left')), { key: 'bicycle-blue_0_0', flipX: true, dx: -LEAD, over: false });
        assert.deepStrictEqual(plain(view(ride, 'down')), { key: 'bicycle-ride-front', flipX: false, dx: 0, over: true });
        assert.deepStrictEqual(plain(view(ride, 'up')), { key: 'bicycle-ride-back', flipX: false, dx: 0, over: false });
    });

    test('bicycle: the front and back views are symmetric, in the pack colours and stand on the pack sprite\'s ground', () => {
        const pixels = game('Bicycle.pixels'), PALETTE = game('Bicycle.PALETTE');
        const colours = new Set(Object.values(PALETTE));
        assert.strictEqual(pixels('side'), null);
        const maps = {};
        for (const name of ['front', 'back']) {
            const px = Array.from(pixels(name), row => Array.from(row));
            maps[name] = JSON.stringify(px);
            assert.strictEqual(px.length, 32, name);
            px.forEach((row, y) => {
                assert.strictEqual(row.length, 32, `${name} row ${y}`);
                assert.deepStrictEqual(row, row.slice().reverse(), `${name} row ${y} is not mirror-symmetric`);
                for (const c of row) assert.ok(c === null || colours.has(c), `${name} row ${y}: ${c}`);
                if (y < 8 || y > 29) assert.ok(row.every(c => c === null), `${name}: ink on row ${y}`);
            });
            assert.ok(px[29].some(Boolean), `${name}: the tyre stands on row 29`);
        }
        assert.notStrictEqual(maps.front, maps.back);
    });

    test('bicycle: the toasts for getting on, on indoors, and off', () => {
        const line = game('Bicycle.line'), item = bicycle();
        assert.strictEqual(line(item, true, false), 'Bicycle: on you get. speed +50% outdoors. use it again to get off');
        assert.strictEqual(line(item, true, true), 'Bicycle: it waits by the door. you are on it as soon as you are outside');
        assert.strictEqual(line(item, false, false), 'Bicycle: you get off. use it again to ride');
    });

    test('bicycle: using it from Items gets you on and off, saved, nothing used up', () => {
        const s = shopWith({ v: 4, money: 200, items: { bicycle: 1 }, used: { 'zone-energy': 2 } });
        assert.strictEqual(s.shop.riding, null);
        s.shop.use('bicycle');
        assert.strictEqual(s.shop.riding, 'bicycle');
        assert.strictEqual(s.saved().riding, 'bicycle');
        assert.deepStrictEqual({ ...s.shop.items }, { bicycle: 1 });
        assert.deepStrictEqual({ ...s.shop.used }, { 'zone-energy': 2 });
        assert.deepStrictEqual(s.toasts, ['Bicycle: on you get. speed +50% outdoors. use it again to get off']);
        s.shop.use('bicycle');
        assert.strictEqual(s.shop.riding, null);
        assert.ok(!('riding' in s.saved()), 'off: no riding in the blob');
        assert.strictEqual(s.toasts[1], 'Bicycle: you get off. use it again to ride');

        const none = shopWith({ v: 4, money: 200, items: {} });
        none.shop.use('bicycle');
        assert.strictEqual(none.shop.riding, null);
        assert.deepStrictEqual(none.toasts, []);

        const rod = shopWith({ v: 4, money: 200, items: { 'fishing-rod': 1 } });
        rod.shop.use('fishing-rod');
        assert.deepStrictEqual(rod.toasts, ['Fishing Rod: bump into any pond to cast. reusable forever.']);
        assert.strictEqual(rod.shop.riding, null);
    });

    test('bicycle: a saved ride loads only for an owned bicycle; older blobs round-trip without one', () => {
        const blob = { v: 4, money: 200, items: { 'fishing-rod': 1 } };
        assert.strictEqual(shopWith({ ...blob, riding: 'bicycle' }).shop.riding, null, 'not owned');
        assert.strictEqual(shopWith({ ...blob, riding: 'fishing-rod' }).shop.riding, null, 'not a ride');
        assert.strictEqual(shopWith({ ...blob, riding: 'unicycle' }).shop.riding, null, 'unknown');
        assert.strictEqual(shopWith({ ...blob, items: { bicycle: 1 }, riding: 'bicycle' }).shop.riding, 'bicycle');
        const old = shopWith(blob);
        old.shop.save();
        assert.ok(!('riding' in old.saved()));
    });

    test('bicycle: every step is 50% faster only while mounted, times the drinks', () => {
        const s = shopWith({ v: 4, money: 200, items: { bicycle: 1 }, riding: 'bicycle' });
        assert.strictEqual(s.shop.movementModifier(), null, 'no bicycle follower: not mounted');
        s.shop.scene.bicycle = { mounted: false };
        assert.strictEqual(s.shop.movementModifier(), null, 'indoors, seated or on a train');
        s.shop.scene.bicycle.mounted = true;
        assert.deepStrictEqual({ ...s.shop.movementModifier() }, { speed: 1.5, scramble: 0 });
        const drink = (id) => { s.shop.effects.drink = s.shop.makeEffect(s.shop.itemById(id), s.shop.now() + 60000); };
        drink('zone-energy');
        assert.deepStrictEqual({ ...s.shop.movementModifier() }, { speed: 2.25, scramble: 0 });
        drink('vodka-redbull');
        assert.deepStrictEqual({ ...s.shop.movementModifier() }, { speed: 3, scramble: 0.2 });
        s.shop.use('bicycle');
        assert.deepStrictEqual({ ...s.shop.movementModifier() }, { speed: 2, scramble: 0.2 }, 'off it: the drink alone');
    });
};
