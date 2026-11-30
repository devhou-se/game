// Issue #453: every shopfront door has a declared interior or a declared reason it stays shut
// (tools/shopfronts.py FRONTS), generate_houses.py takes a shop floor's layout from that row, and
// check_generators.py fails on a shut front door the table does not account for. A copy of an opened front that
// cannot open is accounted for by its SEALED row, and a stale SEALED row fails (#517).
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

    test('shopfronts: a copy that cannot open is passed by its SEALED row, and a stale SEALED row fails (#517)', () => {
        const out = python([
            // two x-shop fronts: at 3,4 (door (4, 7)) and at 13,4 (door (14, 7))
            'def world(transporters=((4, 7),)):',
            '    return {"tilePalette": ["x-shop_0_0"], "rooms": {"Town": {',
            '        "layers": [{"name": "Collidables", "tiles": {"3,4": 0, "13,4": 0}}],',
            '        "transporters": [{"gridX": x, "gridY": y, "targetRoom": "ShopTown_%d_%d" % (x, y)} for x, y in transporters]}}}',
            'doors = {"x-shop_0_0": [(1, 3)]}',
            'rows = {"x-shop": {"interior": "generic"}}',
            'seal = {("Town", (14, 7)): "no cell in front"}',
            'out["none"] = sf.problems(world(), doors, rows, {})',
            'out["sealed"] = sf.problems(world(), doors, rows, seal)',
            'out["opened"] = sf.problems(world(((4, 7), (14, 7))), doors, rows, seal)',
            'out["stray"] = sf.problems(world(), doors, rows, {**seal, ("Town", (1, 1)): "nothing there"})',
            'out["elsewhere"] = sf.problems(world(), doors, rows, {**seal, ("Nowhere", (1, 1)): "a small world"})',
            'out["notOpened"] = sf.problems(world(()), doors, {"x-shop": {"shut": "a sign tower"}}, seal)',
            'out["shape"] = sf.table_problems(sealed={("Town", (1, 1)): " "})',
            'out["shapeOk"] = sf.table_problems(sealed=seal)',
        ].join('\n'));
        assert.strictEqual(out.none.length, 1, out.none.join('\n'));
        assert.ok(has(out.none[0], '(14, 7)', 'declares the interior'), out.none[0]);
        assert.deepStrictEqual(out.sealed, []);
        assert.strictEqual(out.opened.length, 1, out.opened.join('\n'));
        assert.ok(has(out.opened[0], '(14, 7)', 'SEALED', 'ShopTown_14_7'), out.opened[0]);
        assert.strictEqual(out.stray.length, 1, out.stray.join('\n'));
        assert.ok(has(out.stray[0], '(1, 1)', 'SEALED'), out.stray[0]);
        assert.deepStrictEqual(out.elsewhere, [], 'a row for a room this world does not have is not looked at');
        assert.strictEqual(out.notOpened.length, 1, out.notOpened.join('\n'));
        assert.ok(has(out.notOpened[0], '(14, 7)', 'SEALED'), out.notOpened[0]);
        assert.strictEqual(out.shape.length, 1, out.shape.join('\n'));
        assert.deepStrictEqual(out.shapeOk, []);
    });

    test('shopfronts: the committed world passes; a row taken away names its door (#453)', () => {
        const out = python([
            'out["audit"] = sf.audit(".")',
            'cfg = json.load(open("config.json"))',
            'rows = {k: v for k, v in sf.FRONTS.items() if k != "shirakawa-gassho"}',    // the Clock Tower until it opened (#518); this is shut still
            'out["missing"] = sf.problems(cfg, sf.door_sprites(), rows)',
            'doors = sf.door_sprites()',
            'out["house"] = doors["building-entrance-1_0_0"]',
            'out["jam"] = doors["karuizawa-shop-jam_0_0"]',
            'out["shrine"] = doors["shrine-building_0_0"]',
            'out["hikone"] = doors["biwa-hikone-keep_0_0"]',
            'out["hall"] = doors["nara-daibutsuden_0_0"]',
            'out["keep"] = doors["okayama-keep_0_0"]',
            'out["himeji"] = doors["himeji-keep_0_0"]',
        ].join('\n'));
        assert.deepStrictEqual(out.audit, []);
        assert.strictEqual(out.missing.length, 1, out.missing.join('\n'));
        assert.ok(has(out.missing[0], 'Shirakawago', 'shirakawa-gassho', '(20, 27)'), out.missing[0]);
        assert.deepStrictEqual(out.house, [[1, 0]], 'the townhouse prefabs\' door is HOUSE_DOORS\'');
        assert.deepStrictEqual(out.jam, [[1, 3]]);
        assert.deepStrictEqual(out.shrine, [[1, 4]]);
        assert.deepStrictEqual(out.hikone, [[2, 5], [3, 5]], "Hikone's keep: the gate in its base (#523)");
        assert.deepStrictEqual(out.hall, [[5, 7], [6, 7]], 'a landmark\'s pair of doors comes from SHOP_DOORS (#522)');
        assert.deepStrictEqual(out.keep, [[3, 6], [4, 6]], 'a landmark\'s pair of doors comes from SHOP_DOORS (#521)');
        assert.deepStrictEqual(out.himeji, [[5, 7], [6, 7]], 'both Himeji gate cells come from SHOP_DOORS (#520)');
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
            'out["shut"] = raises("sapporo-tv-tower")',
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
        assert.ok(out.shut && out.shut.includes('sapporo-tv-tower'), 'a front declared shut has no interior');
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

    test('shopfronts: the Shinsekai gacha fronts and sign tower A say why they are shut, and the docs list Osaka (#476)', () => {
        const out = python([
            'out["rows"] = {k: v for k, v in sf.FRONTS.items() if k.startswith("osaka-")}',
            'out["landmark"] = sf.LANDMARK',
            'cfg = json.load(open("config.json"))',
            'out["fronts"] = [dict(f, origin=list(f["origin"])) for f in sf.survey(cfg, sf.door_sprites()) if f["room"] == "Osaka"]',
        ].join('\n'));
        for (const key of ['osaka-gacha-row', 'osaka-gacha-single']) {
            const reason = out.rows[key].shut;
            assert.ok(reason && /pavement/.test(reason) && /no entrance/.test(reason), `${key}: ${reason}`);
            assert.ok(!/#\d+/.test(reason), `${key} names no issue: ${reason}`);
        }
        assert.strictEqual(out.rows['osaka-sign-tower-a'].shut, 'a sign tower, not a shop (drawn, not placed)');
        const doc = fs.readFileSync(path.join(GV2, 'docs', 'landmarks-and-towns.md'), 'utf8');
        const list = doc.slice(doc.indexOf("**Osaka's shopfronts, entered or shut**"), doc.indexOf('**Adding a landmark**'));
        assert.ok(list.length > 0, "docs/landmarks-and-towns.md has the list");
        for (const f of out.fronts) {
            const row = out.rows[f.family];
            if (!row || !row.interior) continue;
            // (a front with a pair of doors, Tsutenkaku's, leads into one room by both)
            assert.ok(new Set(f.leads).size === 1 && list.includes('`' + f.leads[0] + '`'), `${f.family}: the list names ${f.leads}`);
        }
        // landmarks have no door to audit: the survey table lists them, this list says so in prose
        for (const key of Object.keys(out.rows)) if (out.rows[key].shut !== out.landmark) assert.ok(list.includes('`' + key + '`'), `the list names ${key}`);
    });

    test('shopfronts: a landmark is a front like any other (#498)', () => {
        const out = python([
            'cfg = json.load(open("config.json"))',
            'doors = sf.door_sprites()',
            'standing = sf.survey(cfg, doors)',
            'first = next((f for f in standing if sf.FRONTS.get(f["family"], {}).get("shut") == sf.LANDMARK), None)',
            'if first:',
            '    family = first["family"]',
            '    copies = [f for f in standing if f["family"] == family]',
            '    out["family"] = family',
            '    out["copies"] = len(copies)',
            '    rows = {**sf.FRONTS, family: {"interior": "x"}}',
            '    rg.SHOP_DOORS[family + "_0_0"] = doors[family + "_0_0"]',
            '    out["table"] = sf.table_problems(rows)',
            '    out["shut"] = sf.problems(cfg, doors, rows)',
            '    for f in copies:',
            '        x, y = f["doors"][0]',
            '        cfg["rooms"][f["room"]].setdefault("transporters", []).append({"gridX": x, "gridY": y, "targetRoom": "Inside"})',
            '    out["open"] = sf.problems(cfg, doors, rows)',
            '    out["openCommitted"] = sf.problems(cfg, doors)',
        ].join('\n'));
        if (!out.family) return; // every landmark with a door point has opened
        assert.deepStrictEqual(out.table, [], 'a landmark with an interior row and a SHOP_DOORS row is a well-formed front');
        assert.strictEqual(out.shut.length, out.copies, out.shut.join('\n'));
        assert.ok(out.shut.every(l => has(l, out.family, 'declares the interior')), out.shut.join('\n'));
        assert.deepStrictEqual(out.open, [], 'an opened landmark with an interior row passes');
        assert.strictEqual(out.openCommitted.length, out.copies, out.openCommitted.join('\n'));
        assert.ok(out.openCommitted.every(l => has(l, out.family, 'declared shut but it leads into')), out.openCommitted.join('\n'));
    });

    test('shopfronts: a row for a building another generator opens is stale (#498)', () => {
        const out = python([
            'out["stale"] = sf.table_problems({"fukuoka-tower": {"shut": sf.LANDMARK}})',
            'out["committed"] = sf.table_problems()',
        ].join('\n'));
        assert.ok(out.stale.some(l => l.startsWith('fukuoka-tower:') && l.includes('OWNED_DOORS')), out.stale.join('\n'));
        assert.deepStrictEqual(out.committed, []);
    });

    test('shopfronts: the doorless buildings of the survey are declared, and their reasons hold (#479)', () => {
        const out = python([
            'import blog_to_npc as bn',
            'cfg = json.load(open("config.json"))',
            'pal = cfg["tilePalette"]',
            'doors = sf.door_sprites()',
            'def placed(room, family):',
            '    return sorted([int(v) for v in xy.split(",")] for layer in cfg["rooms"][room]["layers"]',
            '                  for xy, i in layer.get("tiles", {}).items() if pal[i] == family + "_0_0")',
            'families = ["tanukikoji-south-row-a", "tanukikoji-south-row-b"]',
            'out["shut"] = {f: sf.FRONTS.get(f, {}).get("shut", "") for f in families}',
            'out["doors"] = [f for f in families if f + "_0_0" in doors]',
            'rows = sorted(c for f in families for c in placed("Sapporo", f))',
            'out["rows"] = rows',
            'reach = bn.reachable_cells(cfg, "Sapporo")',
            'out["faceReached"] = [[x + d, 43] for x, y in rows for d in range(3) if (x + d, 43) in reach]',
            'out["roofReached"] = [(x + 1, 40) in reach for x, y in rows]',
            'out["booth"] = sf.FRONTS.get("zoo-ticket-booth", {}).get("shut", "")',
            'out["boothDoor"] = "zoo-ticket-booth_0_0" in doors',
            'out["boothAt"] = placed("Asahikawa", "zoo-ticket-booth")',
            'out["boothIn"] = [t["targetRoom"] for t in cfg["rooms"]["Asahikawa"].get("transporters", [])',
            '                  if 34 <= t["gridX"] <= 35 and 23 <= t["gridY"] <= 25]',
        ].join('\n'));
        for (const [family, reason] of Object.entries(out.shut)) {
            assert.ok(reason.startsWith('no door drawn:'), `${family}: ${reason}`);
        }
        assert.deepStrictEqual(out.doors, [], 'a door point or SHOP_DOORS row was added: open it instead');
        assert.deepStrictEqual(out.rows, [[17, 40], [20, 40], [23, 40], [26, 40], [34, 40], [37, 40], [40, 40]]);
        assert.deepStrictEqual(out.faceReached, [], "the south row's face can be walked to: it is no longer a back wall");
        assert.ok(out.roofReached.every(Boolean), 'the roof row is walked under from the arcade');
        assert.ok(out.booth.startsWith('no door drawn:'), out.booth);
        assert.ok(!out.boothDoor, 'the ticket booth carries a door now: open it instead');
        assert.deepStrictEqual(out.boothAt, [[34, 23]]);
        assert.deepStrictEqual(out.boothIn, [], 'a transporter stands in the ticket booth');
    });

    test('landmarks: the survey table and FRONTS list the same sealed landmarks, and the rule says they open (#498)', () => {
        const doc = fs.readFileSync(path.join(GV2, 'docs', 'landmarks-and-towns.md'), 'utf8').split('\n');
        const start = doc.findIndex(l => l.startsWith('### Sealed landmarks'));
        assert.ok(start >= 0, 'docs/landmarks-and-towns.md has a "### Sealed landmarks" section');
        let end = doc.findIndex((l, i) => i > start && l.startsWith('### '));
        if (end < 0) end = doc.length;
        const rows = doc.slice(start, end).map(l => l.match(/^\| `([a-z0-9-]+)` \| `([A-Za-z]+)` \|/)).filter(Boolean).map(m => [m[1], m[2]]);
        assert.ok(rows.length > 0, 'the section has a table');
        const families = rows.map(r => r[0]);
        assert.strictEqual(new Set(families).size, families.length, `a family listed twice: ${families.join(', ')}`);
        const out = python([
            `rows = ${JSON.stringify(rows)}`,
            'cfg = json.load(open("config.json"))',
            'pal = cfg["tilePalette"]',
            'out["landmark"] = sf.LANDMARK',
            'out["landmarks"] = sorted(k for k, v in sf.FRONTS.items() if v.get("shut") == sf.LANDMARK)',
            'out["shut"] = sorted(k for k, v in sf.FRONTS.items() if "shut" in v)',
            'def stands(family, room):',
            '    key = family + "_0_0"',
            '    if key not in pal:',
            '        return False',
            '    i = pal.index(key)',
            '    return any(i in layer.get("tiles", {}).values() for layer in cfg["rooms"].get(room, {}).get("layers", []))',
            'out["stands"] = {f"{f} {r}": stands(f, r) for f, r in rows}',
        ].join('\n'));
        const missing = out.landmarks.filter(f => !families.includes(f));
        assert.deepStrictEqual(missing, [], 'every shut=LANDMARK row of FRONTS is in the survey table');
        // Tsutenkaku opened (#519): out of the table, into its own interior
        assert.ok(!families.includes('osaka-tsutenkaku'), 'Tsutenkaku left the survey table');
        assert.ok(fs.readFileSync(path.join(GV2, 'tools', 'shopfronts.py'), 'utf8').includes("'osaka-tsutenkaku': dict(interior='tsutenkaku'),"));
        // ...and Tokyo Tower (#500), into Foot Town and its deck
        assert.ok(!families.includes('tokyo-tower'), 'Tokyo Tower left the survey table');
        assert.ok(fs.readFileSync(path.join(GV2, 'tools', 'shopfronts.py'), 'utf8').includes("'tokyo-tower': dict(interior='tokyo-tower'),"));
        const opened = families.filter(f => !out.shut.includes(f));
        assert.deepStrictEqual(opened, [], 'every landmark in the table has a shut row in FRONTS: an opened one leaves the table');
        const nowhere = Object.keys(out.stands).filter(k => !out.stands[k]);
        assert.deepStrictEqual(nowhere, [], 'every landmark in the table stands in its room');
        assert.ok(out.landmark.startsWith('no interior yet') && out.landmark.includes('#436'), out.landmark);
        const rule = fs.readFileSync(path.join(GV2, 'docs', 'working-on-issues.md'), 'utf8').replace(/\s+/g, ' ');
        assert.ok(rule.includes('No sealed buildings'), 'working-on-issues.md keeps the rule');
        assert.ok(!rule.includes('except landmarks'), 'the rule no longer excepts landmarks');
        assert.ok(rule.includes('landmarks-and-towns.md'), 'the rule points at the survey');
    });
};
