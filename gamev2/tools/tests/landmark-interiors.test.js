// The last sealed landmarks of the survey (issue #502): San Franbourne's pyramid, an office block (a tower: its
// lobby and office floor, tools/generate_houses.py --lobbies), its spire, the arts centre (FOYER, a shop floor that
// sells nothing) and Asahikawa Station's hall (CONCOURSE, a room of its own in the station kit, where no train
// stops); and Fukuoka's Dazaifu Tenmangu, already open (#212). Rooms are found by their marker, never by key.
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith, require }) => {
    const { spawnSync } = require('child_process');
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const pal = cfg.tilePalette;
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, pal[t]]);
    const at = (r, key) => named(r, 'Collidables').filter(([, k]) => k === key).map(([xy]) => xy.split(',').map(Number));
    // the room behind a front: the one whose `marker` names that town and that first door
    const behind = (marker, host, [x, y]) => Object.entries(cfg.rooms)
        .find(([, r]) => r[marker] && r[marker].host === host && r[marker].door[0] === x && r[marker].door[1] === y) || [];
    const interactions = () => {
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', ctx);
        return ctx.Interactions;
    };
    // host, sprite, the marker of the room behind it, its door cells from the sprite's top-left cell, its size in cells
    const LANDMARKS = [
        ['SanFranbourne', 'sfb-pyramid_0_0', 'lobby', [[1, 11], [2, 11]], [4, 12]],
        ['SanFranbourne', 'sfb-spire_0_0', 'shop', [[1, 10], [2, 10]], [4, 11]],
        ['Asahikawa', 'asahikawa-station-front_0_0', 'shop', [[4, 4], [5, 4]], [10, 5]],
    ];
    const room = (sprite) => {
        const [host, , marker, doors] = LANDMARKS.find((l) => l[1] === sprite);
        const [[ox, oy]] = at(cfg.rooms[host], sprite);
        return behind(marker, host, [ox + doors[0][0], oy + doors[0][1]]);
    };

    test('landmarks: the pyramid, the spire and Asahikawa Station open by both their doors, and the rest of each stays solid (#502)', () => {
        for (const [host, sprite, marker, offsets, [w, h]] of LANDMARKS) {
            const town = cfg.rooms[host], solid = layer(town, 'Colliders');
            const found = at(town, sprite);
            assert.strictEqual(found.length, 1, `${sprite} stands once in ${host}`);
            const [[ox, oy]] = found;
            const doors = offsets.map(([dx, dy]) => [ox + dx, oy + dy]);
            const [key, inside] = behind(marker, host, doors[0]);
            assert.ok(inside, `${sprite}: no ${marker} room behind ${doors[0]}`);
            assert.deepStrictEqual(inside[marker].doors, doors, `${key}: the marker lists both doors`);
            for (const [x, y] of doors) {
                const ways = town.transporters.filter((t) => t.gridX === x && t.gridY === y);
                assert.deepStrictEqual(ways.map((t) => [t.targetRoom, t.hidden]), [[key, true]], `${sprite}: the door at ${x},${y}`);
                assert.ok(!(`${x},${y}` in solid), `${sprite}: the door at ${x},${y} is sealed`);
                assert.ok(!(`${x},${y + 1}` in solid), `${sprite}: the cell in front of ${x},${y}`);
            }
            // the rest of its bottom row is solid
            for (let x = ox; x < ox + w; x++) {
                if (!doors.some(([dx]) => dx === x)) assert.ok(`${x},${oy + h - 1}` in solid, `${sprite}: ${x},${oy + h - 1} is open`);
            }
            // the way out is the mat, onto the cell below the first door
            const out = inside.transporters[0];
            assert.deepStrictEqual([out.targetRoom, out.targetX, out.targetY], [host, doors[0][0], doors[0][1] + 1], key);
        }
    });

    test('landmarks: the pyramid is an office block - a lobby with its desk, an office floor up its lift, and no FRONTS row (#502)', () => {
        const [key, lobby] = room('sfb-pyramid_0_0');
        assert.strictEqual(lobby.name, 'Lobby · San Franbourne 1');
        assert.ok(Object.values(layer(lobby, 'Collidables')).some((t) => pal[t] === 'lobby-desk_0_0'), 'the reception desk');
        const office = Object.entries(cfg.rooms).filter(([, r]) => r.office && r.office.lobby === key);
        assert.deepStrictEqual(office.map(([, r]) => [r.name, r.office.floor]), [['Office · San Franbourne 1', 2]]);
        assert.ok(!/'sfb-pyramid'/.test(read('tools/shopfronts.py')), 'the pyramid is a tower: shopfronts.py has no row for it');
        const run = spawnSync('python3', ['tools/shopfronts.py'], { cwd: GV2, encoding: 'utf8' });
        assert.strictEqual(run.status, 0, run.stdout + run.stderr);
        assert.ok(/ 0 problem\(s\)/.test(run.stdout), run.stdout);
    });

    test('landmarks: the spire is the arts centre foyer - the box office, the theatre doors, posters, a rope, a sofa, palms, and nothing sold (#502)', () => {
        const [, foyer] = room('sfb-spire_0_0');
        assert.strictEqual(foyer.name, 'Theatre · San Franbourne');
        assert.ok(foyer.interior === true && foyer.shopEnabled === false && !('shopMenu' in foyer), 'a foyer: nothing sold');
        assert.strictEqual(foyer.shop.type, 'foyer');
        assert.deepStrictEqual(named(foyer, 'Collidables').sort(), [['11,3', 'foyer-in-wall-poster-a_0_0'], ['11,7', 'lobby-sofa_0_0'],
            ['12,3', 'foyer-in-wall-poster-b_0_0'], ['12,9', 'lobby-plant_0_0'], ['6,3', 'foyer-in-wall-boxoffice_0_0'],
            ['6,6', 'foyer-in-rope_0_0'], ['6,9', 'lobby-plant_0_0'], ['8,3', 'foyer-in-wall-doors_0_0']]);
        // the carpet up the middle, onto the mat's cell
        const carpet = named(foyer, 'Floor').filter(([, k]) => k === 'foyer-in-carpet_0_0').map(([xy]) => xy).sort();
        const want = ['9,10'];
        for (let x = 8; x <= 10; x++) for (let y = 5; y <= 9; y++) want.push(`${x},${y}`);
        assert.deepStrictEqual(carpet, want.sort());
        assert.deepStrictEqual(named(foyer, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        // the box office's queue: its lane in front of it, behind the rope
        const { world } = worldWith(true);
        world.enter('SanFranbourne', 42, 28);
        assert.ok(world.step('n').transported, 'in through the spire\'s door');
        assert.deepStrictEqual([world.state().room, world.player.gridX, world.player.gridY], [room('sfb-spire_0_0')[0], 9, 9]);
        for (const d of world.path(6, 5)) assert.ok(world.step(d).moved);
        const bump = world.step('n');
        assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === 'box-office', 'the box office says its line');
        const I = interactions();
        for (const [key, kind] of [['foyer-in-wall-boxoffice_0_0', 'box-office'], ['foyer-in-wall-doors_0_0', 'theatre-doors'],
            ['foyer-in-wall-poster-a_0_0', 'show-poster'], ['foyer-in-wall-poster-b_0_0', 'show-poster']]) {
            const h = I.match(key, foyer);
            assert.ok(h && h.kind === kind && h.group === 'flavour' && h.footprint, key);
            assert.ok(h.say === h.say.toLowerCase() && h.say.length >= 1 && h.say.length <= 100, `${key}: ${h.say}`);
        }
        for (const key of ['foyer-in-wall_0_0', 'foyer-in-rope_0_0', 'foyer-in-carpet_0_0']) assert.strictEqual(I.match(key, foyer, {}), null, key);
    });

    test('landmarks: Asahikawa Station is a concourse with no platform - shut gates, the kiosk that sells, benches, and no train (#502)', () => {
        const [key, hall] = room('asahikawa-station-front_0_0');
        assert.strictEqual(hall.name, 'Station · Asahikawa');
        assert.ok(!('shopMenu' in hall) && hall.shopEnabled === false && !hall.lanternLight, key);
        assert.strictEqual(hall.shop.type, 'concourse');
        assert.ok(!(key in cfg.stations) && !('AsahikawaStation' in cfg.rooms), 'not a station');
        assert.ok(!Object.values(cfg.stations).some((s) => s.town === 'Asahikawa'), 'no station in Asahikawa');
        assert.ok(game('Stamps').isStore(hall) === false, 'no stamp');
        // the gate line, from end to end of the floor, is solid: there is no way to a platform
        const solid = layer(hall, 'Colliders');
        for (let x = 4; x <= 14; x++) assert.ok(`${x},4` in solid, `the gate line at ${x},4`);
        assert.deepStrictEqual(at(hall, 'station-gate-shut_0_0'), [[8, 3], [9, 3]]);
        assert.deepStrictEqual(named(hall, 'Tops'), [['7,2', 'station-departures-none_0_0']]);
        assert.deepStrictEqual(named(hall, 'Other').sort(), [['12,3', 'station-name-asahikawa_0_0'], ['4,3', 'station-name-asahikawa_0_0']]);
        const I = interactions(), shut = I.match('station-gate-shut_0_0', hall);
        assert.ok(shut && shut.kind === 'shut-gate' && shut.group === 'flavour' && shut.say.length <= 100 && /no service/.test(shut.say));
        assert.ok(!/^station-gate_/.test('station-gate-shut_0_0'), 'an open gate\'s pattern would match it');
        assert.strictEqual(I.match('station-kiosk_0_0', hall).kind, 'counter');
        const S = game('Seats');
        assert.strictEqual(S.match('station-bench_0_0').kind, 'bench');
        assert.strictEqual(at(hall, 'station-bench_0_0').length, 2);
        // walked: in from Heiwa-dori by either door, up to the gates (shut), to the kiosk (it sells), and out by the mat
        const { world } = worldWith(true);
        for (const x of [32, 33]) {
            world.enter('Asahikawa', x, 10);
            const step = world.step('n');
            assert.ok(step.transported && step.transported.to === key, `in by the door at ${x},9`);
            assert.deepStrictEqual([world.player.gridX, world.player.gridY], [9, 9]);
        }
        for (const d of world.path(9, 5)) assert.ok(world.step(d).moved);
        const gate = world.step('n');
        assert.ok(!gate.moved && gate.interaction && gate.interaction.kind === 'shut-gate', 'the gates are shut');
        for (const d of world.path(12, 7)) assert.ok(world.step(d).moved);
        const kiosk = world.step('n');
        assert.ok(!kiosk.moved && kiosk.interaction && kiosk.interaction.kind === 'counter', 'the kiosk sells');
        for (const d of world.path(9, 9)) assert.ok(world.step(d).moved);
        const out = world.step('s');
        assert.ok(out.transported && out.transported.to === 'Asahikawa');
        assert.deepStrictEqual([world.state().room, world.state().x, world.state().y], ['Asahikawa', 32, 10]);
    });

    test("landmarks: the arts centre's sprites are drawn in the house look's colours (#502)", () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627', '4b6396']));     // and the glare across dark glass (GLARE)
        // key: [cells wide, tall, colours at least, at most]; the wall pieces and the carpet fill their cells
        const SPRITES = { wall: [1, 2, 4, 16], 'wall-doors': [3, 2, 8, 24], 'wall-boxoffice': [2, 2, 8, 24],
            'wall-poster-a': [1, 2, 8, 24], 'wall-poster-b': [1, 2, 8, 24], carpet: [1, 1, 2, 8], rope: [2, 1, 4, 16] };
        for (const [what, [cw, chh, least, most]] of Object.entries(SPRITES)) {
            const key = `foyer-in-${what}_0_0`;
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * chh], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `foyer-in-${what.replace(/-[ab]$/, '')}`);
            const px = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            const flat = what !== 'rope', seen = new Set();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = px(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = px(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                assert.ok(PALETTE.has(c), `${key}: ${c} is not a house-look tone`);
                seen.add(c);
                opaque++;
                if (flat) continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && px(nx, ny)[1] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (flat) assert.strictEqual(opaque, im.width * im.height, `${key} fills its cells`);
            assert.ok(seen.size >= least && seen.size <= most, `${key}: ${seen.size} colours`);
        }
    });

    test("landmarks: Fukuoka's Dazaifu hall is already open into its worship hall (#212, #502)", () => {
        const fukuoka = cfg.rooms.Fukuoka;
        const [[hx, hy]] = at(fukuoka, 'dazaifu-hall_0_0');
        const door = fukuoka.transporters.find((t) => t.gridX === hx + 3 && t.gridY === hy + 4);
        assert.deepStrictEqual([hx + 3, hy + 4], [47, 48]);
        assert.ok(door, 'a door in the hall');
        const hall = cfg.rooms[door.targetRoom];
        assert.ok(hall && hall.shrine && hall.shrine.host === 'Fukuoka', door.targetRoom);
        assert.strictEqual(hall.name, 'Dazaifu Tenmangu');
    });
};
