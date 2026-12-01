// Issue #345 (part 3 of #339, under #288): the six Matsushima bay pieces of tools/generate_sendai_town_art.py
// (Godaido on its islet, the red bridge and its head, the cruise booth, the oyster shack and the bay lamp) are
// drawn in the GuttyKreum house look (docs/generators-and-checks.md): pixel-doubled, only the sheets' colours,
// an ink silhouette, dark glass, gold only as the pack's dim c6a663, rectangles and pixels only. Godaido's roof
// is the pack's tile; the bridge pieces stay flat and tile east-west. Their manifest rows (PIECES) are unchanged.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_sendai_town_art.py');
    const PIECES = {                        // key -> size in cells
        'sendai-godaido_0_0': [4, 4], 'sendai-red-bridge_0_0': [2, 1], 'sendai-red-bridge-head_0_0': [1, 1],
        'sendai-cruise-booth_0_0': [3, 3], 'sendai-oyster-shack_0_0': [4, 3], 'sendai-bay-lamp-post_0_0': [1, 2],
    };
    const BIG = ['sendai-godaido_0_0', 'sendai-cruise-booth_0_0', 'sendai-oyster-shack_0_0'];
    const LAMP = 'sendai-bay-lamp-post_0_0';
    const BRIDGE = ['sendai-red-bridge_0_0', 'sendai-red-bridge-head_0_0'];
    const BUILDERS = ['godaido', 'red_bridge', 'red_bridge_head', 'cruise_booth', 'oyster', 'oyster_shack', 'bay_lamp',
        'mb_crag', 'mb_surf', 'mb_pine', 'mb_ashlar', 'mb_post', 'mb_rail', 'mb_deck', 'mb_span', 'mb_disc',
        'mb_float', 'mb_step'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));
    const counts = (key) => {
        const { data } = load(key);
        const n = new Map();
        let opaque = 0;
        for (let i = 0; i < data.length; i += 4) {
            if (data[i + 3] !== 255) continue;
            opaque++;
            n.set(hex(data, i), (n.get(hex(data, i)) || 0) + 1);
        }
        return { n, opaque };
    };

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

    test('sendai bay art: the six bay pieces keep their sizes, pixel-doubled, alpha 0 or 255 but the lamp\'s shade (#345)', () => {
        for (const [key, [cw, ch]] of Object.entries(PIECES)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
                const a = data[at(x, y) + 3];
                if (a === 0 || a === 255) continue;
                assert.ok(key === LAMP && a === 90 && hex(data, at(x, y)) === '2a3151', `${key}: (${x},${y}) is half clear`);
            }
        }
    });

    test.slow('sendai bay art: the six use sheet colours only, 24 a building and 16 the bridge or the lamp, none on half (#345)', () => {
        const known = sheets();
        for (const key of Object.keys(PIECES)) {
            const { n, opaque } = counts(key);
            assert.ok(n.size <= (BIG.includes(key) ? 24 : 16), `${key}: ${n.size} colours`);
            for (const [c, k] of n) {
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                assert.ok(k * 2 <= opaque, `${key}: ${c} covers ${k} of ${opaque} pixels`);
            }
            for (const bad of ['f6dc8c', 'f2c66a', 'f9c22e', '2b373c', '000000', 'ffffff']) assert.ok(!n.has(bad), `${key}: ${bad}`);
            assert.ok((n.get('f3d890') || 0) < opaque * 0.03, `${key}: f3d890 on ${n.get('f3d890')} of ${opaque}`);
        }
    });

    test('sendai bay art: the six are edged in ink but Godaido\'s foam, and the bridge runs to both ends (#345)', () => {
        for (const key of Object.keys(PIECES)) {
            const { width: w, height: h, data } = load(key);
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[(y * w + x) * 4 + 3] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (data[(y * w + x) * 4 + 3] !== 255 || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) continue;
                const c = hex(data, (y * w + x) * 4);
                if (key === 'sendai-godaido_0_0' && c === '8ec2fa') continue;
                assert.strictEqual(c, '0a1627', `${key}: (${x},${y}) is on the silhouette and ${c}`);
            }
            if (BRIDGE.includes(key)) {
                for (const x of [0, w - 1]) assert.strictEqual(data[(32 * w + x) * 4 + 3], 255, `${key}: clear at (${x},32)`);
            }
        }
    });

    test('sendai bay art: dark glass with its glare, dim gold, and the pack\'s tile on Godaido (#345)', () => {
        for (const [key, g] of [['sendai-cruise-booth_0_0', 1500], ['sendai-oyster-shack_0_0', 500]]) {
            const { n } = counts(key);
            assert.ok((n.get('2c2d51') || 0) >= g, `${key}: 2c2d51 on ${n.get('2c2d51')}`);
            for (const c of ['4b6396', '2a3151', 'c6a663']) assert.ok(n.has(c), `${key}: no ${c}`);
        }
        assert.ok((counts(LAMP).n.get('c6a663') || 0) >= 100, 'the lamp is dim gold');
        const god = counts('sendai-godaido_0_0').n;
        for (const c of ['172459', '434857', '395050', '2e4040']) assert.ok(god.has(c), `godaido: no ${c}`);
    });

    test('sendai bay art: the bay builders draw with rectangles, pixels and whole numbers only (#345)', () => {
        const src = fs.readFileSync(TOOL, 'utf8').split('\n');
        for (const name of BUILDERS) {
            const start = src.findIndex((l) => l.startsWith(`def ${name}(`));
            assert.ok(start >= 0, `def ${name}`);
            const end = src.findIndex((l, i) => i > start && /^(def |[A-Z_]+ = |# ==)/.test(l));
            const body = src.slice(start, end < 0 ? undefined : end).join('\n');
            for (const call of ['.polygon(', '.ellipse(', '.arc(', '.pieslice(', '.chord(', '.line(', 'blob(', 'puff(', 'grounded(', 'round(', 'math.']) {
                assert.ok(!body.includes(call), `${name} calls ${call}`);
            }
            assert.ok(!/(^|[^_\w])roof\(/m.test(body), `${name} calls roof()`);
        }
    });

    const py = (lines, args = []) => {      // runs a snippet in gamev2/ with tools/ on the path; null without Pillow
        const run = spawnSync('python3', ['-c', lines.join('\n'), ...args], { cwd: GV2, encoding: 'utf8',
            timeout: 180000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        return out.pillow ? out : null;     // no Pillow here: check_generators.py lists the art tools as skip too
    };

    test('sendai bay art: PIECES still gives the six their size, door, solid, walk, layer, halo and glow (#345)', () => {
        const out = py(['import json, sys', 'try:', '    from PIL import Image', 'except ImportError:',
            '    print(json.dumps({"pillow": False})); sys.exit(0)', 'import generate_sendai_town_art as s',
            'keys = json.loads(sys.argv[1])',
            'rows = {k: {"size": list(size), "door": m.get("door"), "solid": m.get("solid"), "walk": m.get("walk"),',
            '            "layer": m.get("layer"), "halo": s.halo(k), "glow": s.glow_spots(m)}',
            '        for k, _fn, size, _dist, m, _desc in s.PIECES if k in keys}',
            'print(json.dumps({"pillow": True, "rows": rows}))'], [JSON.stringify(Object.keys(PIECES))]);
        if (!out) return;
        const W = 0xf6dc8c;
        const rows = (w, r0, r1) => { const o = []; for (let r = r0; r <= r1; r++) for (let c = 0; c < w; c++) o.push([c, r]); return o; };
        const none = { door: null, solid: null, walk: null, layer: null, halo: false, glow: [] };
        const want = {
            'sendai-godaido_0_0': { ...none, size: [4, 4], solid: rows(4, 2, 3) },
            'sendai-red-bridge_0_0': { ...none, size: [2, 1], walk: [[0, 0], [1, 0]], layer: 'flat' },
            'sendai-red-bridge-head_0_0': { ...none, size: [1, 1], walk: [[0, 0]], layer: 'flat' },
            'sendai-cruise-booth_0_0': { ...none, size: [3, 3], solid: rows(3, 1, 2),
                glow: [{ x: 1.0, y: 1.8, r: 1.0, color: W, a: 0.5 }, { x: 1.5, y: 0.3, r: 1.2, color: 0xbfd4ff, a: 0.3 }] },
            'sendai-oyster-shack_0_0': { ...none, size: [4, 3], door: [[3, 2]], solid: rows(4, 1, 2),
                glow: [{ x: 1.5, y: 1.9, r: 1.2, color: W, a: 0.5 }, { x: 0.9, y: 2.25, r: 0.8, color: 0xf0903a, a: 0.6 },
                    { x: 3.3, y: 2.0, r: 0.5, color: W, a: 0.5 }] },
            [LAMP]: { ...none, size: [1, 2], solid: [[0, 1]], halo: true },
        };
        assert.deepStrictEqual(out.rows, want);
    });
};
