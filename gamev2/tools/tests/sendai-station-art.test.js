// Issue #336 (part 4 of #288): Sendai's station front, pedestrian deck, arcade and tanabata pieces of
// tools/generate_sendai_town_art.py are drawn in the GuttyKreum house look: pixel-doubled, only the sheets' colours
// (at most 24, none on half the sprite), an ink silhouette, dark glass in place of lit yellow, rectangles and
// pixels only. Their one translucent colour is the ground shade 2a3151, except the arcade roof, whose panes stay
// nearly clear so the floor shows under it. The deck pieces still join each other and the station's rail, and
// the sizes, doors, solid cells and glow spots the manifest gives for them are the ones they had.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_sendai_town_art.py');
    const W = '#f6dc8c';
    const rows = (w, r0, r1) => { const out = []; for (let r = r0; r <= r1; r++) for (let c = 0; c < w; c++) out.push([c, r]); return out; };
    // key -> size in cells and the META the manifest is built from (door, solid, walk, lit)
    const PIECES = {
        'sendai-station-front_0_0': [[9, 5], { door: [[3, 4], [4, 4], [5, 4]], solid: rows(9, 2, 4),
            lit: [[0.7, 4.2, W, 0.8], [1.65, 4.2, W, 0.8], [2.6, 4.2, W, 0.8], [6.5, 4.2, W, 0.8], [7.45, 4.2, W, 0.8],
                [8.4, 4.2, W, 0.8], [4.5, 3.7, '#f9c22e', 1.3, 0.6], [4.5, 2.15, '#fff0c0', 2.0, 0.9],
                [3.6, 2.2, '#7fa6ff', 1.0, 0.5], [5.4, 2.2, '#ffb040', 1.0, 0.5]] }],
        'sendai-deck-span_0_0': [[3, 3], { solid: [[1, 2]], walk: [[0, 2], [2, 2]], lit: [[0.45, 1.6, W, 0.7], [2.55, 1.6, W, 0.7]] }],
        'sendai-deck-span-v_0_0': [[1, 3], { walk: [[0, 2]] }],
        'sendai-deck-end-e_0_0': [[1, 3], { solid: [[0, 2]] }],
        'sendai-deck-end-w_0_0': [[1, 3], { solid: [[0, 2]] }],
        'sendai-deck-end-s_0_0': [[1, 3], { solid: [[0, 2]] }],
        'sendai-deck-stair-e_0_0': [[3, 3], { solid: rows(3, 2, 2) }],
        'sendai-deck-stair-w_0_0': [[3, 3], { solid: rows(3, 2, 2) }],
        'sendai-tanabata-a_0_0': [[1, 3], { solid: [[0, 2]], lit: [[0.56, 0.5, '#ff8fc0', 0.7, 0.4]] }],
        'sendai-tanabata-b_0_0': [[3, 3], { solid: [[1, 2]], lit: [[0.69, 0.62, '#8fc4ff', 0.7, 0.4], [2.31, 0.66, '#9fe6a0', 0.7, 0.4]] }],
        'sendai-arcade-gate_0_0': [[4, 5], { solid: [[0, 4], [3, 4]], walk: [[1, 4], [2, 4]],
            lit: [[2.0, 1.85, '#ffd24a', 1.6, 0.7], [2.0, 2.75, '#ff8fc0', 0.7, 0.4], [2.0, 0.8, '#bfd4ff', 1.4, 0.35]] }],
        'sendai-arcade-roof_0_0': [[4, 4], { solid: [[0, 3], [3, 3]], walk: [[1, 3], [2, 3]],
            lit: [[1.0, 2.5, W, 1.0, 0.35], [3.0, 2.5, W, 1.0, 0.35]] }],
        'sendai-kokeshi-shop_0_0': [[3, 3], { door: [[2, 2]], solid: rows(3, 1, 2), lit: [[0.8, 2.0, W, 1.0], [1.5, 0.75, '#ff8a6a', 1.2, 0.3]] }],
        'sendai-sasakama-shop_0_0': [[3, 3], { door: [[2, 2]], solid: rows(3, 1, 2), lit: [[1.0, 2.4, '#f0903a', 0.9, 0.55], [2.35, 2.3, W, 0.7]] }],
    };
    const KEYS = Object.keys(PIECES);
    const DECK = KEYS.filter((k) => k.startsWith('sendai-deck-'));
    const ROOF = 'sendai-arcade-roof_0_0';
    const BUILDERS = ['station_front', 'deck_span', 'deck_end', 'deck_span_v', 'deck_end_s', 'deck_stair', 'tanabata',
        'arcade_gate', 'arcade_roof', 'kokeshi_shop', 'sasakama_shop'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const cache = {};
    const load = (key) => cache[key] || (cache[key] = png.decode(fs.readFileSync(path.join(SPR, `${key}.png`))));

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

    test('sendai station art: the fourteen pieces keep their sizes and are pixel-doubled (#336)', () => {
        for (const [key, [[cw, ch]]] of Object.entries(PIECES)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
            }
        }
    });

    test('sendai station art: the fourteen use sheet colours only, at most 24, none on half, nothing lit (#336)', () => {
        const known = sheets();
        for (const key of KEYS) {
            const { data } = load(key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                if (data[i + 3] !== 255) continue;
                opaque++;
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
            }
            assert.ok(counts.size <= 24, `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) {
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                assert.ok(n * 2 <= opaque, `${key}: ${c} covers ${n} of ${opaque} pixels`);
            }
            for (const bad of ['000000', '2b373c', 'f6dc8c', 'f2c66a', 'f9c22e']) assert.ok(!counts.has(bad), `${key}: ${bad}`);
            assert.ok((counts.get('f3d890') || 0) < opaque * 0.03, `${key}: f3d890 on ${counts.get('f3d890')} of ${opaque}`);
        }
    });

    test('sendai station art: only the ground shade is translucent, and the arcade roof\'s panes (#336)', () => {
        for (const key of KEYS) {
            const { data } = load(key);
            const allowed = key === ROOF ? ['bbe9ff@70', '7db9fa@95', 'fafcfd@130']
                : DECK.includes(key) ? ['2a3151@140', '2a3151@90']
                    : key.startsWith('sendai-tanabata') ? ['2a3151@90'] : [];
            for (let i = 0; i < data.length; i += 4) {
                const a = data[i + 3];
                if (a === 0 || a === 255) continue;
                const c = `${hex(data, i)}@${a}`;
                assert.ok(allowed.includes(c), `${key}: ${c} at pixel ${i / 4}`);
            }
        }
    });

    test('sendai station art: the fourteen are edged in ink, the canvas edge aside (#336)', () => {
        for (const key of KEYS) {
            const { width: w, height: h, data } = load(key);
            const a = (x, y) => data[(y * w + x) * 4 + 3];
            const shade = (x, y) => a(x, y) === 0 || (key !== ROOF && a(x, y) < 255);
            const out = (x, y) => x >= 0 && y >= 0 && x < w && y < h && shade(x, y);
            const top = {};                 // the arcade roof: its topmost opaque pixel of each column is where the next joins
            if (key === ROOF) {
                for (let x = 12; x < 244; x++) for (let y = 0; y < h; y++) if (a(x, y) === 255) { top[x] = y; break; }
            }
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (a(x, y) !== 255 || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => out(x + dx, y + dy))) continue;
                if (key === ROOF && (top[x] === y || top[x] === y - 1)) continue;
                const c = hex(data, (y * w + x) * 4);
                assert.strictEqual(c, '0a1627', `${key}: (${x},${y}) is on the silhouette and ${c}`);
            }
        }
    });

    test('sendai station art: the deck pieces join each other and the station\'s rail (#336)', () => {
        const half = (key) => {             // the half-size grid the tool draws on
            const { width: w, data } = load(key);
            return (x, y) => data.readUInt32BE((2 * y * w + 2 * x) * 4);
        };
        const span = half('sendai-deck-span_0_0');
        const same = (key, f, xs, ys, g = span, gx = (x) => x) => {
            for (const y of ys) for (const x of xs) assert.strictEqual(f(x, y), g(gx(x), y), `${key}: (${x},${y}) does not join`);
        };
        const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
        for (const y of [...range(4, 7), ...range(34, 46)]) for (let x = 8; x < 96; x++) {
            assert.strictEqual(span(x, y), span(x - 8, y), `span: (${x},${y}) does not repeat every 8px`);
        }
        const st = half('sendai-station-front_0_0');
        for (let y = 98; y <= 110; y++) for (let x = 0; x < 288; x++) {
            assert.strictEqual(st(x, y), span(x % 96, y - 64), `station: (${x},${y}) is not the deck's rail and slab`);
        }
        same('end-e', half('sendai-deck-end-e_0_0'), range(0, 19), range(4, 46));
        same('end-w', half('sendai-deck-end-w_0_0'), range(12, 31), range(4, 46));
        const landing = [...range(4, 18), ...range(23, 46)];
        same('stair-e', half('sendai-deck-stair-e_0_0'), range(0, 14), landing);
        same('stair-w', half('sendai-deck-stair-w_0_0'), range(81, 95), landing);
        same('end-s', half('sendai-deck-end-s_0_0'), range(0, 31), range(34, 46));
        same('span-v', half('sendai-deck-span-v_0_0'), range(0, 31), range(0, 25), half('sendai-deck-end-s_0_0'));
    });

    test('sendai station art: the eleven builders and the sa_ helpers draw with rectangles and pixels only (#336)', () => {
        const src = fs.readFileSync(TOOL, 'utf8').split('\n');
        const names = [...BUILDERS, ...src.filter((l) => l.startsWith('def sa_')).map((l) => l.slice(4, l.indexOf('(')))];
        assert.ok(names.length > BUILDERS.length, 'the sa_ helpers are there');
        for (const name of names) {
            const start = src.findIndex((l) => l.startsWith(`def ${name}(`));
            assert.ok(start >= 0, `def ${name}`);
            const end = src.findIndex((l, i) => i > start && /^(def |[A-Za-z_]+ = |# )/.test(l));
            const body = src.slice(start, end < 0 ? undefined : end).join('\n');
            for (const call of ['.line(', '.polygon(', '.ellipse(', '.arc(', '.chord(', '.pieslice(', 'round(', 'puff(', 'grounded(']) {
                assert.ok(!body.includes(call), `${name} calls ${call}`);
            }
        }
    });

    test('sendai station art: generate_sendai_town_art.py draws the committed fourteen and keeps their map data (#336)', () => {
        const snippet = [
            'import json, sys',
            'try:',
            '    from PIL import Image',
            'except ImportError:',
            '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_sendai_town_art as t',
            'keys = json.loads(sys.argv[1])',
            'differ, sizes = [], {}',
            'for key in keys:',
            '    im = t.SPRITES[key]()',
            '    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)',
            '    if im.tobytes() != Image.open("assets/sprites/%s.png" % key).convert("RGBA").tobytes():',
            '        differ.append(key)',
            'for key, _fn, size, _district, _m, _desc in t.PIECES:',
            '    if key in keys:',
            '        sizes[key] = list(size)',
            'meta = {k: {f: t.META[k][f] for f in ("door", "solid", "walk", "lit") if f in t.META[k]} for k in keys}',
            'print(json.dumps({"pillow": True, "differ": differ, "sizes": sizes, "meta": meta}))',
        ].join('\n');
        const run = spawnSync('python3', ['-c', snippet, JSON.stringify(KEYS)], { cwd: GV2, encoding: 'utf8',
            timeout: 120000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        if (!out.pillow) return;            // no Pillow here: check_generators.py lists the art tools as skip too
        assert.deepStrictEqual(out.differ, [], 'the committed PNGs are what the tool draws');
        for (const [key, [size, meta]] of Object.entries(PIECES)) {
            assert.deepStrictEqual(out.sizes[key], size, `${key}: size`);
            assert.deepStrictEqual(out.meta[key], meta, `${key}: door, solid, walk and lit`);
        }
    });
};
