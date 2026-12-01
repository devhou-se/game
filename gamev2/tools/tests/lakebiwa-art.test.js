// Issue #380: Lake Biwa's own art (tools/generate_lakebiwa_art.py) is drawn in the GuttyKreum house look, and the
// room keeps to the sheets' palette: every opaque colour of every biwa-* sprite, and of every other sprite
// rooms.LakeBiwa's layers use, is a colour of the sheets under art-source/GuttyKreum.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPRITES = path.join(GV2, 'assets', 'sprites');
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const decode = (key) => {
        const file = path.join(SPRITES, `${key}.png`);
        assert.ok(fs.existsSync(file), `${key} has no PNG`);
        return png.decode(fs.readFileSync(file));
    };
    // cells of each biwa-* sprite (the table in the design and generate_lakebiwa_art.py's docstring)
    const ART = {
        'biwa-hikone-keep_0_0': [6, 6], 'biwa-torii_0_0': [2, 3], 'biwa-tunnel_0_0': [4, 3], 'biwa-monkey_0_0': [1, 1],
        'biwa-cycle-sign_0_0': [1, 2], 'biwa-paddy_0_0': [1, 1], 'biwa-station-sign_0_0': [2, 2], 'biwa-fingerpost_0_0': [1, 2],
        // inside the keep (#523; the stair 1x3 and the edge, #556)
        'biwa-keep-in-wall_0_0': [1, 2], 'biwa-keep-in-wall-loophole_0_0': [1, 2], 'biwa-keep-in-wall-beam_0_0': [3, 2],
        'biwa-keep-in-stair-up_0_0': [1, 3], 'biwa-keep-in-edge_0_0': [1, 1], 'biwa-keep-in-stair-down_0_0': [1, 1], 'biwa-keep-in-armour_0_0': [1, 2],
        'biwa-keep-in-banner_0_0': [1, 2], 'biwa-keep-in-window-1_0_0': [2, 2], 'biwa-keep-in-window-2_0_0': [2, 2],
        'biwa-keep-in-window-3_0_0': [2, 2],
    };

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

    test('Lake Biwa art: each biwa-* sprite is 64px a cell at its size, pixel-doubled, and the paddy is opaque ground (#380)', () => {
        const files = fs.readdirSync(SPRITES).filter((f) => /^biwa-/.test(f)).map((f) => f.replace(/\.png$/, '')).sort();
        assert.deepStrictEqual(files, Object.keys(ART).sort(), 'the biwa-* sprites');
        for (const [key, [cw, ch]] of Object.entries(ART)) {
            const { width: w, height: h, data } = decode(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                const c = data.readUInt32BE(at(x, y));
                assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
            }
            for (let i = 0; i < data.length; i += 4) assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: a half-clear pixel`);
        }
        const { data } = decode('biwa-paddy_0_0');
        for (let i = 3; i < data.length; i += 4) assert.strictEqual(data[i], 255, 'biwa-paddy has a clear pixel: it is ground');
    });

    test('Lake Biwa art: every colour of the biwa-* sprites and of every sprite the room uses is a GuttyKreum sheet colour (#380)', () => {
        const known = sheets();
        assert.ok(known.size > 400, 'the GuttyKreum sheets are not under art-source');
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const used = new Set(Object.keys(ART));
        for (const l of cfg.rooms.LakeBiwa.layers) for (const t of Object.values(l.tiles || {})) used.add(cfg.tilePalette[t]);
        used.delete('gk_blank');                              // the Colliders layer's marker: never drawn
        for (const key of [...used].sort()) {
            const { data } = decode(key);
            const off = new Set();
            for (let i = 0; i < data.length; i += 4) if (data[i + 3] && !known.has(hex(data, i))) off.add(hex(data, i));
            assert.deepStrictEqual([...off], [], `${key}: colours in no GuttyKreum sheet`);
        }
    });

    test('Lake Biwa art: check_distinct.py counts its own art as Kansai\'s, and not the paddy (#380)', () => {
        const py = fs.readFileSync(path.join(GV2, 'tools', 'check_distinct.py'), 'utf8');
        const body = py.match(/LANDMARK_ART = re\.compile\(\n([\s\S]*?)\)\nTEMPLE_KIT/)[1];
        const source = [...body.matchAll(/r'([^']*)'/g)].map((m) => m[1]).join('');
        const re = new RegExp(source);
        for (const key of Object.keys(ART)) {
            assert.strictEqual(re.test(key) && key.search(re) === 0, key !== 'biwa-paddy_0_0', `LANDMARK_ART and ${key}`);
        }
    });

    test("Lake Biwa art: the keep's gate is drawn in both door cells, and the hall's wall pieces join (#523)", () => {
        const ramp = (d, i, name) => RAMPS[name].includes(hex(d, i));
        const RAMPS = {             // tools/house_look.py RAMPS
            night: ['080d16', '0a1627', '191c2a', '2c2d51', '444679'],
            steel: ['2a2636', '47485d', '575f79', '848295', 'a4b0b5', 'dae2e4'],
        };
        const keep = decode('biwa-hikone-keep_0_0');
        const px = (img, x, y) => (y * img.width + x) * 4;
        for (const x of [176, 208]) assert.ok(ramp(keep.data, px(keep, x, 356), 'night'), `the gate is open at ${x},356`);
        assert.ok(ramp(keep.data, px(keep, 120, 356), 'steel'), 'the stone base beside the gate');
        // the head beam, rows 0..11 at the game's size, is the same in every wall piece and each third of the beam's
        const head = (img, x0) => {
            const rows = [];
            for (let y = 0; y < 12; y++) for (let x = x0; x < x0 + 64; x++) rows.push(img.data.readUInt32BE(px(img, x, y)));
            return rows.join();
        };
        const pieces = ['wall', 'wall-loophole'].map((k) => decode(`biwa-keep-in-${k}_0_0`));
        const beam = decode('biwa-keep-in-wall-beam_0_0');
        const want = head(pieces[0], 0);
        for (const img of pieces) assert.strictEqual(head(img, 0), want, 'a wall piece whose head beam does not join');
        for (const x0 of [0, 64, 128]) assert.strictEqual(head(beam, x0), want, `the beam's third at ${x0} does not join`);
        // the stair's top cell is the lookout floor's cut edge outside the stairwell (half-size columns 4..27)
        const sides = (img) => {
            const out = [];
            for (let y = 0; y < 64; y++) for (const x0 of [0, 56]) out.push(img.data.slice(px(img, x0, y), px(img, x0 + 8, y)).toString('hex'));
            return out.join();
        };
        assert.strictEqual(sides(decode('biwa-keep-in-stair-up_0_0')), sides(decode('biwa-keep-in-edge_0_0')), 'the stair cuts through the edge');
        const panes = [1, 2, 3].map((n) => decode(`biwa-keep-in-window-${n}_0_0`).data.toString('hex'));
        assert.strictEqual(new Set(panes).size, 3, 'the three panes are one picture');
        const clear = (key) => { const { data } = decode(key); for (let i = 3; i < data.length; i += 4) if (!data[i]) return true; return false; };
        for (const k of Object.keys(ART).filter((k) => /^biwa-keep-in-/.test(k))) {
            assert.strictEqual(clear(k), /armour|banner/.test(k), `${k}: clear pixels only where it stands free`);
        }
    });
};
