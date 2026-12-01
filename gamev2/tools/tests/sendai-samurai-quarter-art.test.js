// Issue #333 (part 3 of #288): the 17 Samurai quarter pieces of tools/generate_sendai_town_art.py (the gate, the
// board fence family, the two houses and the store, the well, the propped pine, the kabuto stand, the andon lamp
// and the three stepping stones) are drawn in the GuttyKreum house look (docs/generators-and-checks.md):
// pixel-doubled, only the sheets' colours, an ink silhouette, nothing lit, roofs hipped and seen from above,
// rectangles and pixels only. Their manifest rows (PIECES) are unchanged. That the tool still draws every
// committed PNG it owns is sendai-town-art.test.js's last test.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_sendai_town_art.py');
    const FENCE = 'sendai-board-fence';
    const QUARTER = {                       // key -> size in cells
        'sendai-samurai-gate_0_0': [4, 3], [`${FENCE}_0_0`]: [1, 2], [`${FENCE}-corner-e_0_0`]: [1, 3],
        [`${FENCE}-corner-w_0_0`]: [1, 3], [`${FENCE}-v_0_0`]: [1, 3], [`${FENCE}-end_0_0`]: [1, 3],
        [`${FENCE}-wicket_0_0`]: [1, 2], 'sendai-samurai-house-a_0_0': [5, 4], 'sendai-samurai-house-b_0_0': [4, 4],
        'sendai-samurai-store_0_0': [3, 3], 'sendai-well_0_0': [1, 2], 'sendai-propped-pine_0_0': [3, 3],
        'sendai-kabuto-stand_0_0': [2, 3], 'sendai-andon-lamp-post_0_0': [1, 2],
        'sendai-stepping-stone-a_0_0': [1, 1], 'sendai-stepping-stone-b_0_0': [1, 1], 'sendai-stepping-stone-c_0_0': [1, 1],
    };
    const STONES = ['a', 'b', 'c'].map((v) => `sendai-stepping-stone-${v}_0_0`);
    const TALL = ['corner-e', 'corner-w', 'v', 'end'].map((k) => `${FENCE}-${k}_0_0`);
    const BUILDERS = ['block', 'pix', 'lacquer_boards', 'cut_stone', 'hip_cells', 'copper_roof', 'thatch_roof',
        'shingle_pent', 'mon', 'gold_band', 'lq_post', 'taper', 'samurai_gate', 'fence', 'paper_screen', 'engawa',
        'entry', 'shoe_stone', 'samurai_house', 'well', 'pine_bough', 'propped_pine', 'kabuto_stand', 'andon_lamp',
        'samurai_store', 'stepping_stone'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));
    const drawn = (key) => {                // the sprite at 32px a cell: px(x, y) is [hex, alpha]
        const { width, height, data } = load(key);
        const w = width / 2, h = height / 2;
        const px = (x, y) => { const i = (y * 2 * width + x * 2) * 4; return [hex(data, i), data[i + 3]]; };
        return { w, h, px };
    };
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

    test('sendai town art: the 17 Samurai quarter pieces keep their sizes, pixel-doubled, alpha 0 or 255 but the pine\'s shade (#333)', () => {
        for (const [key, [cw, ch]] of Object.entries(QUARTER)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
                const a = data[at(x, y) + 3];
                if (a === 0 || a === 255) continue;
                assert.ok(key === 'sendai-propped-pine_0_0' && a === 90 && hex(data, at(x, y)) === '2a3151', `${key}: (${x},${y}) is half clear`);
            }
        }
    });

    test.slow('sendai town art: the Samurai quarter uses sheet colours only, 16 a small piece and 24 a large one, nothing lit (#333)', () => {
        const known = sheets();
        for (const [key, [cw, ch]] of Object.entries(QUARTER)) {
            const { n, opaque } = counts(key);
            assert.ok(n.size <= (cw === 1 ? 16 : 24), `${key}: ${n.size} colours (${cw}x${ch})`);
            for (const [c, k] of n) {
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                assert.ok(k * 2 <= opaque, `${key}: ${c} covers ${k} of ${opaque} pixels`);
            }
            for (const bad of ['f6dc8c', 'f2c66a', 'f9c22e', '2b373c', '000000']) assert.ok(!n.has(bad), `${key}: ${bad}`);
            assert.ok((n.get('f3d890') || 0) < opaque * 0.03, `${key}: f3d890 on ${n.get('f3d890')} of ${opaque}`);
        }
        assert.ok(counts('sendai-andon-lamp-post_0_0').n.has('c6a663'), 'the andon lamp is dim gold');
    });

    test('sendai town art: the Samurai quarter is edged in ink but where a fence run carries on (#333)', () => {
        for (const key of Object.keys(QUARTER)) {
            if (STONES.includes(key)) continue;          // flat stones laid on gravel: a shadow, no ink
            const { w, h, px } = drawn(key);
            const open = TALL.includes(key) ? (key.includes('-v_') ? [17, 48] : [17]) : [];
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && px(x, y)[1] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (px(x, y)[1] !== 255 || open.includes(y)) continue;
                if (![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) continue;
                assert.strictEqual(px(x, y)[0], '0a1627', `${key}: (${x},${y}) is on the silhouette`);
            }
        }
    });

    test('sendai town art: the board fence pieces join one another (#333)', () => {
        const f = drawn(`${FENCE}_0_0`), v = drawn(`${FENCE}-v_0_0`);
        const same = (a, ax, ay, b, bx, by, w, h, what) => {
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                assert.deepStrictEqual(a.px(ax + x, ay + y), b.px(bx + x, by + y), `${what}: (${x},${y})`);
            }
        };
        same(drawn(`${FENCE}-corner-e_0_0`), 0, 48, f, 0, 16, 14, 48, '-corner-e against the straight piece');
        same(drawn(`${FENCE}-corner-w_0_0`), 16, 48, f, 16, 16, 16, 48, '-corner-w against the straight piece');
        same(f, 0, 0, f, 16, 0, 16, 64, 'the straight piece tiles');
        same(v, 0, 17, v, 0, 33, 32, 16, '-v stacks');
        for (const k of ['end', 'corner-e', 'corner-w']) same(drawn(`${FENCE}-${k}_0_0`), 0, 16, v, 0, 16, 32, 31, `-${k} against -v`);
        for (const key of TALL) {
            const p = drawn(key);
            for (let x = 0; x < 32; x++) assert.strictEqual(p.px(x, 16)[1], 0, `${key}: row 16 at ${x}`);
        }
        for (let x = 0; x < 32; x++) assert.strictEqual(v.px(x, 49)[1], 0, `-v: row 49 at ${x}`);
    });

    test('sendai town art: the Samurai quarter builders draw with rectangles and pixels only (#333)', () => {
        const src = fs.readFileSync(TOOL, 'utf8').split('\n');
        for (const name of BUILDERS) {
            const start = src.findIndex((l) => l.startsWith(`def ${name}(`));
            assert.ok(start >= 0, `def ${name}`);
            const end = src.findIndex((l, i) => i > start && /^(def |[A-Z_]+ = |# ==)/.test(l));
            const body = src.slice(start, end < 0 ? undefined : end).join('\n');
            for (const call of ['.polygon(', '.ellipse(', '.arc(', '.pieslice(', '.chord(', '.line(', 'grounded(']) {
                assert.ok(!body.includes(call), `${name} calls ${call}`);
            }
        }
    });

    test('sendai town art: PIECES still gives the Samurai quarter its sizes, doors, solid, walk-through and glow spots (#333)', () => {
        const run = spawnSync('python3', ['-c', [
            'import json, sys',
            'try:',
            '    from PIL import Image',
            'except ImportError:',
            '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_sendai_town_art as s',
            'rows = {k: {"size": list(size), **{f: m.get(f) for f in ("door", "solid", "walk", "lit", "layer")}}',
            '        for k, _fn, size, dist, m, _desc in s.PIECES if dist == s.SQ}',
            'print(json.dumps({"pillow": True, "rows": rows}))'].join('\n')], { cwd: GV2, encoding: 'utf8',
            timeout: 180000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        if (!out.pillow) return;            // no Pillow here: check_generators.py lists the art tools as skip too
        const W = '#f6dc8c', G = '#f0d98c';
        const rows = (w, r0, r1) => { const o = []; for (let r = r0; r <= r1; r++) for (let c = 0; c < w; c++) o.push([c, r]); return o; };
        const row = (size, m = {}) => ({ size, door: null, solid: null, walk: null, lit: null, layer: null, ...m });
        const stone = row([1, 1], { walk: [[0, 0]], layer: 'flat' });
        const want = {
            'sendai-samurai-gate_0_0': row([4, 3], { solid: [[0, 2], [3, 2]], walk: [[1, 2], [2, 2]] }),
            [`${FENCE}_0_0`]: row([1, 2], { solid: [[0, 1]] }),
            [`${FENCE}-corner-e_0_0`]: row([1, 3], { solid: [[0, 2]] }),
            [`${FENCE}-corner-w_0_0`]: row([1, 3], { solid: [[0, 2]] }),
            [`${FENCE}-v_0_0`]: row([1, 3], { solid: [[0, 2]] }),
            [`${FENCE}-end_0_0`]: row([1, 3], { solid: [[0, 2]] }),
            [`${FENCE}-wicket_0_0`]: row([1, 2], { walk: [[0, 1]] }),
            'sendai-samurai-house-a_0_0': row([5, 4], { door: [[2, 3]], solid: rows(5, 2, 3), lit: [[0.6, 2.9, W, 0.9], [2.25, 2.75, W, 0.5]] }),
            'sendai-samurai-house-b_0_0': row([4, 4], { door: [[1, 3]], solid: rows(4, 2, 3), lit: [[1.35, 2.85, W, 0.5], [2.75, 3.0, W, 0.9]] }),
            'sendai-samurai-store_0_0': row([3, 3], { door: [[1, 2]], solid: rows(3, 1, 2) }),
            'sendai-well_0_0': row([1, 2], { solid: [[0, 1]] }),
            'sendai-propped-pine_0_0': row([3, 3], { solid: [[0, 2], [2, 2]], walk: [[1, 2]] }),
            'sendai-kabuto-stand_0_0': row([2, 3], { solid: rows(2, 2, 2), lit: [[1.0, 1.6, G, 1.1, 0.4]] }),
            'sendai-andon-lamp-post_0_0': row([1, 2], { solid: [[0, 1]] }),
            'sendai-stepping-stone-a_0_0': stone, 'sendai-stepping-stone-b_0_0': stone, 'sendai-stepping-stone-c_0_0': stone,
        };
        assert.deepStrictEqual(out.rows, want);
    });
};
