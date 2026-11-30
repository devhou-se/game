// The Great Buddha Hall of Todaiji, Nara (issue #522): the hall's two step cells at Nara (36,9) and (37,9) are its
// doors, by the shopfront mechanism, into a room of its own (tools/generate_houses.py DAIBUTSUDEN, built by
// build_daibutsuden) on the lobby's floor: a back wall three rows deep of white plaster between timber posts, the
// Great Buddha one 5x4 sprite on it whose last row, his platform, lies on the first floor row, an offering box, an
// incense burner and four great pillars, one with the hole, all `daibutsuden-in-*` art from
// tools/generate_house_art.py in the house look. Nothing is sold: the box and the burner are the temple's rules,
// the Buddha and the pillars say a line. The room is found by its `shop` marker, never by its key.
module.exports = ({ test, assert, fs, path, vm, GV2, game, load, worldWith, require }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (r, n) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const named = (r, n) => Object.entries(layer(r, n)).map(([xy, t]) => [xy, name(t)]).sort();
    const read = (rel) => fs.readFileSync(path.join(GV2, rel), 'utf8');
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const found = Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Nara');
    const [KEY, room] = found[0] || [];
    const VOID = 'office-void-autotile_center';
    const cells = (x0, x1, y0, y1) => { const out = []; for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) out.push(`${x},${y}`); return out; };
    const interactions = () => {
        const c = vm.createContext({ window: {} });
        vm.runInContext(read('src/utils/Interactions.js') + '\nthis.Interactions = Interactions;', c);
        return c.Interactions;
    };

    test('daibutsuden: the hall has a door - its two step cells, its shopfronts row and its tables (#522)', () => {
        assert.strictEqual(found.length, 1, 'one shop room in Nara, the Great Buddha Hall');
        const fronts = read('tools/shopfronts.py');
        assert.ok(fronts.includes("'nara-daibutsuden': dict(interior='daibutsuden'),"));
        assert.ok(!fronts.includes("'nara-daibutsuden': dict(shut="), 'the hall is not shut');
        assert.ok(read('tools/roomgen.py').includes("'nara-daibutsuden_0_0': [(5, 7), (6, 7)]"));
        const houses = read('tools/generate_houses.py');
        assert.ok(/SHOP_BUILDERS = \{[^}]*'daibutsuden': build_daibutsuden/.test(houses), 'a room of its own');
        assert.ok(!/SHOP_LAYOUTS = \{[^}]*daibutsuden/.test(houses), 'not a shop layout');
        const town = cfg.rooms.Nara, solid = layer(town, 'Colliders');
        for (const xy of ['36,9', '37,9', '36,10', '37,10']) assert.ok(!(xy in solid), `${xy} is open`);
        for (const x of [36, 37]) {
            const door = town.transporters.find((t) => t.gridX === x && t.gridY === 9);
            assert.ok(door && door.hidden && door.targetRoom === KEY && door.targetX === 9 && door.targetY === 9, `${x},9 leads into the hall`);
        }
        for (const xy of cells(31, 42, 2, 9)) if (xy !== '36,9' && xy !== '37,9') assert.ok(xy in solid, `${xy} is solid`);
        const key = (xy) => xy.split(',').map(Number);
        assert.deepStrictEqual(town.transporters.map((t) => `${t.gridX},${t.gridY}`)
            .sort((a, b) => key(a)[0] - key(b)[0] || key(a)[1] - key(b)[1]),
        ['0,18', '0,19', '0,20', '0,21', '0,22', '23,0', '24,0', '36,9', '37,9', '44,30'], 'no other door moved');
    });

    test('daibutsuden: a hall of its own - the Great Buddha on the back wall, the offering box, the burner and four pillars (#522)', () => {
        assert.strictEqual(room.name, 'Daibutsuden · Nara');
        assert.ok(room.interior === true && room.shopEnabled === false && !('shopMenu' in room), 'nothing is sold');
        assert.ok(room.lanternLight === true && !room.daylight, 'lantern-lit');
        assert.deepStrictEqual(room.npcs, []);
        assert.deepStrictEqual(room.shop, { host: 'Nara', door: [36, 9], type: 'daibutsuden', doors: [[36, 9], [37, 9]] });
        assert.deepStrictEqual(room.boundary, [[4, 1], [15, 1], [15, 10], [10, 10], [10, 11], [9, 11], [9, 10], [4, 10]]);
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, !!t.hidden]),
            [[9, 10, 'Nara', 36, 10, true]]);
        const d = (k) => `daibutsuden-in-${k}_0_0`;
        assert.deepStrictEqual(named(room, 'Collidables'), [['4,1', d('wall')], ['5,1', d('wall')], ['6,1', d('wall')],
            ['12,1', d('wall')], ['13,1', d('wall')], ['14,1', d('wall')], ['7,1', d('buddha')], ['5,3', d('pillar')],
            ['13,3', d('pillar-hole')], ['5,7', d('pillar')], ['13,7', d('pillar')], ['9,5', d('saisen')], ['9,7', d('jokoro')]].sort());
        assert.deepStrictEqual(named(room, 'Over Floor'), [['9,10', 'lobby-mat_0_0']]);
        assert.deepStrictEqual([named(room, 'Other'), named(room, 'Tops')], [[], []]);
        const floor = named(room, 'Floor').filter(([, k]) => k !== VOID);
        assert.deepStrictEqual(floor, [...cells(4, 14, 4, 9), '9,10'].map((xy) => [xy, d('floor')]).sort());
        const solid = [...cells(4, 14, 1, 3), ...cells(7, 11, 4, 4), '5,5', '13,5', '5,9', '13,9', '9,5', '9,7'];
        assert.strictEqual(solid.length, 44);
        assert.deepStrictEqual(Object.keys(layer(room, 'Colliders')).sort(), solid.sort());
        for (const l of room.layers) {
            if (l.name === 'Colliders') continue;
            for (const [xy, t] of Object.entries(l.tiles)) {
                const k = name(t);
                assert.ok(k === VOID || k === 'lobby-mat_0_0' || k.startsWith('daibutsuden-in-'), `${l.name} ${xy}: ${k}`);
            }
        }
        for (const [k, r] of Object.entries(cfg.rooms)) {
            if (k === KEY) continue;
            assert.ok(!r.layers.some((l) => Object.values(l.tiles).some((t) => name(t).startsWith('daibutsuden-in-'))), k);
        }
    });

    test('daibutsuden: the box takes a coin and the burner gives its smoke as a temple\'s do, and the Buddha and the pillars say a line (#522)', () => {
        const I = interactions(), venues = game('Shop.VENUES');
        for (const k of ['daibutsuden', 'temple', 'pagoda', 'zuihoden']) {
            assert.deepStrictEqual({ ...I.match(`${k}-in-saisen_0_0`, room) }, { kind: 'offering', group: 'temple', footprint: true }, k);
        }
        for (const k of ['daibutsuden', 'temple']) {
            assert.deepStrictEqual({ ...I.match(`${k}-in-jokoro_0_0`, room) }, { kind: 'incense', group: 'temple', footprint: true }, k);
        }
        const said = {};
        for (const k of ['buddha', 'pillar-hole', 'pillar']) {
            for (const v of [undefined, venues]) {
                const hit = I.match(`daibutsuden-in-${k}_0_0`, room, v);
                assert.ok(hit && hit.group === 'flavour' && hit.footprint === true, k);
                assert.ok(hit.say === hit.say.toLowerCase() && hit.say.length >= 1 && hit.say.length <= 100, hit.say);
                said[k] = hit.kind;
            }
        }
        assert.deepStrictEqual(said, { buddha: 'great-buddha', 'pillar-hole': 'pillar-hole', pillar: 'hall-pillar' });
        for (const k of ['wall', 'floor']) {
            assert.strictEqual(I.match(`daibutsuden-in-${k}_0_0`, room), null, k);
            assert.strictEqual(I.match(`daibutsuden-in-${k}_0_0`, room, venues), null, k);
        }
        for (const [, k] of named(room, 'Collidables')) {
            const hit = I.match(k, room, venues);
            assert.ok(!hit || hit.group !== 'shop', `${k} sells nothing`);
        }
        assert.strictEqual(I.match('nara-daibutsuden_0_0', cfg.rooms.Nara).kind, 'great-buddha-hall', 'the front still answers a bump');

        const { world } = worldWith(false);
        for (const x of [36, 37]) {
            world.enter('Nara', x, 10);
            const inn = world.step('n');
            assert.strictEqual(inn.transported && inn.transported.to, KEY, `in up the steps from ${x},10`);
            assert.deepStrictEqual([world.here().x, world.here().y], [9, 9]);
        }
        assert.ok(world.step('n').moved, 'up the hall');
        assert.deepStrictEqual([world.here().x, world.here().y], [9, 8]);
        const smoke = world.step('n');
        assert.ok(!smoke.moved && smoke.interaction && smoke.interaction.kind === 'incense' && smoke.interaction.group === 'temple');
        assert.ok(world.describe(smoke.interaction).startsWith('wafts the incense'), world.describe(smoke.interaction));
        world.enter(KEY, 9, 6);
        const coin = world.step('n');
        assert.ok(!coin.moved && coin.interaction && coin.interaction.kind === 'offering' && coin.interaction.group === 'temple');
        assert.ok(world.describe(coin.interaction).startsWith('makes an offering'), world.describe(coin.interaction));
        for (const [x, y, dir, kind] of [[8, 5, 'n', 'great-buddha'], [6, 4, 'e', 'great-buddha'], [13, 6, 'n', 'pillar-hole'],
            [5, 6, 'n', 'hall-pillar'], [5, 8, 's', 'hall-pillar']]) {
            world.enter(KEY, x, y);
            const bump = world.step(dir);
            assert.ok(!bump.moved && bump.interaction && bump.interaction.kind === kind, `${x},${y} ${dir}: ${kind}`);
        }
        world.enter(KEY, 9, 9);
        const out = world.step('s');
        assert.strictEqual(out.transported && out.transported.to, 'Nara', 'out by the mat');
        assert.deepStrictEqual([world.here().x, world.here().y], [36, 10]);
    });

    test('daibutsuden: at night the hall dims and the halo and the burner glow (#522)', () => {
        for (const [n, file] of [['DayNight', 'DayNight.js'], ['Glows', 'utils/Glows.js']]) {
            if (game(`typeof ${n}`) === 'undefined') load(file);
        }
        const DN = game('DayNight'), G = game('Glows');
        assert.deepStrictEqual(plain(DN.gradeFor(room, 'night')), plain(DN.LANTERN_NIGHT));
        assert.strictEqual(DN.gradeFor(room, 'day'), null);
        const spots = (k) => G.spotsFor(k, cfg.spriteMetadata[k]);
        const halo = spots('daibutsuden-in-buddha_0_0'), embers = spots('daibutsuden-in-jokoro_0_0');
        assert.strictEqual(halo.length, 1);
        assert.strictEqual(embers.length, 1);
        assert.ok(embers[0].pulse, 'the embers breathe');
        for (const s of [...halo, ...embers]) assert.ok(Number.isInteger(s.color) && s.r <= 2.5);
    });

    test('daibutsuden: on a phone the camera looks up at the Great Buddha from the cells before his dais (#522)', () => {
        const look = cfg.game.lookUp;
        assert.strictEqual(look.sprites['daibutsuden-in-buddha'], 0);
        const art = read('tools/generate_house_art.py');
        assert.ok(art.includes("LOOK_UP = {'daibutsuden-in-buddha': 0}"));
        assert.ok(art.includes("cfg['game'].setdefault('lookUp', {}).setdefault('sprites', {}).update(LOOK_UP)"));
        if (!game('typeof LandmarkView !== "undefined"')) load('systems/LandmarkView.js');
        const LandmarkView = game('LandmarkView'), G = 64;
        const [bx, by] = Object.entries(layer(room, 'Collidables')).find(([, t]) => name(t) === 'daibutsuden-in-buddha_0_0')[0].split(',').map(Number);
        const png = fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'daibutsuden-in-buddha_0_0.png'));
        const [w, h] = [png.readUInt32BE(16), png.readUInt32BE(20)];
        assert.deepStrictEqual([bx, by, w, h], [7, 1, 320, 256]);
        const [mark] = LandmarkView.index([{ key: 'daibutsuden-in-buddha_0_0', left: bx * G, top: by * G, width: w, height: h }], look.sprites, G);
        assert.strictEqual(mark.feet, 5 * G);
        const phone = { viewH: 480, bar: 46, deadzone: 128, foot: 188 };
        for (const x of [7, 8, 10, 11]) {
            const y = 5 * G + 32;
            const a = LandmarkView.aim(Object.assign({ x: x * G + 32, y, landmarks: [mark], grid: G, cells: look.cells, fade: look.fade, side: look.side }, phone));
            assert.ok(a.weight === 1 && a.offset > 0, `the camera does not look up from ${x},5`);
            assert.ok(y - a.offset - 240 <= G, `from ${x},5 the view does not reach his top (${y - a.offset - 240})`);
        }
        // on desktop the room is the whole view: the camera's bounds hold it still
        assert.deepStrictEqual([room.worldWidth, room.worldHeight], [1280, 960]);
    });

    test('daibutsuden: its seven sprites are drawn in the house look\'s colours (#522)', () => {
        const png = require('./png');
        const ramps = read('tools/house_look.py');
        const timber = read('tools/generate_house_art.py').match(/TIMBER = \[hl\.rgb\(t\) for t in '([0-9a-f ]+)'/)[1].split(' ');
        const PALETTE = new Set([...ramps.slice(ramps.indexOf('RAMPS = {'), ramps.indexOf('}.items()}')).matchAll(/'([0-9a-f ]{6,})'/g)]
            .flatMap((m) => m[1].split(' ')).concat(timber, ['0a1627']));
        assert.ok(PALETTE.size > 36 && timber.length === 6, 'the ramps and the timber were read');
        // key: [cells wide, cells tall, colours at least, at most]
        const SPRITES = { wall: [1, 3, 6, 16], buddha: [5, 4, 12, 28], pillar: [1, 3, 6, 16], 'pillar-hole': [1, 3, 6, 16],
            saisen: [1, 1, 6, 16], jokoro: [1, 1, 6, 16], floor: [1, 1, 3, 8] };
        const FILLED = ['wall', 'buddha', 'floor'];
        assert.deepStrictEqual(Object.keys(cfg.spriteMetadata).filter((k) => k.startsWith('daibutsuden-in-')).sort(),
            Object.keys(SPRITES).map((w) => `daibutsuden-in-${w}_0_0`).sort());
        const decoded = {};
        for (const [what, [cw, ch, least, most]] of Object.entries(SPRITES)) {
            const key = `daibutsuden-in-${what}_0_0`;
            const im = decoded[what] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [64 * cw, 64 * ch], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { frameCount: 1, anchorX: 32 / im.width, anchorY: 32 / im.height }, key);
            assert.strictEqual(cfg.tileNames[key], `daibutsuden-in-${what}`);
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
            if (what !== 'floor') assert.ok(Math.max(...seen.values()) <= opaque / 2, `${key}: one colour over half of it`);
        }
        // the two pillars share a silhouette and differ by the hole
        const p = decoded.pillar.data, q = decoded['pillar-hole'].data;
        assert.ok(!p.equals(q), 'the hole is drawn');
        for (let i = 3; i < p.length; i += 4) assert.strictEqual(p[i], q[i], 'the same silhouette');
        // the wall and the Buddha join: the Buddha's first 32 and last 32 half-size columns of its courses are the wall's
        const wall = decoded.wall, buddha = decoded.buddha;
        for (let y = 0; y < 32; y++) {
            const w = wall.data.slice(y * wall.width * 4, (y + 1) * wall.width * 4);
            const row = (x0) => buddha.data.slice((y * buddha.width + x0) * 4, (y * buddha.width + x0 + 64) * 4);
            assert.ok(row(0).equals(w) && row(256).equals(w), `the courses join on row ${y}`);
        }
    });
};
