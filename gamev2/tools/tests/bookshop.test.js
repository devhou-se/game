// Heiwa-dori's second-hand bookshop in Asahikawa (issue #478): three books over its own counter, kept for good,
// in a room of its own (tools/generate_houses.py SHOP_LAYOUTS 'books'), drawn in the house look
// (tools/generate_house_art.py).
module.exports = ({ test, assert, fs, path, vm, GV2, game, realConfig, shopWith, require }) => {
    const BOOKS = ['used-paperback', 'road-atlas', 'manga-volume'];
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const room = cfg.rooms.ShopAsahikawa_17_9;
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (n) => Object.entries(layer(room, n)).map(([xy, t]) => [xy, name(t)]);

    test('the bookshop sells three books, kept for good and never eaten, and nowhere else sells them (#478)', () => {
        const venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        assert.strictEqual(venues.books.title, 'USED BOOKS');
        const sold = items.filter(venues.books.sells);
        assert.deepStrictEqual(sold.map((i) => i.id), BOOKS);
        for (const i of sold) {
            assert.ok(i.category === 'gear' && i.permanent === true && i.price > 0, i.id);
            assert.ok(!('effect' in i) && !('energy' in i), `${i.id}: a book has no effect and no energy`);
            assert.strictEqual(i.icon.shape, 'book', i.id);
            assert.ok(i.desc.length <= 66, `${i.id}: ${i.desc.length} characters`);
        }
        for (const [id, v] of Object.entries(venues)) {
            if (id === 'books') continue;
            assert.ok(!items.filter(v.sells).some((i) => BOOKS.includes(i.id)), `${id} sells a book`);
        }
        const { shop } = shopWith({ v: 4, money: 0, items: {} });
        assert.ok(!shop.consumables().some((i) => BOOKS.includes(i.id)), 'a book is not food or drink');
        // its icon: 16 rows of 16, every pixel drawn from the book's own colours or the outline
        const shape = game('ItemIcons.SHAPES').book;
        assert.ok(shape.length === 16 && shape.every((r) => r.length === 16 && /^[.oabcd]+$/.test(r)));
    });

    test("bought over the bookshop's counter, a book is kept: once only, no stamp, and reading it leaves it in the bag (#478)", () => {
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = realConfig();
        s.shop.scene.roomManager = { currentRoom: 'ShopAsahikawa_17_9', currentDistrict: () => 'ShopAsahikawa_17_9' };
        const buy = (id) => {
            Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'books', selected: 0, qty: 1 });
            s.shop.refreshStock();
            s.shop.selected = s.shop.stock.findIndex((i) => i.id === id);
            s.shop.buy(false);
            return s.toasts.pop();
        };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'books', selected: 0, qty: 1 });
        s.shop.refreshStock();
        assert.deepStrictEqual(s.shop.stock.map((i) => i.name), ['Used Paperback', 'Road Atlas', 'Manga Vol. 1']);
        const said = buy('used-paperback');
        assert.ok(/bought Used Paperback/.test(said) && !/stamp/.test(said), said);
        assert.strictEqual(s.shop.money, 2000 - 300);
        assert.strictEqual(s.shop.items['used-paperback'], 1);
        assert.strictEqual(s.saved().items['used-paperback'], 1);
        assert.deepStrictEqual({ ...s.saved().stamps }, {}, 'not a store: no stamp');
        assert.strictEqual(buy('used-paperback'), 'you already have one');
        assert.strictEqual(s.shop.money, 2000 - 300, 'the second one cost nothing');
        assert.strictEqual(s.shop.items['used-paperback'], 1);
        s.shop.use('used-paperback');
        assert.strictEqual(s.toasts.pop(), 'Used Paperback: a detective novel. a train ticket marks page 112.');
        assert.strictEqual(s.shop.items['used-paperback'], 1, 'still owned');
        assert.deepStrictEqual({ ...s.shop.effects }, {}, 'no effect slot is set');
        assert.strictEqual(s.shop.energy, 50, 'a book is not eaten');
    });

    test("ShopAsahikawa_17_9 is the bookshop: a wall of shelves, two stacks, the reading table, the till, the box, the door on Heiwa-dori (#478)", () => {
        assert.strictEqual(room.name, 'Bookshop · Asahikawa');
        assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'books');
        assert.deepStrictEqual(room.shop, { host: 'Asahikawa', door: [17, 9], type: 'books' });
        assert.deepStrictEqual(room.boundary, [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Asahikawa', 17, 10, true]]);
        const things = Object.fromEntries(named('Collidables'));
        for (let x = 6; x <= 12; x++) assert.strictEqual(things[`${x},4`], `bookshop-in-wall-${'ab'[(x - 6) % 2]}_0_0`, `the wall at ${x},4`);
        assert.deepStrictEqual([things['6,6'], things['11,8'], things['10,6'], things['10,7'], things['7,8'], things['6,9']],
            ['bookshop-in-shelf_0_0', 'bookshop-in-shelf_0_0', 'bookshop-in-table_0_0', 'izakaya-stool_0_0',
                'bookshop-in-counter_0_0', 'bookshop-in-pile_0_0']);
        assert.strictEqual(named('Collidables').length, 13, 'nothing else stands in the room');
        assert.deepStrictEqual(named('Other'), []);
        assert.deepStrictEqual(named('Tops'), []);
        const walk = ['9,10'];
        for (let x = 6; x <= 12; x++) for (let y = 5; y <= 9; y++) walk.push(`${x},${y}`);
        assert.deepStrictEqual(named('Floor').filter(([, k]) => k === 'bookshop-in-floor_0_0').map(([xy]) => xy).sort(), walk.sort());
        assert.deepStrictEqual(named('Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        // the bookseller stands at the till's west end, in the corner the box shuts off below (#528)
        assert.deepStrictEqual(room.npcs.map((n) => [n.name, n.gridX, n.gridY, n.staff, n.stationary]), [['Bookseller', 6, 8, true, true]]);
        const office = room.layers.flatMap((l) => Object.values(l.tiles).map(name)).filter((k) => /^office-/.test(k));
        assert.deepStrictEqual([...new Set(office)], ['office-void-autotile_center'], 'nothing of the plain shop floor but the void');
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'Interactions.js'), 'utf8') + '\nthis.Interactions = Interactions;', ctx);
        assert.deepStrictEqual({ ...ctx.Interactions.match('bookshop-in-counter_0_0', room, { books: {} }) },
            { kind: 'books', group: 'shop', footprint: true });
        const lines = {};
        for (const key of ['bookshop-in-wall-a_0_0', 'bookshop-in-wall-b_0_0', 'bookshop-in-shelf_0_0', 'bookshop-in-table_0_0', 'bookshop-in-pile_0_0']) {
            const h = ctx.Interactions.match(key, room, { books: {} });
            assert.ok(h && h.group === 'flavour' && h.say && h.say.length <= 100, key);
            lines[h.kind] = h.say;
        }
        assert.deepStrictEqual(Object.keys(lines), ['book-wall', 'book-stack', 'reading-table', 'book-box']);
        // and in Asahikawa: the door at the right of the bookshop's foot opens
        const town = cfg.rooms.Asahikawa;
        assert.deepStrictEqual(town.transporters.filter((t) => t.gridX === 17 && t.gridY === 9).map((t) => [t.targetRoom, t.targetX, t.targetY]),
            [['ShopAsahikawa_17_9', 9, 9]]);
        assert.ok(!('17,9' in layer(town, 'Colliders')), 'no collider on the door');
    });

    test("the bookshop's sprites are drawn in the pack's colours (#478)", () => {
        const png = require('./png');
        const src = fs.readFileSync(path.join(GV2, 'tools', 'house_look.py'), 'utf8');
        const ramps = src.slice(src.indexOf('RAMPS = {'), src.indexOf('}.items()}'));
        const art = fs.readFileSync(path.join(GV2, 'tools', 'generate_house_art.py'), 'utf8');
        const timber = /^TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'\.split\(\)\]/m.exec(art)[1].split(' ');
        assert.strictEqual(timber.length, 6, 'the timber was read');
        const PALETTE = new Set([...ramps.matchAll(/'([0-9a-f ]{6,})'/g)].flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 30, 'the ramps were read');
        // key: [cells wide, stands (outlined), fewest colours, most colours]
        const SPRITES = { floor: [1, false, 4, 16], 'wall-a': [1, false, 4, 16], 'wall-b': [1, false, 4, 16], pile: [1, true, 8, 16],
            shelf: [2, true, 8, 24], table: [2, true, 8, 24], counter: [2, true, 8, 24] };
        for (const [what, [cw, stands, least, most]] of Object.entries(SPRITES)) {
            const key = `bookshop-in-${what}_0_0`;
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `bookshop-in-${what.replace(/-[ab]$/, '')}`);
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
            if (!stands) assert.strictEqual(opaque, im.width * im.height, `${key} fills its cell`);
            else assert.ok(seen.has('0a1627'), `${key}: an ink silhouette`);
            assert.ok(seen.size >= least && seen.size <= most, `${key}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
    });
};
