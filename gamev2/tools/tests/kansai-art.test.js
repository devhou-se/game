// Issue #425 (part 1 of #296): the 27 sprites of tools/generate_kansai_art.py (Himeji, Okayama, Nara and the
// district fingerposts) are drawn in the GuttyKreum house look (docs/generators-and-checks.md): pixel-doubled,
// only the sheets' colours, an ink silhouette, rectangles and pixels only, 2a3151 at alpha 90 the one
// translucent colour (the ground shade of the standing props). The gateways, the wall seams, the bridge decks
// and the three fingerposts are pinned (with Okayama's keep landing, #521: two more sprites, the steps in the keep's
// base and the bridge's open north-west corner), and okayama-bank-rock (the pond rim's own stones) is left as it was.
// check_generators.py already rebuilds the PNGs, so no rebuild test is added here.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_kansai_art.py');
    const ALL = {                           // key -> size in cells, from the tool's docstring
        'himeji-keep_0_0': [10, 8], 'himeji-turret_0_0': [3, 4], 'himeji-gate_0_0': [6, 4],
        'himeji-bridge_0_0': [2, 4], 'himeji-kokoen-gate_0_0': [4, 3], 'himeji-wall_0_0': [1, 2],
        'himeji-kokoen-wall-v_0_0': [1, 1], 'himeji-kokoen-wall-v-top_0_0': [1, 1],
        'himeji-kokoen-wall-v-end_0_0': [1, 2], 'kansai-fingerpost_0_0': [1, 2],
        'okayama-keep_0_0': [8, 7], 'okayama-bridge_0_0': [2, 4], 'okayama-bank-rock_0_0': [2, 2],
        'okayama-landing_0_0': [5, 1], 'okayama-landing-steps_0_0': [2, 1],
        'okayama-crane_0_0': [1, 2], 'okayama-momotaro_0_0': [2, 3], 'okayama-bizen-stall_0_0': [3, 3],
        'okayama-mound_0_0': [5, 4], 'okayama-fingerpost_0_0': [1, 2],
        'nara-daibutsuden_0_0': [12, 8], 'nara-nandaimon_0_0': [6, 4], 'nara-kasuga-torii_0_0': [4, 4],
        'nara-deer-bow_0_0': [1, 1], 'nara-senbei-stall_0_0': [2, 2], 'nara-stone-lantern_0_0': [1, 2],
        'nara-fingerpost_0_0': [1, 2],
    };
    const FLAT = ['himeji-bridge_0_0', 'okayama-bridge_0_0', 'okayama-bank-rock_0_0', 'okayama-landing_0_0', 'okayama-landing-steps_0_0'];
    const SHADED = ['okayama-crane_0_0', 'nara-deer-bow_0_0', 'okayama-bizen-stall_0_0', 'nara-senbei-stall_0_0'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const cache = new Map();
    const load = (key) => {
        if (!cache.has(key)) cache.set(key, png.decode(fs.readFileSync(path.join(SPR, `${key}.png`))));
        return cache.get(key);
    };
    // the half-size pixel (x, y) as colour + alpha
    const px = (img, x, y) => { const i = (2 * y * img.width + 2 * x) * 4; return hex(img.data, i) + img.data[i + 3]; };
    const alpha = (img, x, y) => img.data[(2 * y * img.width + 2 * x) * 4 + 3];

    let sheetColours = null;                // every opaque colour of the GuttyKreum sheets (not the previews)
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

    test('kansai art: the 27 keep their sizes and anchors, pixel-doubled, alpha 0 or 255 but the props\' shade (#425, #521)', () => {
        const meta = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8')).spriteMetadata;
        for (const [key, [cw, ch]] of Object.entries(ALL)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            const want = { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h };
            if (FLAT.includes(key)) want.depthBias = -200;
            assert.deepStrictEqual(meta[key], want, key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
                const a = data[at(x, y) + 3];
                if (a === 0 || a === 255) continue;
                assert.ok(SHADED.includes(key) && a === 90 && hex(data, at(x, y)) === '2a3151',
                    `${key}: (${x},${y}) is ${hex(data, at(x, y))} at alpha ${a}`);
            }
        }
    });

    test('kansai art: the 27 use sheet colours only, none on half, nothing lit (#425, #521)', () => {
        const known = sheets();
        for (const [key, [cw]] of Object.entries(ALL)) {
            const { data } = load(key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                if (data[i + 3] !== 255) continue;
                opaque++;
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
            }
            assert.ok(counts.size <= (cw === 1 ? 16 : 24), `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) {
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                assert.ok(n * 2 <= opaque, `${key}: ${c} covers ${n} of ${opaque} pixels`);
            }
            for (const c of ['f6dc8c', 'f2c66a', 'f9c22e', '000000']) assert.ok(!counts.has(c), `${key}: ${c}`);
            assert.ok((counts.get('f3d890') || 0) < opaque * 0.03, `${key}: f3d890 on ${counts.get('f3d890')} of ${opaque}`);
        }
    });

    test('kansai art: the 27 are edged in ink (#425, #521)', () => {
        for (const key of Object.keys(ALL)) {
            const { width: w, height: h, data } = load(key);
            const clear = (x, y) => data[(y * w + x) * 4 + 3] === 0;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const i = (y * w + x) * 4;
                if (clear(x, y) || data[i + 3] === 90) continue;
                const edge = [[2, 0], [-2, 0], [0, 2], [0, -2]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < w && ny < h && clear(nx, ny);
                });
                if (edge) assert.strictEqual(hex(data, i), '0a1627', `${key}: (${x / 2},${y / 2}) is on the silhouette`);
            }
        }
    });

    test('kansai art: the gateways stay clear and the decks are whole (#425, #521)', () => {
        const clearBox = (key, x0, y0, x1, y1) => {
            const img = load(key);
            for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
                assert.strictEqual(alpha(img, x, y), 0, `${key}: the way through at (${x},${y}) is clear`);
            }
        };
        clearBox('himeji-gate_0_0', 76, 66, 115, 127);
        clearBox('himeji-kokoen-gate_0_0', 36, 52, 91, 95);
        clearBox('nara-nandaimon_0_0', 72, 66, 119, 127);
        clearBox('nara-kasuga-torii_0_0', 32, 32, 95, 127);
        // Himeji's gate spans two cells with one dark opening and one stone sill.
        const himeji = load('himeji-keep_0_0');
        for (let x = 176; x <= 208; x++) assert.strictEqual(px(himeji, x, 236), '2c2d51255', `open gate at ${x}`);
        for (const x of [176, 208]) assert.strictEqual(px(himeji, x, 252), 'a4b0b5255', `stone sill at ${x}`);
        for (const x of [163, 219]) assert.strictEqual(px(himeji, x, 236), '71412a255', `timber post at ${x}`);
        for (const x of [159, 224]) assert.ok(['bcc7cc', 'a4b0b5', 'd1e2eb'].includes(px(himeji, x, 236).slice(0, 6)), `stone outside the gate at ${x}`);
        // the keep's steps under its door, and the bridge's north cell open to the quay (#521)
        const keep = load('okayama-keep_0_0'), bridge = load('okayama-bridge_0_0');
        for (let x = 120; x <= 135; x++) assert.strictEqual(px(keep, x, 197), 'fafcfd255', `the keep's top step at ${x}`);
        assert.notStrictEqual(px(keep, 128, 199), '0a1627255', 'the keep\'s steps are inked over');
        for (let x = 0; x <= 4; x++) assert.strictEqual(alpha(bridge, x, 10), 255, `the bridge's north-west corner at ${x} is not deck`);
        assert.strictEqual(px(bridge, 3, 50), '575f79255', 'the bridge\'s west girder is gone below its north cell');
        for (const key of ['himeji-bridge_0_0', 'okayama-bridge_0_0']) {
            const img = load(key);
            for (let y = 2; y <= 125; y++) for (let x = 3; x <= 60; x++) {
                assert.strictEqual(alpha(img, x, y), 255, `${key}: the deck at (${x},${y}) is opaque`);
            }
        }
    });

    test('kansai art: the walls tile without seams and the Koko-en gate joins the earthen wall (#425)', () => {
        const wall = load('himeji-wall_0_0');
        for (const x of [0, 31]) for (let y = 1; y <= 62; y++) {
            assert.strictEqual(alpha(wall, x, y), 255, `himeji-wall's column ${x} at y ${y} is opaque`);
            assert.notStrictEqual(px(wall, x, y), '0a1627255', `himeji-wall's column ${x} at y ${y} is not inked`);
        }
        const v = load('himeji-kokoen-wall-v_0_0'), top = load('himeji-kokoen-wall-v-top_0_0');
        const end = load('himeji-kokoen-wall-v-end_0_0');
        for (let x = 8; x <= 23; x++) for (const y of [0, 31]) {
            assert.strictEqual(alpha(v, x, y), 255, `the v piece's row ${y} at x ${x} is opaque`);
        }
        for (let x = 0; x < 32; x++) {
            for (let y = 8; y <= 31; y++) assert.strictEqual(px(top, x, y), px(v, x, y), `top (${x},${y}) is v's`);
            for (let y = 0; y <= 7; y++) assert.strictEqual(px(end, x, y), px(v, x, y), `end (${x},${y}) is v's`);
        }
        const gate = load('himeji-kokoen-gate_0_0'), earthen = load('sendai-earthen-wall_0_0');
        const cols = [];
        for (let x = 0; x <= 20; x++) cols.push(x);
        for (let x = 107; x <= 127; x++) cols.push(x);
        const rows = [];
        for (let y = 44; y <= 57; y++) rows.push(y);
        for (let y = 88; y <= 95; y++) rows.push(y);
        for (const y of rows) for (const x of cols) {
            assert.strictEqual(px(gate, x, y), px(earthen, x % 32, y - 32), `gate (${x},${y}) and the earthen wall (${x % 32},${y - 32})`);
        }
    });

    test('kansai art: the three fingerposts are one drawing and the bank rock is the pond rim\'s (#425)', () => {
        const a = load('kansai-fingerpost_0_0').data;
        for (const key of ['okayama-fingerpost_0_0', 'nara-fingerpost_0_0']) assert.ok(a.equals(load(key).data), key);
        const crypto = require('crypto');
        assert.strictEqual(crypto.createHash('sha1').update(load('okayama-bank-rock_0_0').data).digest('hex'),
            '5dfa62113198d93de511455a3ad64b2e2591c1a6');
    });

    test('kansai art: the tool draws with rectangles and pixels only (#425)', () => {
        const lines = fs.readFileSync(TOOL, 'utf8').split('\n');
        const start = lines.findIndex((l) => l.startsWith('def pebble('));
        const end = lines.findIndex((l, i) => i > start && /^def /.test(l));
        assert.ok(start >= 0 && end > start, 'def pebble');
        lines.forEach((l, i) => {      // pebble draws the pond rim's own stones, left as they were
            if (i >= start && i < end) return;
            for (const call of ['.polygon(', '.ellipse(', '.arc(', '.pieslice(', '.chord(', '.line(', '.rounded_rectangle(',
                'ImageFilter', 'ImageChops']) {
                assert.ok(!l.includes(call) || /^from PIL import/.test(l), `line ${i + 1} calls ${call}`);
            }
            assert.ok(!(/\bimport\b/.test(l) && l.includes('generate_hokuriku_art')), `line ${i + 1} imports generate_hokuriku_art`);
        });
    });
};
