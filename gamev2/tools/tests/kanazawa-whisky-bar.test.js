// Kanazawa's whisky bar (issue #477): the whisky bar front's door opens into a bar of its own on the shop floor
// (tools/generate_houses.py WHISKY, built by build_shop): a back-bar of bottles against a panelled wall, the counter
// (the till) in front of it, five stools that are seats, three casks, two lamps hung over the bar, the room
// lanternLight; all `whisky-in-*` art from tools/generate_house_art.py in the house look. The room is found by its
// marker, never by key: it is renumbered when another Kanazawa shop door sorts before it.
module.exports = (helpers) => {
    const { test, assert, fs, path, vm, GV2, game, load, realConfig, shopWith, require } = helpers;
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const found = Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Kanazawa' && r.shop.type === 'whisky');
    const [KEY, room] = found[0] || [];
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };

    test('the whisky bar has a door: its shopfronts row, its SHOP_DOORS row and its cell in Kanazawa (#477)', () => {
        assert.strictEqual(found.length, 1, 'one room is the whisky bar');
        assert.ok(read('tools/shopfronts.py').includes("'kanazawa-whisky-bar': dict(interior='whisky'),"));
        assert.ok(read('tools/roomgen.py').includes("'kanazawa-whisky-bar_0_0': [(1, 3)]"));
        const houses = read('tools/generate_houses.py');
        assert.ok(houses.includes("'whisky': WHISKY"));
        assert.ok(!/SHOP_BUILDERS = \{[^}]*whisky/.test(houses), 'build_shop builds it, from the layout');
        const town = cfg.rooms.Kanazawa, solid = layer(town, 'Colliders');
        assert.ok(!('10,28' in solid), 'the door cell is open');
        const door = town.transporters.find((t) => t.gridX === 10 && t.gridY === 28);
        assert.ok(door && door.hidden && door.targetRoom === KEY && door.targetX === 9 && door.targetY === 9, 'its door leads into the bar');
        for (const xy of ['9,28', '11,28', '12,28', ...cells(9, 12, 27, 27)]) assert.ok(xy in solid, `${xy} is solid`);
    });

    test('the whisky bar: a back-bar against the wall, the counter, five stools, three casks, two lamps hung over the bar (#477)', () => {
        assert.strictEqual(room.name, 'Whisky bar · Kanazawa');
        assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'whisky');
        assert.ok(room.lanternLight === true && !room.daylight, 'lit by its lamps, not the day');
        assert.deepStrictEqual(room.shop, { host: 'Kanazawa', door: [10, 28], type: 'whisky' });
        assert.deepStrictEqual(room.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Kanazawa', 10, 29, true]]);
        const things = [...cells(6, 12, 3, 3).map((xy) => [xy, 'whisky-in-wall_0_0']), ['6,4', 'whisky-in-backbar_0_0'],
            ['6,6', 'whisky-in-counter_0_0'], ...cells(6, 10, 7, 7).map((xy) => [xy, 'whisky-in-stool_0_0']),
            ...['12,5', '6,9', '12,9'].map((xy) => [xy, 'whisky-in-cask_0_0'])];
        assert.deepStrictEqual(named(room, 'Collidables'), things.sort());
        assert.deepStrictEqual(named(room, 'Tops'), [['10,4', 'whisky-in-lamp_0_0'], ['7,4', 'whisky-in-lamp_0_0']]);
        assert.deepStrictEqual(named(room, 'Other'), []);
        assert.deepStrictEqual(named(room, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        const floor = named(room, 'Floor').filter(([, k]) => k !== 'office-void-autotile_center');
        assert.deepStrictEqual(floor, [...cells(6, 12, 5, 9), '9,10'].map((xy) => {
            const [x, y] = xy.split(',').map(Number);
            return [xy, `izakaya-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`];
        }).sort());
        // the wall, the back-bar's foot, the counter, the stools and the casks are solid; the rest is open
        const solid = [...cells(6, 12, 3, 4), ...cells(6, 11, 5, 6), ...cells(6, 10, 7, 7), '12,5', '6,9', '12,9'];
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), solid.sort());
    });

    test('in the whisky bar the counter opens WHISKY BAR, the casks say a line and the stools are seats (#477)', () => {
        const I = interactions(), venues = game('Shop.VENUES');
        assert.deepStrictEqual({ ...I.match('whisky-in-counter_0_0', room, venues) }, { kind: 'whisky', group: 'shop', footprint: true });
        assert.strictEqual(I.match('whisky-in-counter_0_0', cfg.rooms.Kanazawa, venues), null, 'only where there is a list');
        const cask = I.match('whisky-in-cask_0_0', room, venues);
        assert.ok(cask && cask.kind === 'whisky-cask' && cask.group === 'flavour' && cask.footprint === true);
        assert.ok(cask.say === cask.say.toLowerCase() && cask.say.length >= 1 && cask.say.length <= 100, cask.say);
        for (const what of ['wall', 'backbar', 'stool', 'lamp']) assert.strictEqual(I.match(`whisky-in-${what}_0_0`, room, venues), null, what);
        const stool = game('Seats').match('whisky-in-stool_0_0');
        assert.deepStrictEqual([stool.kind, stool.pose.face], ['stool', 'up']);
        const things = layer(room, 'Collidables'), solid = layer(room, 'Colliders');
        for (const [xy] of named(room, 'Collidables').filter(([, k]) => k === 'whisky-in-stool_0_0')) {
            const [x, y] = xy.split(',').map(Number);
            assert.ok(!(`${x},${y + 1}` in solid), `${xy}: free floor below it`);
            const counter = Object.keys(things).find((k) => name(things[k]) === 'whisky-in-counter_0_0');
            const [cx, cy] = counter.split(',').map(Number);
            assert.ok(cy === y - 1 && x >= cx && x < cx + 6, `${xy}: the counter above it`);
        }
        const v = venues.whisky;
        assert.strictEqual(v.title, 'WHISKY BAR');
        assert.deepStrictEqual(Array.from(game('Shop.DEFAULT_ITEMS')).filter(v.sells).map((i) => i.id), ['highball']);
        assert.ok(!v.buys && !v.grills);
    });

    test('whisky bar: a highball bought at the counter is paid for and saved, with no stamp (#477)', () => {
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = realConfig();
        s.shop.scene.roomManager = { currentRoom: KEY, currentDistrict: () => 'Kanazawa' };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'whisky', selected: 0, qty: 1 });
        s.shop.refreshStock();
        assert.deepStrictEqual(s.shop.stock.map((i) => i.id), ['highball']);
        s.shop.buy(false);
        const toast = s.toasts.pop();
        assert.ok(toast && !/stamp/.test(toast), toast);
        assert.strictEqual(s.shop.money, 1500);
        assert.strictEqual(s.saved().money, 1500);
        assert.strictEqual(s.saved().items.highball, 1);
        assert.deepStrictEqual({ ...(s.saved().stamps || {}) }, {});
    });

    test('whisky bar: at night the room dims and the lamps and the back-bar glow (#477)', () => {
        for (const [n, file] of [['DayNight', 'DayNight.js'], ['Glows', 'utils/Glows.js']]) {
            if (game(`typeof ${n}`) === 'undefined') load(file);
        }
        const DN = game('DayNight'), G = game('Glows');
        assert.deepStrictEqual(plain(DN.gradeFor(room, 'night')), plain(DN.LANTERN_NIGHT));
        assert.strictEqual(DN.gradeFor(room, 'day'), null);
        const spots = (k) => G.spotsFor(k, cfg.spriteMetadata[k]);
        assert.strictEqual(spots('whisky-in-lamp_0_0').length, 1);
        assert.strictEqual(spots('whisky-in-backbar_0_0').length, 2);
        for (const s of [...spots('whisky-in-lamp_0_0'), ...spots('whisky-in-backbar_0_0')]) assert.ok(Number.isInteger(s.color) && s.r <= 2.5);
    });

    test("the whisky bar's sprites are drawn in the house look's colours (#477)", () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, cells tall, colours at least, at most]
        const SPRITES = { wall: [1, 2, 4, 16], backbar: [6, 2, 8, 24], counter: [6, 1, 8, 24], stool: [1, 1, 6, 16], cask: [1, 1, 8, 16], lamp: [1, 2, 5, 16] };
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('whisky-in-')).sort(),
            Object.keys(SPRITES).map((w) => `whisky-in-${w}_0_0`).sort());
        for (const [what, [cw, ch, least, most]] of Object.entries(SPRITES)) {
            const key = `whisky-in-${what}_0_0`;
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `whisky-in-${what}`);
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            const seen = new Map();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                assert.ok(PALETTE.has(c) && c !== 'f3d890', `${key}: ${c} is not a house-look tone, or is lit yellow`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
                if (what === 'wall') continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (what === 'wall') assert.strictEqual(opaque, im.width * im.height, 'the wall fills its cells');
            assert.ok(seen.size >= least && seen.size <= most, `${key}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
    });
};
