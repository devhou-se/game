// Issue #348 (part of #291): Dazaifu's umegae-mochi stall, lattice cafe, stone lantern and bronze ox are
// drawn in the GuttyKreum house look by tools/generate_fukuoka_town_art.py: pixel-doubled, every opaque
// colour one of the sheets', a navy outline, a ground shadow, dark glass in the cafe's doors and the lamps
// under the glow spots that PIECES hands on.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const SIZES = {
        'fukuoka-umegae-stall_0_0': [192, 192, 24],
        'fukuoka-lattice-cafe_0_0': [256, 256, 24],
        'fukuoka-stone-lantern_0_0': [64, 128, 16],
        'fukuoka-ox-statue_0_0': [128, 128, 24],
    };
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));
    // the colours of the sprite's opaque pixels inside a box of whole 64px cells, with their counts
    const colours = ({ width, data }, x0 = 0, y0 = 0, x1 = width, y1 = data.length / 4 / width) => {
        const n = new Map();
        for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
            const i = (y * width + x) * 4;
            if (data[i + 3] === 255) n.set(hex(data, i), (n.get(hex(data, i)) || 0) + 1);
        }
        return n;
    };

    let sheetColours = null;
    const sheets = () => {
        if (sheetColours) return sheetColours;
        sheetColours = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheetColours.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return sheetColours;
    };

    test('Dazaifu art: the stall, cafe, lantern and ox keep their sizes (#348)', () => {
        for (const [key, [w, h]] of Object.entries(SIZES)) {
            const im = load(key);
            assert.deepStrictEqual([im.width, im.height], [w, h], key);
        }
    });

    test('Dazaifu art: pixel-doubled, pack colours only, a navy outline and a ground shadow (#348)', () => {
        for (const [key, [, , most]] of Object.entries(SIZES)) {
            const im = load(key), { width: w, height: h, data } = im;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE((y * w + x) * 4);
                for (const [dx, dy] of [[1, 0], [0, 1], [1, 1]]) {
                    assert.strictEqual(data.readUInt32BE(((y + dy) * w + x + dx) * 4), c, `${key}: (${x},${y}) is not a 2x2 block`);
                }
            }
            let shadow = 0;
            for (let i = 0; i < data.length; i += 4) {
                const a = data[i + 3];
                assert.ok([0, 90, 255].includes(a), `${key}: alpha ${a}`);
                if (a === 90) { assert.strictEqual(hex(data, i), '2a3151', `${key}: the shadow`); shadow++; }
            }
            assert.ok(shadow > 0, `${key} casts a shadow`);
            const n = colours(im);
            const off = [...n.keys()].filter((c) => !sheets().has(c) || c === 'ffffff' || c === '000000');
            assert.deepStrictEqual(off, [], `${key}: colours not in the pack`);
            assert.ok(n.has('172459'), `${key}: the navy outline`);
            assert.ok(n.size <= most, `${key}: ${n.size} colours, at most ${most}`);
        }
    });

    test('Dazaifu art: dark glass in the cafe doors, lamps under the glow spots, a tiled roof, a rubbed head (#348)', () => {
        const cafe = load('fukuoka-lattice-cafe_0_0');
        const doors = colours(cafe, 64, 192, 192, 256);              // cells [1,3] and [2,3]
        assert.ok((doors.get('2c2d51') || 0) > 1000, `dark glass in the doors: ${doors.get('2c2d51')}`);
        assert.ok(doors.has('4b6396'), 'the glare on the glass');
        const lantern = load('fukuoka-stone-lantern_0_0');
        assert.ok(colours(lantern, 0, 0, 64, 64).has('c6a663'), 'the lantern\'s fire box, in its upper cell');
        const stall = load('fukuoka-umegae-stall_0_0');
        assert.ok(colours(stall).has('c6a663'), 'the stall\'s lamplit counter');
        assert.ok(colours(stall, 0, 0, 192, 64).has('395050'), 'the stall\'s kawara, in its top cell row');
        const ox = load('fukuoka-ox-statue_0_0');
        assert.ok(colours(ox, 0, 0, 64, 128).has('c6aa71'), 'the ox\'s head is rubbed bright');
        assert.ok(!colours(ox, 64, 0, 128, 128).has('c6aa71'), 'and only its head, to the west');
    });
};
