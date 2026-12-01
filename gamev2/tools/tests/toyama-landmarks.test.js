// Toyama's Glass Art Museum and port observation tower (issue #516, part of #499): their doors opened by the
// shopfront mechanism, a gallery behind the museum's pair of doors and, behind the tower's, a lobby whose lift goes
// up to a lookout that is all window (tools/generate_houses.py MUSEUM, TOWER, LOOKOUT), drawn in the house look
// by tools/generate_hokuriku_art.py. The rooms are found by their doors: Toyama's shop rooms are numbered in door order.
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const find = (door) => Object.entries(cfg.rooms)
        .find(([, r]) => r.shop && r.shop.host === 'Toyama' && String(r.shop.door) === door) || [];
    const [towerKey, tower] = find('37,8');
    const [museumKey, museum] = find('37,18');
    const [lookoutKey, lookout] = Object.entries(cfg.rooms)
        .find(([, r]) => r.shop && towerKey && r.shop.of === towerKey) || [];
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const solid = (r) => Object.keys(layer(r, 'Colliders')).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const exits = (r) => r.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]);
    const cells = (x0, x1, y0, y1) => {
        const out = [];
        for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`);
        return out;
    };

    test("Toyama's glass museum and port tower open: their SHOP_DOORS and shopfronts rows and their cells in Toyama (#516)", () => {
        assert.ok(tower && museum && lookout, 'a room behind the tower, one up its lift, and one behind the museum');
        const roomgen = read('tools/roomgen.py'), fronts = read('tools/shopfronts.py'), houses = read('tools/generate_houses.py');
        assert.ok(roomgen.includes("'toyama-port-tower_0_0': [(1, 6)], 'toyama-glass-museum_0_0': [(2, 5), (3, 5)]"));
        assert.ok(fronts.includes("'toyama-glass-museum': dict(interior='glass-museum'),"));
        assert.ok(fronts.includes("'toyama-port-tower': dict(interior='port-tower'),"));
        for (const f of ['toyama-glass-museum', 'toyama-port-tower']) assert.ok(!fronts.includes(`'${f}': dict(shut=`), `${f} is not shut`);
        assert.ok(/SHOP_BUILDERS = \{[^}]*'glass-museum': build_museum[^}]*'port-tower': build_port_tower/.test(houses));
        const town = cfg.rooms.Toyama, walls = layer(town, 'Colliders');
        for (const xy of ['37,8', '37,18', '38,18']) assert.ok(!(xy in walls), `${xy} is open`);
        const door = (x, y) => town.transporters.find((t) => t.gridX === x && t.gridY === y);
        for (const [x, y, to, tx, ty] of [[37, 8, towerKey, 10, 8], [37, 18, museumKey, 9, 9], [38, 18, museumKey, 9, 9]]) {
            const t = door(x, y);
            assert.ok(t && t.hidden && t.targetRoom === to && t.targetX === tx && t.targetY === ty, `${x},${y} leads into ${to} ${tx},${ty}`);
        }
        for (const xy of ['36,8', '38,8', '37,7', '36,18', '39,18', '37,17', '38,17']) assert.ok(xy in walls, `${xy} is solid`);
        assert.deepStrictEqual(museum.shop, { host: 'Toyama', door: [37, 18], doors: [[37, 18], [38, 18]], type: 'glass-museum' });
        assert.deepStrictEqual(tower.shop, { host: 'Toyama', door: [37, 8], type: 'port-tower' });
        assert.deepStrictEqual(lookout.shop, { host: 'Toyama', of: towerKey, type: 'port-tower' });
        assert.strictEqual(lookoutKey, towerKey.replace(/^Shop/, 'Lookout'));
        // the blog stands by the two buildings are neither a door nor the cell in front of one
        const doors = new Set(town.transporters.map((t) => `${t.gridX},${t.gridY}`));
        const fronts_ = new Set(town.transporters.map((t) => `${t.gridX},${t.gridY + 1}`));
        for (const xy of ['36,19', '35,8']) assert.ok(!doors.has(xy) && !fronts_.has(xy), `${xy} is clear of the doors`);
    });

    test('the glass museum is a gallery: louvres, the float boat, reeds, two works, a desk and a sofa (#516)', () => {
        assert.strictEqual(museum.name, 'Glass Art Museum · Toyama');
        assert.ok(museum.interior === true && museum.shopEnabled === false);
        assert.ok(!('shopMenu' in museum) && !('daylight' in museum));
        assert.deepStrictEqual(museum.boundary, [[4, 2], [15, 2], [15, 10], [10, 10], [10, 11], [9, 11], [9, 10], [4, 10]]);
        assert.deepStrictEqual(exits(museum), [[9, 10, 'Toyama', 37, 19, true]]);
        const things = [['5,3', 'toyama-museum-in-work-a_0_0'], ['13,3', 'toyama-museum-in-work-b_0_0'],
            ['6,5', 'toyama-museum-in-reeds_0_0'], ['12,5', 'toyama-museum-in-reeds_0_0'], ['8,4', 'toyama-museum-in-boat_0_0'],
            ['5,8', 'toyama-museum-in-desk_0_0'], ['11,8', 'lobby-sofa-back_0_0'], ['4,9', 'lobby-plant_0_0'], ['14,9', 'lobby-plant_0_0']];
        for (let x = 4; x <= 14; x++) things.push([`${x},2`, 'toyama-museum-in-wall_0_0']);
        assert.deepStrictEqual(named(museum, 'Collidables'), things.sort());
        assert.deepStrictEqual(named(museum, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        assert.deepStrictEqual(named(museum, 'Other'), []);
        assert.deepStrictEqual(named(museum, 'Tops'), []);
        const floor = Object.fromEntries(named(museum, 'Floor').filter(([, k]) => k !== 'gk_blank' && !/void/.test(k)));
        const want = { '9,10': 'lobby-floor_a' };
        for (let x = 4; x <= 14; x++) for (let y = 4; y <= 9; y++) want[`${x},${y}`] = `lobby-floor_${'ab'[(x - 4 + y - 4) % 2]}`;
        assert.deepStrictEqual(floor, want);
        const want_ = [...cells(4, 14, 2, 3), '5,4', '13,4', '6,6', '12,6', ...cells(8, 10, 4, 5),
            '5,8', '6,8', '11,8', '12,8', '4,9', '14,9'];
        assert.deepStrictEqual(solid(museum), want_.sort());
    });

    test('the port tower is a lobby with a lift up to a lookout that is all window (#516)', () => {
        assert.strictEqual(tower.name, 'Port tower · Toyama');
        assert.ok(tower.interior === true && tower.shopEnabled === false && !('shopMenu' in tower) && !('daylight' in tower));
        assert.deepStrictEqual(tower.boundary, [[7, 4], [13, 4], [13, 9], [11, 9], [11, 10], [10, 10], [10, 9], [7, 9]]);
        assert.deepStrictEqual(exits(tower), [[10, 9, 'Toyama', 37, 9, true], [9, 5, lookoutKey, 9, 9, true], [10, 5, lookoutKey, 10, 9, true]]);
        assert.deepStrictEqual(named(tower, 'Collidables'), [['7,4', 'toyama-tower-in-wall_0_0'], ['8,4', 'toyama-tower-in-board_0_0'],
            ['9,4', 'toyama-tower-in-lift_0_0'], ['11,4', 'toyama-tower-in-wall_0_0'], ['12,4', 'toyama-tower-in-wall_0_0'],
            ['7,6', 'lobby-plant_0_0'], ['12,6', 'lobby-plant_0_0']].sort());
        assert.deepStrictEqual(solid(tower), [...cells(7, 12, 4, 4), '7,5', '8,5', '11,5', '12,5', '7,6', '12,6'].sort(),
            "the lift's doors, 9,5 and 10,5, are open");

        assert.strictEqual(lookout.name, 'Lookout · Toyama');
        assert.ok(lookout.interior === true && lookout.daylight === true && lookout.shopEnabled === false && !('shopMenu' in lookout));
        assert.deepStrictEqual(lookout.boundary, [[6, 3], [14, 3], [14, 10], [11, 10], [11, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(exits(lookout), [[9, 10, towerKey, 9, 6, true], [10, 10, towerKey, 10, 6, true]]);
        assert.deepStrictEqual(named(lookout, 'Collidables'), [['6,3', 'toyama-tower-in-window-1_0_0'], ['8,3', 'toyama-tower-in-window-2_0_0'],
            ['10,3', 'toyama-tower-in-window-3_0_0'], ['12,3', 'toyama-tower-in-window-4_0_0'],
            ['7,8', 'lobby-sofa-back_0_0'], ['11,8', 'lobby-sofa-back_0_0']].sort());
        assert.deepStrictEqual(named(lookout, 'Over Floor'), [['9,10', 'toyama-tower-in-sill_0_0']]);
        const boards = Object.fromEntries(named(lookout, 'Floor').filter(([, k]) => k === 'home-wood-floor_0_0'));
        assert.deepStrictEqual(Object.keys(boards).sort(), [...cells(6, 13, 6, 9), '9,10', '10,10'].sort());
        assert.deepStrictEqual(solid(lookout), [...cells(6, 13, 3, 5), '7,8', '8,8', '11,8', '12,8'].sort());
        // not the job's lobby kit, and not Fukuoka's deck
        for (const [k, r] of [[towerKey, tower], [lookoutKey, lookout], [museumKey, museum]]) {
            for (const l of r.layers) for (const t of Object.values(l.tiles || {})) {
                assert.ok(!/^(lobby-lift|lobby-desk|lobby-directory|deck-in-)/.test(name(t)), `${k} has ${name(t)}`);
            }
            assert.ok(!('deck' in r), `${k} is not a deck`);
        }
    });

    test.slow("the tower's lift is ridden both ways and a held key never rides back; the museum's door leads out (#516)", () => {
        const { world } = worldWith(false);
        const at = () => [world.here().room, world.here().x, world.here().y];
        world.enter(towerKey, 10, 8);
        for (const y of [7, 6]) {
            const s = world.step('n');
            assert.ok(s.moved && !s.transported && world.here().y === y, `up the lobby to ${y}`);
        }
        let s = world.step('n');
        assert.ok(s.transported && s.transported.to === lookoutKey, 'into the lift and up');
        assert.deepStrictEqual(at(), [lookoutKey, 10, 9]);
        s = world.step('n');
        assert.ok(s.moved && !s.transported, 'a held key walks on into the lookout');
        assert.deepStrictEqual(at(), [lookoutKey, 10, 8]);
        assert.ok(world.step('s').moved);
        s = world.step('s');
        assert.ok(s.transported && s.transported.to === towerKey, 'onto the sill and down');
        assert.deepStrictEqual(at(), [towerKey, 10, 6]);
        s = world.step('s');
        assert.ok(s.moved && !s.transported, 'a held key walks on into the lobby');
        assert.deepStrictEqual(at(), [towerKey, 10, 7]);

        world.enter(towerKey, 10, 8);
        s = world.step('s');
        assert.ok(s.transported && s.transported.to === 'Toyama');
        assert.deepStrictEqual(at(), ['Toyama', 37, 9]);
        assert.strictEqual(world.step('s').moved, false, 'the quay edge');

        world.enter(museumKey, 9, 9);
        for (let i = 0; i < 3; i++) assert.ok(world.step('n').moved);
        assert.deepStrictEqual(at(), [museumKey, 9, 6]);
        s = world.step('n');
        assert.ok(!s.moved && s.interaction && s.interaction.kind === 'glass-boat', 'the boat says its line');
        world.enter(museumKey, 9, 9);
        s = world.step('s');
        assert.ok(s.transported && s.transported.to === 'Toyama');
        assert.deepStrictEqual(at(), ['Toyama', 37, 19]);

        world.enter(museumKey, 9, 9);
        for (const [x, y] of [[11, 8], [12, 8]]) assert.strictEqual((world.seatAt(x, y) || {}).kind, 'sofa', `museum ${x},${y}`);
        world.enter(lookoutKey, 10, 9);
        for (const [x, y] of [[7, 8], [8, 8], [11, 8], [12, 8]]) assert.strictEqual((world.seatAt(x, y) || {}).kind, 'sofa', `lookout ${x},${y}`);
        for (const k of [towerKey, lookoutKey, museumKey]) {
            const lint = world.lint(k);
            assert.deepStrictEqual(JSON.parse(JSON.stringify([lint.errors, lint.warns])), [{}, {}], `${k} lint`);
        }
    });

    test('in the museum and up the tower six things say a line and nothing is the job or a till (#516)', () => {
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', ctx);
        const { Interactions } = ctx;
        const venues = game('Shop.VENUES');
        const want = { 'toyama-museum-in-boat_0_0': 'glass-boat', 'toyama-museum-in-reeds_0_0': 'glass-reeds',
            'toyama-museum-in-work-a_0_0': 'glass-work', 'toyama-museum-in-work-b_0_0': 'glass-work',
            'toyama-museum-in-desk_0_0': 'museum-desk', 'toyama-tower-in-board_0_0': 'tower-board' };
        for (let n = 1; n <= 4; n++) want[`toyama-tower-in-window-${n}_0_0`] = 'port-view';
        assert.deepStrictEqual(new Set(Object.values(want)).size, 6);
        for (const [key, kind] of Object.entries(want)) {
            const h = Interactions.match(key, museum, venues);
            assert.ok(h && h.kind === kind && h.group === 'flavour' && h.footprint === true, key);
            assert.ok(typeof h.say === 'string' && h.say === h.say.toLowerCase() && h.say.length >= 1 && h.say.length <= 100, `${key}: ${h.say}`);
        }
        for (const key of ['toyama-museum-in-wall_0_0', 'toyama-tower-in-wall_0_0', 'toyama-tower-in-lift_0_0',
            'toyama-tower-in-sill_0_0', 'lobby-sofa-back_0_0']) {
            assert.strictEqual(Interactions.match(key, tower, venues), null, key);
        }
        for (const [k, r] of [[towerKey, tower], [lookoutKey, lookout], [museumKey, museum]]) {
            const resolved = { layers: r.layers.map((l) => ({ name: l.name, tiles: Object.fromEntries(Object.entries(l.tiles).map(([xy, t]) => [xy, name(t)])) })) };
            const hits = Interactions.all(resolved, r, { venues });
            assert.ok(hits.length > 0, `${k}: something to bump`);
            for (const h of hits) assert.ok(!['shop', 'career'].includes(h.group), `${k}: ${h.key} is ${h.group}`);
        }
    });
};
