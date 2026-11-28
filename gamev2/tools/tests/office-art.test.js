// Issue #301: the office-* sprites the shop floors still place (tools/generate_office_art.py) are on the
// game's 2x2 grid in the house look, at the keys, sizes and anchors they had.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const DRAWN = ['office-register_0_0', 'office-plant-b_0_0', 'office-poster-menu_0_0', 'office-poster-photo_0_0'];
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

    test('the till, the snake plant, the calendar and the framed picture are drawn in the house look: doubled pixels, sheet colours, a small palette, inked silhouettes (#301)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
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
        for (const key of DRAWN) {
            const im = sprite(key), { width: w, height: h, data } = im;
            assert.deepStrictEqual([w, h], [64, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { anchorX: 0.5, anchorY: 0.5, frameCount: 1 }, key);
            assert.ok(cfg.tilePalette.includes(key), key);
            assert.strictEqual(offGrid(im), null, `${key}: not a 2x2 block`);
            const colours = new Set();
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: alpha ${data[i + 3]}`);
                if (data[i + 3] === 255) colours.add(hex(data, i));
            }
            assert.deepStrictEqual([...colours].filter((col) => !sheets.has(col)), [], `${key}: colours in no GuttyKreum sheet`);
            assert.ok(colours.size >= 8 && colours.size <= 16, `${key}: ${colours.size} colours`);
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
        }
        const check = fs.readFileSync(path.join(GV2, 'tools', 'check_generators.py'), 'utf8');
        assert.ok(check.includes("'generate_office_art'") && check.indexOf("'generate_office_art'") < check.indexOf('ART_TOOLS += [WORLDMAP]'),
            'check_generators.py runs the art tool, before the world map');
    });

    test('every office-* sprite a room places is on the 2x2 grid; the two left as they were are placed by none (#301)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const placed = new Set();
        for (const room of Object.values(cfg.rooms)) {
            for (const layer of room.layers || []) {
                for (const t of Object.values(layer.tiles || {})) placed.add(cfg.tilePalette[t]);
            }
        }
        const office = [...placed].filter((key) => /^office-/.test(key)).sort();
        for (const key of DRAWN) assert.ok(office.includes(key), `${key} is placed by no room: is it still drawn for something?`);
        for (const key of office) assert.strictEqual(offGrid(sprite(key)), null, `${key} is placed and is not on the 2x2 grid`);
        // the wall clock went with the Izakaya's rebuild (#286) and no room ever hung the chart: redraw one before placing it again
        for (const key of ['office-clock_0_0', 'office-poster-chart_0_0']) assert.ok(!placed.has(key), `${key} is placed again`);
    });
};
