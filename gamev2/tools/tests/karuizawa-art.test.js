// Issue #317 (part 4 of #289): Karuizawa's eight sprites (tools/generate_karuizawa_art.py) are drawn in the
// GuttyKreum house look: sheet colours only, held in the tool itself; the larches and the falls' moss ragged
// clumps shading through green and teal into blue and purple; every pane the pack's dark glass, lit only by
// the glow spots at night; bread, corn and brass the pack's dim gold. Keys, sizes and anchors stay.
// The tool also draws the Ginza's three insides (#562); tools/tests/karuizawa-shops.test.js holds those.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const colours = ({ data }) => {
        const n = new Map();
        for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) n.set(hex(data, i), (n.get(hex(data, i)) || 0) + 1);
        return n;
    };
    const cfg = () => JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    // the eight sprites and their sizes in cells, as SPRITES draws them
    const SPRITES = {
        'karuizawa-fingerpost_0_0': [1, 2], 'karuizawa-larch_0_0': [2, 3], 'karuizawa-larch_0_1': [2, 4],
        'karuizawa-falls_0_0': [8, 3], 'karuizawa-corn-stall_0_0': [3, 2], 'karuizawa-shop-bakery_0_0': [3, 4],
        'karuizawa-shop-jam_0_0': [3, 4], 'karuizawa-shop-lounge_0_0': [3, 4],
    };
    const SHADED = ['karuizawa-larch_0_0', 'karuizawa-larch_0_1', 'karuizawa-corn-stall_0_0'];
    const FRONTS = ['karuizawa-shop-bakery_0_0', 'karuizawa-shop-jam_0_0', 'karuizawa-shop-lounge_0_0'];
    const LARCHES = ['karuizawa-larch_0_0', 'karuizawa-larch_0_1'];

    // every opaque colour of the GuttyKreum sheets (the previews are screenshots, not the art)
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

    test('karuizawa art: the eight sprites keep their sizes and anchors and are pixel-doubled (#317)', () => {
        const meta = cfg().spriteMetadata;
        for (const [key, [w, h]] of Object.entries(SPRITES)) {
            const im = load(key);
            assert.deepStrictEqual([im.width, im.height], [w * 64, h * 64], key);
            assert.strictEqual(meta[key].frameCount, 1, key);
            assert.strictEqual(meta[key].anchorX, 1 / (2 * w), `${key} anchorX`);
            assert.strictEqual(meta[key].anchorY, 1 / (2 * h), `${key} anchorY`);
            const at = (x, y) => (y * im.width + x) * 4;
            for (let y = 0; y < im.height; y += 2) for (let x = 0; x < im.width; x += 2) {
                const c = im.data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => im.data.readUInt32BE(at(x + dx, y + dy)) === c),
                    `${key}: (${x},${y}) is not a 2x2 block`);
            }
        }
    });

    test('karuizawa art: every colour is a sheet colour, and the only part-clear pixels are the pack\'s ground shade (#317)', () => {
        const known = sheets();
        for (const key of Object.keys(SPRITES)) {
            const { data } = load(key);
            let shade = 0;
            for (let i = 0; i < data.length; i += 4) {
                const a = data[i + 3];
                if (a === 255) assert.ok(known.has(hex(data, i)), `${key}: ${hex(data, i)} is in no GuttyKreum sheet`);
                else if (a) {
                    assert.ok(a === 90 && hex(data, i) === '2a3151', `${key}: ${hex(data, i)} at alpha ${a}`);
                    shade++;
                }
            }
            assert.strictEqual(shade > 0, SHADED.includes(key), `${key}: ${shade} pixels of ground shade`);
        }
    });

    test('karuizawa art: at most 32 colours a sprite, none covering half of it, inked in the pack\'s navy (#317)', () => {
        for (const key of Object.keys(SPRITES)) {
            const n = colours(load(key));
            const opaque = [...n.values()].reduce((a, b) => a + b, 0);
            assert.ok(n.size <= 32, `${key}: ${n.size} colours`);
            for (const [c, k] of n) assert.ok(k * 2 <= opaque, `${key}: ${c} covers ${k} of ${opaque} pixels`);
            assert.ok(n.has('0a1627'), `${key}: no ink`);
            assert.ok(!n.has('000000'), `${key}: black`);
        }
    });

    test('karuizawa art: nothing is lit by day; the fronts\' panes are dark glass with a glare and glow spots (#317)', () => {
        const meta = cfg().spriteMetadata;
        for (const key of Object.keys(SPRITES)) {
            const n = colours(load(key));
            for (const c of ['f6dc8c', 'fff4d6', 'f9c22e', 'f0a843', 'ffd27a']) assert.ok(!n.has(c), `${key} holds ${c}`);
        }
        for (const key of FRONTS) {
            const n = colours(load(key));
            assert.ok((n.get('2c2d51') || 0) > 200, `${key}: ${n.get('2c2d51') || 0} pixels of dark glass`);
            assert.ok(n.has('4b6396'), `${key}: no glare`);
            assert.ok((meta[key].glow || []).length >= 2, `${key}: glow spots`);
        }
    });

    test('karuizawa art: the larches and the falls\' moss shade through green and teal into blue and purple (#317)', () => {
        for (const key of LARCHES) {
            const n = colours(load(key));
            for (const c of ['f3d890', 'c6a663', 'a7843b', '93c297', '508582', '425faa', '3c396d']) assert.ok(n.has(c), `${key}: no ${c}`);
            assert.ok(n.size <= 16, `${key}: ${n.size} colours`);
        }
        const falls = colours(load('karuizawa-falls_0_0'));
        for (const c of ['b1dfdc', '93c297', '83af6f', '508582', '425faa', '3c396d']) assert.ok(falls.has(c), `falls: no ${c}`);
    });

    test('karuizawa art: the tool holds its own sheet colours and imports only helpers (#317)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'generate_karuizawa_art.py'), 'utf8');
        assert.ok(src.includes('\nfrom generate_hokkaido import C, rgb, canvas, outline\n'), 'the generate_hokkaido import');
        assert.ok(src.includes('\nfrom generate_sendai_art import foliage, ground_shade, pane, roof_tile, speck, stem, LEAF\n'),
            'the generate_sendai_art import');
        const known = sheets();
        const hexes = [...src.matchAll(/rgb\('([0-9a-f]{6})'/g)].map((m) => m[1]);
        for (const m of src.matchAll(/\[rgb\(c\) for c in \(?'([^\]]*)\]/g)) hexes.push(...m[1].match(/[0-9a-f]{6}/g));
        assert.ok(hexes.length > 60, `${hexes.length} colours found in the source`);
        // the preview sheet's grass is the only colour that is not drawn into a sprite
        for (const c of hexes.filter((c) => c !== '83af6f')) assert.ok(known.has(c), `the tool's ${c} is in no GuttyKreum sheet`);
    });
};
