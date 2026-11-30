// Zuihoden, Date Masamune's mausoleum in Sendai (issue #515): the hall's door at Sendai (50,12) opens into a worship
// room of its own (tools/generate_houses.py ZUIHODEN, built by build_zuihoden) on the shop floor: a wall of black
// lacquer under gilt beams and painted brackets, the seated statue behind open gilt doors, the offering box with a
// candle either side, a case of relics and the armour, all `zuihoden-in-*` art from tools/generate_house_art.py in
// the house look. Nothing is sold: the box takes an offering as a temple's does, the rest says a line. The room is
// found by its `shop` marker, never by its key.
module.exports = ({ test, assert, fs, path, vm, GV2, game, load, worldWith, require }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const found = Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Sendai');
    const [KEY, room] = found[0] || [];
    const VOID = 'office-void-autotile_center';
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };

    test('zuihoden: the mausoleum has a door - its prefab, its shopfronts row and its cell in Sendai (#515)', () => {
        assert.strictEqual(found.length, 1, 'one shop room in Sendai, Zuihoden');
        const prefab = JSON.parse(read('tiled/prefabs/sendai-zuihoden.tmj'));
        const doors = prefab.layers.flatMap((l) => l.objects || [])
            .filter((o) => (o.properties || []).some((p) => p.name === 'kind' && p.value === 'door'));
        assert.deepStrictEqual(doors.map((o) => [o.x, o.y]), [[224, 288]], 'one door point, in cell (3, 4)');
        assert.ok(read('tools/shopfronts.py').includes("'sendai-zuihoden': dict(interior='zuihoden'),"));
        assert.ok(read('tools/roomgen.py').includes("'sendai-zuihoden_0_0': [(3, 4)]"));
        const houses = read('tools/generate_houses.py');
        assert.ok(/SHOP_BUILDERS = \{[^}]*'zuihoden': build_zuihoden/.test(houses), 'a room of its own');
        assert.ok(!/SHOP_LAYOUTS = \{[^}]*zuihoden/.test(houses), 'not a shop layout');
        const town = cfg.rooms.Sendai, solid = layer(town, 'Colliders');
        for (const xy of ['50,12', '50,13']) assert.ok(!(xy in solid), `${xy} is open`);
        const door = town.transporters.find((t) => t.gridX === 50 && t.gridY === 12);
        assert.ok(door && door.hidden && door.targetRoom === KEY && door.targetX === 9 && door.targetY === 9, 'its door leads into the hall');
        for (const xy of [...cells(47, 49, 12, 12), ...cells(51, 53, 12, 12), ...cells(47, 53, 8, 11)]) assert.ok(xy in solid, `${xy} is solid`);
        const key = (xy) => xy.split(',').map(Number);
        assert.deepStrictEqual(town.transporters.filter((t) => t.hidden).map((t) => `${t.gridX},${t.gridY}`)
            .sort((a, b) => key(a)[0] - key(b)[0] || key(a)[1] - key(b)[1]),
        ['5,33', '17,33', '22,33', '23,20', '26,44', '27,33', '28,20', '35,9', '39,20', '50,12', '53,43'], 'no other door moved (53,43: the Shiogama Devhouse, #552)');
    });

    test('zuihoden: a worship room of its own - the statue on the back wall, the offering box, two candles, the relics and the armour (#515)', () => {
        assert.strictEqual(room.name, 'Zuihoden · Sendai');
        assert.ok(room.interior === true && room.shopEnabled === false && !('shopMenu' in room), 'nothing is sold');
        assert.ok(room.lanternLight === true && !room.daylight, 'lit by its candles');
        assert.deepStrictEqual(room.npcs, []);
        assert.deepStrictEqual(room.shop, { host: 'Sendai', door: [50, 12], type: 'zuihoden' });
        assert.deepStrictEqual(room.boundary, [[6, 3], [13, 3], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Sendai', 50, 13, true]]);
        const z = (k) => `zuihoden-in-${k}_0_0`;
        assert.deepStrictEqual(named(room, 'Collidables'), [['6,3', z('wall')], ['12,3', z('wall')], ['7,3', z('wall-crest')],
            ['11,3', z('wall-crest')], ['8,3', z('shrine')], ['6,4', z('shokudai')], ['12,4', z('shokudai')], ['9,5', z('saisen')],
            ['6,7', z('case')], ['12,6', z('armour')]].sort());
        assert.deepStrictEqual(named(room, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        assert.deepStrictEqual([named(room, 'Other'), named(room, 'Tops')], [[], []]);
        const floor = named(room, 'Floor').filter(([, k]) => k !== VOID);
        assert.deepStrictEqual(floor, [...cells(6, 12, 5, 9), '9,10'].map((xy) => {
            const [x, y] = xy.split(',').map(Number);
            return [xy, `izakaya-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`];
        }).sort());
        const solid = [...cells(6, 12, 3, 4), '6,5', '9,5', '12,5', '6,7', '7,7', '12,7'];
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), solid.sort());
        for (const l of room.layers) {
            if (l.name === 'Colliders') continue;
            for (const [xy, t] of Object.entries(l.tiles)) {
                const k = name(t);
                assert.ok(k === VOID || k.startsWith('izakaya-in-floor-') || k === 'lobby-mat_0_0' || k.startsWith('zuihoden-in-'), `${l.name} ${xy}: ${k}`);
            }
        }
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === KEY) continue;
            assert.ok(!r.layers.some((l) => Object.values(l.tiles).some((t) => name(t).startsWith('zuihoden-in-'))), k);
        }
    });

    test('zuihoden: the offering box takes a coin as a temple\'s does, and the statue, the relics and the armour say a line (#515)', () => {
        const I = interactions(), venues = game('Shop.VENUES');
        for (const k of ['zuihoden', 'temple', 'pagoda']) {
            assert.deepStrictEqual({ ...I.match(`${k}-in-saisen_0_0`, room) }, { kind: 'offering', group: 'temple', footprint: true }, k);
        }
        const said = {};
        for (const k of ['shrine', 'case', 'armour']) {
            for (const v of [undefined, venues]) {
                const hit = I.match(`zuihoden-in-${k}_0_0`, room, v);
                assert.ok(hit && hit.group === 'flavour' && hit.footprint === true, k);
                assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length >= 1 && hit.say.length <= 100, hit.say);
                said[k] = hit.kind;
            }
        }
        assert.deepStrictEqual(said, { shrine: 'masamune-statue', case: 'zuihoden-relics', armour: 'zuihoden-armour' });
        for (const k of ['wall', 'wall-crest', 'shokudai']) {
            assert.strictEqual(I.match(`zuihoden-in-${k}_0_0`, room), null, k);
            assert.strictEqual(I.match(`zuihoden-in-${k}_0_0`, room, venues), null, k);
        }
        for (const [, k] of named(room, 'Collidables')) {
            const hit = I.match(k, room, venues);
            assert.ok(!hit || hit.group !== 'shop', `${k} sells nothing`);
        }

        const { world } = worldWith(false);
        world.enter('Sendai', 50, 13);
        const inn = world.step('n');
        assert.strictEqual(inn.transported && inn.transported.to, KEY, 'in through the door');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 9]);
        for (let i = 0; i < 3; i++) assert.ok(world.step('n').moved, 'up the hall');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 6]);
        const coin = world.step('n');
        assert.ok(!coin.moved && coin.interaction && coin.interaction.kind === 'offering' && coin.interaction.group === 'temple');
        assert.ok(world.describe(coin.interaction).startsWith('makes an offering'), world.describe(coin.interaction));
        for (const [x, y, kind] of [[8, 5, 'masamune-statue'], [6, 8, 'zuihoden-relics'], [12, 8, 'zuihoden-armour']]) {
            world.enter(KEY, x, y);
            const bump = world.step('n');
            assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${x},${y}: ${kind}`);
        }
        world.enter(KEY, 9, 9);
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, 'Sendai', 'out by the mat');
        assert.deepStrictEqual([world.here().x, world.here().y], [50, 13]);
    });

    test('zuihoden: at night the room dims and the candles and the altar glow (#515)', () => {
        for (const [n, file] of [['DayNight', 'DayNight.js'], ['Glows', 'utils/Glows.js']]) {
            if (game(`typeof ${n}`) === 'undefined') load(file);
        }
        const DN = game('DayNight'), G = game('Glows');
        assert.deepStrictEqual(plain(DN.gradeFor(room, 'night')), plain(DN.LANTERN_NIGHT));
        assert.strictEqual(DN.gradeFor(room, 'day'), null);
        const spots = (k) => G.spotsFor(k, cfg.spriteMetadata[k]);
        const candle = spots('zuihoden-in-shokudai_0_0'), altar = spots('zuihoden-in-shrine_0_0');
        assert.strictEqual(candle.length, 1);
        assert.ok(candle[0].pulse, 'the candle breathes');
        assert.strictEqual(altar.length, 1);
        for (const s of [...candle, ...altar]) assert.ok(Number.isInteger(s.color) && s.r <= 2.5);
    });

    test('zuihoden: its seven sprites are drawn in the house look\'s colours (#515)', () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, cells tall, colours at least, at most]
        const SPRITES = { wall: [1, 2, 6, 16], 'wall-crest': [1, 2, 6, 16], shrine: [3, 2, 10, 24], saisen: [1, 1, 6, 16],
            shokudai: [1, 2, 5, 16], case: [2, 1, 8, 24], armour: [1, 2, 8, 16] };
        const FILLED = ['wall', 'wall-crest', 'shrine'];
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('zuihoden-in-')).sort(),
            Object.keys(SPRITES).map((w) => `zuihoden-in-${w}_0_0`).sort());
        const decoded = {};
        for (const [what, [cw, ch, least, most]] of Object.entries(SPRITES)) {
            const key = `zuihoden-in-${what}_0_0`;
            const im = decoded[what] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `zuihoden-in-${what}`);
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
        // the two wall pieces differ (the crest) and join: the same beam, brackets, rail and plinth
        const a = decoded.wall.data, b = decoded['wall-crest'].data, row = 64 * 4 * 2;   // a half-size row, doubled
        assert.ok(!a.equals(b), 'the crest is drawn');
        assert.ok(a.slice(0, 14 * row).equals(b.slice(0, 14 * row)), 'the courses at the top join');
        assert.ok(a.slice(58 * row).equals(b.slice(58 * row)), 'the plinth joins');
    });
};
