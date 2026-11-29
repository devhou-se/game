// Shinsekai's arch in the house look (#432, left over from #296): tools/generate_osaka_art.py, the section
// between its two #432 markers, drawn in #427's SK_ colours and sk_ helpers.
module.exports = ({ test, assert, fs, path, GV2, require }) => {
    const png = require('./png');
    const KEY = 'osaka-shinsekai-arch_0_0';
    const read = () => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', KEY + '.png')));
    const hex = (data, p) => data.readUIntBE(p, 3).toString(16).padStart(6, '0');
    const packColours = () => {          // every opaque colour in the GuttyKreum sheets (the previews are screenshots)
        const pack = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const f = path.join(dir, e.name);
            if (e.isDirectory()) walk(f);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(f));
                for (let p = 0; p < data.length; p += 4) if (data[p + 3] === 255) pack.add(hex(data, p));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return pack;
    };

    test('Shinsekai arch: 5x4, pixel-doubled, alpha 0 or 255, pack colours only, at most 24 (#432)', () => {
        const { width, height, data } = read();
        assert.deepStrictEqual([width, height], [320, 256]);
        for (let y = 0; y < height; y += 2) for (let x = 0; x < width; x += 2) {
            const c = data.readUInt32BE((y * width + x) * 4);
            assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(((y + dy) * width + x + dx) * 4) === c),
                `(${x},${y}) is not a 2x2 block`);
        }
        const colours = packColours(), seen = new Map();
        let n = 0;
        for (let p = 0; p < data.length; p += 4) {
            assert.ok(data[p + 3] === 0 || data[p + 3] === 255, 'a half-clear pixel');
            if (!data[p + 3]) continue;
            const c = hex(data, p);
            assert.ok(colours.has(c) && !['ffffff', '000000'].includes(c), `${c} is not a pack colour`);
            seen.set(c, (seen.get(c) || 0) + 1);
            n++;
        }
        assert.ok(seen.size <= 24, `${seen.size} colours, more than 24`);
        for (const [c, k] of seen) assert.ok(k < n / 2, `${c} is on half the pixels`);
        const gold = (seen.get('c6a663') || 0) + (seen.get('f3d890') || 0);
        assert.ok(gold > 0 && gold < 0.08 * n, `${gold} px of lamp gold of ${n}: lamps only`);
    });

    test('Shinsekai arch has a navy outline all round (#432)', () => {
        const { width, height, data } = read();
        const clear = (x, y) => x < 0 || y < 0 || x >= width || y >= height || !data[(y * width + x) * 4 + 3];
        for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
            if (clear(x, y)) continue;
            if (clear(x - 1, y) || clear(x + 1, y) || clear(x, y - 1) || clear(x, y + 1)) {
                assert.strictEqual(hex(data, (y * width + x) * 4), '172459', `(${x}, ${y}) is an edge that is not navy`);
            }
        }
    });

    test('Shinsekai arch: the three cells walked through under the beam are clear (#432)', () => {
        const { width, data } = read();
        for (let y = 192; y < 256; y++) for (let x = 64; x < 256; x++) {
            assert.strictEqual(data[(y * width + x) * 4 + 3], 0, `(${x}, ${y}) is drawn in a walk-through cell`);
        }
    });

    test('Shinsekai arch keeps its anchor and glow spots in config.json (#432)', () => {
        const meta = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8')).spriteMetadata[KEY];
        assert.deepStrictEqual([meta.anchorX, meta.anchorY, meta.frameCount], [0.1, 0.125, 1]);
        assert.deepStrictEqual(meta.glow.map((g) => [g.x, g.y]), [[2.5, 0.9], [2.5, 1.55], [2.5, 0.3]]);
    });

    test('Shinsekai arch is drawn in rectangles and pixels only, with no old helper (#432)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'generate_osaka_art.py'), 'utf8');
        const a = src.indexOf('# ---- the house look (#432)'), z = src.indexOf('# ---- end of the house look (#432)');
        assert.ok(a > 0 && z > a, 'the #432 section is marked');
        const body = src.slice(a, z);
        assert.ok(body.includes('def shinsekai_arch('), 'shinsekai_arch() is in the #432 section');
        for (const bad of ['.ellipse(', '.polygon(', '.arc(', '.pieslice(', '.chord(', '.line(', 'math.']) {
            assert.ok(!body.includes(bad), `the #432 section calls ${bad}`);
        }
        for (const name of ['ball', 'tube', 'chochin', 'doorway', 'lit_window', 'person', 'facade_tile', 'pent_roof',
            'stripes', 'board', 'bulbs', 'steam', 'star', 'glass_door', 'text', 'kana', 'ctext', 'ckana']) {
            assert.ok(!new RegExp(`(?<![\\w.])${name}\\(`).test(body), `the #432 section calls the old ${name}()`);
        }
    });
};
