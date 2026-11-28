// Fukuoka's station front and Christmas market in the house look (#353, part of #291):
// tools/generate_fukuoka_town_art.py's hakata_station(), hut(kind), xmas_tree() and illumination_arch().
// None of them is placed in a room yet.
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
    const STATION = 'fukuoka-hakata-station_0_0';
    const CHARCOAL = ['5a5662', '7c7886', '423f4a', '2b2932', '64606e'];    // the station's kept tile
    const OLD = ['fff2b0', 'ffd24a', 'ffd84a', 'ffffff', '000000', '0a1627'];
    const HUTS = ['wine', 'wurst', 'gifts'].map((k) => `fukuoka-xmas-hut-${k}_0_0`);
    // key: [size, most colours, the dark glass box [x0, y0, x1, y1] or null]
    const PIECES = {
        [STATION]: [[576, 384], 40, [192, 320, 383, 383]],
        ...Object.fromEntries(HUTS.map((k) => [k, [[192, 192], 27, [28, 100, 163, 145]]])),
        'fukuoka-xmas-tree_0_0': [[192, 320], 24, null],
        'fukuoka-illumination-arch_0_0': [[192, 192], 16, null],
    };

    test('Fukuoka\'s station front and market are in the house look: pack colours, navy, dim gold, dark glass, a shadow (#353)', () => {
        const colours = packColours();
        for (const [key, [size, most, glassBox]] of Object.entries(PIECES)) {
            const { width, height, data } = read(key);
            assert.deepStrictEqual([width, height], size, key);
            const seen = new Set();
            let shadow = 0, glass = 0;
            for (let p = 0; p < data.length; p += 4) {
                if (!data[p + 3]) continue;
                const c = hex(data, p);
                seen.add(c);
                assert.ok(!OLD.includes(c), `${key}: the old colour ${c}`);
                assert.ok(colours.has(c) || (key === STATION && CHARCOAL.includes(c)), `${key}: ${c} is not a pack colour`);
                if (c === '2a3151' && data[p + 3] === 90) shadow++;
                else assert.strictEqual(data[p + 3], 255, `${key}: a half-clear pixel that is not the shadow`);
                const x = (p / 4) % width, y = Math.floor(p / 4 / width);
                if (glassBox && c === '2c2d51' && x >= glassBox[0] && x <= glassBox[2] && y >= glassBox[1] && y <= glassBox[3]) glass++;
            }
            assert.ok(seen.has('172459'), `${key}: no navy outline`);
            assert.ok(seen.has('c6a663'), `${key}: no dim gold`);
            assert.ok(shadow > 0, `${key}: no shadow on the paving`);
            assert.ok(seen.size <= most, `${key}: ${seen.size} colours, more than ${most}`);
            if (glassBox) assert.ok(glass > 1500, `${key}: ${glass} px of dark glass in its doors or window`);
        }
    });

    test('Hakata Station keeps its charcoal tile, and the illumination arch is clear to the ground in its middle (#353)', () => {
        const st = read(STATION);
        let tile = 0;
        for (let p = 0; p < st.data.length; p += 4) if (st.data[p + 3] && CHARCOAL.includes(hex(st.data, p))) tile++;
        assert.ok(tile > st.width * st.height / 5, `the station has ${tile} px of its charcoal tile`);
        const arch = read('fukuoka-illumination-arch_0_0');
        for (let y = 128; y < 192; y++) {
            for (let x = 64; x < 128; x++) {
                assert.strictEqual(arch.data[(y * arch.width + x) * 4 + 3], 0, `the arch's walk cell is drawn at (${x}, ${y})`);
            }
        }
    });
};
