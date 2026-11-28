// Nakasu's riverside set in the house look (#356, part of #311): tools/generate_fukuoka_town_art.py's pub,
// river railing, lantern railing and gate sign. None of them is placed in a room yet.
module.exports = ({ test, assert, fs, path, GV2, require }) => {
    const png = require('./png');
    const read = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
    const hex = (data, p) => data.readUIntBE(p, 3).toString(16).padStart(6, '0');
    let pack = null;
    const packColours = () => {          // every colour in the GuttyKreum sheets
        if (pack) return pack;
        pack = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const f = path.join(dir, e.name);
            if (e.isDirectory()) walk(f);
            else if (e.name.endsWith('.png')) {
                const { data } = png.decode(fs.readFileSync(f));
                for (let p = 0; p < data.length; p += 4) if (data[p + 3]) pack.add(hex(data, p));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return pack;
    };
    // key: [width, height, most colours, has a shadow, colours it must have]
    const PIECES = {
        'fukuoka-pub_0_0': [256, 256, 30, true, ['c6a663']],
        'fukuoka-nakasu-gate_0_0': [256, 256, 18, true, ['ff9b92', '7db9fa']],
        'fukuoka-river-rail_0_0': [64, 64, 8, false, []],
        'fukuoka-river-rail-lanterns_0_0': [64, 128, 16, false, ['c6a663']],
    };

    test('Nakasu\'s pub, railings and gate are in the house look: pack colours, a navy outline, dark glass, a railing that joins (#356)', () => {
        const colours = packColours();
        for (const [key, [w, h, most, shadowed, wanted]] of Object.entries(PIECES)) {
            const { width, height, data } = read(key);
            assert.deepStrictEqual([width, height], [w, h], key);
            const seen = new Map();
            let shadow = 0;
            for (let p = 0; p < data.length; p += 4) {
                if (!data[p + 3]) continue;
                const c = hex(data, p);
                assert.ok(colours.has(c) && c !== 'ffffff' && c !== '000000', `${key}: ${c} is not a pack colour`);
                seen.set(c, (seen.get(c) || 0) + 1);
                if (c === '2a3151' && data[p + 3] === 90) shadow++;
                else assert.strictEqual(data[p + 3], 255, `${key}: a half-clear pixel that is not the shadow`);
            }
            assert.ok(seen.has('172459'), `${key}: no navy outline`);
            assert.strictEqual(shadow > 0, shadowed, `${key}: ${shadow} px of shadow`);
            assert.ok(seen.size <= most, `${key}: ${seen.size} colours, more than ${most}`);
            for (const c of wanted) assert.ok(seen.has(c), `${key}: no ${c}`);
            if (key === 'fukuoka-pub_0_0') {
                assert.ok((seen.get('2c2d51') || 0) > 2500, `the pub has ${seen.get('2c2d51') || 0} px of dark glass`);
            }
        }
        for (const [key, oy] of [['fukuoka-river-rail_0_0', 0], ['fukuoka-river-rail-lanterns_0_0', 64]]) {
            const { width, data } = read(key);
            for (const [r0, r1] of [[22, 27], [52, 61]]) {          // the top rail and the kerb
                for (let y = r0 + oy; y <= r1 + oy; y++) {
                    for (const x of [0, width - 1]) {
                        assert.ok(data[(y * width + x) * 4 + 3] === 255, `${key}: (${x}, ${y}) is clear, so a run has a gap`);
                    }
                }
            }
        }
    });
};
