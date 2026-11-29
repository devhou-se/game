// Kanazawa's Higashi Chaya teahouses (issue #475): each of the four doors of the teahouse row opens into a room of
// its own on the shop floor (tools/generate_houses.py CHAYA, built by build_chaya), not the shared SHOP floor: a
// tatami room with a low table and cushions round it, the hearth under the tea shelf, a gold screen, a shamisen.
// Two dresses of the same room, mirrored: `chaya-gunjo` (blue walls, gold tatami) behind the indigo noren
// (kanazawa-chaya-a), `chaya-bengara` (red walls, green tatami) behind the cream ones (kanazawa-chaya-b). The home
// kit is reused; seven `chaya-in-*` sprites are drawn by tools/generate_house_art.py. The table sells green tea.
module.exports = ({ test, assert, fs, path, vm, GV2, game, realConfig, shopWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.fromEntries(Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]));
    const VOID = 'office-void-autotile_center';
    const DOORS = [[5, 18], [9, 18], [13, 18], [17, 18]];
    // found by marker, so another Kanazawa shop (the whisky bar, #477) does not move them
    const teahouses = Object.keys(cfg.rooms).filter((k) => {
        const s = cfg.rooms[k].shop;
        return s && s.host === 'Kanazawa' && s.type === 'teahouse';
    }).sort((a, b) => cfg.rooms[a].shop.door[0] - cfg.rooms[b].shop.door[0]);     // along the row, west to east
    const SPRITES = ['wall-bengara', 'wall-gunjo', 'byobu', 'shelf', 'ro', 'table', 'shamisen'].map((s) => `chaya-in-${s}_0_0`);
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'Interactions.js'), 'utf8') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };
    // the two dresses: the whole of what stands, the cushions and the mat, the colliders, the tatami
    const DRESS = {
        gunjo: {
            tatami: 'home-tatami-gold',
            collidables: {
                '6,3': 'chaya-in-wall-gunjo_0_0', '7,3': 'home-wall-shoji_0_0', '8,3': 'chaya-in-wall-gunjo_0_0',
                '9,3': 'chaya-in-wall-gunjo_0_0', '10,3': 'home-tokonoma_0_0', '12,3': 'chaya-in-wall-gunjo_0_0',
                '6,5': 'home-andon_0_0', '8,4': 'chaya-in-byobu_0_0', '12,4': 'chaya-in-shelf_0_0', '12,6': 'chaya-in-ro_0_0',
                '6,6': 'chaya-in-shamisen_0_0', '9,7': 'chaya-in-table_0_0',
            },
            overFloor: {
                '9,6': 'home-zabuton-red_0_0', '10,6': 'home-zabuton-green_0_0', '8,7': 'home-zabuton-red_0_0',
                '11,7': 'home-zabuton-green_0_0', '9,8': 'home-zabuton-red_0_0', '10,8': 'home-zabuton-green_0_0',
                '9,10': 'home-doormat_0_0',
            },
            solid: ['6,5', '8,5', '9,5', '12,5', '12,6', '6,7', '9,7', '10,7'],
        },
        bengara: {
            tatami: 'home-tatami-green',
            collidables: {
                '6,3': 'chaya-in-wall-bengara_0_0', '7,3': 'home-tokonoma_0_0', '9,3': 'chaya-in-wall-bengara_0_0',
                '10,3': 'chaya-in-wall-bengara_0_0', '11,3': 'home-wall-shoji_0_0', '12,3': 'chaya-in-wall-bengara_0_0',
                '6,4': 'chaya-in-shelf_0_0', '9,4': 'chaya-in-byobu_0_0', '12,5': 'home-andon_0_0', '6,6': 'chaya-in-ro_0_0',
                '12,6': 'chaya-in-shamisen_0_0', '8,7': 'chaya-in-table_0_0',
            },
            overFloor: {
                '8,6': 'home-zabuton-indigo_0_0', '9,6': 'home-zabuton-green_0_0', '7,7': 'home-zabuton-indigo_0_0',
                '10,7': 'home-zabuton-green_0_0', '8,8': 'home-zabuton-indigo_0_0', '9,8': 'home-zabuton-green_0_0',
                '9,10': 'home-doormat_0_0',
            },
            solid: ['6,5', '9,5', '10,5', '12,5', '6,6', '8,7', '9,7', '12,7'],
        },
    };
    const dressOf = (i) => (i % 2 === 0 ? 'gunjo' : 'bengara');

    test('kanazawa teahouses: four rooms behind the four doors of the teahouse row, gunjo and bengara in turn (#475)', () => {
        assert.deepStrictEqual(teahouses, ['ShopKanazawa_5_18', 'ShopKanazawa_9_18', 'ShopKanazawa_13_18', 'ShopKanazawa_17_18']);
        const town = cfg.rooms.Kanazawa;
        teahouses.forEach((key, i) => {
            const room = cfg.rooms[key], [dx, dy] = DOORS[i], dress = DRESS[dressOf(i)];
            assert.strictEqual(room.name, `Teahouse · Kanazawa ${i + 1}`);
            assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'teahouse', key);
            assert.deepStrictEqual(room.shop, { host: 'Kanazawa', door: [dx, dy], type: 'teahouse' });
            assert.deepStrictEqual(room.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]], key);
            assert.deepStrictEqual(room.transporters, [{ gridX: 9, gridY: 10, hidden: true, targetRoom: 'Kanazawa', targetX: dx, targetY: dy + 1 }], key);
            assert.ok(town.transporters.some((t) => t.hidden && t.gridX === dx && t.gridY === dy && t.targetRoom === key &&
                t.targetX === 9 && t.targetY === 9), `the door at ${dx},${dy}`);
            assert.ok(!(`${dx},${dy}` in layer(town, 'Colliders')), `the door at ${dx},${dy} is open`);
            assert.deepStrictEqual(named(room, 'Collidables'), dress.collidables, key);
            assert.deepStrictEqual(named(room, 'Over Floor'), dress.overFloor, key);
            const walls = [];
            for (let y = 3; y <= 4; y++) for (let x = 6; x <= 12; x++) walls.push(`${x},${y}`);
            assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), [...walls, ...dress.solid].sort(), key);
            const floor = Object.entries(named(room, 'Floor')).filter(([, k]) => k !== VOID);
            assert.strictEqual(floor.length, 36, 'seven by five and the doorway');
            for (const [xy, k] of floor) {
                const [x, y] = xy.split(',').map(Number);
                const want = xy === '9,9' ? 'home-agari_0_0' : xy === '9,10' ? 'home-genkan_0_0'
                    : `${dress.tatami}_${(x - 6 + y - 5) % 2 === 0 ? 'w' : 'e'}`;
                assert.strictEqual(k, want, `${key} ${xy}`);
            }
            for (const l of room.layers) {
                for (const [xy, t] of Object.entries(l.tiles)) {
                    const k = name(t);
                    if (l.name === 'Colliders' || k === VOID) continue;
                    assert.ok(/^(chaya-in-|home-)/.test(k), `${key} ${l.name} ${xy}: ${k}`);
                }
            }
        });
    });

    test('kanazawa teahouses: the low table opens the list, the hearth, screen and shamisen say a line, nothing is a seat (#475)', () => {
        const I = interactions();
        const venues = game('Shop.VENUES');
        const room = cfg.rooms.ShopKanazawa_5_18;
        assert.deepStrictEqual({ ...I.match('chaya-in-table_0_0', room, venues) }, { kind: 'teahouse', group: 'shop', footprint: true });
        assert.strictEqual(I.match('chaya-in-table_0_0', cfg.rooms.Kanazawa, venues), null, 'only where there is a list');
        for (const key of ['chaya-in-ro_0_0', 'chaya-in-byobu_0_0', 'chaya-in-shamisen_0_0']) {
            const hit = I.match(key, room, venues);
            assert.ok(hit && hit.group === 'flavour' && hit.footprint === true, key);
            assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length <= 100, hit.say);
        }
        for (const key of ['chaya-in-wall-bengara_0_0', 'chaya-in-wall-gunjo_0_0', 'chaya-in-shelf_0_0', 'home-andon_0_0',
            'home-tokonoma_0_0', 'home-zabuton-red_0_0', 'home-doormat_0_0']) {
            assert.strictEqual(I.match(key, room, venues), null, key);
        }
        const S = game('Seats');
        for (const key of SPRITES) assert.strictEqual(S.match(key), null, key);
    });

    test('kanazawa teahouses: green tea bought over the low table is paid for and saved, with no stamp (#475)', () => {
        assert.strictEqual(game('Shop.VENUES').teahouse.title, 'TEAHOUSE');
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = realConfig();
        s.shop.scene.roomManager = { currentRoom: 'ShopKanazawa_5_18', currentDistrict: () => 'Kanazawa' };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'teahouse', selected: 0, qty: 1 });
        s.shop.refreshStock();
        assert.deepStrictEqual(s.shop.stock.map((i) => i.id), ['green-tea']);
        s.shop.buy(false);
        const toast = s.toasts.pop();
        assert.ok(toast && !/stamp/.test(toast), toast);
        assert.strictEqual(s.shop.money, 1840);
        assert.strictEqual(s.saved().money, 1840);
        assert.strictEqual(s.saved().items['green-tea'], 1);
        assert.deepStrictEqual({ ...(s.saved().stamps || {}) }, {});
    });

    test('kanazawa teahouses: the seven chaya-in sprites are in the house look, sheet colours only and no lit yellow (#475)', () => {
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
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('chaya-in-')).sort(), [...SPRITES].sort());
        const SIZE = { 'wall-bengara': [1, 2], 'wall-gunjo': [1, 2], byobu: [2, 2], shelf: [1, 2], ro: [1, 1], table: [2, 1], shamisen: [1, 2] };
        const FLAT = ['wall-bengara', 'wall-gunjo'];
        const RANGE = { 'wall-bengara': [4, 12], 'wall-gunjo': [4, 12], byobu: [8, 24] };
        for (const key of SPRITES) {
            const part = key.slice('chaya-in-'.length, -'_0_0'.length);
            const [w, h] = SIZE[part];
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [w * 64, h * 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], key.replace(/_0_0$/, '').replace(/-(bengara|gunjo)$/, ''), key);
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
            const most = Math.max(...count.values());
            assert.ok(most <= opaque / 2, `${key}: one colour covers more than half of it`);
        }
    });

    test('kanazawa teahouses: both fronts are declared interiors and have their door rows (#475)', () => {
        const fronts = fs.readFileSync(path.join(GV2, 'tools', 'shopfronts.py'), 'utf8');
        assert.ok(fronts.includes("'kanazawa-chaya-a': dict(interior='chaya-gunjo')"));
        assert.ok(fronts.includes("'kanazawa-chaya-b': dict(interior='chaya-bengara')"));
        const roomgen = fs.readFileSync(path.join(GV2, 'tools', 'roomgen.py'), 'utf8');
        assert.ok(roomgen.includes("'kanazawa-chaya-a_0_0': [(1, 3)], 'kanazawa-chaya-b_0_0': [(1, 3)]"));
    });
};
