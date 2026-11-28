// Issue #360 (part of #291): Old Hakata's Tochoji hall, Hakata-ori shop and rice-cracker shop are drawn in the
// GuttyKreum house look (docs/generators-and-checks.md): pixel-doubled, the sheets' colours only, a navy
// silhouette with its shadow on the ground, dark glass, lamps in dim gold where PIECES says they glow.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    // key: [cols, rows, the glow spots of PIECES (x, y in cells from the sprite's top-left)]
    const HOUSES = {
        'fukuoka-tochoji-hall_0_0': [5, 4, [[2.5, 2.7], [1.3, 2.55], [3.65, 2.55], [1.2, 2.15], [3.8, 2.15], [2.5, 1.65]]],
        'fukuoka-hakata-ori-shop_0_0': [4, 4, [[1.05, 3.0], [2.4, 3.4], [3.4, 3.2]]],
        'fukuoka-senbei-shop_0_0': [3, 4, [[1.0, 2.9], [1.2, 3.2], [2.35, 3.35]]],
    };
    const load = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
    const sheets = () => {
        const colours = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) colours.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return colours;
    };

    test('Old Hakata houses: sizes kept, pixel-doubled, a navy silhouette, a shadow of 2a3151 at alpha 90 (#360)', () => {
        for (const [key, [cols, rows]] of Object.entries(HOUSES)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cols * 64, rows * 64], key);
            const at = (x, y) => (y * w + x) * 4;
            const solid = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[at(x, y) + 3] === 255;
            let shadow = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const i = at(x, y), a = data[i + 3];
                assert.strictEqual(data.readUInt32BE(i), data.readUInt32BE(at(x - x % 2, y - y % 2)), `${key}: (${x},${y}) is not in a 2x2 block`);
                assert.ok(a === 0 || a === 255 || (a === 90 && hex(data, i) === '2a3151'), `${key}: (${x},${y}) alpha ${a}`);
                if (a === 90) shadow++;
                if (a === 255 && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => !solid(x + dx, y + dy))) {
                    assert.strictEqual(hex(data, i), '172459', `${key}: (${x},${y}) is on the silhouette and not navy`);
                }
            }
            assert.ok(shadow > 0, `${key}: no shadow on the ground`);
        }
    });

    test('Old Hakata houses: the sheets\' colours, 24 at most, none on half the sprite, kawara, dark glass, a lamp at every glow spot (#360)', () => {
        const pack = sheets();
        for (const [key, [, , spots]] of Object.entries(HOUSES)) {
            const { width: w, height: h, data } = load(key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) { opaque++; counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1); }
            assert.deepStrictEqual([...counts.keys()].filter((c) => !pack.has(c) || c === 'ffffff' || c === '000000'), [], `${key}: colours not the sheets'`);
            assert.ok(counts.size <= 24, `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) assert.ok(n * 2 < opaque, `${key}: ${c} covers half the sprite`);
            for (const c of ['395050', '2c2d51', 'c6a663', 'f3d890']) assert.ok(counts.has(c), `${key}: no ${c}`);
            // the roof is kawara, not a front elevation: the tile colour fills the top cell row more than any wall colour
            let tile = 0;
            for (let y = 0; y < 64; y++) for (let x = 0; x < w; x++) if (data[(y * w + x) * 4 + 3] === 255 && ['395050', '434857', '53596d'].includes(hex(data, (y * w + x) * 4))) tile++;
            assert.ok(tile > w * 64 / 4, `${key}: the top row of cells is not tiled (${tile})`);
            for (const [sx, sy] of spots) {
                let lamp = false;
                for (let y = Math.max(0, sy * 64 - 24 | 0); y < Math.min(h, sy * 64 + 24) && !lamp; y++) {
                    for (let x = Math.max(0, sx * 64 - 24 | 0); x < Math.min(w, sx * 64 + 24); x++) {
                        if (['c6a663', 'f3d890', 'd16b56'].includes(hex(data, (y * w + x) * 4))) { lamp = true; break; }
                    }
                }
                assert.ok(lamp, `${key}: no lamp at the glow spot (${sx}, ${sy})`);
            }
        }
    });
};
