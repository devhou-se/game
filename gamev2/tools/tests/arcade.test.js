// Shinsekai's retro arcade (issue #470): the door at Osaka (34,37) opens into a room of its own (tools/generate_houses.py
// ARCADE, built by build_arcade) on the shop floor: shelves of prizes over a prize counter, three upright cabinets
// under a GAME marquee, two crane machines and two table cabinets with a stool each, all `arcade-in-*` art from
// tools/generate_house_art.py in the house look. Nothing is sold: each piece says a line. The room is found by its
// `shop` marker, not its key (shop rooms are numbered in door order).
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.fromEntries(Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]));
    const [key, room] = Object.entries(cfg.rooms).find(([, r]) => r.shop && r.shop.host === 'Osaka' && r.shop.door[0] === 34 && r.shop.door[1] === 37) || [];
    const VOID = 'office-void-autotile_center';
    const SPRITES = ['floor-a', 'floor-b', 'mat', 'wall', 'wall-sign', 'wall-prizes', 'counter', 'cabinet-pink', 'cabinet-blue',
        'cabinet-mint', 'crane-pink', 'crane-mint', 'table', 'stool-w', 'stool-e'].map((s) => `arcade-in-${s}_0_0`);
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'Interactions.js'), 'utf8') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };

    test('arcade: the retro arcade\'s door opens into a room of its own on the shop floor (#470)', () => {
        assert.ok(room, 'a room marked as the shop behind Osaka 34,37');
        assert.deepStrictEqual(named(room, 'Collidables'), {
            '6,3': 'arcade-in-wall-prizes_0_0', '8,3': 'arcade-in-wall-sign_0_0', '11,3': 'arcade-in-wall_0_0', '12,3': 'arcade-in-wall_0_0',
            '6,5': 'arcade-in-counter_0_0', '8,4': 'arcade-in-cabinet-pink_0_0', '9,4': 'arcade-in-cabinet-blue_0_0',
            '10,4': 'arcade-in-cabinet-mint_0_0', '11,4': 'arcade-in-crane-pink_0_0', '12,4': 'arcade-in-crane-mint_0_0',
            '7,7': 'arcade-in-stool-w_0_0', '8,7': 'arcade-in-table_0_0', '10,7': 'arcade-in-table_0_0', '11,7': 'arcade-in-stool-e_0_0',
        });
        assert.deepStrictEqual(named(room, 'Over Floor'), { '9,10': 'arcade-in-mat_0_0' });
        assert.deepStrictEqual([named(room, 'Other'), named(room, 'Tops')], [{}, {}]);
        const floor = Object.entries(named(room, 'Floor')).filter(([, k]) => k !== VOID);
        assert.strictEqual(floor.length, 36, 'seven by five and the doorway');
        for (const [xy, k] of floor) {
            const [x, y] = xy.split(',').map(Number);
            assert.strictEqual(k, `arcade-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`, xy);
        }
        assert.strictEqual(named(room, 'Floor')['9,10'], 'arcade-in-floor-a_0_0');
        for (const l of room.layers) {
            for (const [xy, t] of Object.entries(l.tiles)) {
                const k = name(t);
                if (l.name === 'Colliders' || k === VOID) continue;
                assert.ok(k.startsWith('arcade-in-'), `${l.name} ${xy}: ${k}`);
            }
        }
        const cells = [];
        for (let y = 3; y <= 5; y++) for (let x = 6; x <= 12; x++) cells.push(`${x},${y}`);
        cells.push('7,7', '8,7', '10,7', '11,7');
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), cells.sort());
        assert.deepStrictEqual(room.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.ok(!room.lanternLight && !room.daylight, 'the room is not graded');
        assert.strictEqual(room.name, 'Arcade · Osaka');
        assert.deepStrictEqual(room.shop, { host: 'Osaka', door: [34, 37], type: 'arcade' });
        assert.ok(room.interior === true && room.shopEnabled === false && !('shopMenu' in room), 'nothing is sold');
        assert.deepStrictEqual(room.transporters, [{ gridX: 9, gridY: 10, hidden: true, targetRoom: 'Osaka', targetX: 34, targetY: 38 }]);
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === key) continue;
            const keys = r.layers.flatMap((l) => Object.values(l.tiles).map(name));
            assert.ok(!keys.some((n) => n.startsWith('arcade-in-')), k);
        }
        const osaka = cfg.rooms.Osaka;
        assert.ok(!('34,37' in layer(osaka, 'Colliders')), 'the door is open');
        assert.deepStrictEqual(osaka.transporters.filter((t) => t.gridX === 34 && t.gridY === 37),
            [{ gridX: 34, gridY: 37, hidden: true, targetRoom: key, targetX: 9, targetY: 9 }]);
    });

    test('arcade: the counter, the cabinets, the cranes and the tables say a line, and the stools are seats at a table (#470)', () => {
        const I = interactions();
        const venues = game('Shop.VENUES');
        const said = {};
        for (const k of ['counter', 'cabinet-pink', 'cabinet-blue', 'cabinet-mint', 'crane-pink', 'crane-mint', 'table']) {
            const tile = `arcade-in-${k}_0_0`;
            for (const v of [undefined, venues]) {
                const hit = I.match(tile, room, v);
                assert.ok(hit && hit.group === 'flavour' && hit.footprint === true, tile);
                assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length <= 100, hit.say);
                said[k] = hit.kind;
            }
        }
        assert.deepStrictEqual(said, { counter: 'prize-counter', 'cabinet-pink': 'arcade-cabinet', 'cabinet-blue': 'arcade-cabinet',
            'cabinet-mint': 'arcade-cabinet', 'crane-pink': 'crane-machine', 'crane-mint': 'crane-machine', table: 'table-cabinet' });
        for (const k of ['wall', 'wall-sign', 'wall-prizes', 'stool-w', 'stool-e', 'floor-a', 'floor-b', 'mat']) {
            assert.strictEqual(I.match(`arcade-in-${k}_0_0`, room), null, k);
            assert.strictEqual(I.match(`arcade-in-${k}_0_0`, room, venues), null, `${k}: nothing opens a list`);
        }
        const S = game('Seats');
        const w = S.match('arcade-in-stool-w_0_0'), e = S.match('arcade-in-stool-e_0_0');
        assert.deepStrictEqual([w.kind, w.pose.face, e.kind, e.pose.face], ['stool', 'right', 'stool', 'left']);
        assert.ok(!w.pose.cover && !e.pose.cover, 'nothing is drawn over you');
        assert.ok(!S.match('arcade-in-table_0_0'), 'the table is no seat');

        const { world } = worldWith(true);
        world.enter(key, 9, 9);
        for (const d of world.path(6, 7)) assert.ok(world.step(d).moved);
        const sit = world.step('e');
        assert.ok(sit.moved && sit.seat && sit.seat.kind === 'stool', 'onto the stool');
        assert.deepStrictEqual([world.player.gridX, world.player.gridY], [7, 7]);
        const play = world.step('e');
        assert.ok(!play.moved && play.interaction && play.interaction.kind === 'table-cabinet', 'the table\'s line, from the seat');
        for (const [x, y, kind] of [[8, 6, 'arcade-cabinet'], [11, 6, 'crane-machine'], [6, 6, 'prize-counter']]) {
            world.enter(key, x, y);
            const bump = world.step('n');
            assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${x},${y}: ${kind}`);
        }
    });

    test('arcade: its fifteen sprites are in the house look, sheet colours only and no lit yellow (#470)', () => {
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
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('arcade-in-')).sort(), [...SPRITES].sort());
        const SIZE = { 'wall-sign': [3, 2], 'wall-prizes': [2, 2], counter: [2, 1], wall: [1, 2], 'cabinet-pink': [1, 2],
            'cabinet-blue': [1, 2], 'cabinet-mint': [1, 2], 'crane-pink': [1, 2], 'crane-mint': [1, 2] };
        const FLAT = ['floor-a', 'floor-b', 'wall', 'wall-sign', 'wall-prizes'];
        const RANGE = { 'floor-a': [3, 6], 'floor-b': [3, 6], mat: [4, 8], 'wall-sign': [8, 24], 'wall-prizes': [8, 24] };
        const LABEL = { 'floor-a': 'floor', 'floor-b': 'floor', 'cabinet-pink': 'cabinet', 'cabinet-blue': 'cabinet', 'cabinet-mint': 'cabinet',
            'crane-pink': 'crane', 'crane-mint': 'crane', 'stool-w': 'stool', 'stool-e': 'stool' };
        for (const k of SPRITES) {
            const part = k.slice('arcade-in-'.length, -'_0_0'.length);
            const [w, h] = SIZE[part] || [1, 1];
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            assert.deepStrictEqual([im.width, im.height], [w * 64, h * 64], k);
            assert.deepStrictEqual(cfg.spriteMetadata[k], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, k);
            assert.strictEqual(cfg.tileNames[k], `arcade-in-${LABEL[part] || part}`, k);
            assert.ok(cfg.tilePalette.includes(k), k);
            const { data } = im, at = (x, y) => (y * im.width + x) * 4;
            const count = new Map();
            let opaque = 0, clear = 0;
            for (let y = 0; y < im.height; y++) {
                for (let x = 0; x < im.width; x++) {
                    const i = at(x, y), j = at(x - (x % 2), y - (y % 2));
                    assert.ok(data.slice(i, i + 4).every((v, n) => v === data[j + n]), `${k}: ${x},${y} is not doubled`);
                    const a = data[i + 3];
                    assert.ok(a === 0 || a === 255, `${k}: ${x},${y} alpha ${a}`);
                    if (a === 0) { clear++; continue; }
                    opaque++;
                    const c = hex(data, i);
                    count.set(c, (count.get(c) || 0) + 1);
                }
            }
            for (const c of count.keys()) assert.ok(sheet.has(c), `${k}: ${c} is in no sheet`);
            assert.ok(!count.has('f3d890'), `${k}: lit yellow`);
            if (FLAT.includes(part)) assert.strictEqual(clear, 0, `${k} fills its cells`);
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
                        if (edge) assert.strictEqual(hex(data, i), '0a1627', `${k}: ${x},${y} on the silhouette`);
                    }
                }
            }
            const [lo, hi] = RANGE[part] || [8, 16];
            assert.ok(count.size >= lo && count.size <= hi, `${k}: ${count.size} colours, not ${lo} to ${hi}`);
            if (!['floor-a', 'floor-b', 'mat'].includes(part)) {
                const most = Math.max(...count.values());
                assert.ok(most <= opaque / 2, `${k}: one colour covers more than half of it`);
            }
        }
    });
};
