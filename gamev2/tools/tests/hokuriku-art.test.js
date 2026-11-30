// Issue #304 (part 1 of #290): the 42 sprites (14 inside Toyama's museum and port tower, #516; 7 inside Shirakawa-go's farmhouse, #517) of tools/generate_hokuriku_art.py are drawn in the GuttyKreum
// house look (docs/generators-and-checks.md): pixel-doubled, only the sheets' colours (at most 24, 16 for a
// one-cell tile or sign, none on half the sprite), a navy silhouette, no lit window, rectangles and pixels
// only. kanazawa-chaya-a/-b were the model and stay as they were. Seven are the inside of Shirakawa-go's gassho
// farmhouse museum (#517).
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const png = require(path.join(GV2, 'tools', 'png'));
    const SPR = path.join(GV2, 'assets', 'sprites');
    const TOOL = path.join(GV2, 'tools', 'generate_hokuriku_art.py');
    const SPRITES = {                       // key -> size in cells
        'kanazawa-ishikawa-gate_0_0': [8, 4], 'kanazawa-kotoji_0_0': [2, 2], 'kanazawa-chaya-a_0_0': [4, 4],
        'kanazawa-chaya-b_0_0': [4, 4], 'kanazawa-whisky-bar_0_0': [4, 4], 'kanazawa-canal-bridge_0_0': [2, 4],
        'hokuriku-ginkgo_0_0': [2, 3], 'shirakawa-gassho_0_0': [5, 5], 'shirakawa-gassho-small_0_0': [4, 4],
        'shirakawa-paddy_0_0': [1, 1], 'shirakawa-hasa_0_0': [3, 2], 'shirakawa-bridge_0_0': [8, 2],
        'shirakawa-lookout_0_0': [4, 1], 'shirakawa-peak_0_0': [6, 4], 'shirakawa-bear-sign_0_0': [1, 2],
        'toyama-glass-museum_0_0': [6, 6], 'toyama-tram_0_0': [5, 2], 'toyama-tram-rail_0_0': [1, 1],
        'toyama-tram-stop_0_0': [3, 2], 'toyama-ramen_0_0': [4, 4], 'toyama-port-tower_0_0': [3, 7],
        // inside the Glass Art Museum and the port tower (#516)
        'toyama-museum-in-wall_0_0': [1, 2], 'toyama-museum-in-boat_0_0': [3, 2], 'toyama-museum-in-reeds_0_0': [1, 2],
        'toyama-museum-in-work-a_0_0': [1, 2], 'toyama-museum-in-work-b_0_0': [1, 2], 'toyama-museum-in-desk_0_0': [2, 1],
        'toyama-tower-in-wall_0_0': [1, 2], 'toyama-tower-in-board_0_0': [1, 2], 'toyama-tower-in-lift_0_0': [2, 2],
        'toyama-tower-in-sill_0_0': [2, 1], 'toyama-tower-in-window-1_0_0': [2, 3], 'toyama-tower-in-window-2_0_0': [2, 3],
        'toyama-tower-in-window-3_0_0': [2, 3], 'toyama-tower-in-window-4_0_0': [2, 3],
        'gassho-in-wall_0_0': [1, 2], 'gassho-in-wall-hatch_0_0': [1, 2], 'gassho-in-wall-mino_0_0': [1, 2],
        'gassho-in-ladder_0_0': [1, 2], 'gassho-in-trays_0_0': [1, 2], 'gassho-in-wall-tools_0_0': [2, 2],
        'gassho-in-bales_0_0': [1, 1],
    };
    const RAIL = 'toyama-tram-rail_0_0', GINKGO = 'hokuriku-ginkgo_0_0';
    const SMALL = ['shirakawa-paddy_0_0', RAIL, 'shirakawa-bear-sign_0_0'];
    const FLAT = ['kanazawa-canal-bridge_0_0', 'shirakawa-bridge_0_0'];
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const load = (key) => png.decode(fs.readFileSync(path.join(SPR, `${key}.png`)));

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

    test('hokuriku art: the 42 keep their sizes and metadata, pixel-doubled, alpha 0 or 255 (#304, #516, #517)', () => {
        const meta = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8')).spriteMetadata;
        for (const [key, [cw, ch]] of Object.entries(SPRITES)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], key);
            const m = meta[key];
            assert.strictEqual(m.frameCount, 1, key);
            assert.strictEqual(m.anchorX, 32 / w, key); assert.strictEqual(m.anchorY, 32 / h, key);
            assert.strictEqual(m.depthBias, FLAT.includes(key) ? -200 : undefined, `${key} depthBias`);
            assert.ok(!('glow' in m), `${key} glows`);
            const at = (x, y) => (y * w + x) * 4;
            for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
                if (key !== RAIL) {
                    const c = data.readUInt32BE(at(x, y));
                    assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === c), `${key}: (${x},${y}) is not a 2x2 block`);
                }
                const a = data[at(x, y) + 3];
                assert.ok([0, 255].includes(a) || (key === GINKGO && a === 90 && hex(data, at(x, y)) === '2a3151'),
                    `${key}: (${x},${y}) is half clear`);
            }
        }
    });

    test('hokuriku art: sheet colours only, at most 24 (16 a small tile), none on half, no lit yellow (#304)', () => {
        const known = sheets();
        for (const key of Object.keys(SPRITES)) {
            const { data } = load(key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                if (data[i + 3] !== 255) continue;
                opaque++;
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
            }
            assert.ok(counts.size <= (SMALL.includes(key) ? 16 : 24), `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) {
                assert.ok(known.has(c), `${key}: ${c} is in no GuttyKreum sheet`);
                if (key !== RAIL) assert.ok(n * 2 <= opaque, `${key}: ${c} covers ${n} of ${opaque} pixels`);
            }
            for (const bad of ['f6dc8c', 'f2c66a', 'f9c22e', '2b373c', '000000']) assert.ok(!counts.has(bad), `${key}: ${bad}`);
            if (key !== GINKGO) {                // the ginkgo's f3d890 is leaf; elsewhere it is a lamp's core
                assert.ok((counts.get('f3d890') || 0) < opaque * 0.03, `${key}: f3d890 on ${counts.get('f3d890')} of ${opaque}`);
            }
        }
    });

    test('hokuriku art: the 42 are edged in navy ink, the canvas edge aside (#304, #516, #517)', () => {
        for (const key of Object.keys(SPRITES)) {
            const { width: w, height: h, data } = load(key);
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[(y * w + x) * 4 + 3] === 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (!data[(y * w + x) * 4 + 3] || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) continue;
                const c = hex(data, (y * w + x) * 4);
                assert.strictEqual(c, '0a1627', `${key}: (${x},${y}) is on the silhouette and ${c}`);
            }
        }
    });

    test('hokuriku art: the tool draws with rectangles and pixels only (#304)', () => {
        const src = fs.readFileSync(TOOL, 'utf8');
        for (const call of ['.polygon(', '.ellipse(', '.arc(', '.pieslice(', '.chord(', '.rounded_rectangle(', '.line(',
            'lit_window', 'tiled_roof', 'blob(', 'trunk(']) {
            assert.ok(!src.includes(call), `the tool calls ${call}`);
        }
    });

    test('hokuriku art: the chaya teahouses are left as they were (#304)', () => {
        const crypto = require('crypto');
        const sha = (key) => crypto.createHash('sha1').update(load(key).data).digest('hex');
        assert.strictEqual(sha('kanazawa-chaya-a_0_0'), '6809a8245bd31d6a83613a7f95bef96cb17571ae');
        assert.strictEqual(sha('kanazawa-chaya-b_0_0'), '5e412fec5160dfbb6e0b4d396ba314b7ed526b38');
    });

    const python = (snippet) => {
        const run = spawnSync('python3', ['-c', snippet], { cwd: GV2, encoding: 'utf8',
            timeout: 180000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        return JSON.parse(run.stdout.trim().split('\n').pop());
    };

    test('hokuriku art: generate_hokuriku_art.py rebuilds the 42 committed PNGs (#304, #516, #517)', () => {
        const out = python([
            'import json, sys',
            'try:',
            '    from PIL import Image',
            'except ImportError:',
            '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_hokuriku_art as h',
            'differ = []',
            'for key, (fn, scale, _) in h.SPRITES.items():',
            '    im = fn()',
            '    if scale != 1:',
            '        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)',
            '    if im.tobytes() != Image.open("assets/sprites/%s.png" % key).convert("RGBA").tobytes():',
            '        differ.append(key)',
            'print(json.dumps({"pillow": True, "keys": sorted(h.SPRITES), "differ": differ}))',
        ].join('\n'));
        if (!out.pillow) return;           // no Pillow here: check_generators.py lists the art tools as skip too
        assert.deepStrictEqual(out.keys, Object.keys(SPRITES).sort());
        assert.deepStrictEqual(out.differ, [], 'the committed PNGs are what the tool draws');
    });

    test('hokuriku art: a rerun of generate_hokuriku_art.py leaves the committed PNGs byte for byte (#304)', () => {
        // Into a copy of the committed sprites and config, run from the copy: every file whose pixels are unchanged
        // is left as it is, even when Pillow would encode it differently; a missing or different file is written.
        const out = python([
            'import contextlib, io, json, os, shutil, sys, tempfile',
            'try:',
            '    from PIL import Image',
            'except ImportError:',
            '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_hokuriku_art as h, house_look as hl',
            'here = os.getcwd()',
            'keys = sorted(h.SPRITES)',
            'tmp = tempfile.mkdtemp()',
            'try:',
            '    for key in keys + ["road-plain_0_0"]:',
            '        shutil.copy("assets/sprites/%s.png" % key, tmp)',
            '    shutil.copy("config.json", tmp)',
            '    p = lambda key: os.path.join(tmp, key + ".png")',
            '    gone, other, reenc = keys[0], keys[1], keys[2]',
            '    os.remove(p(gone))',
            '    Image.new("RGBA", (64, 64), (255, 0, 0, 255)).save(p(other))',
            '    Image.open(p(reenc)).convert("RGBA").save(p(reenc), compress_level=0)',
            '    stamp = open(p(reenc), "rb").read()',
            '    h.SPR, hl.FONT, sys.argv = tmp, os.path.join(here, hl.FONT), ["generate_hokuriku_art.py"]',
            '    os.chdir(tmp)',
            '    with contextlib.redirect_stdout(io.StringIO()):',
            '        h.main()',
            '    os.chdir(here)',
            '    rewritten = [key for key in keys if key != reenc and open(p(key), "rb").read() != open("assets/sprites/%s.png" % key, "rb").read()]',
            '    same_cfg = json.load(open(os.path.join(tmp, "config.json"))) == json.load(open("config.json"))',
            '    print(json.dumps({"pillow": True, "rewritten": rewritten, "reenc_kept": open(p(reenc), "rb").read() == stamp, "same_cfg": same_cfg}))',
            'finally:',
            '    os.chdir(here)',
            '    shutil.rmtree(tmp)',
        ].join('\n'));
        if (!out.pillow) return;
        assert.ok(out.reenc_kept, 'a file with the same pixels in another encoding was rewritten');
        assert.deepStrictEqual(out.rewritten, [], 'files differ from the committed ones after a run');
        assert.ok(out.same_cfg, 'the run changed config.json');
    });
};
