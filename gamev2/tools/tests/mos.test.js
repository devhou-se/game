// MOS Burger in Osaka (issue #377): tools/generate_mos.py, tools/generate_mos_art.py, Shop.VENUES.mos.
// The checks it shares with the pub and the other interiors of #217 are tools/tests/interiors.js.
module.exports = (helpers) => {
    const { test, assert, game } = helpers;
    const HOST = 'Osaka', KEY = 'MosOsaka1', NAME = 'MOS Burger';
    const I = require('./interiors')(helpers, { HOST, KEY, NAME, MARK: 'mos', SPRITE: 'mos-front_0_0', DOORS: [[1, 3]], PREFIX: 'mos-in-', BEHIND: 1 });
    const { cfg, tiles, plain, K } = I;
    const BURGERS = ['mos-burger', 'teriyaki-burger', 'rice-burger'];

    test('MOS Burger stands at the east end of Dotonbori\'s north bank: its door leads into a room of its own, the mats back out to the boardwalk (#377)', () => {
        const c = cfg(), host = c.rooms[HOST];
        const { doors, mats } = I.doorsOpen(c);
        assert.deepStrictEqual(I.outside(c).sprite, [45, 13]);
        assert.deepStrictEqual(doors, [[46, 16]]);
        assert.strictEqual(mats.length, 2, 'a doorway two cells wide');
        assert.deepStrictEqual(Object.keys(c.rooms).filter((k) => /^Mos/.test(k)), [KEY]);
        assert.deepStrictEqual([c.rooms[KEY].interior, c.rooms[KEY].shopEnabled, !!c.rooms[KEY].lanternLight], [true, false, false]);
        // nobody but one of the staff, in the aisle behind the counter, tending it and sorted a row nearer (#540)
        assert.deepStrictEqual(c.rooms[KEY].npcs.map((n) => [n.name, n.sprite, n.staff, n.stationary, n.gridX, n.gridY, n.tends, n.depthRows]),
            [['Crew', 'mos-in-crew_0_0', true, true, 5, 3, [5, 4], 1]]);
        // the way up to the door is clear: the lamp that stood on (46,18) is on (47,18)
        const solid = tiles(host, 'Colliders');
        assert.ok(!(K(46, 18) in solid) && K(47, 18) in solid);
        assert.deepStrictEqual(I.placed(host, c, 'blue-lamp-post_0_0').filter(([, y]) => y === 18).map(([x]) => x).sort((a, b) => a - b), [9, 47]);
    });

    test('nobody stands in MOS Burger\'s doorway or in front of it on any date (#377)', () => {
        const c = cfg(), host = c.rooms[HOST], { doors, fronts } = I.outside(c);
        const cells = doors.concat(fronts).map(([x, y]) => K(x, y));
        const inWay = host.npcs.flatMap((n) => [['base', n], ...Object.entries(n.states || {})]
            .filter(([, s]) => cells.includes(K(s.gridX, s.gridY))).map(([date]) => `${n.name} ${date}`));
        assert.deepStrictEqual(inWay, []);
        const mgr = game('Object.create(NPCManager.prototype)');
        mgr.scene = { roomManager: { currentRoom: 'here', rooms: { here: host } } };
        for (const cell of cells) assert.ok(mgr.atDoorway(...cell.split(',').map(Number)), `a wanderer may stand on ${cell}`);
    });

    test('MOS Burger is a burger restaurant: the counter under the menu boards, five tables with a chair either side, a plant; every floor cell reached (#377)', () => {
        const c = cfg(), room = c.rooms[KEY], solid = tiles(room, 'Colliders');
        assert.deepStrictEqual([room.name, room.worldWidth / 64, room.worldHeight / 64], [NAME, 20, 15]);
        const floor = Object.entries(tiles(room, 'Floor')).filter(([, id]) => /^mos-in-floor-[ab]_/.test(c.tilePalette[id])).map(([k]) => k);
        const want = [];
        for (let x = 4; x <= 15; x++) for (let y = 3; y <= 9; y++) want.push(K(x, y));
        assert.deepStrictEqual(floor.sort(), want.sort(), 'a 12x7 floor of the restaurant\'s tile');
        assert.deepStrictEqual(I.one(room, c, 'wall-menu'), [4, 1]);
        assert.deepStrictEqual(I.one(room, c, 'counter'), [4, 3]);
        for (let x = 4; x <= 7; x++) for (let y = 3; y <= 4; y++) assert.ok(K(x, y) in solid, `counter ${x},${y}`);
        for (let x = 4; x <= 15; x++) for (let y = 1; y <= 2; y++) assert.ok(K(x, y) in solid, `back wall ${x},${y}`);
        const TABLES = [[6, 6], [6, 8], [12, 4], [12, 6], [12, 8]];
        const sort = (a) => a.slice().sort((p, q) => p[0] - q[0] || p[1] - q[1]);
        assert.deepStrictEqual(sort(I.at(room, c, 'table')), sort(TABLES));
        assert.deepStrictEqual(sort(I.at(room, c, 'chair-w')), sort(TABLES.map(([x, y]) => [x - 1, y])));
        assert.deepStrictEqual(sort(I.at(room, c, 'chair-e')), sort(TABLES.map(([x, y]) => [x + 2, y])));
        for (const [x, y] of TABLES) for (const cx of [x - 1, x, x + 1, x + 2]) assert.ok(K(cx, y) in solid, `table ${cx},${y}`);
        const [px, py] = I.one(room, c, 'plant');
        assert.deepStrictEqual([px, py, K(px, py) in solid, K(px, py + 1) in solid], [15, 2, true, true], 'the plant\'s foot on (15,3)');
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetX, t.targetY]), [[9, 10, 46, 17], [10, 10, 46, 17]]);
        const used = new Set(room.layers.flatMap((l) => Object.values(l.tiles)).map((id) => c.tilePalette[id]));
        assert.ok([...used].every((k) => /^(mos-in-|office-void)/.test(k) || k === 'gk_blank'), [...used].join(' '));
        const { seen, open } = I.reach(c);
        assert.deepStrictEqual([...open].filter((k) => !(k in solid) && !seen.has(k)), []);
        assert.ok(seen.size >= 50, `${seen.size} cells to walk on`);
        // the menu boards and the front glow at night; the front's spots are inside it
        I.glow(c, 'wall-menu');
        const spots = c.spriteMetadata['mos-front_0_0'].glow;
        assert.strictEqual(spots.length, 4);
        for (const s of spots) assert.ok(s.x > 0 && s.x < 3 && s.y > 0 && s.y < 4 && s.r <= 0.8 && s.a <= 0.5, JSON.stringify(s));
    });

    test('you walk in off the boardwalk in Osaka on the day of its post, order at the counter and at every table, and walk out again (#377)', () => {
        const { world, config } = helpers.worldWith(false);
        I.walkThrough(world, config, '2025-11-15', Array(6).fill('mos'), /opens the MOS BURGER shop: /);
    });

    test('MOS Burger\'s chairs are seats facing their tables: sit, and the table in front of you is the shop (#377)', () => {
        const { world, config } = helpers.worldWith(false);
        world.enter(KEY, 9, 6);
        const sit = world.step('w');
        assert.ok(sit.moved && sit.seat && sit.seat.kind === 'chair' && sit.seat.pose.face === 'left', JSON.stringify(plain(sit.seat)));
        assert.deepStrictEqual([world.here().x, world.here().y], [8, 6]);
        const at = world.interactionAt(7, 6);
        assert.deepStrictEqual(plain([at.kind, at.group]), ['mos', 'shop']);
        // every chair is a seat, and faces a table cell on its own row
        const room = config.rooms[KEY], step = { left: -1, right: 1 };
        for (const piece of ['chair-w', 'chair-e']) for (const [x, y] of I.at(room, config, piece)) {
            const seat = world.seatAt(x, y);
            assert.ok(seat && seat.kind === 'chair' && seat.solid, `${piece} ${x},${y}`);
            const tx = x + step[seat.pose.face];
            const table = I.at(room, config, 'table').some(([a, b]) => b === y && (a === tx || a + 1 === tx));
            assert.ok(table, `${piece} ${x},${y} faces ${seat.pose.face}, at no table`);
        }
    });

    test('MOS Burger sells three burgers, eaten there, then green tea and canned coffee; an order is eaten on the spot (#377)', () => {
        const VENUES = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        assert.deepStrictEqual(items.filter(VENUES.mos.sells).map((i) => i.id), BURGERS.concat(['green-tea', 'canned-coffee']));
        assert.strictEqual(VENUES.mos.title, 'MOS BURGER');
        assert.ok(!VENUES.mos.buys && !VENUES.mos.grills);
        for (const id of BURGERS) {
            const b = items.find((i) => i.id === id);
            assert.deepStrictEqual([b.category, b.eatIn, b.icon.shape, b.effect.secs], ['food', true, 'burger', 240], id);
            assert.ok(b.energy >= 80 && b.desc.length <= 66, id);
            for (const key in b.effect) assert.ok(key === 'secs' || game('Shop.EFFECT_KINDS')[key], `${id}: ${key}`);
            assert.deepStrictEqual(Object.keys(VENUES).filter((v) => VENUES[v].sells(b)), ['mos'], `${id} is sold at MOS Burger only`);
        }
        const Rules = game('Interactions'), room = { interior: true, shopEnabled: false };
        for (const piece of ['counter', 'table']) assert.deepStrictEqual(plain(Rules.match(`mos-in-${piece}_0_0`, room, VENUES)), { kind: 'mos', group: 'shop', footprint: true });
        for (const piece of ['chair-w', 'chair-e', 'wall-menu', 'plant']) assert.strictEqual(plain(Rules.match(`mos-in-${piece}_0_0`, room, VENUES)), null, piece);
        assert.strictEqual(game('Stamps').placeFor('mos', KEY, cfg().rooms[KEY]), null, 'no stamp');

        const { shop, toasts, saved } = helpers.shopWith({ v: 4, money: 2000, items: {}, energy: 0 });
        shop.scene.player = { sprite: { setTint() {}, clearTint() {}, setScale() {}, scale: 1 } };
        shop.scene.tweens = { add: () => ({ stop() {} }) };
        Object.assign(shop, { visible: true, mode: 'buy', kind: 'mos', selected: 0, qty: 1 });
        shop.refreshStock();
        assert.strictEqual(shop.stock[0].id, 'mos-burger');
        assert.strictEqual(shop.maxQty(shop.stock[0]), 1, 'one at a time');
        shop.buy(false);
        assert.strictEqual(shop.money, 2000 - 480);
        assert.strictEqual(shop.energy, 80);
        assert.strictEqual(shop.effects.food.id, 'mos-burger');
        assert.strictEqual(shop.buff('speed'), 1.15);
        assert.ok(/^MOS Burger: speed \+15% for 4:00 · energy \+80$/.test(toasts.pop()));
        assert.deepStrictEqual({ ...shop.items }, {});
        assert.deepStrictEqual({ ...saved().items }, {});
        assert.deepStrictEqual({ ...game('Shop.buyLabels')(shop.itemById('rice-burger')) }, { buy: '', useNow: '[ order & eat ]', hint: 'ENTER order & eat' });
    });

    test('the restaurant is "MOS Burger" on the bar, short enough to count down on a phone, and the map says it is in Osaka (#377)', () => {
        I.named(cfg(), 'MOS Burger (in Osaka)');
    });

    test('the MOS Burger generator and its art tool are checked, own the door through roomgen, and rebuild the same room from a sealed front (#377)', () => {
        I.plumbing({ generator: 'generate_mos', art: 'generate_mos_art', sprites: 14, after: 'drugstore-in-basket_0_0',
            owned: "MOS_PREFIX: ('mos', MOS_DOORS)", table: "MOS_DOORS = {'mos-front_0_0': [(1, 3)]}" });
        assert.ok(/rg\.MOS_DOORS/.test(I.tool('generate_mos.py')), 'the generator has no door sprites of its own');
        assert.ok(/b\.stamp\('mos-front', 45, 13\)/.test(I.tool('generate_osaka.py')));
    });

    test('MOS Burger is drawn in the house look: pack colours only, at sizes in whole cells, the standing pieces outlined in the pack\'s ink (#377)', () => {
        const { fs, path, GV2 } = helpers, png = helpers.require('./png');
        const RAMPS = ['8a3a22 aa4d31 d16b56 e78d7b ffe2e0', '904a37 aa4d31 ce6a42 f6a583 ffe2e0', '86624f a7843b c6a663 f3d890 fafcfd',
            '2e4040 395050 506b6b 6c8e7f 93c297', '172459 314b8e 425faa 5a86de 7db9fa bbe9ff', '2a233b 3c396d 444679 8f72b6 bfabd7 c9cbff',
            '83374f bb6479 ff9b92 ffe2e0', '2a2636 47485d 575f79 848295 a4b0b5 dae2e4', '8e7366 be9e8c e4cecc fafcfd',
            '080d16 0a1627 191c2a 2c2d51 444679', 'a0bbc2 bfd2db d1e2eb ecfaff fafcfd'];
        const PALETTE = new Set(RAMPS.join(' ').split(' ').concat(['0a1627', '080d16']));
        const files = fs.readdirSync(path.join(GV2, 'assets', 'sprites')).filter((f) => /^mos-/.test(f));
        assert.strictEqual(files.length, 16, files.join(' '));     // with the crew member, out of the counter (#540)
        for (const f of files) {
            const { width, height, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', f)));
            assert.ok(width % 64 === 0 && height % 64 === 0, `${f}: ${width}x${height}`);
            let ink = 0;
            for (let p = 0; p < data.length; p += 4) {
                if (!data[p + 3]) continue;
                assert.strictEqual(data[p + 3], 255, `${f}: a pixel half drawn`);
                const hex = data.toString('hex', p, p + 3);
                assert.ok(PALETTE.has(hex), `${f}: #${hex} is not one of the pack's colours`);
                if (hex === '0a1627') ink++;
            }
            assert.ok(ink || /floor-/.test(f), `${f}: outlined in the pack's ink`);
        }
    });
};
