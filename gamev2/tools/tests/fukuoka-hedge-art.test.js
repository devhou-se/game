// Issue #349 (part 2 of #323): Fukuoka's ten sasanqua hedge pieces of tools/generate_fukuoka_town_art.py are
// drawn in the GuttyKreum house look: leafy clumps in the pack's tree colours, pale green to teal, blue and
// purple, a navy outline. A length is the same clumps every cell and a piece is cut out of the lengths it
// joins, so every open edge is the length's own and the outline neither crosses a seam nor breaks at one.
// check_generators.py rebuilds the PNGs (ART_TOOLS), so there is no rebuild test here.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_fukuoka_town_art.py');
    const CONN = {                          // key suffix -> the sides it joins
        '': 'ew', '-v': 'ns', '-corner-nw': 'es', '-corner-ne': 'ws', '-corner-sw': 'en', '-corner-se': 'wn',
        '-end-e': 'w', '-end-w': 'e', '-end-n': 's', '-end-s': 'n',
    };
    const KEYS = Object.keys(CONN).map((s) => `fukuoka-hedge${s}_0_0`);
    const conn = (key) => CONN[key.slice('fukuoka-hedge'.length, -'_0_0'.length)];
    const NAVY = '172459';
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));
    // a piece at half size, 32x32: null where clear, else the colour
    const half = (key) => {
        const { width: w, data } = load(key);
        return Array.from({ length: 32 }, (_, y) => Array.from({ length: 32 }, (_, x) => {
            const i = (2 * y * w + 2 * x) * 4;
            return data[i + 3] ? hex(data, i) : null;
        }));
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

    // in grid g (rows of colours or null), within the box, a drawn leaf pixel never touches clear, and every
    // navy pixel touches a leaf: the outline is whole and is only round the hedge
    const outlined = (g, x0, y0, x1, y1, what) => {
        const H = g.length, W = g[0].length;
        const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? undefined : g[y][x]);
        const N4 = [[1, 0], [-1, 0], [0, 1], [0, -1]];
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
            const c = g[y][x];
            if (c === null) continue;
            const near = N4.map(([dx, dy]) => at(x + dx, y + dy)).filter((v) => v !== undefined);
            if (c === NAVY) assert.ok(near.some((v) => v !== null && v !== NAVY), `${what}: navy at (${x},${y}) touches no leaf`);
            else assert.ok(!near.includes(null), `${what}: ${c} at (${x},${y}) touches clear with no outline`);
        }
    };

    test('fukuoka hedge: the ten pieces are 64x64, pixel-doubled, alpha 0 or 255 (#349)', () => {
        for (const key of KEYS) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [64, 64], key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
                assert.ok([0, 255].includes(data[at(x, y) + 3]), `${key}: (${x},${y}) is half clear`);
            }
        }
    });

    test('fukuoka hedge: sheet colours only, 8 to 16, none on half, green to purple, not the old greens (#349)', () => {
        const known = sheets();
        for (const key of KEYS) {
            const { data } = load(key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                if (!data[i + 3]) continue;
                opaque++;
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
            }
            assert.ok(counts.size >= 8 && counts.size <= 16, `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) {
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                assert.ok(n * 2 <= opaque, `${key}: ${c} covers ${n} of ${opaque} pixels`);
            }
            for (const c of ['83af6f', '508582', '425faa', '3c396d', NAVY]) assert.ok(counts.has(c), `${key}: no ${c}`);
            for (const c of ['3f6f4c', '5f9458', '2f5644', '213f38']) assert.ok(!counts.has(c), `${key}: the old green ${c}`);
        }
    });

    test('fukuoka hedge: open edges are the length\'s, closed ones clear, the outline whole across all 32 joins (#349)', () => {
        const g = Object.fromEntries(KEYS.map((k) => [k, half(k)]));
        const ew = g['fukuoka-hedge_0_0'], ns = g['fukuoka-hedge-v_0_0'];
        const col = (p, x) => p.map((r) => r[x]);
        const row = (p, y) => p[y].slice();
        const empty = (v) => v.every((c) => c === null);
        for (const key of KEYS) {
            const p = g[key], c = conn(key);
            const edges = { e: [col(p, 31), col(ew, 31)], w: [col(p, 0), col(ew, 0)], s: [row(p, 31), row(ns, 31)], n: [row(p, 0), row(ns, 0)] };
            for (const [side, [mine, length]] of Object.entries(edges)) {
                if (c.includes(side)) {
                    assert.deepStrictEqual(mine, length, `${key}: its ${side} edge is not the length's`);
                    assert.ok(!empty(mine), `${key}: its ${side} edge is open but empty`);
                } else assert.ok(empty(mine), `${key}: its closed ${side} edge is drawn`);
            }
            outlined(p, 0, 0, 31, 31, key);
        }
        const withSide = (s) => KEYS.filter((k) => conn(k).includes(s));
        let pairs = 0;
        for (const a of withSide('e')) for (const b of withSide('w')) {     // a west of b
            const pair = g[a].map((r, y) => r.concat(g[b][y]));
            outlined(pair, 26, 0, 37, 31, `${a} | ${b}`);
            pairs++;
        }
        for (const a of withSide('s')) for (const b of withSide('n')) {     // a north of b
            outlined(g[a].concat(g[b]), 0, 26, 31, 37, `${a} over ${b}`);
            pairs++;
        }
        assert.strictEqual(pairs, 32);
    });

    test('fukuoka hedge: the ten rows are as PIECES wrote them and the hedge is drawn without shapes (#349)', () => {
        const src = fs.readFileSync(TOOL, 'utf8');
        for (const key of KEYS) {
            const r = `('${key}', lambda: hedge('${conn(key)}'), (1, 1), DZ, dict(solid=[[0, 0]]),`;
            assert.ok(src.includes(r), `the row ${r} is gone`);
        }
        const body = (name) => {
            const a = src.indexOf(`\ndef ${name}(`);
            assert.ok(a >= 0, `no ${name}()`);
            const b = src.indexOf('\ndef ', a + 1), c = src.indexOf('\n# ====', a + 1);
            return src.slice(a, Math.min(...[b, c].filter((v) => v > 0)));
        };
        for (const name of ['hedge_clump', 'hedge']) {
            for (const bad of ['.polygon(', '.ellipse(', '.arc(', '.pieslice(', '.chord(', '.line(', '.point(', 'ImageDraw']) {
                assert.ok(!body(name).includes(bad), `${name}() uses ${bad}`);
            }
        }
    });
};
