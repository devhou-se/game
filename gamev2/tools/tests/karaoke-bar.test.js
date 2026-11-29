// Susukino's karaoke bar (issue #372): ShopSapporo_40_46 is a room of its own (tools/generate_houses.py BAR, built by
// build_bar), not the shared shop floor: a wall of bottles and a karaoke screen, a bar that is the till, a stool,
// a microphone stand, a speaker, a low table and a sofa, all `karaoke-in-*` art from tools/generate_house_art.py
// in the house look. Its list is still the room's shopMenu, Shop.VENUES.bar.
module.exports = ({ test, assert, fs, path, vm, GV2, game, realConfig, shopWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.fromEntries(Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]));
    const bar = cfg.rooms.ShopSapporo_40_46;
    const solid = (x, y) => `${x},${y}` in layer(bar, 'Colliders');
    const VOID = 'office-void-autotile_center';
    const SPRITES = ['floor-a', 'floor-b', 'mat', 'wall', 'wall-bottles', 'wall-screen', 'bar', 'stool', 'mic', 'speaker', 'sofa', 'table']
        .map((s) => `karaoke-in-${s}_0_0`);
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'Interactions.js'), 'utf8') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };

    test('karaoke bar: ShopSapporo_40_46 is its own bar on the shop floor, door and marker unchanged (#372)', () => {
        assert.deepStrictEqual(named(bar, 'Collidables'), {
            '6,3': 'karaoke-in-wall-bottles_0_0', '9,3': 'karaoke-in-wall_0_0', '10,3': 'karaoke-in-wall-screen_0_0',
            '12,3': 'karaoke-in-wall_0_0', '6,5': 'karaoke-in-bar_0_0', '7,6': 'karaoke-in-stool_0_0',
            '10,5': 'karaoke-in-mic_0_0', '12,4': 'karaoke-in-speaker_0_0', '10,8': 'karaoke-in-table_0_0',
            '10,9': 'karaoke-in-sofa_0_0',
        });
        assert.deepStrictEqual(named(bar, 'Over Floor'), { '9,10': 'karaoke-in-mat_0_0' });
        const floor = Object.entries(named(bar, 'Floor')).filter(([, k]) => k !== VOID);
        assert.strictEqual(floor.length, 36, 'seven by five and the doorway');
        for (const [xy, k] of floor) {
            const [x, y] = xy.split(',').map(Number);
            assert.strictEqual(k, `karaoke-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`, xy);
        }
        assert.strictEqual(named(bar, 'Floor')['9,10'], 'karaoke-in-floor-a_0_0');
        for (const l of bar.layers) {
            for (const [xy, t] of Object.entries(l.tiles)) {
                const k = name(t);
                if (l.name === 'Colliders' || k === VOID) continue;
                assert.ok(k.startsWith('karaoke-in-'), `${l.name} ${xy}: ${k}`);
            }
        }
        const cells = [];
        for (let y = 3; y <= 4; y++) for (let x = 6; x <= 12; x++) cells.push(`${x},${y}`);
        cells.push('6,5', '7,5', '8,5', '7,6', '10,6', '12,5', '10,8', '11,8', '10,9', '11,9');
        assert.deepStrictEqual(Object.keys(layer(bar, 'Colliders')).sort(), cells.sort());
        assert.deepStrictEqual(bar.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.ok(!bar.lanternLight && !bar.daylight, 'the room is not graded');
        assert.strictEqual(bar.name, 'Karaoke bar · Sapporo');
        assert.deepStrictEqual(bar.shop, { host: 'Sapporo', door: [40, 46], type: 'bar' });
        assert.ok(bar.interior === true && bar.shopEnabled === false && bar.shopMenu === 'bar');
        assert.deepStrictEqual(bar.transporters, [{ gridX: 9, gridY: 10, hidden: true, targetRoom: 'Sapporo', targetX: 40, targetY: 47 }]);
        for (const key of ['ShopSapporo_19_37', 'ShopSapporo_26_37', 'ShopSapporo_36_37']) {
            const keys = cfg.rooms[key].layers.flatMap((l) => Object.values(l.tiles).map(name));
            assert.ok(!keys.some((k) => k.startsWith('karaoke-in-')), key);
        }
    });

    test('karaoke bar: the bar opens the list, the screen and the microphone say a line, the stool and the sofa are seats (#372)', () => {
        const I = interactions();
        const venues = game('Shop.VENUES');
        assert.deepStrictEqual({ ...I.match('karaoke-in-bar_0_0', bar, venues) }, { kind: 'bar', group: 'shop', footprint: true });
        assert.strictEqual(I.match('karaoke-in-bar_0_0', cfg.rooms.Sapporo, venues), null, 'only where there is a list');
        for (const key of ['karaoke-in-wall-screen_0_0', 'karaoke-in-mic_0_0']) {
            const hit = I.match(key, bar, venues);
            assert.ok(hit && hit.group === 'flavour' && hit.footprint === true, key);
            assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length <= 100, hit.say);
        }
        for (const key of ['karaoke-in-wall-bottles_0_0', 'karaoke-in-wall_0_0', 'karaoke-in-stool_0_0', 'karaoke-in-sofa_0_0',
            'karaoke-in-table_0_0', 'karaoke-in-speaker_0_0', 'karaoke-in-mat_0_0']) {
            assert.strictEqual(I.match(key, bar, venues), null, key);
        }
        const S = game('Seats');
        const stool = S.match('karaoke-in-stool_0_0'), sofa = S.match('karaoke-in-sofa_0_0');
        assert.deepStrictEqual([stool.kind, stool.pose.face], ['stool', 'up']);
        assert.deepStrictEqual([sofa.kind, sofa.pose.face], ['sofa', 'up']);
        assert.ok(Array.isArray(sofa.pose.cover), 'the sofa seen from behind is drawn over you');
        assert.strictEqual(named(bar, 'Collidables')['6,5'], 'karaoke-in-bar_0_0');
        assert.ok(solid(7, 5) && !solid(7, 7), 'the bar above the stool, free floor below it');
        assert.ok(!solid(9, 9) && !solid(12, 9), 'the sofa is got on from either end');
    });

    test('karaoke bar: a highball bought at the bar is paid for and saved, with no stamp (#372)', () => {
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = realConfig();
        s.shop.scene.roomManager = { currentRoom: 'ShopSapporo_40_46', currentDistrict: () => 'Sapporo' };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'bar', selected: 0, qty: 1 });
        s.shop.refreshStock();
        assert.deepStrictEqual(s.shop.stock.map((i) => i.id), ['highball', 'nama-beer', 'edamame']);
        s.shop.selected = s.shop.stock.findIndex((i) => i.id === 'highball');
        s.shop.buy(false);
        const toast = s.toasts.pop();
        assert.ok(toast && !/stamp/.test(toast), toast);
        assert.strictEqual(s.shop.money, 1500);
        assert.strictEqual(s.saved().money, 1500);
        assert.strictEqual(s.saved().items.highball, 1);
        assert.deepStrictEqual({ ...(s.saved().stamps || {}) }, {});
    });

    test('karaoke bar: its twelve sprites are in the house look, sheet colours only and no lit yellow (#372)', () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
        const sheet = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheet.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('karaoke-in-')).sort(), [...SPRITES].sort());
        const SIZE = { 'wall-bottles': [3, 2], 'wall-screen': [2, 2], bar: [3, 1], wall: [1, 2], mic: [1, 2], speaker: [1, 2], sofa: [2, 1], table: [2, 1] };
        const FLAT = ['floor-a', 'floor-b', 'wall', 'wall-bottles', 'wall-screen'];
        const RANGE = { 'floor-a': [3, 4], 'floor-b': [3, 4], mat: [4, 8], 'wall-bottles': [8, 24], 'wall-screen': [8, 24], bar: [8, 24] };
        for (const key of SPRITES) {
            const part = key.slice('karaoke-in-'.length, -'_0_0'.length);
            const [w, h] = SIZE[part] || [1, 1];
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [w * 64, h * 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], key.replace(/_0_0$/, '').replace(/-[ab]$/, ''), key);
            assert.ok(cfg.tilePalette.includes(key), key);
            const { data } = im, at = (x, y) => (y * im.width + x) * 4;
            const count = new Map();
            let opaque = 0, clear = 0;
            for (let y = 0; y < im.height; y++) {
                for (let x = 0; x < im.width; x++) {
                    const i = at(x, y), j = at(x - (x % 2), y - (y % 2));
                    assert.ok(data.slice(i, i + 4).every((v, n) => v === data[j + n]), `${key}: ${x},${y} is not doubled`);
                    const a = data[i + 3];
                    assert.ok(a === 0 || a === 255, `${key}: ${x},${y} alpha ${a}`);
                    if (a === 0) { clear++; continue; }
                    opaque++;
                    const c = hex(data, i);
                    count.set(c, (count.get(c) || 0) + 1);
                }
            }
            for (const c of count.keys()) assert.ok(sheet.has(c), `${key}: ${c} is in no sheet`);
            assert.ok(!count.has('f3d890'), `${key}: lit yellow`);
            if (FLAT.includes(part)) assert.strictEqual(clear, 0, `${key} fills its cells`);
            else {
                // the silhouette: every opaque pixel next to a clear one (or the edge) is ink
                for (let y = 0; y < im.height; y++) {
                    for (let x = 0; x < im.width; x++) {
                        const i = at(x, y);
                        if (data[i + 3] === 0) continue;
                        const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                            const nx = x + dx, ny = y + dy;
                            return nx < 0 || ny < 0 || nx >= im.width || ny >= im.height || data[at(nx, ny) + 3] === 0;
                        });
                        if (edge) assert.strictEqual(hex(data, i), '0a1627', `${key}: ${x},${y} on the silhouette`);
                    }
                }
            }
            const [lo, hi] = RANGE[part] || [8, 16];
            assert.ok(count.size >= lo && count.size <= hi, `${key}: ${count.size} colours, not ${lo} to ${hi}`);
            if (!['floor-a', 'floor-b', 'mat'].includes(part)) {
                const most = Math.max(...count.values());
                assert.ok(most <= opaque / 2, `${key}: one colour covers more than half of it`);
            }
        }
    });
};
