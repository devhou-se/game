// Issues #301 and #415: the office kit of the shop floors (tools/generate_office_art.py) is on
// the game's 2x2 grid in the house look, at the keys, sizes and anchors it had.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    // every object the tool draws: [width, height, anchorX, anchorY]
    const OBJECTS = {
        'office-register_0_0': [64, 64, 0.5, 0.5], 'office-plant-b_0_0': [64, 64, 0.5, 0.5],
        'office-poster-menu_0_0': [64, 64, 0.5, 0.5], 'office-poster-photo_0_0': [64, 64, 0.5, 0.5],
        'office-plant-a_0_0': [64, 64, 0.5, 0.5], 'office-shelf-drinks_0_0': [64, 64, 0.5, 0.5],
        'office-shelf-snacks_0_0': [64, 64, 0.5, 0.5], 'office-shelf-glass_0_0': [64, 64, 0.5, 0.5],
        'office-freezer_0_0': [64, 64, 0.5, 0.5], 'office-cabinet_0_0': [64, 64, 0.5, 0.5],
        'office-watercooler_0_0': [64, 64, 0.5, 0.5],
        'office-counter2_0_0': [128, 64, 0.25, 0.5], 'office-counter_0_0': [192, 64, 0.1667, 0.5],
        'office-boxes-small_0_0': [128, 128, 0.25, 0.25], 'office-boxes-large_0_0': [192, 128, 0.1667, 0.25],
    };
    // and the tiles: a cell each, opaque from edge to edge, no ink
    const TILES = ['office-wall-white_0_0', 'office-floor-autotile_center', 'office-warm-autotile_center'];
    // not the tool's: two no room places (#301), the cooler (generate_cooler_art.py), and the dark round every interior,
    // which the pagodas' and the temple's wall pieces are drawn to meet (0c0c11: pagodas.test.js, temple.test.js), and the
    // office floors' desk and chair, drawn with the lobby's (generate_house_art.py, house-art.test.js, #462)
    const LEFT = ['office-clock_0_0', 'office-poster-chart_0_0', 'office-fridge_0_0', 'office-void-autotile_center',
        'office-desk-computer_0_0', 'office-chair_0_0'];
    // drawn, and placed by no room today (the last six were the Don Quijote stores' until their own floor, #430; the
    // water cooler stands on the office floors since #551)
    const SPARE = ['office-counter_0_0', 'office-plant-b_0_0', 'office-freezer_0_0', 'office-cabinet_0_0',
        'office-boxes-small_0_0', 'office-boxes-large_0_0', 'office-floor-autotile_center'];
    const sprite = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    // the first block that is not one colour, or null: shrunk by 2 and enlarged again, the picture is the same
    const offGrid = ({ width: w, height: h, data }) => {
        const at = (x, y) => data.readUInt32BE((y * w + x) * 4);
        for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
            if (![[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => at(x + dx, y + dy) === at(x, y))) return [x, y];
        }
        return null;
    };

    test('the office kit is drawn in the house look: doubled pixels, sheet colours, a small palette, inked silhouettes, tiles without ink (#301, #415)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const tool = fs.readFileSync(path.join(GV2, 'tools', 'generate_office_art.py'), 'utf8');
        const sheets = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheets.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        const all = { ...OBJECTS, ...Object.fromEntries(TILES.map((key) => [key, [64, 64, 0.5, 0.5]])) };
        for (const [key, [width, height, anchorX, anchorY]] of Object.entries(all)) {
            const im = sprite(key), { width: w, height: h, data } = im;
            const tile = TILES.includes(key);
            assert.deepStrictEqual([w, h], [width, height], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { anchorX, anchorY, frameCount: 1 }, key);
            assert.ok(cfg.tilePalette.includes(key), key);
            assert.ok(tool.includes(`'${key}'`), `${key}: generate_office_art.py does not draw it`);
            assert.strictEqual(offGrid(im), null, `${key}: not a 2x2 block`);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: alpha ${data[i + 3]}`);
                if (data[i + 3] !== 255) continue;
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
                opaque++;
            }
            assert.deepStrictEqual([...counts.keys()].filter((col) => !sheets.has(col)), [], `${key}: colours in no GuttyKreum sheet`);
            assert.ok(Math.max(...counts.values()) <= opaque / 2, `${key}: one colour covers over half`);
            if (tile) {
                assert.strictEqual(opaque, w * h, `${key}: a tile with a hole in it`);
                assert.ok(counts.size >= 4 && !counts.has('0a1627'), `${key}: ${counts.size} colours, ink ${counts.has('0a1627')}`);
                continue;
            }
            // 8 to 16 colours for a sprite of one or two cells, up to 24 for the piles of cartons
            assert.ok(counts.size >= 8 && counts.size <= (w * h > 2 * 64 * 64 ? 24 : 16), `${key}: ${counts.size} colours`);
            const clear = (x, y) => x < 0 || y < 0 || x >= w || y >= h || data[(y * w + x) * 4 + 3] === 0;
            let top = h, bottom = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (clear(x, y)) continue;
                top = Math.min(top, y);
                bottom = Math.max(bottom, y);
                if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) {
                    assert.strictEqual(hex(data, (y * w + x) * 4), '0a1627', `${key}: (${x},${y}) is on the silhouette and not ink`);
                }
            }
            // the till stands on the table top of office-counter2 (rows 16..43 of its cell), not on its front or in the air
            if (key === 'office-register_0_0') assert.ok(top >= 8 && bottom >= 40 && bottom <= 45, `the till is at rows ${top}..${bottom}`);
            // that table top is where it was: under the till on either cell, bare so the till may stand on either
            if (key === 'office-counter2_0_0') assert.deepStrictEqual([top, bottom], [14, 63], 'the counter\'s rows');
        }
        // office-counter is office-counter2's table, 16px into a canvas a cell wider
        const two = sprite('office-counter2_0_0'), three = sprite('office-counter_0_0');
        for (let y = 0; y < 64; y++) for (let x = 0; x < 192; x++) {
            const from = x >= 16 && x < 144 ? two.data.readUInt32BE((y * 128 + x - 16) * 4) : 0;
            assert.strictEqual(three.data.readUInt32BE((y * 192 + x) * 4), from, `office-counter (${x},${y})`);
        }
        // nothing of the old pack comes back under an office-* name
        const files = fs.readdirSync(path.join(GV2, 'assets', 'sprites')).filter((f) => /^office-.*\.png$/.test(f)).map((f) => f.slice(0, -4));
        assert.deepStrictEqual(files.sort(), [...Object.keys(all), ...LEFT].sort());
        const check = fs.readFileSync(path.join(GV2, 'tools', 'check_generators.py'), 'utf8');
        assert.ok(check.includes("'generate_office_art'") && check.indexOf("'generate_office_art'") < check.indexOf('ART_TOOLS += [WORLDMAP]'),
            'check_generators.py runs the art tool, before the world map');
    });

    test('every office-* sprite a room places is on the 2x2 grid; the spares are placed by none (#301, #430)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const placed = new Set();
        for (const room of Object.values(cfg.rooms)) {
            for (const layer of room.layers || []) {
                for (const t of Object.values(layer.tiles || {})) placed.add(cfg.tilePalette[t]);
            }
        }
        const office = [...placed].filter((key) => /^office-/.test(key)).sort();
        for (const key of [...Object.keys(OBJECTS), ...TILES]) {
            assert.strictEqual(office.includes(key), !SPARE.includes(key), `${key}: placed ${office.includes(key)}; is it still drawn for something?`);
        }
        for (const key of office) assert.strictEqual(offGrid(sprite(key)), null, `${key} is placed and is not on the 2x2 grid`);
        // the wall clock went with the Izakaya's rebuild (#286) and no room ever hung the chart: redraw one before placing it again
        for (const key of ['office-clock_0_0', 'office-poster-chart_0_0']) assert.ok(!placed.has(key), `${key} is placed again`);
    });
};
