// Hikone's keep on Lake Biwa (issue #523, part of #501): a timber gate drawn in its stone base, its two cells opened
// by the shopfront mechanism into a small hall - bare boards, white plaster, a bent beam, the Ii clan's red armour,
// their banner, a gun port - whose stair is walked up, in the same room (#556), to a lookout of three bell windows
// over the lake (tools/generate_houses.py HIKONE, build_keep), drawn by tools/generate_lakebiwa_art.py. The room is
// found by its marker.
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const [KEY, hall] = Object.entries(cfg.rooms).find(([, r]) => r.shop && r.shop.host === 'LakeBiwa' && r.shop.door) || [];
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
    const K = (k) => `biwa-keep-in-${k}_0_0`;

    test('hikone keep: a gate in its base, a pair of doors off the apron (#523)', () => {
        assert.ok(hall, 'a room behind the keep');
        assert.deepStrictEqual(Object.keys(cfg.rooms).filter((k) => cfg.rooms[k].shop && cfg.rooms[k].shop.of === KEY), [],
            'no room up from it: the lookout is in the same room (#556)');
        assert.ok(!Object.values(cfg.rooms).some((r) => r.name === 'Lookout · Lake Biwa'), 'no lookout room of its own');
        const roomgen = read('tools/roomgen.py'), fronts = read('tools/shopfronts.py'), houses = read('tools/generate_houses.py');
        assert.ok(roomgen.includes("'biwa-hikone-keep_0_0': [(2, 5), (3, 5)]"));
        assert.ok(fronts.includes("'biwa-hikone-keep': dict(interior='hikone-keep'),"));
        assert.ok(!fronts.includes("'biwa-hikone-keep': dict(shut="), 'the keep is not shut');
        assert.ok(/SHOP_BUILDERS = \{[^}]*'hikone-keep': build_keep/.test(houses));
        const town = cfg.rooms.LakeBiwa, walls = layer(town, 'Colliders');
        for (const xy of ['35,11', '36,11', '35,12', '36,12']) assert.ok(!(xy in walls), `${xy} is open`);
        for (const xy of cells(33, 38, 6, 11)) if (xy !== '35,11' && xy !== '36,11') assert.ok(xy in walls, `${xy} is solid`);
        for (const x of [35, 36]) {
            const t = town.transporters.find((d) => d.gridX === x && d.gridY === 11);
            assert.ok(t && t.hidden && t.targetRoom === KEY && t.targetX === 9 && t.targetY === 15, `${x},11 leads into ${KEY} 9,15`);
        }
        assert.deepStrictEqual(hall.shop, { host: 'LakeBiwa', door: [35, 11], doors: [[35, 11], [36, 11]], type: 'hikone-keep' });
        // the blog stand on the apron, (34,12), is neither a door nor the cell under one, and nobody there is in the way
        const doors = new Set(town.transporters.map((t) => `${t.gridX},${t.gridY}`));
        const under = new Set(town.transporters.map((t) => `${t.gridX},${t.gridY + 1}`));
        assert.ok(!doors.has('34,12') && !under.has('34,12'), '34,12 is clear of the doors');
        const known = JSON.parse(read('tools/wanderers_known.json')).known;
        assert.deepStrictEqual(Object.keys(known).filter((k) => k.startsWith('LakeBiwa ')), [], 'a wanderer of Lake Biwa is still known');
    });

    test('hikone keep: one room - the small hall, and over its back wall the lookout up the stair (#523, #556)', () => {
        assert.strictEqual(hall.name, 'Hikone keep · Lake Biwa');
        assert.deepStrictEqual([hall.worldWidth, hall.worldHeight], [20 * 64, 18 * 64]);
        assert.ok(hall.interior === true && hall.shopEnabled === false && !('shopMenu' in hall));
        assert.ok(!('daylight' in hall) && !('lanternLight' in hall), 'lit at every hour');
        assert.deepStrictEqual(hall.npcs || [], []);
        assert.deepStrictEqual(hall.boundary, [[6, 3], [13, 3], [13, 8], [12, 8], [12, 9], [13, 9], [13, 16], [10, 16], [10, 17],
            [9, 17], [9, 16], [6, 16], [6, 9], [11, 9], [11, 8], [6, 8]]);
        assert.deepStrictEqual(exits(hall), [[9, 16, 'LakeBiwa', 35, 12, true]], 'one way out, the mat');
        assert.deepStrictEqual(named(hall, 'Collidables'), [['6,9', K('wall-loophole')], ['7,9', K('wall')], ['12,9', K('wall')],
            ['8,9', K('wall-beam')], ['7,10', K('banner')], ['9,10', K('armour')],
            ['6,3', K('wall')], ['7,3', K('window-1')], ['9,3', K('window-2')], ['11,3', K('window-3')]].sort());
        assert.deepStrictEqual(named(hall, 'Over Floor'), [['11,7', K('stair-down')], ['11,8', K('stair-up')], ['9,16', 'lobby-mat_0_0']]);
        assert.deepStrictEqual(named(hall, 'Other'), []);
        assert.deepStrictEqual(named(hall, 'Tops'), []);
        const boards = named(hall, 'Floor').filter(([, k]) => k === 'home-wood-floor_0_0').map(([xy]) => xy);
        assert.deepStrictEqual(boards, [...cells(6, 12, 5, 7), ...cells(6, 12, 11, 15), '9,16'].sort());
        const edge = named(hall, 'Floor').filter(([, k]) => k === K('edge')).map(([xy]) => xy);
        assert.deepStrictEqual(edge, cells(6, 12, 8, 8).sort());
        for (const [xy, k] of named(hall, 'Floor')) assert.ok(k === 'home-wood-floor_0_0' || k === K('edge') || /void/.test(k), `${xy}: ${k}`);
        const want = [...cells(6, 12, 3, 4), ...cells(6, 12, 9, 10).filter((xy) => xy !== '11,9' && xy !== '11,10'), '7,11', '9,11'];
        assert.deepStrictEqual(solid(hall), want.sort());
        assert.strictEqual(want.length, 28);
        // nothing in the room but the void, the boards, the mat and the keep's own art, which is nowhere else
        for (const l of hall.layers) for (const t of Object.values(l.tiles || {})) {
            const n = name(t);
            assert.ok(/void/.test(n) || ['gk_blank', 'home-wood-floor_0_0', 'lobby-mat_0_0'].includes(n) || n.startsWith('biwa-keep-in-'), `${KEY} has ${n}`);
        }
        assert.ok(!('deck' in hall), `${KEY} is not a deck`);
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === KEY) continue;
            for (const l of r.layers || []) for (const t of Object.values(l.tiles || {})) assert.ok(!name(t).startsWith('biwa-keep-in-'), `${k} has ${name(t)}`);
        }
    });

    test('hikone keep: walked in by either door, up the stair and down with no fade, and out (#523, #556)', () => {
        const { world } = worldWith(false);
        const at = () => [world.here().room, world.here().x, world.here().y];
        world.enter('LakeBiwa', 35, 13);
        let s = world.step('n');
        assert.ok(s.moved && !s.transported);
        assert.deepStrictEqual(at(), ['LakeBiwa', 35, 12]);
        s = world.step('n');
        assert.ok(s.transported && s.transported.to === KEY, 'in by the west door');
        assert.deepStrictEqual(at(), [KEY, 9, 15]);
        for (let i = 0; i < 3; i++) assert.ok(world.step('n').moved);
        assert.deepStrictEqual(at(), [KEY, 9, 12]);
        s = world.step('n');
        assert.ok(!s.moved && s.interaction && s.interaction.kind === 'hikone-armour', 'a held key stops at the armour');
        world.enter('LakeBiwa', 36, 12);
        s = world.step('n');
        assert.ok(s.transported && s.transported.to === KEY, 'in by the east door');
        assert.deepStrictEqual(at(), [KEY, 9, 15]);

        // up the stair, through the floor and out of the hatch, onto the lookout: one room, every step walked
        world.enter(KEY, 11, 11);
        for (let y = 10; y >= 5; y--) {
            s = world.step('n');
            assert.ok(s.moved && !s.transported, `up to 11,${y}`);
            assert.deepStrictEqual(at(), [KEY, 11, y]);
        }
        s = world.step('n');
        assert.ok(!s.moved && s.interaction && s.interaction.kind === 'lake-view', 'the window says its line');
        for (let y = 6; y <= 15; y++) {
            s = world.step('s');
            assert.ok(s.moved && !s.transported, `down to 11,${y}`);
            assert.deepStrictEqual(at(), [KEY, 11, y]);
        }
        assert.ok(!world.step('s').moved, 'the hall\'s front edge');
        // the stair holds you between the wall and the cut edge; the lookout's edge holds you beside the hatch
        for (const [x, y] of [[11, 8], [11, 9]]) {
            for (const d of ['e', 'w']) {
                world.enter(KEY, x, y);
                assert.ok(!world.step(d).moved, `${x},${y} ${d}: off the stair`);
            }
        }
        for (const x of [10, 12]) {
            world.enter(KEY, x, 7);
            assert.ok(!world.step('s').moved, `${x},7 s: off the lookout's edge`);
        }
        world.enter(KEY, 11, 7);
        assert.ok(world.step('s').moved && world.here().y === 8, 'down the hatch onto the stair');

        world.enter(KEY, 9, 15);
        s = world.step('s');
        assert.ok(s.transported && s.transported.to === 'LakeBiwa');
        assert.deepStrictEqual(at(), ['LakeBiwa', 35, 12]);
        s = world.step('s');
        assert.ok(s.moved && !s.transported && !s.interaction, 'a held key walks on down the steps');
        assert.deepStrictEqual(at(), ['LakeBiwa', 35, 13]);

        const bump = (x, y) => { world.enter(KEY, x, y); const b = world.step('n'); return b.moved ? 'moved' : (b.interaction || {}).kind; };
        assert.strictEqual(bump(7, 12), 'hikone-banner');
        assert.strictEqual(bump(6, 11), 'hikone-loophole');
        assert.strictEqual(bump(8, 11), 'hikone-beam');
        assert.strictEqual(bump(10, 11), 'hikone-beam');
        assert.strictEqual(bump(12, 11), undefined, 'the plain wall says nothing');
        assert.strictEqual(bump(7, 5), 'lake-view');
        assert.strictEqual(bump(6, 5), undefined, 'the plain bay says nothing');
        const lint = world.lint(KEY);
        assert.deepStrictEqual(JSON.parse(JSON.stringify([lint.errors, lint.warns])), [{}, {}], `${KEY} lint`);

        const stitched = worldWith(true).world;
        stitched.enter('LakeBiwa', 36, 12);
        s = stitched.step('n');
        assert.ok(s.transported && s.transported.to === KEY, 'the door works in the stitched city');
    });

    test('hikone keep: five things say a line, nothing is a till or the job (#523)', () => {
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', ctx);
        const { Interactions } = ctx;
        const venues = game('Shop.VENUES');
        const want = { [K('armour')]: 'hikone-armour', [K('banner')]: 'hikone-banner', [K('wall-beam')]: 'hikone-beam',
            [K('wall-loophole')]: 'hikone-loophole' };
        for (let n = 1; n <= 3; n++) want[K(`window-${n}`)] = 'lake-view';
        assert.strictEqual(new Set(Object.values(want)).size, 5);
        for (const [key, kind] of Object.entries(want)) {
            const h = Interactions.match(key, hall, venues);
            assert.ok(h && h.kind === kind && h.group === 'flavour' && h.footprint === true, key);
            assert.ok(typeof h.say === 'string' && h.say === h.say.toLowerCase() && h.say.length >= 1 && h.say.length <= 100, `${key}: ${h.say}`);
        }
        for (const key of [K('wall'), K('stair-up'), K('stair-down'), K('edge')]) assert.strictEqual(Interactions.match(key, hall, venues), null, key);
        const resolved = { layers: hall.layers.map((l) => ({ name: l.name, tiles: Object.fromEntries(Object.entries(l.tiles).map(([xy, t]) => [xy, name(t)])) })) };
        const hits = Interactions.all(resolved, hall, { venues });
        assert.ok(hits.length > 0, 'something to bump');
        for (const h of hits) assert.ok(!['shop', 'career'].includes(h.group), `${h.key} is ${h.group}`);
    });
};
