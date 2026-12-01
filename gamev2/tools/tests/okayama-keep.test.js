// Okayama Castle's keep (issue #521): a stone quay on the river at its foot, walked on from the Tsukimi bridge's
// north cell, leads to steps cut in its base, its pair of doors at Okayama (17,18) and (18,18). They open into a
// display floor of its own (tools/generate_houses.py KEEP, built by build_keep: the palanquin, the armour,
// a gilded roof fish, a rack of spears) and, up a stair in its back wall walked in the same room (#556), a lookout
// of four open windows over Korakuen. Nothing is sold. The quay's boat steps carry no water, so a key held on the
// way out casts no line. The room is found by its `shop` marker, never by its key.
module.exports = ({ test, assert, fs, path, vm, GV2, game, worldWith, require }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const found = Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Okayama' && r.shop.door);
    const [KEY, hall] = found[0] || [];
    const VOID = 'office-void-autotile_center';
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    // the checker from the floor's first column; rows 5 and 11 have the same parity, and y - 5 is never negative
    const boards = (ox) => (xy) => { const [x, y] = xy.split(',').map(Number); return [xy, `izakaya-in-floor-${'ab'[(x - ox + y - 5) % 2]}_0_0`]; };
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };
    const transporters = (r) => r.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]);

    test('okayama keep: its pair of doors, up steps from a landing on the river (#521)', () => {
        assert.strictEqual(found.length, 1, 'one front room in Okayama, the keep\'s hall');
        assert.ok(read('tools/roomgen.py').includes("'okayama-keep_0_0': [(3, 6), (4, 6)]"));
        assert.ok(read('tools/shopfronts.py').includes("'okayama-keep': dict(interior='okayama-keep'),"));
        assert.ok(/SHOP_BUILDERS = \{[^}]*'okayama-keep': build_keep/.test(read('tools/generate_houses.py')), 'a room of its own');
        assert.deepStrictEqual(Object.keys(cfg.rooms).filter((k) => cfg.rooms[k].shop && cfg.rooms[k].shop.of === KEY), [],
            'no room up from it: the lookout is in the same room (#556)');
        assert.ok(!Object.values(cfg.rooms).some((r) => r.name === 'Lookout · Okayama'), 'no lookout room of its own');
        const town = cfg.rooms.Okayama, solid = layer(town, 'Colliders');
        // the landing: two flat sprites over the river
        const flat = named(town, 'Non-Collidables').filter(([, k]) => k.startsWith('okayama-landing'));
        assert.deepStrictEqual(flat, [['17,19', 'okayama-landing_0_0'], ['17,20', 'okayama-landing-steps_0_0']]);
        for (const k of ['okayama-landing_0_0', 'okayama-landing-steps_0_0']) assert.strictEqual(cfg.spriteMetadata[k].depthBias, -200, k);
        // the quay is open over its water; the steps are solid with no water; the rest of the river and the keep stay shut
        for (const xy of ['17,18', '18,18', ...cells(17, 21, 19, 19)]) assert.ok(!(xy in solid), `${xy} is open`);
        for (const xy of cells(17, 21, 19, 19)) assert.strictEqual(name(layer(town, 'Water')[xy]), 'pond-autotile_edge-n', `${xy} keeps its water`);
        for (const xy of ['17,20', '18,20']) assert.ok(xy in solid && !(xy in layer(town, 'Water')), `${xy}: solid, no water`);
        for (const xy of ['16,19', ...cells(19, 21, 20, 20)]) assert.ok(xy in solid, `${xy} is solid`);
        for (const xy of cells(14, 21, 12, 18)) if (xy !== '17,18' && xy !== '18,18') assert.ok(xy in solid, `the keep at ${xy} is solid`);
        // the two doors, hidden, into the hall at its mat
        for (const x of [17, 18]) {
            const door = town.transporters.find((t) => t.gridX === x && t.gridY === 18);
            assert.ok(door && door.hidden && door.targetRoom === KEY && door.targetX === 9 && door.targetY === 15, `the door on ${x},18`);
        }
        assert.deepStrictEqual(hall.shop, { host: 'Okayama', door: [17, 18], doors: [[17, 18], [18, 18]], type: 'okayama-keep' });
        // the boat steps answer nothing; the river beside them is still fished
        const I = interactions(), { world, config } = worldWith(false), sizeOf = (k) => world.cells(k);
        for (const x of [17, 18]) assert.strictEqual(I.find(config.rooms.Okayama, config.rooms.Okayama, x, 20, { sizeOf }), null, `${x},20`);
        const fish = I.find(config.rooms.Okayama, config.rooms.Okayama, 19, 20, { sizeOf });
        assert.strictEqual(fish && fish.kind, 'pond');
    });

    test('okayama keep: one room - the display floor, and over its back wall the lookout up the stair (#521, #556)', () => {
        assert.strictEqual(hall.name, 'Castle · Okayama');
        assert.deepStrictEqual([hall.worldWidth, hall.worldHeight], [20 * 64, 18 * 64]);
        assert.ok(hall.interior === true && hall.shopEnabled === false && !('shopMenu' in hall), 'nothing is sold');
        assert.ok(!('daylight' in hall) && !('lanternLight' in hall), 'lit at every hour');
        assert.deepStrictEqual(hall.npcs, []);
        assert.deepStrictEqual(hall.boundary, [[5, 3], [14, 3], [14, 8], [12, 8], [12, 9], [14, 9], [14, 16], [10, 16], [10, 17],
            [9, 17], [9, 16], [5, 16], [5, 9], [11, 9], [11, 8], [5, 8]]);
        assert.deepStrictEqual(transporters(hall), [[9, 16, 'Okayama', 17, 19, true]], 'one way out, the mat');
        const k = (w) => `okayama-keep-in-${w}_0_0`;
        assert.deepStrictEqual(named(hall, 'Collidables'), [...['5,9', '8,9', '9,9', '10,9', '12,9', '13,9'].map((xy) => [xy, k('wall')]),
            ['6,9', k('wall-rack')], ['5,11', k('armour')], ['13,11', k('shachi')], ['8,11', k('palanquin')],
            ['5,3', k('window-1')], ['7,3', k('window-2')], ['9,3', k('wall')], ['10,3', k('window-3')], ['12,3', k('window-4')]].sort());
        assert.deepStrictEqual(named(hall, 'Over Floor'), [['11,7', k('stair-down')], ['11,8', k('stair-up')], ['9,16', 'lobby-mat_0_0']]);
        assert.deepStrictEqual([named(hall, 'Other'), named(hall, 'Tops')], [[], []]);
        assert.deepStrictEqual(named(hall, 'Floor').filter(([, t]) => t !== VOID),
            [...[...cells(5, 13, 5, 7), ...cells(5, 13, 11, 15), '9,16'].map(boards(5)), ...cells(5, 13, 8, 8).map((xy) => [xy, k('edge')])].sort());
        const solid = [...cells(5, 13, 3, 4), ...cells(5, 13, 9, 10).filter((xy) => xy !== '11,9' && xy !== '11,10'),
            '5,12', '8,12', '9,12', '10,12', '13,12'];
        assert.strictEqual(solid.length, 39);
        assert.deepStrictEqual(Object.keys(layer(hall, 'Colliders')).sort(), solid.sort());
        assert.ok(!('deck' in hall), 'not Fukuoka Tower\'s deck');
        for (const l of hall.layers) {
            if (l.name === 'Colliders') continue;
            for (const [xy, t] of Object.entries(l.tiles)) {
                const n = name(t);
                assert.ok(n === VOID || n.startsWith('izakaya-in-floor-') || n === 'lobby-mat_0_0' || n.startsWith('okayama-keep-in-'), `${l.name} ${xy}: ${n}`);
            }
        }
        for (const [key, r] of Object.entries(cfg.rooms)) {
            if (key === KEY) continue;
            assert.ok(!r.layers.some((l) => Object.values(l.tiles).some((t) => name(t).startsWith('okayama-keep-in-'))), key);
        }
    });

    test('okayama keep: walked from the court, up the stair and down with no fade; a held key casts no line (#521, #556)', () => {
        const { world } = worldWith(false);
        const here = () => [world.here().room, world.here().x, world.here().y];
        world.enter('Okayama', 22, 18);
        assert.ok(world.step('s').moved, 'onto the bridge');
        for (let i = 0; i < 4; i++) assert.ok(world.step('w').moved, 'along the quay');
        assert.deepStrictEqual(here(), ['Okayama', 18, 19]);
        const inn = world.step('n');
        assert.strictEqual(inn.transported && inn.transported.to, KEY, 'in through the door');
        assert.deepStrictEqual(here(), [KEY, 9, 15]);
        for (let i = 0; i < 2; i++) assert.ok(world.step('n').moved, 'up the hall');
        let bump = world.step('n');
        assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === 'keep-palanquin', 'the palanquin');
        // up the stair, through the floor and out of the hatch, on to the window, which says its line
        world.enter(KEY, 11, 11);
        for (let y = 10; y >= 5; y--) {
            const r = world.step('n');
            assert.ok(r.moved && !r.transported, `up to 11,${y}`);
            assert.deepStrictEqual(here(), [KEY, 11, y]);
        }
        bump = world.step('n');
        assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === 'keep-view', 'the window');
        // down the hatch and the hall's free column with the key held, to the hall's front edge
        for (let y = 6; y <= 15; y++) {
            const r = world.step('s');
            assert.ok(r.moved && !r.transported, `down to 11,${y}`);
            assert.deepStrictEqual(here(), [KEY, 11, y]);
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
        // out with the key held: onto the quay, and the next press answers nothing
        world.enter(KEY, 9, 15);
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, 'Okayama', 'out by the mat');
        assert.deepStrictEqual(here(), ['Okayama', 17, 19]);
        const held = world.step('s');
        assert.ok(!held.moved && !held.interaction, 'a held key casts a line from the quay');
        for (const [x, y, d, kind] of [[6, 12, 'w', 'keep-armour'], [12, 12, 'e', 'keep-shachi'], [6, 11, 'n', 'keep-rack'],
            [5, 5, 'n', 'keep-view'], [13, 5, 'n', 'keep-view']]) {
            world.enter(KEY, x, y);
            bump = world.step(d);
            assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${x},${y} ${d}: ${kind}`);
        }
        world.enter(KEY, 9, 5);
        bump = world.step('n');
        assert.ok(!bump.moved && !bump.interaction, 'the plain bay says nothing');
        const lint = world.lint(KEY);
        assert.deepStrictEqual(plain([lint.errors, lint.warns]), [{}, {}], `lint ${KEY}`);
    });

    test('okayama keep: five things say a line, nothing is a till or the job (#521)', () => {
        const I = interactions(), venues = game('Shop.VENUES');
        const said = {};
        for (const k of ['palanquin', 'armour', 'shachi', 'wall-rack', 'window-1', 'window-2', 'window-3', 'window-4']) {
            const hit = I.match(`okayama-keep-in-${k}_0_0`, hall, venues);
            assert.ok(hit && hit.group === 'flavour' && hit.footprint === true, k);
            assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length >= 1 && hit.say.length <= 100, hit.say);
            said[k] = hit.kind;
        }
        assert.deepStrictEqual(said, { palanquin: 'keep-palanquin', armour: 'keep-armour', shachi: 'keep-shachi', 'wall-rack': 'keep-rack',
            'window-1': 'keep-view', 'window-2': 'keep-view', 'window-3': 'keep-view', 'window-4': 'keep-view' });
        for (const k of ['wall', 'stair-up', 'stair-down', 'edge']) assert.strictEqual(I.match(`okayama-keep-in-${k}_0_0`, hall, venues), null, k);
        for (const l of ['Collidables', 'Over Floor']) for (const [, k] of named(hall, l)) {
            const hit = I.match(k, hall, venues);
            assert.ok(!hit || (hit.group !== 'shop' && hit.group !== 'career'), `${k} sells nothing`);
        }
    });

    test('okayama keep: its twelve sprites are drawn in the house look\'s colours (#521, #556)', () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, cells tall, colours at least, at most]
        const SPRITES = { wall: [1, 2, 6, 16], 'wall-rack': [2, 2, 8, 24], 'stair-up': [1, 3, 6, 16], edge: [1, 1, 3, 8], 'stair-down': [1, 1, 5, 16],
            armour: [1, 2, 8, 16], shachi: [1, 2, 6, 16], palanquin: [3, 2, 10, 24],
            'window-1': [2, 2, 8, 24], 'window-2': [2, 2, 8, 24], 'window-3': [2, 2, 8, 24], 'window-4': [2, 2, 8, 24] };
        const FILLED = Object.keys(SPRITES).filter((w) => !['armour', 'shachi', 'palanquin'].includes(w));
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('okayama-keep-in-')).sort(),
            Object.keys(SPRITES).map((w) => `okayama-keep-in-${w}_0_0`).sort());
        const decoded = {};
        for (const [what, [cw, ch, least, most]] of Object.entries(SPRITES)) {
            const key = `okayama-keep-in-${what}_0_0`;
            const im = decoded[what] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `okayama-keep-in-${what}`);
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
                if (FILLED.includes(what)) continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (FILLED.includes(what)) assert.strictEqual(opaque, im.width * im.height, `${key} fills its cells`);
            assert.ok(seen.size >= least && seen.size <= most, `${key}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
        // the wall, the rack and the stair join: the same beam and plaster over their first 32 half-size columns
        const top = (im) => { const out = []; for (let y = 0; y < 40; y++) out.push(im.data.slice(y * im.width * 4, (y * im.width + 64) * 4).toString('hex')); return out.join(); };
        assert.strictEqual(top(decoded['wall-rack']), top(decoded.wall), 'the rack joins the wall');
        // the stair's top cell is the lookout floor's cut edge outside the stairwell (half-size columns 4..27)
        const sides = (im) => {
            const out = [];
            for (let y = 0; y < 64; y++) for (const x0 of [0, 56]) out.push(im.data.slice((y * im.width + x0) * 4, (y * im.width + x0 + 8) * 4).toString('hex'));
            return out.join();
        };
        assert.strictEqual(sides(decoded['stair-up']), sides(decoded.edge), 'the stair cuts through the edge');
        const panes = [1, 2, 3, 4].map((n) => decoded[`window-${n}`].data.toString('hex'));
        assert.strictEqual(new Set(panes).size, 4, 'the four panes are one view, not one picture');
    });
};
