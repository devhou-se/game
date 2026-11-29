// Issue #426 (part 2 of #296): the Dotonbori pieces of tools/generate_osaka_art.py are drawn in the GuttyKreum
// house look (docs/generators-and-checks.md): pixel-doubled, only the sheets' colours and none of the old lit yellows, an ink silhouette, dark glass in every front and door cell, neon as
// tubes in ramp colours rather than gold, rails and rope that join tile to tile, and rectangles and pixels only.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_osaka_art.py');
    // key (osaka-<key>_0_0) -> [size in cells, colour ceiling]
    const PIECES = {
        'crab-restaurant': [[4, 5], 32], 'okonomiyaki-front': [[3, 4], 32], 'gyoza-izakaya': [[4, 5], 32],
        'dragon-ramen': [[4, 5], 32], 'boat-pier': [[3, 3], 24], 'neon-lanterns': [[1, 3], 16],
        'canal-rail': [[1, 1], 16], 'canal-rail-post': [[1, 1], 16], 'queue-rope': [[1, 1], 16],
        'menu-board': [[1, 1], 16], 'takoyaki-stand': [[4, 4], 32],
        'sprinter-billboard': [[6, 6], 40], 'sign-tower-a': [[3, 7], 40], 'sign-tower-b': [[4, 6], 40],
        'boat-landing': [[3, 2], 24], 'river-boat': [[4, 2], 24], 'quay-wall': [[1, 1], 16],
        'quay-wall-drain': [[1, 1], 16],
    };
    const GROUND = ['boat-landing', 'quay-wall', 'quay-wall-drain'];
    const RAILS = ['canal-rail', 'canal-rail-post'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const cache = {};
    const load = (key) => cache[key] || (cache[key] = png.decode(fs.readFileSync(path.join(SPR, `osaka-${key}_0_0.png`))));
    const counts = (key, box) => {
        const { width: w, height: h, data } = load(key);
        const [x0, y0, x1, y1] = box || [0, 0, w - 1, h - 1];
        const c = new Map();
        let opaque = 0;
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
            const i = (y * w + x) * 4;
            if (!data[i + 3]) continue;
            opaque++;
            c.set(hex(data, i), (c.get(hex(data, i)) || 0) + 1);
        }
        return { c, opaque };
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

    test('osaka dotonbori art: the 22 pieces keep their sizes and are pixel-doubled, alpha 0 or 255 (#296)', () => {
        for (const [key, [[cw, ch]]] of Object.entries(PIECES)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
                assert.ok([0, 255].includes(data[at(x, y) + 3]), `${key}: (${x},${y}) is half clear`);
            }
        }
    });

    test('osaka dotonbori art: sheet colours only, within their ceilings, none on half, no lit yellow (#296)', () => {
        const known = sheets();
        for (const [key, [, ceiling]] of Object.entries(PIECES)) {
            const { c, opaque } = counts(key);
            assert.ok(c.size <= ceiling, `${key}: ${c.size} colours, more than ${ceiling}`);
            for (const [col, n] of c) {
                assert.ok(known.has(col), `${key}: ${col} is in no GuttyKreum sheet`);
                assert.ok(n * 2 < opaque, `${key}: ${col} covers ${n} of ${opaque} pixels`);
            }
            for (const no of ['ffffff', '000000', 'f6dc8c', 'f2c66a', 'f9c22e']) assert.ok(!c.has(no), `${key}: ${no}`);
            assert.ok((c.get('f3d890') || 0) < opaque * 0.03, `${key}: f3d890 on ${c.get('f3d890')} of ${opaque}`);
        }
    });

    test('osaka dotonbori art: the standing pieces are edged in ink (#296)', () => {
        for (const key of Object.keys(PIECES).filter((k) => !GROUND.includes(k) && !RAILS.includes(k))) {
            const { width: w, height: h, data } = load(key);
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[(y * w + x) * 4 + 3] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (!data[(y * w + x) * 4 + 3] || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) continue;
                assert.strictEqual(hex(data, (y * w + x) * 4), '0a1627', `${key}: (${x},${y}) is on the silhouette`);
            }
        }
    });

    test('osaka dotonbori art: the fronts have dark glass, more of it than lit gold, and in every door cell (#296)', () => {
        const fronts = ['crab-restaurant', 'okonomiyaki-front', 'gyoza-izakaya', 'dragon-ramen', 'takoyaki-stand',
            'sprinter-billboard', 'sign-tower-a', 'sign-tower-b', 'boat-pier'];
        for (const key of fronts) {
            const { c } = counts(key);
            assert.ok(c.has('2c2d51') && c.has('4b6396'), `${key}: no dark glass with its glare`);
            assert.ok(c.get('2c2d51') > (c.get('f3d890') || 0), `${key}: more lit gold than glass`);
        }
        const doors = { 'crab-restaurant': [1, 4], 'gyoza-izakaya': [1, 4], 'dragon-ramen': [1, 4],
            'okonomiyaki-front': [1, 3], 'sprinter-billboard': [2, 5], 'sign-tower-a': [1, 6], 'sign-tower-b': [1, 5] };
        for (const [key, [cx, cy]] of Object.entries(doors)) {
            const { c } = counts(key, [cx * 64, cy * 64, cx * 64 + 63, cy * 64 + 63]);
            assert.ok(c.has('2c2d51'), `${key}: no glass in the door cell [${cx}, ${cy}]`);
        }
    });

    test('osaka dotonbori art: neon is tubes in ramp colours, not gold (#296)', () => {
        for (const [key, box] of [['sprinter-billboard', [0, 6, 383, 246]], ['neon-lanterns', null]]) {
            const { c } = counts(key, box);
            const tubes = ['ff9b92', '7db9fa', '93c297', 'f6a583'].filter((t) => c.has(t));
            assert.ok(tubes.length >= 2, `${key}: tubes ${tubes}`);
            for (const t of tubes) assert.ok(c.get(t) > (c.get('f3d890') || 0), `${key}: ${t} under the gold`);
        }
    });

    test('osaka dotonbori art: the rails and the queue rope join tile to tile (#296)', () => {
        const edges = (key) => {
            const { width: w, height: h, data } = load(key);
            const col = (x) => [...Array(h).keys()].filter((y) => data[(y * w + x) * 4 + 3]).join(',');
            return [col(0), col(w - 1)];
        };
        for (const key of ['canal-rail', 'canal-rail-post', 'queue-rope']) {
            const [first, last] = edges(key);
            assert.strictEqual(first, last, `${key}: its west and east columns do not meet`);
        }
        assert.strictEqual(edges('canal-rail')[0], edges('canal-rail-post')[0], 'the rail and the post do not meet');
    });

    test('osaka dotonbori art: the builders draw with rectangles and pixels only (#296)', () => {
        const src = fs.readFileSync(TOOL, 'utf8').split('\n');
        const at = (line, from = 0) => {
            const i = src.findIndex((l, k) => k >= from && (l === line || l.startsWith(`${line} (`)));
            assert.ok(i >= 0, line);
            return i;
        };
        const fn = (name) => {
            const start = src.findIndex((l) => l.startsWith(`def ${name}(`));
            assert.ok(start >= 0, `def ${name}`);
            const end = src.findIndex((l, i) => i > start && /^(def |[A-Z_]+ = |# ==)/.test(l));
            return [start, end];
        };
        const db = at('# Dotonbori'), ground = at('# Ground families', db);
        const [sk0, sk1] = fn('skewer');
        const redrawn = at('# Dotonbori, redrawn'), shinsekai = at('# Shinsekai, redrawn', redrawn);
        const parts = [src.slice(db, sk0), src.slice(sk1, ground), src.slice(redrawn, shinsekai)];
        const body = parts.flat().join('\n');
        for (const call of ['.polygon(', '.ellipse(', '.arc(', '.pieslice(', '.chord(', '.line(', 'math.sin', 'math.cos',
            'math.hypot', 'math.radians']) {
            assert.ok(!body.includes(call), `the Dotonbori builders call ${call}`);
        }
        for (const name of ['ball', 'tube', 'steam', 'chochin', 'person', 'doorway', 'lit_window', 'facade_tile',
            'pent_roof', 'stripes', 'bulbs', 'board', 'burst', 'walker', 'glass_door', 'star', 'glyphs', 'text',
            'kana', 'ctext', 'ckana']) {
            const re = new RegExp(`(^|[^\\w.])${name}\\(`, 'm');
            assert.ok(!re.test(body.replace(/^\s*def \w+\(.*$/gm, '')), `the Dotonbori builders call the old ${name}()`);
        }
    });
};
