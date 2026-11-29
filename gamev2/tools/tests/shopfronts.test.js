// Issue #453: every shopfront door has a declared interior or a declared reason it stays shut
// (tools/shopfronts.py FRONTS), generate_houses.py takes a shop floor's layout from that row, and
// check_generators.py fails on a shut front door the table does not account for.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const os = require('os');
    // A snippet run with tools/ on the path, from gamev2/; it fills `out`, printed as JSON on the last line.
    const HEAD = ['import json, os, sys, tempfile', 'import shopfronts as sf', 'import roomgen as rg', 'out = {}', ''].join('\n');
    const python = (snippet) => {
        const run = spawnSync('python3', ['-c', HEAD + snippet + '\nprint("\\n" + json.dumps(out))\n'],
            { cwd: GV2, encoding: 'utf8', timeout: 120000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        return JSON.parse(run.stdout.trim().split('\n').pop());
    };
    const has = (line, ...parts) => parts.every(p => line.includes(p));

    test('shopfronts: a shut front nobody declared fails, a reason passes (#453)', () => {
        const out = python([
            // a shop front at 3,4 with its door at (1, 3), and a shut machiya, which is a house and not looked at
            'def world(transporters=()):',
            '    return {"tilePalette": ["x-shop_0_0", "gk_blank", "machiya-red_0_0"], "rooms": {"Town": {',
            '        "layers": [{"name": "Collidables", "tiles": {"3,4": 0, "10,4": 2}}],',
            '        "transporters": [{"gridX": x, "gridY": y, "targetRoom": "ShopTown1"} for x, y in transporters]}}}',
            'doors = {"x-shop_0_0": [(1, 3)], "machiya-red_0_0": [(2, 4)]}',
            'out["none"] = sf.problems(world(), doors, {})',
            'out["reason"] = sf.problems(world(), doors, {"x-shop": {"shut": "a sign tower"}})',
            'out["interiorShut"] = sf.problems(world(), doors, {"x-shop": {"interior": "generic"}})',
            'out["openInterior"] = sf.problems(world([(4, 7)]), doors, {"x-shop": {"interior": "generic"}})',
            'out["openNoRow"] = sf.problems(world([(4, 7)]), doors, {})',
            'out["openShut"] = sf.problems(world([(4, 7)]), doors, {"x-shop": {"shut": "a sign tower"}})',
            'out["typo"] = sf.problems(world(), doors, {"x-shop": {"shut": "a sign tower"}, "x-shpo": {"shut": "a sign tower"}})',
        ].join('\n'));
        assert.strictEqual(out.none.length, 1, out.none.join('\n'));
        assert.ok(has(out.none[0], 'Town', 'x-shop', '(4, 7)'), out.none[0]);
        assert.deepStrictEqual(out.reason, []);
        assert.strictEqual(out.interiorShut.length, 1, out.interiorShut.join('\n'));
        assert.ok(has(out.interiorShut[0], 'Town', 'x-shop', '(4, 7)'), out.interiorShut[0]);
        assert.deepStrictEqual(out.openInterior, []);
        assert.deepStrictEqual(out.openNoRow, [], 'an open front with no row (a konbini) is fine');
        assert.strictEqual(out.openShut.length, 1, out.openShut.join('\n'));
        assert.ok(has(out.openShut[0], 'Town', 'x-shop', 'ShopTown1'), out.openShut[0]);
        assert.strictEqual(out.typo.length, 1, out.typo.join('\n'));
        assert.ok(has(out.typo[0], 'x-shpo'), out.typo[0]);
    });

    test('shopfronts: the committed world passes; a row taken away names its door (#453)', () => {
        const out = python([
            'out["audit"] = sf.audit(".")',
            'cfg = json.load(open("config.json"))',
            'rows = {k: v for k, v in sf.FRONTS.items() if k != "sapporo-clock-tower"}',
            'out["missing"] = sf.problems(cfg, sf.door_sprites(), rows)',
            'doors = sf.door_sprites()',
            'out["house"] = doors["building-entrance-1_0_0"]',
            'out["jam"] = doors["karuizawa-shop-jam_0_0"]',
            'out["shrine"] = doors["shrine-building_0_0"]',
        ].join('\n'));
        assert.deepStrictEqual(out.audit, []);
        assert.strictEqual(out.missing.length, 1, out.missing.join('\n'));
        assert.ok(has(out.missing[0], 'Sapporo', 'sapporo-clock-tower', '(39, 18)'), out.missing[0]);
        assert.deepStrictEqual(out.house, [[1, 0]], 'the townhouse prefabs\' door is HOUSE_DOORS\'');
        assert.deepStrictEqual(out.jam, [[1, 3]]);
        assert.deepStrictEqual(out.shrine, [[1, 4]]);
    });

    test('shopfronts: the table and generate_houses.py agree, and no new front joins generic (#448, #453)', () => {
        const out = python([
            'import generate_houses as gh',
            'inside = {k: v["interior"] for k, v in sf.FRONTS.items() if "interior" in v}',
            'out["families"] = sorted(inside)',
            'out["types"] = sorted(gh.SHOP_TYPES)',
            'out["doors"] = sorted(k[:-len("_0_0")] for k in rg.SHOP_DOORS)',
            'out["unknown"] = sorted(v for v in inside.values() if v not in set(gh.SHOP_LAYOUTS) | set(gh.SHOP_BUILDERS))',
            'out["table"] = sf.table_problems()',
            'out["generic"] = gh.SHOP_LAYOUTS["generic"] is gh.SHOP',
            'out["onGeneric"] = sorted(k for k, v in inside.items() if v == "generic")',
            'def raises(family):',
            '    try:',
            '        sf.interior(family)',
            '    except AssertionError as e:',
            '        return str(e)',
            'out["shut"] = raises("sapporo-clock-tower")',
            'out["nothing"] = raises("nothing")',
            'out["bad"] = sf.table_problems({"a": {}, "b": {"interior": "crab", "shut": "x"}, "c": {"shut": " "}})',
        ].join('\n'));
        assert.deepStrictEqual(out.families, out.types, 'every front with an interior has a SHOP_TYPES row, and back');
        assert.deepStrictEqual(out.families, out.doors, 'every front with an interior has a SHOP_DOORS row, and back');
        assert.deepStrictEqual(out.unknown, [], 'an interior key with no layout or builder');
        assert.deepStrictEqual(out.table, []);
        assert.ok(out.generic, "SHOP_LAYOUTS['generic'] is the plain SHOP floor");
        // a front leaves this list when it gets a floor of its own; none joins it (#448)
        assert.deepStrictEqual(out.onGeneric, ['heiwa-shop-bakery', 'heiwa-shop-sake', 'heiwa-shop-woodcraft',
            'karuizawa-shop-bakery', 'karuizawa-shop-jam', 'karuizawa-shop-lounge', 'osaka-oni-kushikatsu', 'osaka-tachinomi']);
        assert.ok(out.shut && out.shut.includes('sapporo-clock-tower'), 'a front declared shut has no interior');
        assert.ok(out.nothing && out.nothing.includes('nothing'), 'a front with no row has no interior');
        assert.ok(['a:', 'b:', 'c:'].every(p => out.bad.some(l => l.startsWith(p))), out.bad.join('\n'));
    });

    test('shopfronts: check_generators.py runs the audit, and the docs say where the table is (#453)', () => {
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'shopfronts-'));
        try {
            const out = python([
                'import check_generators as cg',
                'out["inChecks"] = "shopfronts" in cg.CHECKS',
                'out["last"] = cg.CHECKS[-1] == cg.WORLDMAP',
                'out["committed"] = cg.check(["shopfronts"], ".")',
                'pal = json.load(open("config.json"))["tilePalette"]',
                // a town with a 7-Eleven whose door leads nowhere: a shut front with no row
                `root = ${JSON.stringify(tmp)}`,
                'json.dump({"tilePalette": pal, "rooms": {"Town": {"layers": [{"name": "Collidables",',
                '    "tiles": {"2,2": pal.index("seven-eleven_0_0")}}], "transporters": []}}}, open(os.path.join(root, "config.json"), "w"))',
                'out["shut"] = cg.check(["shopfronts"], root)',
            ].join('\n'));
            assert.ok(out.inChecks && out.last, 'shopfronts is a check, and make_worldmap stays the last');
            assert.deepStrictEqual(out.committed, {});
            assert.deepStrictEqual(Object.keys(out.shut), ['shopfronts']);
            assert.strictEqual(out.shut.shopfronts.length, 1, out.shut.shopfronts.join('\n'));
            assert.ok(has(out.shut.shopfronts[0], 'Town', 'seven-eleven', '(3, 5)'), out.shut.shopfronts[0]);
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
        const run = spawnSync('python3', ['tools/check_generators.py', 'shopfronts'],
            { cwd: GV2, encoding: 'utf8', timeout: 60000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
        assert.strictEqual(run.status, 0, run.stdout + run.stderr);
        assert.ok(run.stdout.includes('ok    shopfronts.py'), run.stdout);
        const doc = fs.readFileSync(path.join(GV2, 'docs', 'generators-and-checks.md'), 'utf8');
        assert.ok(doc.includes('tools/shopfronts.py') && doc.includes('FRONTS'), 'docs/generators-and-checks.md names the table');
    });
};
