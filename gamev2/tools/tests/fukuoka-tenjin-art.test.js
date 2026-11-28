// Issue #351 (for #291): Fukuoka's department store and office block (tools/generate_fukuoka_town_art.py,
// dept_store, office_block and the mannequin in the store's windows) are drawn in the GuttyKreum house look:
// pack colours only, a navy silhouette with a shadow on the pavement, a flat roof seen from above, dark glass
// with a slanted glare and gold lamps. Keys and sizes are as PIECES writes them.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');

    // every opaque colour of the GuttyKreum sheets (the previews are screenshots, not the art)
    const sheets = new Set();
    const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
        const p = path.join(dir, e.name);
        if (e.isDirectory()) walk(p);
        else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
            const { data } = png.decode(fs.readFileSync(p));
            for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheets.add(hex(data, i));
        }
    });

    test('Fukuoka\'s department store and office block are in the house look: pack colours, at most 24 of them, a navy silhouette, a roof seen from above, dark glass doors, gold lamps (#351)', () => {
        if (!sheets.size) walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        const sprites = { 'fukuoka-dept-store_0_0': [320, 384], 'fukuoka-office_0_0': [192, 384] };
        for (const [key, size] of Object.entries(sprites)) {
            const { width: w, height: h, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
            assert.deepStrictEqual([w, h], size, key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
            }
            const count = new Map(), roof = new Set(), clear = (x, y) => x < 0 || y < 0 || x >= w || y >= h || data[at(x, y) + 3] === 0;
            let opaque = 0, shadow = 0, doorGlass = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const i = at(x, y), a = data[i + 3], c = hex(data, i);
                if (!a) continue;
                if (a !== 255) {
                    assert.deepStrictEqual([a, c], [90, '2a3151'], `${key}: (${x},${y}) is translucent and not the shadow`);
                    shadow++;
                    continue;
                }
                assert.ok(sheets.has(c) && c !== 'ffffff' && c !== '000000', `${key}: (${x},${y}) ${c} is not a pack colour`);
                opaque++;
                count.set(c, (count.get(c) || 0) + 1);
                if (y < 64) roof.add(c);
                if (x >= 128 && x < 192 && y >= 320 && c === '2c2d51') doorGlass++;
                if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) {
                    assert.strictEqual(c, '172459', `${key}: (${x},${y}) is on the silhouette and not navy`);
                }
            }
            assert.ok(shadow > 0, `${key}: no shadow on the pavement`);
            assert.ok(count.size <= 24, `${key}: ${count.size} colours`);
            for (const [c, n] of count) assert.ok(n <= opaque / 4, `${key}: ${c} covers ${n} of ${opaque} px`);
            assert.ok(roof.has('94a2a8') && roof.has('698592'), `${key}: no roof seen from above in cell row 0`);
            assert.ok(!roof.has('2c2d51'), `${key}: glass in cell row 0`);
            assert.ok(doorGlass > 1000, `${key}: ${doorGlass} px of dark glass in the door cell`);
            assert.ok(count.has('c6a663') && count.has('f3d890'), `${key}: no gold lamps`);
        }
    });
};
