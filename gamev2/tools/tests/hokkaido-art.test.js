// Issue #355: the Hokkaido sprites generate_hokkaido.py draws are in the GuttyKreum house look
// (tools/house_look.py, the recipe in docs/generators-and-checks.md) at the sizes and anchors the maps place
// them by, and the snow bank beside the dirt and gravel paths is the snow field's own pixels.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPRITES = path.join(GV2, 'assets', 'sprites');
    const decode = (key) => png.decode(fs.readFileSync(path.join(SPRITES, `${key}.png`)));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const meta = () => JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8')).spriteMetadata;

    // every opaque colour of the GuttyKreum sheets (the previews are screenshots, not the art)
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

    test('the Clock Tower, the TV Tower, the bridge, the banner and the route marker are in the house look, at the sizes and anchors the maps place them by (#355)', () => {
        const known = sheets(), md = meta();
        const drawn = {
            'sapporo-clock-tower_0_0': { size: [320, 512], colours: [17, 24] },
            'sapporo-tv-tower_0_0': { size: [384, 832], colours: [17, 24] },
            'asahikawa-bridge_0_0': { size: [128, 320], colours: [8, 16], depthBias: -200 },
            'ramen-banner_0_0': { size: [64, 128], colours: [8, 16] },
            'route12-sign_0_0': { size: [64, 128], colours: [8, 16] },          // Route 12's marker
        };
        for (const [key, want] of Object.entries(drawn)) {
            const { width: w, height: h, data } = decode(key);
            assert.deepStrictEqual([w, h], want.size, key);
            const anchor = { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h };
            if (want.depthBias) anchor.depthBias = want.depthBias;
            assert.deepStrictEqual(md[key], anchor, `${key}: spriteMetadata`);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
            }
            // the eaves touch the picture's edge: a pixel there is not judged by what is beyond it
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[at(x, y) + 3] === 0;
            const counts = new Map();
            let opaque = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const a = data[at(x, y) + 3];
                if (!a) continue;
                assert.strictEqual(a, 255, `${key}: a half-clear pixel at (${x},${y})`);
                opaque++;
                const c = hex(data, at(x, y));
                counts.set(c, (counts.get(c) || 0) + 1);
                if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) {
                    assert.strictEqual(c, '0a1627', `${key}: (${x},${y}) is on the silhouette and not ink`);
                }
            }
            const [lo, hi] = want.colours;
            assert.ok(counts.size >= lo && counts.size <= hi, `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) {
                assert.ok(n * 2 <= opaque, `${key}: ${c} covers ${n} of ${opaque} pixels`);
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
            }
            if (key.includes('tower')) {
                assert.ok((counts.get('2c2d51') || 0) > (counts.get('4b6396') || 0), `${key}: the glass is not dark`);
            }
            const cell = (cx, cy) => {
                const s = new Set();
                for (let y = cy * 64; y < cy * 64 + 64; y++) for (let x = cx * 64; x < cx * 64 + 64; x++) {
                    if (data[at(x, y) + 3]) s.add(hex(data, at(x, y)));
                }
                return s;
            };
            if (key === 'sapporo-clock-tower_0_0') assert.ok(cell(2, 7).has('86624f'), 'Clock Tower: no doors in cell (2,7)');
            if (key === 'sapporo-tv-tower_0_0') {
                assert.ok(cell(2, 12).has('2c2d51') && cell(3, 12).has('2c2d51'), 'TV Tower: no entrance glass in cells (2,12), (3,12)');
                assert.ok(counts.has('f3d890'), 'TV Tower: the clock has no lit figures');
            }
        }
    });

    test('the snow bank beside the dirt and gravel paths is the snow field\'s own pixels, edged in two sheet tones (#355)', () => {
        const known = sheets(), md = meta();
        const field = decode('snow-autotile_center');
        const fieldColours = new Set();
        for (let i = 0; i < field.data.length; i += 4) fieldColours.add(hex(field.data, i));
        const swap = { '508582': 'bfd2db', '425faa': 'adb2c2' };
        const roles = ['center', 'edge-n', 'edge-s', 'edge-e', 'edge-w', 'corner-ne', 'corner-nw', 'corner-se', 'corner-sw'];
        for (const [srcFam, dstFam] of Object.entries({ 'dirt-outside-autotile': 'dirt-snow-autotile', 'gravel-autotile': 'gravel-snow-autotile' })) {
            for (const role of roles) {
                const s = `${srcFam}_${role}`, d = `${dstFam}_${role}`;
                assert.deepStrictEqual(md[d], md[s], `${d}: spriteMetadata`);
                const src = decode(s).data, dst = decode(d).data;
                assert.strictEqual(dst.length, src.length, d);
                for (let i = 0; i < src.length; i += 4) {
                    const c = hex(src, i);
                    const want = c === '83af6f' ? hex(field.data, i) : swap[c] || c;
                    assert.strictEqual(hex(dst, i), want, `${d}: pixel ${i / 4}`);
                    assert.strictEqual(dst[i + 3], src[i + 3], `${d}: alpha at pixel ${i / 4}`);
                    if (dst[i + 3] === 255 && !fieldColours.has(hex(dst, i))) {
                        assert.ok(known.has(hex(dst, i)), `${d}: ${hex(dst, i)} is in no GuttyKreum sheet`);
                    }
                }
            }
        }
    });
};
