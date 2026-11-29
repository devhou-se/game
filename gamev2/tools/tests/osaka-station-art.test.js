// Osaka's station front and wheel mall in the house look (#429, part of #296): tools/generate_osaka_art.py.
// Neither is placed in a room yet.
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
    const STATION = 'osaka-station-front_0_0', MALL = 'osaka-wheel-mall_0_0';
    // key -> [width, height] in the file, and at most how many colours
    const SPRITES = { [STATION]: [640, 384, 40], [MALL]: [320, 448, 32] };
    // how many px of a colour in the cell [cx, cy] (64 px a cell in the file), or in the whole sprite
    const count = ({ width, data }, c, cell) => {
        let n = 0;
        for (let p = 0; p < data.length; p += 4) {
            const x = (p / 4) % width, y = Math.floor(p / 4 / width);
            if (cell && (Math.floor(x / 64) !== cell[0] || Math.floor(y / 64) !== cell[1])) continue;
            if (data[p + 3] && hex(data, p) === c) n++;
        }
        return n;
    };

    test('Osaka\'s station front and wheel mall keep their size, drawn at half size, alpha 0 or 255 (#429)', () => {
        for (const [key, [w, h]] of Object.entries(SPRITES)) {
            const { width, height, data } = read(key);
            assert.deepStrictEqual([width, height], [w, h], key);
            for (let y = 0; y < height; y += 2) {
                for (let x = 0; x < width; x += 2) {
                    const p = (y * width + x) * 4;
                    assert.ok(data[p + 3] === 0 || data[p + 3] === 255, `${key}: (${x}, ${y}) is half clear`);
                    for (const [dx, dy] of [[1, 0], [0, 1], [1, 1]]) {
                        const q = ((y + dy) * width + x + dx) * 4;
                        assert.ok(data.readUInt32BE(p) === data.readUInt32BE(q), `${key}: the 2x2 block at (${x}, ${y}) is not one colour`);
                    }
                }
            }
        }
    });

    test('Osaka\'s station front and wheel mall are in pack colours only, few lamp highlights, capped colour counts (#429)', () => {
        const colours = packColours();
        for (const [key, [, , cap]] of Object.entries(SPRITES)) {
            const { data } = read(key);
            const seen = new Map();
            let opaque = 0;
            for (let p = 0; p < data.length; p += 4) {
                if (!data[p + 3]) continue;
                const c = hex(data, p);
                assert.ok(colours.has(c), `${key}: ${c} is not a pack colour`);
                assert.ok(!['ffffff', '000000', 'f6dc8c', 'f2c66a', 'f9c22e'].includes(c), `${key}: ${c} is not the look's`);
                seen.set(c, (seen.get(c) || 0) + 1);
                opaque++;
            }
            assert.ok(seen.size <= cap, `${key}: ${seen.size} colours`);
            for (const [c, n] of seen) assert.ok(n < opaque / 2, `${key}: ${c} is on half the pixels`);
            const bright = seen.get('f3d890') || 0;
            assert.ok(bright < opaque * 0.03, `${key}: ${bright} px of f3d890`);
        }
    });

    test('Osaka\'s station front and wheel mall have an ink outline all round, off the canvas edge (#429)', () => {
        for (const key of Object.keys(SPRITES)) {
            const { width, height, data } = read(key);
            const clear = (x, y) => !data[(y * width + x) * 4 + 3];
            const outside = new Uint8Array(width * height);
            const stack = [];
            for (let x = 0; x < width; x++) stack.push([x, 0], [x, height - 1]);
            for (let y = 0; y < height; y++) stack.push([0, y], [width - 1, y]);
            while (stack.length) {
                const [x, y] = stack.pop();
                if (x < 0 || y < 0 || x >= width || y >= height || outside[y * width + x] || !clear(x, y)) continue;
                outside[y * width + x] = 1;
                stack.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
            }
            const out = (x, y) => x < 0 || y < 0 || x >= width || y >= height || outside[y * width + x];
            for (let y = 0; y < height; y++) {
                for (let x = 0; x < width; x++) {
                    if (clear(x, y)) continue;
                    if (out(x - 1, y) || out(x + 1, y) || out(x, y - 1) || out(x, y + 1)) {
                        assert.strictEqual(hex(data, (y * width + x) * 4), '0a1627', `${key}: (${x}, ${y}) is an edge that is not ink`);
                    }
                }
            }
        }
    });

    test('Osaka\'s wheel mall: the wheel is open, with no ink inside its rim (#429)', () => {
        const { width, height, data } = read(MALL);
        let n = 0, clear = 0;
        for (let y = 0; y < height; y++) {
            for (let x = 0; x < width; x++) {
                if ((x - 160) ** 2 + (y - 136) ** 2 > 80 * 80) continue;
                const p = (y * width + x) * 4;
                n++;
                if (!data[p + 3]) clear++;
                else assert.notStrictEqual(hex(data, p), '0a1627', `ink inside the wheel at (${x}, ${y})`);
            }
        }
        assert.ok(clear > n / 3, `${clear} of ${n} px inside the wheel are clear`);
    });

    test('Osaka\'s station and wheel mall doors are dark glass (#429)', () => {
        for (const [key, cell] of [[STATION, [4, 5]], [STATION, [5, 5]], [MALL, [2, 6]]]) {
            const n = count(read(key), '2c2d51', cell);
            assert.ok(n > 800, `${key}: the door cell [${cell}] has ${n} px of dark glass`);
        }
        for (const key of Object.keys(SPRITES)) assert.ok(count(read(key), '4b6396') > 0, `${key}: no glare on its glass`);
    });

    test('Osaka\'s station front and wheel mall are drawn in rectangles and pixels only (#429)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'generate_osaka_art.py'), 'utf8');
        const a = src.indexOf('# ---- the house look (#429)'), z = src.indexOf('# ---- end of the house look (#429)');
        assert.ok(a > 0 && z > a, 'the #429 section is marked');
        const body = src.slice(a, z);
        assert.ok(body.includes('def station_front(') && body.includes('def wheel_mall('), 'both builders are in the #429 section');
        for (const bad of ['.ellipse(', '.polygon(', '.arc(', '.pieslice(', '.chord(', '.line(',
            'math.sin', 'math.cos', 'math.radians', 'math.hypot']) {
            assert.ok(!body.includes(bad), `the #429 section calls ${bad}`);
        }
        for (const old of ['bar', 'ball', 'tube', 'bulbs', 'board', 'lit_window', 'facade_tile', 'person', 'walker',
            'doorway', 'glass_door', 'star', 'text', 'ctext']) {
            assert.ok(!new RegExp(`(?<![\\w.])${old}\\(`).test(body), `the #429 section calls the old ${old}()`);
        }
    });

    test('Osaka\'s station front and wheel mall keep their size, door, solid and glow spots (#429)', () => {
        const run = spawnSync('python3', ['-c', ['import json, sys', 'try:', '    from PIL import Image',
            'except ImportError:', '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_osaka_art as f', 'keys = json.loads(sys.argv[1])',
            'rows = {k: {"size": list(size), "door": m.get("door"), "solid": m.get("solid"), "lit": m.get("lit")}',
            '        for k, _fn, size, _dist, m, _desc in f.PIECES if k in keys}',
            'print(json.dumps({"pillow": True, "rows": rows}))'].join('\n'), JSON.stringify(Object.keys(SPRITES))],
        { cwd: GV2, encoding: 'utf8', timeout: 180000,
            env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        if (!out.pillow) return;            // no Pillow here: check_generators.py lists the art tools as skip too
        const WARM = 0xffc070, PAPER = 0xfff0d0, RED = 0xff6050, COOL = 0xbfd4ff;
        const L = (x, y, color, r = 0.9, a = 0.5, ry) => (ry === undefined ? { x, y, r, color, a } : { x, y, r, color, a, ry });
        const rows = (w, r0, r1) => { const o = []; for (let r = r0; r <= r1; r++) for (let c = 0; c < w; c++) o.push([c, r]); return o; };
        assert.deepStrictEqual(out.rows, {
            [STATION]: { size: [10, 6], door: [[4, 5], [5, 5]], solid: rows(10, 3, 5),
                lit: [L(2.75, 1.56, 0xfff0c0, 0.7, 0.7), L(5, 0.75, COOL, 3.2, 0.25, 0.8),
                    L(2.6, 2.45, 0xffe9b0, 2.4, 0.3, 0.4), L(7.4, 2.45, 0xffe9b0, 2.4, 0.3, 0.4),
                    L(2.1, 3.4, 0xffb347, 1.2, 0.45, 0.4), L(7.8, 3.4, PAPER, 1.2, 0.3, 0.4),
                    L(5, 4.9, COOL, 1.3, 0.6), L(1.05, 4.95, WARM, 0.9, 0.55), L(2.85, 4.9, 0xdfe9f2, 0.9, 0.45),
                    L(7.1, 4.95, WARM, 0.9, 0.55), L(8.95, 4.95, WARM, 0.9, 0.55)] },
            [MALL]: { size: [5, 7], door: [[2, 6]], solid: rows(5, 4, 6),
                lit: [L(2.5, 2.1, RED, 2.3, 0.35), L(2.5, 2.1, 0xfff0c0, 0.6, 0.6), L(2.5, 4.1, PAPER, 2.0, 0.35, 0.4),
                    L(2.5, 5.15, COOL, 0.9, 0.5), L(1.1, 5.1, WARM, 1.0, 0.4), L(3.9, 5.1, WARM, 1.0, 0.4),
                    L(1.1, 6.45, WARM, 1.0, 0.6), L(3.9, 6.45, WARM, 1.0, 0.6), L(2.5, 6.5, COOL, 0.6, 0.4)] },
        });
    });
};
