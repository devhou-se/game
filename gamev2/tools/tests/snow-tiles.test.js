// Issue #357 (part of #285): the Hokkaido snow tiles that tools/make_snow_tiles.py writes are exact colour
// swaps of the pack tiles they come from, into the GuttyKreum sheets' colours (house_look's `snow` ramp):
// the source's form, alpha, texture and ink are kept, flat centres stay flat, the shrubs get one dithered
// crescent, and the fringe families (generate_hokkaido.SNOW_FRINGE) and the derived Sapporo and Asahikawa
// paving still join the snow ground.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));
    const ROLES = ['center', 'edge-n', 'edge-s', 'edge-e', 'edge-w', 'corner-ne', 'corner-nw', 'corner-se', 'corner-sw'];
    const ROLE_TABLE = (dst, src, table) => ROLES.map((r) => [`${dst}_${r}`, `${src}_${r}`, table]);
    // (written, source, swap table): the table in the design's Context
    const PAIRS = [
        ...ROLE_TABLE('snow-autotile', 'grass-autotile', 'snow'),
        ...ROLE_TABLE('ice-pond-autotile', 'pond-autotile', 'ice'),
        ['tree-3-top-snow_0_0', 'tree-3-top_0_0', 'pine'],
        ['tree-3-base-shadow-snow_0_0', 'tree-3-base-shadow_0_0', 'shadow'],
        ['shrub-large-circle-snow_0_0', 'shrub-large-circle_0_0', 'shrub'],
        ['shrub-small-circle-snow_0_0', 'shrub-small-circle_0_0', 'shrub'],
    ];
    const SHRUBS = new Set(['shrub-large-circle-snow_0_0', 'shrub-small-circle-snow_0_0']);
    const NEW = new Set(['a0bbc2', 'bfd2db', 'bcd3de', 'd1e2eb', 'ecfaff', 'fafcfd', '949bb2']);
    const FRINGED = ['dirt-snow-autotile', 'gravel-snow-autotile'];
    // the colours of a tile's drawn pixels, with counts
    const colours = ({ data }) => {
        const n = new Map();
        for (let i = 0; i < data.length; i += 4) if (data[i + 3]) n.set(hex(data, i), (n.get(hex(data, i)) || 0) + 1);
        return n;
    };

    // every opaque colour of the GuttyKreum sheets (the previews are screenshots, not the art);
    // the same walker as house-look.test.js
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

    test('snow tiles: the 22 keep their source\'s size, metadata, alpha and 2x2 pixels (#357)', () => {
        assert.strictEqual(PAIRS.length, 22);
        for (const [dst, src] of PAIRS) {
            const a = load(dst), b = load(src);
            assert.deepStrictEqual([a.width, a.height], [b.width, b.height], dst);
            assert.deepStrictEqual(cfg.spriteMetadata[dst], cfg.spriteMetadata[src], dst);
            assert.strictEqual(cfg.tileNames[dst], dst);
            for (let i = 3; i < a.data.length; i += 4) assert.strictEqual(a.data[i], b.data[i], `${dst}: alpha at ${(i - 3) / 4}`);
            const at = (x, y) => (y * a.width + x) * 4;
            for (let y = 0; y < a.height; y += 2) for (let x = 0; x < a.width; x += 2) {
                const c = a.data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => a.data.readUInt32BE(at(x + dx, y + dy)) === c), `${dst}: (${x},${y}) is not a 2x2 block`);
            }
        }
    });

    test('snow tiles: an exact swap into the sheets\' colours, the ink kept (#357)', () => {
        const sheet = sheets();
        for (const key of [...PAIRS.map(([d]) => d), ...FRINGED.flatMap((f) => ROLES.map((r) => `${f}_${r}`))]) {
            for (const c of colours(load(key)).keys()) assert.ok(sheet.has(c), `${key}: ${c} is in no sheet`);
        }
        const maps = {};
        for (const [dst, src, table] of PAIRS) {
            const a = load(dst).data, b = load(src).data;
            for (let i = 0; i < a.length; i += 4) {
                if (!b[i + 3]) continue;
                const from = hex(b, i), to = hex(a, i);
                if (from !== to) assert.ok(NEW.has(to), `${dst}: ${from} became ${to}, not a snow tone`);
                if (from === '080d16' || from === '1f1f3b') assert.strictEqual(to, from, `${dst}: ink lost`);
                if (SHRUBS.has(dst)) continue;
                const m = (maps[table] = maps[table] || {});
                assert.ok(!(from in m) || m[from] === to, `${table}: ${from} maps to ${m[from]} and ${to}`);
                m[from] = to;
            }
        }
    });

    test('snow tiles: flat where the pack is flat, never on an object (#357)', () => {
        assert.deepStrictEqual([...colours(load('snow-autotile_center')).keys()], ['ecfaff']);
        assert.deepStrictEqual([...colours(load('ice-pond-autotile_center')).keys()], ['bcd3de']);
        for (const key of ['tree-3-top-snow_0_0', ...SHRUBS]) {
            const n = colours(load(key)), total = [...n.values()].reduce((s, v) => s + v, 0);
            for (const [c, v] of n) assert.ok(v * 2 < total, `${key}: ${c} covers ${v} of ${total}`);
        }
        for (const key of SHRUBS) {
            const a = load(key).data, b = load(key.replace('-snow', '')).data, cap = new Set();
            for (let i = 0; i < a.length; i += 4) if (b[i + 3] && hex(b, i) === '83af6f') cap.add(hex(a, i));
            assert.deepStrictEqual([...cap].sort(), ['d1e2eb', 'fafcfd'], key);
        }
    });

    test('snow tiles: the dirt and gravel fringes and the derived paving join the snow ground (#357)', () => {
        const snow = hex(load('snow-autotile_center').data, 0);
        for (const fam of FRINGED) {
            for (const r of ROLES) {
                const n = colours(load(`${fam}_${r}`));
                for (const c of ['83af6f', '508582', '425faa']) assert.ok(!n.has(c), `${fam}_${r} still holds ${c}`);
            }
            const line = (key, pick) => {
                const im = load(`${fam}_${key}`), out = [];
                for (let k = 0; k < im.width; k++) {
                    const [x, y] = pick(k, im.width, im.height);
                    out.push(hex(im.data, (y * im.width + x) * 4));
                }
                return out;
            };
            for (const [key, pick] of [['edge-n', (k) => [k, 0]], ['edge-s', (k, w, h) => [k, h - 1]], ['edge-w', (k) => [0, k]]]) {
                assert.ok(line(key, pick).every((c) => c === snow), `${fam}_${key}'s outer line is not the snow ground`);
            }
            const east = line('edge-e', (k, w) => [w - 1, k]), count = {};
            east.forEach((c) => { count[c] = (count[c] || 0) + 1; });
            assert.strictEqual(Object.keys(count).sort((p, q) => count[q] - count[p])[0], snow, `${fam}_edge-e`);
        }
        for (const key of ['heiwa-paving-autotile_edge-n', 'ramen-alley-autotile_edge-s', 'snow-path-autotile_edge-n']) {
            assert.ok(colours(load(key)).has(snow), `${key} does not meet the snow ground (rerun the art tools in order)`);
        }
        const src = fs.readFileSync(path.join(GV2, 'tools', 'generate_hokkaido.py'), 'utf8');
        for (const v of ['(0xec, 0xfa, 0xff)', '(0xbf, 0xd2, 0xdb)', '(0xa0, 0xbb, 0xc2)']) assert.ok(src.includes(v), `SNOW_FRINGE lacks ${v}`);
    });
};
