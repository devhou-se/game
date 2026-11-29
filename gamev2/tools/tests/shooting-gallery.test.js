// The shooting gallery of Shinsekai in Osaka (issue #474): a door drawn on its front, and a cork-gun range behind
// it (tools/generate_houses.py GALLERY, on the shop floor), drawn in the house look (tools/generate_house_art.py).
module.exports = ({ test, assert, fs, path, vm, GV2, game, require }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const room = cfg.rooms.ShopOsaka_39_37;
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (n) => Object.entries(layer(room, n)).map(([xy, t]) => [xy, name(t)]);
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');

    test('the shooting gallery has a door: its prefab, its shopfronts row and its cell in Osaka (#474)', () => {
        const prefab = JSON.parse(read('tiled/prefabs/osaka-shooting-gallery.tmj'));
        const doors = prefab.layers.flatMap((l) => l.objects || [])
            .filter((o) => (o.properties || []).some((p) => p.name === 'kind' && p.value === 'door'));
        assert.deepStrictEqual(doors.map((o) => [o.x, o.y]), [[160, 224]], 'one door point, in cell (2, 3)');
        const fronts = read('tools/shopfronts.py'), houses = read('tools/generate_houses.py');
        assert.ok(fronts.includes("'osaka-shooting-gallery': dict(interior='shateki'),"));
        assert.ok(!fronts.includes('no door drawn (#456)'), 'the old reason is gone');
        assert.ok(houses.includes("'shateki': GALLERY"));
        assert.ok(!/SHOP_BUILDERS = \{[^}]*shateki/.test(houses), 'build_shop builds it, from the layout');
        const osaka = cfg.rooms.Osaka, solid = layer(osaka, 'Colliders');
        assert.ok(!('39,37' in solid), 'the door cell is open');
        const door = osaka.transporters.find((t) => t.gridX === 39 && t.gridY === 37);
        assert.ok(door && door.hidden && door.targetRoom === 'ShopOsaka_39_37', 'its door leads into ShopOsaka_39_37');
        for (const xy of ['37,37', '38,37', '37,36', '38,36', '39,36']) assert.ok(xy in solid, `${xy} is solid`);
    });

    test('ShopOsaka_39_37 is the range: targets, prizes and rifles on the wall, a lane, the counter open at its east end, the keeper behind it (#474, #528)', () => {
        assert.strictEqual(room.name, 'Shooting gallery · Osaka');
        assert.ok(room.interior === true && room.shopEnabled === false && room.shopMenu === 'shateki');
        assert.deepStrictEqual(room.shop, { host: 'Osaka', door: [39, 37], type: 'shateki' });
        assert.deepStrictEqual(room.boundary, [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Osaka', 39, 38, true]]);
        const count = (key) => named('Collidables').filter(([, k]) => k === key).length;
        assert.deepStrictEqual([count('shateki-in-wall_0_0'), count('shateki-in-counter_0_0'), count('shateki-in-crate_0_0')], [7, 1, 2]);
        assert.strictEqual(named('Collidables').length, 10, 'nothing else stands in the room');
        assert.deepStrictEqual(named('Collidables').filter(([, k]) => k === 'shateki-in-counter_0_0').map(([xy]) => xy), ['6,7']);
        assert.deepStrictEqual(named('Collidables').filter(([, k]) => k === 'shateki-in-crate_0_0').map(([xy]) => xy).sort(), ['12,9', '6,9']);
        assert.deepStrictEqual(named('Other').sort(), [['11,4', 'shateki-in-rack_0_0'], ['6,4', 'shateki-in-prizes_0_0'], ['8,4', 'shateki-in-targets_0_0']]);
        assert.deepStrictEqual(named('Tops'), []);
        const walk = ['9,10'];
        for (let x = 6; x <= 12; x++) for (let y = 5; y <= 9; y++) walk.push(`${x},${y}`);
        assert.deepStrictEqual(named('Floor').filter(([, k]) => k === 'home-wood-floor_0_0').map(([xy]) => xy).sort(), walk.sort());
        assert.deepStrictEqual(named('Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        // the wall, the counter's six cells and the two crates are solid; the keeper's end and the lane are open
        const solid = ['6,9', '12,9'];
        for (let x = 6; x <= 12; x++) solid.push(`${x},4`);
        for (let x = 6; x <= 11; x++) solid.push(`${x},7`);
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), solid.sort());
        // the keeper stands behind the counter's east end, the way round it at the open end still free (#528)
        assert.deepStrictEqual(room.npcs.map((n) => [n.name, n.gridX, n.gridY, n.staff, n.stationary]), [['Keeper', 11, 6, true, true]]);
    });

    test('in the gallery the counter opens SHATEKI and the targets, prizes, rack and crates say a line (#474)', () => {
        const ctx = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', ctx);
        const venues = game('Shop.VENUES');
        assert.deepStrictEqual({ ...ctx.Interactions.match('shateki-in-counter_0_0', room, venues) },
            { kind: 'shateki', group: 'shop', footprint: true });
        for (const [what, kind] of [['targets', 'shateki-targets'], ['prizes', 'shateki-prizes'], ['rack', 'shateki-rack'], ['crate', 'shateki-crate']]) {
            const h = ctx.Interactions.match(`shateki-in-${what}_0_0`, room, venues);
            assert.ok(h && h.kind === kind && h.group === 'flavour', what);
            assert.ok(typeof h.say === 'string' && h.say.length >= 1 && h.say.length <= 100, `${what}: ${h.say}`);
        }
        assert.strictEqual(ctx.Interactions.match('shateki-in-wall_0_0', room, venues), null, 'the wall says nothing');
    });

    test('SHATEKI sells three prizes off the catalogue, buys nothing and grills nothing (#474)', () => {
        const venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        assert.deepStrictEqual(items.filter(venues.shateki.sells).map((i) => i.id).sort(), ['melon-pan', 'ramune', 'zone-energy']);
        assert.strictEqual(venues.shateki.title, 'SHATEKI');
        assert.ok(!venues.shateki.buys && !venues.shateki.grills);
    });

    test("the shooting gallery's sprites are drawn in the house look's colours (#474)", () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, colours at least, at most]
        const SPRITES = { wall: [1, 4, 16], targets: [3, 8, 24], prizes: [2, 8, 24], rack: [2, 8, 16], counter: [6, 8, 24], crate: [1, 8, 16] };
        for (const [what, [cw, least, most]] of Object.entries(SPRITES)) {
            const key = `shateki-in-${what}_0_0`;
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `shateki-in-${what}`);
            const at = (x, y) => { const i = (y * im.width + x) * 4; return [im.data.slice(i, i + 3).toString('hex'), im.data[i + 3]]; };
            const seen = new Map();
            let opaque = 0;
            for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
                const [c, a] = at(x, y);
                assert.ok(a === 0 || a === 255, `${key} ${x},${y}: alpha ${a}`);
                const [c0, a0] = at(x & ~1, y & ~1);
                assert.ok(c === c0 && a === a0, `${key} ${x},${y}: not pixel-doubled`);
                if (a !== 255) continue;
                assert.ok(PALETTE.has(c), `${key}: ${c} is not a house-look tone`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
                if (what === 'wall') continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < im.width && ny < im.height && at(nx, ny)[1] === 0;
                });
                assert.ok(!edge || c === '0a1627', `${key} ${x},${y}: ${c} on its silhouette, not ink`);
            }
            if (what === 'wall') assert.strictEqual(opaque, im.width * im.height, 'the wall fills its cell');
            assert.ok(seen.size >= least && seen.size <= most, `${key}: ${seen.size} colours`);
            assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
    });
};
