// The open-plan office floor up every tower (issue #551): tools/generate_houses.py OFFICE, on timber boards under
// five panes of one view, with a beer fridge, a kitchenette, a water cooler, a ping-pong table and a lounge of sofas
// and beanbags on a rug. The cooler pours the konbini's cup of water, four things say a line (Interactions.js,
// room: 'office'), the beanbags are seats (Seats.js). The ten `openplan-*` sprites are generate_house_art.py's.
module.exports = ({ test, assert, fs, path, GV2, game, worldWith }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));
    const offices = Object.keys(cfg.rooms).filter((k) => cfg.rooms[k].office);
    const OFFICE = { interior: true, shopEnabled: false, office: { host: 'Town', lobby: 'LobbyT', floor: 2 } };
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');

    test('open-plan office: the cooler pours water, the fridge, kitchenette, panes and table say a line, only on an office floor (#551)', () => {
        const I = game('Interactions'), venues = game('Shop').VENUES;
        const want = { 'office-watercooler_0_0': ['water', 'water'], 'home-kitchen_0_0': ['flavour', 'kitchenette'],
            'openplan-beer-fridge_0_0': ['flavour', 'beer-fridge'], 'openplan-pingpong_0_0': ['flavour', 'ping-pong'] };
        for (let n = 1; n <= 5; n++) want[`openplan-window-${n}_0_0`] = ['flavour', 'office-view'];
        for (const [key, [group, kind]] of Object.entries(want)) {
            const hit = plain(I.match(key, OFFICE, venues));
            assert.deepStrictEqual([hit && hit.group, hit && hit.kind, hit && hit.footprint], [group, kind, true], key);
            if (group === 'flavour') assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length <= 100, hit.say);
        }
        // the kitchen is silent in a home, and the cooler pours only in an office or a konbini
        const home = { interior: true, shopEnabled: false, house: { host: 'Town' } };
        assert.strictEqual(I.match('home-kitchen_0_0', home, venues), null);
        assert.strictEqual(I.match('office-watercooler_0_0', home, venues), null);
        assert.strictEqual(plain(I.match('office-watercooler_0_0', { interior: true }, venues)).kind, 'water');
        // nothing on the floor sells or gives anything away
        for (const key of ['openplan-beer-fridge_0_0', 'openplan-pingpong_0_0', 'openplan-rug_0_0', 'openplan-beanbag-w_0_0']) {
            const hit = I.match(key, OFFICE, venues);
            assert.ok(!hit || hit.group === 'flavour', key);
        }
    });

    test('open-plan office: on every floor the glass, the cooler and the fridge are bumped, and every sofa and beanbag is sat on (#551)', () => {
        const { world, config } = worldWith(false), RM = game('RoomManager'), rooms = world.roomManager.rooms;
        assert.strictEqual(offices.length, 25);
        for (const key of offices) {
            const stop = RM.liftStop(rooms, config.rooms, key);
            world.enter(key, stop.x, stop.y);
            const reach = world.reachable(), at = {};
            for (const layer of world.room.layers) for (const [cell, sprite] of Object.entries(layer.tiles)) (at[sprite] = at[sprite] || []).push(cell.split(',').map(Number));
            const bump = ([x, y], dir, kind) => {
                const [dx, dy] = { n: [0, -1], e: [1, 0], w: [-1, 0] }[dir];
                assert.ok(reach.has(`${x},${y}`), `${key} ${x},${y} cannot be walked to`);
                world.player.gridX = x; world.player.gridY = y;
                const out = world.step(dir);
                assert.deepStrictEqual(plain([out.moved, out.bumped, out.interaction && out.interaction.kind]), [false, [x + dx, y + dy], kind], `${key}: ${kind} from ${x},${y}`);
            };
            // a step north from the floor under each half of each pane
            for (let n = 1; n <= 5; n++) {
                const [[x, y]] = at[`openplan-window-${n}_0_0`];
                bump([x, y + 2], 'n', 'office-view');
                bump([x + 1, y + 2], 'n', 'office-view');
            }
            // the cooler from beside it, the fridge and the kitchenette from the row in front of their feet
            const [[cx, cy]] = at['office-watercooler_0_0'];
            bump([cx, cy + 1], 'n', 'water');
            const [[fx, fy]] = at['openplan-beer-fridge_0_0'];
            bump([fx, fy + 2], 'n', 'beer-fridge');
            const [[kx, ky]] = at['home-kitchen_0_0'];
            bump([kx + 1, ky + 2], 'n', 'kitchenette');
            const [[px, py]] = at['openplan-pingpong_0_0'];
            bump([px + 3, py], 'w', 'ping-pong');
            // every sofa and beanbag cell is a seat got on from a cell that can be walked to
            let seats = 0;
            for (const sprite of ['lobby-sofa_0_0', 'lobby-sofa-back_0_0', 'openplan-beanbag-w_0_0', 'openplan-beanbag-e_0_0']) {
                const w = sprite.startsWith('lobby') ? 2 : 1;
                for (const [x0, y] of at[sprite]) {
                    for (let x = x0; x < x0 + w; x++) {
                        assert.ok(world.seatAt(x, y), `${key} ${x},${y}: ${sprite} is not a seat`);
                        const from = [[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]].find(([sx, sy]) => reach.has(`${sx},${sy}`) && world.canSit(sx, sy, x, y));
                        assert.ok(from, `${key} ${x},${y}: ${sprite} cannot be sat on`);
                        seats++;
                    }
                }
            }
            assert.strictEqual(seats, 6, key);
        }
    });

    test('open-plan office: its ten sprites are pixel-doubled, in sheet colours, the panes and the rug filling their cells and the rest inked (#551)', () => {
        const sheets = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheets.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        // key: [cells wide, cells tall, label, fills its cells]
        const SPRITES = { 'openplan-beer-fridge_0_0': [1, 2, 'openplan-beer-fridge', false],
            'openplan-beanbag-w_0_0': [1, 1, 'openplan-beanbag', false], 'openplan-beanbag-e_0_0': [1, 1, 'openplan-beanbag', false],
            'openplan-pingpong_0_0': [3, 2, 'openplan-pingpong', false], 'openplan-rug_0_0': [1, 1, 'openplan-rug', true] };
        for (let n = 1; n <= 5; n++) SPRITES[`openplan-window-${n}_0_0`] = [2, 2, 'openplan-window', true];
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('openplan-')).sort(), Object.keys(SPRITES).sort());
        const decoded = {};
        for (const [key, [cw, ch, label, fills]] of Object.entries(SPRITES)) {
            const im = decoded[key] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], label, key);
            assert.ok(cfg.tilePalette.includes(key), key);
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [hex(im.data, i), im.data[i + 3]]; };
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                opaque++;
                assert.ok(sheets.has(c) && c !== 'f3d890', `${key}: ${c} is in no GuttyKreum sheet, or is lit yellow`);
                if (fills) continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                });
                // the ink, or the konbini cooler's navy edge the fridge is drawn in
                assert.ok(!edge || c === '0a1627' || c === '172459', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (fills) assert.strictEqual(opaque, im.width * im.height, `${key} fills its cells`);
        }
        // the panes are five views, and each joins the lobby's panelling with no step: the same cornice and skirting
        const panes = [1, 2, 3, 4, 5].map((n) => decoded[`openplan-window-${n}_0_0`]);
        assert.strictEqual(new Set(panes.map((im) => im.data.toString('hex'))).size, 5, 'the five panes are five views');
        const wall = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'lobby-wall_0_0.png')));
        const row = (im, y, x) => hex(im.data, (y * im.width + x) * 4);
        for (const im of panes) {
            for (const y of [0, 2, 4, 6, 8, 10, 12, 116, 118, 120, 122, 124, 126]) {
                for (const x of [4, 20, 36, 52, 68, 100]) assert.strictEqual(row(im, y, x), row(wall, y, x % 64), `row ${y}: the pane does not meet the panelling`);
            }
        }
    });
};
