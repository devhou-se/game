// The shogi parlour of Shinsekai in Osaka (issue #473): its door opened, and a tatami room of boards behind it
// (tools/generate_houses.py SHOGI, on the shop floor), drawn in the house look (tools/generate_house_art.py).
// The room is found by its door, not by its number: Osaka's shop rooms are numbered in door order.
module.exports = ({ test, assert, fs, path, vm, GV2, game, require, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const [key, room] = Object.entries(cfg.rooms)
        .find(([, r]) => r.shop && r.shop.host === 'Osaka' && String(r.shop.door) === '10,37') || [];
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (n) => Object.entries(layer(room, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');

    test("the shogi parlour's door is open: its prefab, its shopfronts row and its cell in Osaka (#473)", () => {
        assert.ok(room, 'a shop room behind the door at 10,37');
        const prefab = JSON.parse(read('tiled/prefabs/osaka-shogi-parlour.tmj'));
        const doors = prefab.layers.flatMap((l) => l.objects || [])
            .filter((o) => (o.properties || []).some((p) => p.name === 'kind' && p.value === 'door'));
        assert.deepStrictEqual(doors.map((o) => [o.x, o.y]), [[96, 224]], 'one door point, in cell (1, 3)');
        const fronts = read('tools/shopfronts.py'), houses = read('tools/generate_houses.py');
        assert.ok(fronts.includes("'osaka-shogi-parlour': dict(interior='shogi'),"));
        assert.ok(!fronts.includes("'osaka-shogi-parlour': dict(shut="), 'no longer shut');
        assert.ok(houses.includes("'shogi': SHOGI"));
        assert.ok(!/SHOP_BUILDERS = \{[^}]*shogi/.test(houses), 'build_shop builds it, from the layout');
        const osaka = cfg.rooms.Osaka, solid = layer(osaka, 'Colliders');
        assert.ok(!('10,37' in solid), 'the door cell is open');
        const door = osaka.transporters.find((t) => t.gridX === 10 && t.gridY === 37);
        assert.ok(door && door.hidden && door.targetRoom === key && door.targetX === 9 && door.targetY === 9, `its door leads into ${key}`);
        for (const xy of ['9,37', '11,37', '9,36', '10,36', '11,36']) assert.ok(xy in solid, `${xy} is solid`);
    });

    test('the shogi parlour is three boards on tatami, a cushion either side of each, the desk and the shelf at the back (#473)', () => {
        assert.strictEqual(room.name, 'Shogi parlour · Osaka');
        assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'shogi');
        assert.deepStrictEqual(room.shop, { host: 'Osaka', door: [10, 37], type: 'shogi' });
        assert.deepStrictEqual(room.boundary, [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Osaka', 10, 38, true]]);
        const stands = [['6,5', 'shogi-in-desk_0_0'], ['12,5', 'shogi-in-shelf_0_0'], ['7,7', 'shogi-in-board-a_0_0'],
            ['11,7', 'shogi-in-board-a_0_0'], ['9,7', 'shogi-in-board-b_0_0']];
        for (let x = 6; x <= 12; x++) stands.push([`${x},4`, 'shogi-in-wall_0_0']);
        assert.deepStrictEqual(named('Collidables'), stands.sort());
        assert.deepStrictEqual(named('Other'), [['10,4', 'shogi-in-frame_0_0'], ['6,4', 'shogi-in-nameboard_0_0']]);
        assert.deepStrictEqual(named('Tops'), []);
        assert.deepStrictEqual(named('Over Floor'), [['11,6', 'home-zabuton-indigo_0_0'], ['11,8', 'home-zabuton-red_0_0'],
            ['7,6', 'home-zabuton-indigo_0_0'], ['7,8', 'home-zabuton-red_0_0'], ['9,10', 'lobby-mat_0_0'],
            ['9,6', 'home-zabuton-indigo_0_0'], ['9,8', 'home-zabuton-red_0_0']]);
        const floor = Object.fromEntries(named('Floor').filter(([, k]) => k !== 'gk_blank' && !/void/.test(k)));
        const want = { '9,10': 'home-wood-floor_0_0' };
        for (let x = 6; x <= 12; x++) {
            for (let y = 5; y <= 8; y++) want[`${x},${y}`] = `home-tatami-green_${'we'[(x - 6 + y - 5) % 2]}`;
            want[`${x},9`] = 'home-wood-floor_0_0';
        }
        assert.deepStrictEqual(floor, want);
        // the wall, the desk, the shelf and the three boards are solid; every cushion is floor
        const solid = ['6,5', '12,5', '7,7', '9,7', '11,7'];
        for (let x = 6; x <= 12; x++) solid.push(`${x},4`);
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), solid.sort());
        // its kit is its own, and nobody else's room has it
        const kinds = /^(crabshop-|karaoke-in-|omiyage-in-|drugstore-in-|shateki-in-|okonomiyaki-in-)/;
        for (const l of room.layers) for (const [xy, t] of Object.entries(l.tiles || {})) {
            const k = name(t);
            assert.ok(!kinds.test(k) && !(k.startsWith('office-') && !/void/.test(k)), `${xy}: ${k} is another shop's`);
        }
        for (const [other, r] of Object.entries(cfg.rooms)) {
            if (other === key) continue;
            for (const l of r.layers || []) for (const t of Object.values(l.tiles || {})) assert.ok(!name(t).startsWith('shogi-in-'), `${other} has ${name(t)}`);
        }
    });

    test('in the parlour the desk opens SHOGI PARLOUR and the boards, name tags, frame and shelf say a line (#473)', () => {
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', ctx);
        const venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        assert.deepStrictEqual({ ...ctx.Interactions.match('shogi-in-desk_0_0', room, venues) },
            { kind: 'shogi', group: 'shop', footprint: true });
        assert.strictEqual(ctx.Interactions.match('shogi-in-desk_0_0', cfg.rooms.Osaka, venues), null, 'only in a venue room');
        for (const [what, kind] of [['board-a', 'shogi-board'], ['board-b', 'shogi-board'], ['nameboard', 'shogi-ranks'],
            ['frame', 'shogi-osho'], ['shelf', 'shogi-shelf']]) {
            const h = ctx.Interactions.match(`shogi-in-${what}_0_0`, room, venues);
            assert.ok(h && h.kind === kind && h.group === 'flavour', what);
            assert.ok(typeof h.say === 'string' && h.say.length >= 1 && h.say.length <= 100, `${what}: ${h.say}`);
        }
        for (const k of ['shogi-in-wall_0_0', 'home-zabuton-indigo_0_0', 'home-zabuton-red_0_0', 'home-tatami-green_w']) {
            assert.strictEqual(ctx.Interactions.match(k, room, venues), null, k);
        }
        assert.deepStrictEqual(items.filter(venues.shogi.sells).map((i) => i.id).sort(), ['canned-coffee', 'green-tea', 'onigiri']);
        assert.strictEqual(venues.shogi.title, 'SHOGI PARLOUR');
        assert.ok(!venues.shogi.buys && !venues.shogi.grills, 'it buys no fish and grills none');
        // played: in at the door, onto the middle cushion, and the board stops you; the desk from beside it
        const { world } = worldWith(false);
        world.enter(key, 9, 9);
        let s = world.step('n');
        assert.ok(s.moved && world.here().x === 9 && world.here().y === 8, 'onto the cushion, a plain step');
        s = world.step('n');
        assert.strictEqual(s.moved, false);
        assert.ok(s.interaction && s.interaction.kind === 'shogi-board', 'the board says its line');
        world.enter(key, 6, 6);
        s = world.step('n');
        assert.strictEqual(s.moved, false);
        assert.ok(/^opens the SHOGI PARLOUR shop: /.test(world.describe(s.interaction)), world.describe(s.interaction));
        // the cushions are a home's: sat on where you stop (#488); the board between them is not a seat
        for (const [x, y] of [[7, 6], [9, 6], [11, 6], [7, 8], [9, 8], [11, 8]]) {
            const seat = world.seatAt(x, y);
            assert.ok(seat && seat.kind === 'cushion' && /^home-zabuton-/.test(seat.key) && !seat.solid, `${x},${y}`);
        }
        assert.strictEqual(world.seatAt(9, 7), null, 'the board is not a seat');
    });

    test("the shogi parlour's seven sprites are drawn in the house look's colours (#473)", () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, colours at least, at most]
        const SPRITES = { wall: [1, 4, 16], nameboard: [3, 8, 24], frame: [2, 6, 16], 'board-a': [1, 6, 16],
            'board-b': [1, 6, 16], desk: [1, 8, 24], shelf: [1, 8, 24] };
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('shogi-in-')).sort(),
            Object.keys(SPRITES).map((w) => `shogi-in-${w}_0_0`).sort());
        const decoded = {};
        for (const [what, [cw, least, most]] of Object.entries(SPRITES)) {
            const k = `shogi-in-${what}_0_0`;
            const im = decoded[what] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64], k);
            assert.deepStrictEqual(cfg.spriteMetadata[k], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, k);
            assert.strictEqual(cfg.tileNames[k], `shogi-in-${what}`);
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            const seen = new Map();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${k} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${k} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                assert.ok(PALETTE.has(c) && c !== 'f3d890', `${k}: ${c} is not a house-look tone`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
                if (what === 'wall') continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${k} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (what === 'wall') assert.strictEqual(opaque, im.width * im.height, 'the wall fills its cell');
            assert.ok(seen.size >= least && seen.size <= most, `${k}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) <= opaque / 2, `${k}: one colour over half of it`);
        }
        // the two boards are one drawing: the same silhouette, a different game
        const a = decoded['board-a'].data, b = decoded['board-b'].data;
        let differ = false;
        for (let i = 0; i < a.length; i += 4) {
            assert.strictEqual(a[i + 3], b[i + 3], 'the two boards have one silhouette');
            if (a[i + 3] && (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2])) differ = true;
        }
        assert.ok(differ, 'the two games differ');
    });
};
