// Fukuoka's ramen shop, mentaiko shop, neon bar and motsunabe house in the house look (#354, part of #291):
// tools/generate_fukuoka_town_art.py. None of them is placed in a room yet.
module.exports = ({ test, assert, fs, path, GV2, require }) => {
    const png = require('./png');
    const { spawnSync } = require('child_process');
    const read = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
    const hex = (data, p) => data.readUIntBE(p, 3).toString(16).padStart(6, '0');
    let pack = null;
    const packColours = () => {          // every colour in the GuttyKreum sheets
        if (pack) return pack;
        pack = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const f = path.join(dir, e.name);
            if (e.isDirectory()) walk(f);
            else if (e.name.endsWith('.png')) {
                const { data } = png.decode(fs.readFileSync(f));
                for (let p = 0; p < data.length; p += 4) if (data[p + 3]) pack.add(hex(data, p));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return pack;
    };
    const SHOPS = { 'fukuoka-ramen-shop_0_0': [192, 256], 'fukuoka-mentaiko-shop_0_0': [192, 192],
        'fukuoka-neon-bar_0_0': [384, 256], 'fukuoka-motsunabe-shop_0_0': [256, 256] };
    // how many px of a colour, in the cell [cx, cy] (64 px a cell in the file) or in rows y0..y1
    const count = ({ width, data }, c, { cell, y0 = 0, y1 = Infinity } = {}) => {
        let n = 0;
        for (let p = 0; p < data.length; p += 4) {
            const x = (p / 4) % width, y = Math.floor(p / 4 / width);
            if (cell && (Math.floor(x / 64) !== cell[0] || Math.floor(y / 64) !== cell[1])) continue;
            if (y < y0 || y > y1 || !data[p + 3]) continue;
            if (hex(data, p) === c) n++;
        }
        return n;
    };

    test('Fukuoka\'s food and night shops are in pack colours only, alpha 0 or 255, at most 24 colours (#354)', () => {
        const colours = packColours();
        for (const [key, size] of Object.entries(SHOPS)) {
            const { width, height, data } = read(key);
            assert.deepStrictEqual([width, height], size, key);
            const seen = new Map();
            let opaque = 0;
            for (let p = 0; p < data.length; p += 4) {
                assert.ok(data[p + 3] === 0 || data[p + 3] === 255, `${key}: a half-clear pixel`);
                if (!data[p + 3]) continue;
                const c = hex(data, p);
                assert.ok(colours.has(c) && !['ffffff', '000000', '2b373c'].includes(c), `${key}: ${c} is not a pack colour`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
            }
            assert.ok(seen.size <= 24, `${key}: ${seen.size} colours`);
            for (const [c, n] of seen) assert.ok(n < opaque / 2, `${key}: ${c} is on half the pixels`);
        }
    });

    test('Fukuoka\'s food and night shops have a navy outline all round (#354)', () => {
        for (const key of Object.keys(SHOPS)) {
            const { width, height, data } = read(key);
            const clear = (x, y) => x < 0 || y < 0 || x >= width || y >= height || !data[(y * width + x) * 4 + 3];
            for (let y = 0; y < height; y++) {
                for (let x = 0; x < width; x++) {
                    if (clear(x, y)) continue;
                    if (clear(x - 1, y) || clear(x + 1, y) || clear(x, y - 1) || clear(x, y + 1)) {
                        assert.strictEqual(hex(data, (y * width + x) * 4), '172459', `${key}: (${x}, ${y}) is an edge that is not navy`);
                    }
                }
            }
        }
    });

    test('Fukuoka\'s ramen, mentaiko and motsunabe doors are dark glass (#354)', () => {
        for (const [key, cell] of [['fukuoka-ramen-shop_0_0', [2, 3]], ['fukuoka-mentaiko-shop_0_0', [2, 2]],
            ['fukuoka-motsunabe-shop_0_0', [2, 3]]]) {
            const n = count(read(key), '2c2d51', { cell });
            assert.ok(n > 800, `${key}: the door cell [${cell}] has ${n} px of dark glass`);
        }
    });

    test('Fukuoka\'s neon bar: the tubes are pink, blue, green and orange, never gold; gold is the ramen shop\'s lamps (#354)', () => {
        const bar = read('fukuoka-neon-bar_0_0');
        const top = { y1: 127 };
        for (const c of ['c6a663', 'f3d890']) assert.strictEqual(count(bar, c, top), 0, `gold ${c} on the bar's boards`);
        for (const c of ['ff9b92', '7db9fa', '93c297', 'f6a583']) {
            const n = count(bar, c, top);
            assert.ok(n > 300, `the bar's boards have ${n} px of ${c}`);
        }
        const pink = count(bar, 'ff9b92', { cell: [1, 3] });
        assert.ok(pink > 200, `the bar's door cell has ${pink} px of pink neon`);
        assert.strictEqual(count(bar, '2c2d51', { cell: [1, 3] }), 0, 'the bar\'s padded door is not glass');
        const lamps = count(read('fukuoka-ramen-shop_0_0'), 'c6a663');
        assert.ok(lamps > 300, `the ramen shop has ${lamps} px of lamp gold`);
    });

    test('Fukuoka\'s food and night shops are drawn in rectangles and pixels only (#354)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'generate_fukuoka_town_art.py'), 'utf8');
        const a = src.indexOf('# ---- the house look (#354)'), z = src.indexOf('def leaded(');
        const n = src.indexOf('def neon('), c = src.indexOf('def cocktail(');
        assert.ok(a > 0 && a < n && n < c && c < z, 'the #354 section is where it was');
        const body = src.slice(a, n) + src.slice(c, z);
        for (const bad of ['.ellipse(', '.polygon(', '.arc(', '.pieslice(', '.chord(', '.line(', 'puff(', 'kana(', 'round(', 'math.']) {
            assert.ok(!body.includes(bad), `the #354 section calls ${bad}`);
        }
    });

    test('Fukuoka\'s food and night shops keep their size, door and solid, with the neon\'s glow spots (#354)', () => {
        const run = spawnSync('python3', ['-c', ['import json, sys', 'try:', '    from PIL import Image',
            'except ImportError:', '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_fukuoka_town_art as f', 'keys = json.loads(sys.argv[1])',
            'rows = {k: {"size": list(size), "door": m.get("door"), "solid": m.get("solid"), "lit": m.get("lit")}',
            '        for k, _fn, size, _dist, m, _desc in f.PIECES if k in keys}',
            'print(json.dumps({"pillow": True, "rows": rows}))'].join('\n'), JSON.stringify(Object.keys(SHOPS))],
        { cwd: GV2, encoding: 'utf8', timeout: 180000,
            env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        if (!out.pillow) return;            // no Pillow here: check_generators.py lists the art tools as skip too
        const WARM = 0xf6dc8c, GOLD = 0xffd24a, RED = 0xd16b56, PINK = 0xff5fa8, CYAN = 0x5fe6f0, COAL = 0xf0903a, GREEN = 0x7cf08a;
        const rows = (w, r0, r1) => { const o = []; for (let r = r0; r <= r1; r++) for (let c = 0; c < w; c++) o.push([c, r]); return o; };
        assert.deepStrictEqual(out.rows, {
            'fukuoka-ramen-shop_0_0': { size: [3, 4], door: [[2, 3]], solid: rows(3, 2, 3),
                lit: [[0.8, 3.2, WARM, 0.9], [2.4, 3.45, WARM, 0.7, 0.5], [1.7, 3.1, GOLD, 0.5, 0.6], [1.3, 1.6, RED, 1.2, 0.3]] },
            'fukuoka-mentaiko-shop_0_0': { size: [3, 3], door: [[2, 2]], solid: rows(3, 1, 2),
                lit: [[1.0, 2.1, WARM, 1.1, 0.8], [2.4, 2.35, 0xd8f4ff, 0.6, 0.4], [1.5, 1.1, 0xffe8e0, 1.1, 0.3]] },
            'fukuoka-neon-bar_0_0': { size: [6, 4], door: [[1, 3]], solid: rows(6, 2, 3),
                lit: [[0.7, 0.9, PINK, 0.8, 0.7], [0.7, 1.55, CYAN, 0.6, 0.6], [2.2, 0.65, COAL, 1.1, 0.7],
                    [2.2, 1.6, RED, 0.9, 0.35], [3.7, 1.2, GREEN, 0.9, 0.7], [5.1, 0.65, COAL, 0.8, 0.6],
                    [5.1, 1.45, CYAN, 1.1, 0.7], [1.5, 3.35, PINK, 0.8, 0.7], [4.45, 3.05, CYAN, 0.5, 0.6],
                    [3.5, 3.3, 0xb98cff, 0.6, 0.5], [5.4, 3.3, GREEN, 0.4, 0.5],
                    [0.97, 3.1, WARM, 0.4], [2.97, 3.1, WARM, 0.4], [3.97, 3.1, WARM, 0.4],
                    [1.0, 2.47, PINK, 0.9, 0.3], [3.0, 2.47, GREEN, 0.9, 0.3], [5.2, 2.47, CYAN, 0.9, 0.3]] },
            'fukuoka-motsunabe-shop_0_0': { size: [4, 4], door: [[2, 3]], solid: rows(4, 2, 3),
                lit: [[1.05, 3.25, WARM, 1.1, 0.75], [2.5, 3.45, WARM, 0.7, 0.75], [3.4, 3.3, RED, 0.8, 0.8], [1.5, 2.15, GOLD, 1.2, 0.3]] },
        });
    });
};
