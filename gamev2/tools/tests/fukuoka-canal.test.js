// Issue #358: Canal City's canal pieces (generate_fukuoka_town_art.py) are drawn in the GuttyKreum house look
// (docs/generators-and-checks.md): opaque 1x2 ground, pixel-doubled, 8 to 16 colours with none on half the piece,
// every colour one of the sheets'. The water stays teal and is not the pond's; the ends and the bridge meet the
// straight piece; the quays are cream setts, not a flat fill.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPRITES = path.join(GV2, 'assets', 'sprites');
    const KINDS = ['', '-jets', '-end-e', '-end-w', '-bridge'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const load = (k) => png.decode(fs.readFileSync(path.join(SPRITES, `fukuoka-canal${k}_0_0.png`)));

    // every opaque colour of the GuttyKreum sheets (the previews are screenshots, not the art)
    const sheets = () => {
        const colours = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) colours.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return colours;
    };

    test('fukuoka canal: five opaque, pixel-doubled pieces in sheet colours, teal water, ends that meet the run, sett quays (#358)', () => {
        const known = sheets();
        const im = Object.fromEntries(KINDS.map((k) => [k, load(k)]));
        const commonest = {};
        for (const k of KINDS) {
            const { width: w, height: h, data } = im[k], name = `fukuoka-canal${k}`;
            assert.deepStrictEqual([w, h], [64, 128], name);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${name}: (${x},${y}) is not a 2x2 block`);
            }
            const counts = new Map();
            for (let i = 0; i < data.length; i += 4) {
                assert.strictEqual(data[i + 3], 255, `${name}: a pixel that is not opaque`);
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
            }
            assert.ok(counts.size >= 8 && counts.size <= 16, `${name}: ${counts.size} colours`);
            for (const [c, n] of counts) {
                assert.ok(n * 2 < w * h, `${name}: ${c} covers ${n} of ${w * h} pixels`);
                assert.ok(known.has(c), `${name}: ${c} is in no GuttyKreum sheet`);
            }
            assert.ok(!counts.has('425faa'), `${name}: has the pond's water`);
            commonest[k] = [...counts].sort((a, b) => b[1] - a[1])[0][0];
        }
        assert.strictEqual(commonest[''], '3f827f', 'the run\'s commonest colour is the teal water');

        // the columns [x0, x1) of piece a equal those of piece b
        const same = (a, b, x0, x1) => {
            for (let y = 0; y < 128; y++) for (let x = x0; x < x1; x++) {
                const i = (y * 64 + x) * 4;
                assert.strictEqual(im[a].data.readUInt32BE(i), im[b].data.readUInt32BE(i), `fukuoka-canal${a} (${x},${y}) differs from the run`);
            }
        };
        same('-end-e', '', 0, 16);
        same('-end-w', '', 48, 64);
        same('-bridge', '', 0, 4);
        same('-bridge', '', 62, 64);

        // the ends' quays, past the basin, are setts in the four creams and nothing else
        const quay = (k, x0, x1) => {
            const cs = new Set();
            for (let y = 0; y < 128; y++) for (let x = x0; x < x1; x++) cs.add(hex(im[k].data, (y * 64 + x) * 4));
            return [...cs].sort();
        };
        const setts = ['be9e8c', 'd7b6ab', 'e4cecc', 'fafcfd'];
        assert.deepStrictEqual(quay('-end-e', 54, 64), setts, '-end-e\'s quay');
        assert.deepStrictEqual(quay('-end-w', 0, 10), setts, '-end-w\'s quay');

        // drawn by pixel in the canal's own colours
        const src = fs.readFileSync(path.join(GV2, 'tools', 'generate_fukuoka_town_art.py'), 'utf8');
        const a = src.indexOf('def quay_px'), b = src.indexOf('def fan_tex');
        assert.ok(a > 0 && b > a, 'quay_px comes before fan_tex');
        const body = src.slice(a, b);
        for (const s of ['ellipse(', 'arc(', 'polygon(', '.line(', 'math.', 'TEAL', 'TERRA', 'HONEY']) {
            assert.ok(!body.includes(s), `the canal's painter uses ${s}`);
        }
    });
};
