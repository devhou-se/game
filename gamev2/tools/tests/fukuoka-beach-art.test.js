// Momochi's beach set in the house look (#318, part of #291): tools/generate_fukuoka_town_art.py's cafe,
// parasols, lifeguard's chair and the 24 surf tiles. None of them is placed in a room yet.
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
    const PROPS = { 'fukuoka-beach-house_0_0': [256, 192], 'fukuoka-beach-umbrella-a_0_0': [128, 128],
        'fukuoka-beach-umbrella-b_0_0': [128, 128], 'fukuoka-lifeguard-chair_0_0': [128, 192] };
    const SHAPES = ['e', 'w', 'n', 's', 'outer-ne', 'outer-nw', 'outer-se', 'outer-sw',
        'inner-ne', 'inner-nw', 'inner-se', 'inner-sw'];
    const SURF = SHAPES.flatMap((s) => [`fukuoka-wet-sand-${s}_0_0`, `fukuoka-shallows-${s}_0_0`]);

    test('Momochi\'s beach props are in the house look: pack colours, a navy outline, a shadow on the sand, the cafe\'s door dark glass (#318)', () => {
        const colours = packColours();
        for (const [key, size] of Object.entries(PROPS)) {
            const { width, height, data } = read(key);
            assert.deepStrictEqual([width, height], size, key);
            let outline = 0, shadow = 0;
            for (let p = 0; p < data.length; p += 4) {
                if (!data[p + 3]) continue;
                const c = hex(data, p);
                assert.ok(colours.has(c) && c !== 'ffffff' && c !== '000000', `${key}: ${c} is not a pack colour`);
                if (c === '172459' && data[p + 3] === 255) outline++;
                if (c === '2a3151' && data[p + 3] === 90) shadow++;
                else assert.strictEqual(data[p + 3], 255, `${key}: a half-clear pixel that is not the shadow`);
            }
            assert.ok(outline > 0, `${key}: no navy outline`);
            assert.ok(shadow > 0, `${key}: no shadow on the sand`);
        }
        const { width, data } = read('fukuoka-beach-house_0_0');
        let glass = 0;
        for (let y = 128; y < 192; y++) {
            for (let x = 128; x < 192; x++) if (hex(data, (y * width + x) * 4) === '2c2d51') glass++;
        }
        assert.ok(glass > 400, `the cafe's door cell [2, 2] has ${glass} px of dark glass`);
    });

    test('Momochi\'s 24 surf tiles keep the sand set\'s sand and take the pack\'s blues and whites (#318)', () => {
        const colours = packColours();
        const allowed = new Set(['bcae94', 'd3c5a4', 'c8b996', 'e6dcc2', 'c9b48a']);
        const beach = read('fukuoka-beach-autotile_center');
        for (let p = 0; p < beach.data.length; p += 4) allowed.add(hex(beach.data, p));
        const WAS = ['4a6fb6', '5584c2', '5f97c8', '74aed6', '8cc4e0', 'a8d4e6', 'c6e6f0', 'ffffff', 'e4f2f6'];
        for (const key of SURF) {
            const { width, height, data } = read(key);
            assert.deepStrictEqual([width, height], [64, 64], key);
            for (let p = 0; p < data.length; p += 4) {
                assert.strictEqual(data[p + 3], 255, `${key}: a see-through pixel`);
                const c = hex(data, p);
                assert.ok(!WAS.includes(c), `${key}: the old water colour ${c}`);
                assert.ok(colours.has(c) || allowed.has(c), `${key}: ${c} is neither a pack colour nor the sand's`);
            }
        }
    });
};
