// Shinsekai's fronts and street pieces and Osaka's two grounds in the house look (#427, part of #296):
// tools/generate_osaka_art.py, the section between its two #427 markers and the two ground families.
module.exports = ({ test, assert, fs, path, GV2, require }) => {
    const png = require('./png');
    const read = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
    const hex = (data, p) => data.readUIntBE(p, 3).toString(16).padStart(6, '0');
    let pack = null;
    const packColours = () => {          // every opaque colour in the GuttyKreum sheets (the previews are screenshots)
        if (pack) return pack;
        pack = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const f = path.join(dir, e.name);
            if (e.isDirectory()) walk(f);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(f));
                for (let p = 0; p < data.length; p += 4) if (data[p + 3] === 255) pack.add(hex(data, p));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return pack;
    };
    // key -> [cells wide, cells high, most colours]
    const SPRITES = {
        'osaka-oni-kushikatsu_0_0': [4, 5, 24], 'osaka-retro-arcade_0_0': [4, 5, 24],
        'osaka-shooting-gallery_0_0': [3, 4, 24], 'osaka-shogi-parlour_0_0': [3, 4, 24], 'osaka-tachinomi_0_0': [3, 4, 24],
        'osaka-lucky-idol_0_0': [2, 3, 24], 'osaka-fugu-lantern_0_0': [2, 3, 24], 'osaka-fugu-sign_0_0': [2, 2, 24],
        'osaka-gacha-row_0_0': [2, 2, 24], 'osaka-gacha-single_0_0': [1, 2, 16],
        'osaka-shinsekai-lanterns_0_0': [1, 2, 16], 'osaka-beer-crates_0_0': [1, 1, 16],
    };
    const FRONTS = ['osaka-oni-kushikatsu_0_0', 'osaka-retro-arcade_0_0', 'osaka-shooting-gallery_0_0',
        'osaka-shogi-parlour_0_0', 'osaka-tachinomi_0_0'];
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
    const opaque = ({ data }) => { let n = 0; for (let p = 3; p < data.length; p += 4) if (data[p]) n++; return n; };

    test('Shinsekai pieces: sizes, pixel-doubled, alpha 0 or 255, pack colours only, within their colour caps (#427)', () => {
        const colours = packColours();
        for (const [key, [cw, ch, cap]] of Object.entries(SPRITES)) {
            const { width, height, data } = read(key);
            assert.deepStrictEqual([width, height], [cw * 64, ch * 64], key);
            for (let y = 0; y < height; y += 2) for (let x = 0; x < width; x += 2) {
                const c = data.readUInt32BE((y * width + x) * 4);
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(((y + dy) * width + x + dx) * 4) === c),
                    `${key}: (${x},${y}) is not a 2x2 block`);
            }
            const seen = new Map();
            let n = 0;
            for (let p = 0; p < data.length; p += 4) {
                assert.ok(data[p + 3] === 0 || data[p + 3] === 255, `${key}: a half-clear pixel`);
                if (!data[p + 3]) continue;
                const c = hex(data, p);
                assert.ok(colours.has(c) && !['ffffff', '000000'].includes(c), `${key}: ${c} is not a pack colour`);
                seen.set(c, (seen.get(c) || 0) + 1);
                n++;
            }
            assert.ok(seen.size <= cap, `${key}: ${seen.size} colours, more than ${cap}`);
            for (const [c, k] of seen) assert.ok(k < n / 2, `${key}: ${c} is on half the pixels`);
        }
    });

    test('Shinsekai pieces have a navy outline all round (#427)', () => {
        for (const key of Object.keys(SPRITES)) {
            const { width, height, data } = read(key);
            const clear = (x, y) => x < 0 || y < 0 || x >= width || y >= height || !data[(y * width + x) * 4 + 3];
            for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
                if (clear(x, y)) continue;
                if (clear(x - 1, y) || clear(x + 1, y) || clear(x, y - 1) || clear(x, y + 1)) {
                    assert.strictEqual(hex(data, (y * width + x) * 4), '172459', `${key}: (${x}, ${y}) is an edge that is not navy`);
                }
            }
        }
    });

    test('Shinsekai fronts: the doors are dark glass with glare (#427, #474)', () => {
        for (const [key, cell] of [['osaka-oni-kushikatsu_0_0', [2, 4]], ['osaka-retro-arcade_0_0', [2, 4]],
            ['osaka-shogi-parlour_0_0', [1, 3]], ['osaka-tachinomi_0_0', [1, 3]], ['osaka-shooting-gallery_0_0', [2, 3]]]) {
            const im = read(key);
            const n = count(im, '2c2d51', { cell });
            assert.ok(n > 500, `${key}: the door cell [${cell}] has ${n} px of dark glass`);
            assert.ok(count(im, '4b6396') > 0, `${key}: no glare on its glass`);
        }
    });

    test('Shinsekai fronts are not lit by day; the lantern post keeps the pack\'s lamp gold up top (#427)', () => {
        for (const key of FRONTS) {
            const im = read(key);
            const gold = count(im, 'c6a663') + count(im, 'f3d890');
            assert.ok(gold < 0.08 * opaque(im), `${key}: ${gold} px of lamp gold of ${opaque(im)}`);
        }
        const post = read('osaka-shinsekai-lanterns_0_0');
        assert.ok(count(post, 'c6a663', { y1: 63 }) > 0, 'the lantern post has no lamp gold in its top cell');
    });

    test('Shinsekai pieces are drawn in rectangles and pixels only (#427)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'generate_osaka_art.py'), 'utf8');
        const a = src.indexOf('# ---- the house look (#427)'), z = src.indexOf('# ---- end of the house look (#427)');
        assert.ok(a > 0 && z > a, 'the #427 section is marked');
        const body = src.slice(a, z);
        for (const bad of ['.ellipse(', '.polygon(', '.arc(', '.pieslice(', '.chord(', '.line(', 'math.']) {
            assert.ok(!body.includes(bad), `the #427 section calls ${bad}`);
        }
        for (const name of ['ball', 'tube', 'chochin', 'doorway', 'lit_window', 'person', 'facade_tile', 'pent_roof',
            'stripes', 'board', 'bulbs', 'steam', 'star', 'glass_door', 'text', 'kana', 'ctext', 'ckana']) {
            assert.ok(!new RegExp(`(?<![\\w.])${name}\\(`).test(body), `the #427 section calls the old ${name}()`);
        }
    });

    // ---- the two grounds, as sendai-ground.test.js holds Sendai's ----
    const KERB = { 'retro-paving': 3, boardwalk: 3 };
    const ROLES = ['center', 'edge-n', 'edge-s', 'edge-e', 'edge-w', 'corner-ne', 'corner-nw', 'corner-se', 'corner-sw'];
    const file = (fam, role) => path.join(GV2, 'assets', 'sprites', `osaka-${fam}-autotile_${role}.png`);
    const tile = (fam, role) => {
        const im = png.decode(fs.readFileSync(file(fam, role)));
        return { ...im, at: (x, y) => hex(im.data, (y * im.width + x) * 4) };     // x, y in drawn pixels (0..31) x 2
    };
    const inKerb = (s, kw, x, y) => ({ n: y < kw, s: y >= 32 - kw, w: x < kw, e: x >= 32 - kw })[s];

    test('Osaka ground: the two families keep their 18 files, 64 px, opaque and pixel-doubled (#427)', () => {
        for (const fam of Object.keys(KERB)) for (const role of ROLES) {
            const { width: w, height: h, data } = png.decode(fs.readFileSync(file(fam, role)));
            assert.deepStrictEqual([w, h], [64, 64], `${fam} ${role}`);
            for (let i = 3; i < data.length; i += 4) assert.strictEqual(data[i], 255, `${fam} ${role}: not opaque`);
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE((y * w + x) * 4);
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(((y + dy) * w + x + dx) * 4) === c),
                    `${fam} ${role}: (${x},${y}) is not a 2x2 block`);
            }
        }
    });

    test('Osaka ground: every colour is the sheets\', at most 16 a tile, none on half of one (#427)', () => {
        const ok = packColours();
        for (const fam of Object.keys(KERB)) for (const role of ROLES) {
            const t = tile(fam, role), n = {};
            for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) n[t.at(x * 2, y * 2)] = (n[t.at(x * 2, y * 2)] || 0) + 1;
            const off = Object.keys(n).filter((c) => !ok.has(c));
            assert.deepStrictEqual(off, [], `${fam} ${role}: colours not on the GuttyKreum sheets`);
            assert.ok(Object.keys(n).length <= 16, `${fam} ${role}: ${Object.keys(n).length} colours`);
            const [top, most] = Object.entries(n).sort((a, b) => b[1] - a[1])[0];
            assert.ok(most <= 512, `${fam} ${role}: ${top} covers ${most} of 1024 pixels`);
        }
    });

    test('Osaka ground: each role is the centre outside its kerb, and a corner\'s arms are its edges\' kerbs (#427)', () => {
        for (const [fam, kw] of Object.entries(KERB)) {
            const t = Object.fromEntries(ROLES.map((r) => [r, tile(fam, r)]));
            for (const role of ROLES.slice(1)) {
                const sides = role.split('-')[1].split('');
                for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) {
                    const hit = sides.filter((s) => inKerb(s, kw, x, y));
                    let want;
                    if (hit.length === 0) want = t.center;
                    else if (hit.length === 1 && sides.length === 2) want = t[`edge-${hit[0]}`];
                    else continue;                                  // an edge's own kerb, or a corner's square
                    assert.strictEqual(t[role].at(x * 2, y * 2), want.at(x * 2, y * 2), `${fam} ${role}: (${x},${y}) does not join`);
                }
            }
        }
    });
};
