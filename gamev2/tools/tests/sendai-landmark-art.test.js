// Issue #324 (part 1 of #288): five sprites of tools/generate_sendai_art.py (the kiln house, Masamune, the
// samurai gate, the earthen wall and the casks) are drawn in the GuttyKreum house look
// (docs/generators-and-checks.md): pixel-doubled, only the sheets' colours, an ink silhouette, rectangles and
// pixels only, 2a3151 at alpha 90 the one translucent colour (the casks' ground shade). The wall's courses
// (coping, plaster, footing) are shared with the gate's wings and with Himeji's Koko-en pieces, so the seams
// are pinned too. check_generators.py already rebuilds the PNGs, so no rebuild test is added here.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_sendai_art.py');
    const FIVE = {                          // key -> size in cells
        'sendai-kiln_0_0': [5, 6], 'sendai-masamune_0_0': [3, 4], 'sendai-gate_0_0': [4, 3],
        'sendai-earthen-wall_0_0': [1, 2], 'sendai-barrels_0_0': [2, 2],
    };
    const SMALL = ['sendai-earthen-wall_0_0', 'sendai-barrels_0_0'];     // 16 colours at most
    const BUILDERS = ['masamune', 'coping', 'plaster', 'footing', 'earthen_wall', 'gate', 'hip_roof', 'eave', 'ridge',
        'brickwork', 'arch', 'arched_pane', 'disc', 'cast', 'oval', 'modelled', 'kiln', 'cask', 'barrels'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));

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

    test('sendai landmark art: the five keep their sizes and anchors, pixel-doubled, alpha 0 or 255 but the casks\' shade (#324)', () => {
        const meta = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8')).spriteMetadata;
        for (const [key, [cw, ch]] of Object.entries(FIVE)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            assert.deepStrictEqual(meta[key], { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }, key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
                const a = data[at(x, y) + 3];
                if (a === 0 || a === 255) continue;
                assert.ok(key === 'sendai-barrels_0_0' && a === 90 && hex(data, at(x, y)) === '2a3151',
                    `${key}: (${x},${y}) is ${hex(data, at(x, y))} at alpha ${a}`);
            }
        }
    });

    test.slow('sendai landmark art: the five use sheet colours only, none on half, no lit window (#324)', () => {
        const known = sheets();
        for (const key of Object.keys(FIVE)) {
            const { data } = load(key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                if (data[i + 3] !== 255) continue;
                opaque++;
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
            }
            assert.ok(counts.size <= (SMALL.includes(key) ? 16 : 24), `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) {
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                assert.ok(n * 2 <= opaque, `${key}: ${c} covers ${n} of ${opaque} pixels`);
            }
            for (const c of ['f6dc8c', 'f2c66a', 'f9c22e', '2b373c', '000000']) assert.ok(!counts.has(c), `${key}: ${c}`);
            assert.ok((counts.get('f3d890') || 0) < opaque * 0.03, `${key}: f3d890 on ${counts.get('f3d890')} of ${opaque}`);
        }
    });

    test('sendai landmark art: the five are edged in ink (#324)', () => {
        for (const key of Object.keys(FIVE)) {
            const { width: w, height: h, data } = load(key);
            const clear = (x, y) => data[(y * w + x) * 4 + 3] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const i = (y * w + x) * 4;
                if (clear(x, y) || data[i + 3] === 90) continue;
                const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
                    const nx = x + dx, ny = y + dy;
                    return nx >= 0 && ny >= 0 && nx < w && ny < h && clear(nx, ny);
                });
                if (edge) assert.strictEqual(hex(data, i), '0a1627', `${key}: (${x},${y}) is on the silhouette`);
            }
        }
    });

    test('sendai landmark art: the gate\'s wings join the wall and its gateway stays clear (#324)', () => {
        const wall = load('sendai-earthen-wall_0_0'), gate = load('sendai-gate_0_0');
        const px = (img, x, y) => hex(img.data, (2 * y * img.width + 2 * x) * 4) + img.data[(2 * y * img.width + 2 * x) * 4 + 3];
        const cols = [];
        for (let x = 0; x <= 17; x++) cols.push(x);
        for (let x = 110; x <= 127; x++) cols.push(x);
        const rows = [];
        for (let y = 11; y <= 25; y++) rows.push(y);
        for (let y = 56; y <= 63; y++) rows.push(y);
        for (const y of rows) for (const x of cols) {
            assert.strictEqual(px(gate, x, y + 32), px(wall, x % 32, y), `gate (${x},${y + 32}) and wall (${x % 32},${y})`);
        }
        const commonest = (img, y, xs) => {
            const n = new Map();
            for (const x of xs) n.set(px(img, x, y), (n.get(px(img, x, y)) || 0) + 1);
            return [...n].sort((a, b) => b[1] - a[1])[0][0];
        };
        for (let y = 26; y <= 55; y++) {
            assert.strictEqual(commonest(gate, y + 32, cols), commonest(wall, y, cols.map((x) => x % 32)), `the earth's row ${y}`);
        }
        const a = (img, x, y) => img.data[(y * img.width + x) * 4 + 3];
        for (const x of [0, 63]) for (let y = 22; y <= 127; y++) {
            assert.strictEqual(a(wall, x, y), 255, `the wall's column ${x} at y ${y} is opaque`);
            if (y >= 52 && y <= 111) assert.notStrictEqual(hex(wall.data, (y * wall.width + x) * 4), '0a1627', `the wall's column ${x} at y ${y} is not inked`);
        }
        for (let y = 100; y <= 191; y++) for (let x = 78; x <= 177; x++) {
            assert.strictEqual(a(gate, x, y), 0, `the gateway at (${x},${y}) is clear`);
        }
    });

    test('sendai landmark art: the builders draw with rectangles, pixels and whole numbers only (#324)', () => {
        const src = fs.readFileSync(TOOL, 'utf8').split('\n');
        for (const name of BUILDERS) {
            const start = src.findIndex((l) => l.startsWith(`def ${name}(`));
            assert.ok(start >= 0, `def ${name}`);
            const end = src.findIndex((l, i) => i > start && /^(def |[A-Z_, ]+ = |# --)/.test(l));
            const body = src.slice(start, end < 0 ? undefined : end).join('\n');
            for (const call of ['.polygon(', '.ellipse(', '.arc(', '.pieslice(', '.chord(', '.line(', 'shade(im', 'round(', 'tiles(']) {
                assert.ok(!body.includes(call), `${name} calls ${call}`);
            }
            assert.ok(!/math\.(?!isqrt)/.test(body), `${name} uses math other than isqrt`);
        }
    });
};
