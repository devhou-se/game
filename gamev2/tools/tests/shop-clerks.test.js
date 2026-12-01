// Shop staff (issues #466, #540): staff NPCs standing still at the counter of the shop floors whose layout has a
// `clerk` cell, or on the customers' side at its `server` cell (tools/generate_houses.py: the layout's `clerk` /
// `server`, the front's row in SHOP_CLERKS / SHOP_SERVERS). Rooms are found by their `shop` marker and display name.
module.exports = ({ test, assert, fs, path, GV2, worldWith }) => {
    const { spawnSync } = require('child_process');
    const tiles = (room, layer) => (room.layers.find((l) => l.name === layer) || { tiles: {} }).tiles;
    // the shops with a clerk: display name -> [the name over their head, the sprite set]
    const CLERKS = {
        'Souvenirs · Sapporo': ['Shopkeeper', 'sam'], 'Crab shop · Sapporo': ['Fishmonger', 'khoi'],
        'Drugstore · Sapporo': ['Pharmacist', 'xander'],
        'Sake bar · Asahikawa': ['Bartender', 'khoi'], 'Bakery · Asahikawa': ['Baker', 'xander'],
        'Woodcraft · Asahikawa': ['Shopkeeper', 'sam'],
        'Souvenirs · Karuizawa': ['Shopkeeper', 'khoi'],
        'Crab house · Osaka': ['Chef', 'xander'], 'Kushikatsu · Osaka': ['Cook', 'khoi'], 'Stand bar · Osaka': ['Bartender', 'sam'],
        // the floors opened since that have a free cell at the till (#528)
        'Bookshop · Asahikawa': ['Bookseller', 'sam'], 'Shooting gallery · Osaka': ['Keeper', 'xander'],
    };
    const shops = (config) => Object.entries(config.rooms).filter(([, r]) => r.shop);
    const kinds = (hit) => hit.group === 'npc' ? 'npc/npc' : `${hit.group}/${hit.kind}`;

    // everybody else who works a shop floor (#540): behind a closed counter, or a server on the customers' side
    const STAFF = Object.assign(Object.fromEntries(Object.entries(CLERKS).map(([k, v]) => [k, [v]])), {
        'Ramen · Asahikawa 1': [['Cook', 'khoi'], ['Server', 'xander']], 'Ramen · Asahikawa 2': [['Cook', 'sam'], ['Server', 'khoi']],
        'Ramen · Asahikawa 3': [['Cook', 'xander'], ['Server', 'sam']], 'Ramen · Toyama': [['Cook', 'sam'], ['Server', 'khoi']],
        'Tokyo Tower · Shiba Park': [['Attendant', 'khoi']], 'Ramen · Osaka': [['Cook', 'khoi'], ['Server', 'xander']],
        'Gyoza izakaya · Osaka': [['Cook', 'xander']], 'Okonomiyaki · Osaka': [['Server', 'sam']],
        'Whisky bar · Kanazawa': [['Bartender', 'sam']], 'Shogi parlour · Osaka': [['Keeper', 'sam']],
        'Nakamise · Asakusa 1': [['Stallkeeper', 'khoi']], 'Nakamise · Asakusa 2': [['Stallkeeper', 'sam']],
        'Karaoke bar · Sapporo': [['Bartender', 'xander']], 'Arcade · Osaka': [['Attendant', 'khoi']],
        'Teahouse · Kanazawa 1': [['Hostess', 'sam']], 'Teahouse · Kanazawa 2': [['Hostess', 'xander']],
        'Teahouse · Kanazawa 3': [['Hostess', 'sam']], 'Teahouse · Kanazawa 4': [['Hostess', 'xander']],
        // Karuizawa's baker and bartender behind their counters (#562)
        'Bakery · Karuizawa': [['Baker', 'sam']], 'Lounge · Karuizawa': [['Bartender', 'xander']],
    });

    test('every shop floor but Zuihoden has its staff, at a till or on the customers\' side, and neighbours never look alike (#466, #528, #540)', () => {
        const { world, config } = worldWith(false);
        const named = new Set();
        const rows = {};
        for (const [key, room] of shops(config)) {
            if (!(room.name in STAFF)) {
                assert.deepStrictEqual(room.npcs, [], `${room.name}: somebody works here`);
                continue;
            }
            named.add(room.name);
            assert.deepStrictEqual(room.npcs.map((n) => [n.name, n.sprite]), STAFF[room.name].map(([who, base]) => [who, `${base}_front`]), room.name);
            world.enter(key, room.transporters[0].gridX, room.transporters[0].gridY - 1);
            const floor = tiles(room, 'Floor'), solid = tiles(room, 'Colliders');
            for (const n of room.npcs) {
                const at = `${room.name} ${n.name}`, base = n.sprite.replace(/_front$/, '');
                assert.strictEqual(n.staff, true, at);
                assert.strictEqual(n.stationary, true, at);
                assert.ok(!n.states && !n.trip, `${at}: dated`);
                assert.ok(['khoi', 'sam', 'xander'].includes(base), base);
                for (const dir of ['down', 'right', 'up']) assert.ok(config.spriteMetadata[n.directionalSprites[dir]], `${at}: ${dir}`);
                assert.strictEqual(n.dialogue.length, 2, at);
                for (const line of n.dialogue) assert.ok(typeof line === 'string' && line.length > 0 && line.length <= 60 && /^[\x20-\x7e]+$/.test(line), `"${line}"`);
                const cell = `${n.gridX},${n.gridY}`;
                // what they tend is a till (the arcade sells nothing: its attendant tends nothing)
                if (room.name === 'Arcade · Osaka') assert.strictEqual(n.tends, undefined, at);
                else assert.strictEqual((world.served(world.room.npcs.find((m) => m.name === n.name)) || {}).group, 'shop', `${at}: tends no till`);
                if (cell in solid) {
                    // behind a closed counter: the till right below them
                    assert.deepStrictEqual(n.tends, [n.gridX, n.gridY + 1], `${at}: not behind what they tend`);
                } else {
                    // on lit floor, out of the door's column
                    assert.ok(floor[cell] && floor[cell] !== 'office-void-autotile_center', `${at}: off the floor`);
                    assert.ok(room.transporters.every((t) => t.gridX !== n.gridX), `${at}: in line with the door`);
                }
            }
            const row = `${room.shop.host}:${room.shop.door[1]}`;
            (rows[row] = rows[row] || []).push([room.shop.door[0], room.npcs.map((n) => n.sprite).slice(0, 1)]);   // the one at the till: three looks cannot keep two apart from a neighbour's two
            if (room.npcs.length > 1) assert.strictEqual(new Set(room.npcs.map((n) => n.sprite)).size, room.npcs.length, `${room.name}: two staff look alike`);
        }
        assert.deepStrictEqual([...named].sort(), Object.keys(STAFF).sort(), 'a shop with staff is missing');
        // three sprite sets: the next staffed door along a row never shares a look (#528, #540)
        for (const [row, doors] of Object.entries(rows)) {
            const looks = doors.sort((a, b) => a[0] - b[0]).map(([, l]) => l);
            for (let i = 1; i < looks.length; i++) assert.ok(!looks[i].some((l) => looks[i - 1].includes(l)), `${row}: neighbouring staff look alike`);
        }
    });

    test('you can walk into every clerked shop, talk to the clerk and still buy, and the clerk takes no kind of bump away (#466)', () => {
        // every kind of bump from the floor reached from the door, with the room's people standing where they stand
        const bumps = (world, key, room) => {
            world.enter(room.shop.host, room.shop.door[0], room.shop.door[1] + 1);
            const inn = world.step('n');
            assert.strictEqual(inn.transported && inn.transported.to, key, `${room.name}: the door does not open`);
            const { x: ax, y: ay } = world.here();
            const floor = tiles(room, 'Floor'), solid = tiles(room, 'Colliders');
            const taken = new Set(room.npcs.map((n) => `${n.gridX},${n.gridY}`));
            const free = new Set(Object.keys(floor).filter((c) => floor[c] !== 'office-void-autotile_center' && !(c in solid) && !taken.has(c)));
            const seen = new Set([`${ax},${ay}`]), todo = [[ax, ay]], got = {};
            while (todo.length) {
                const [x, y] = todo.pop();
                for (const [tx, ty] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
                    const cell = `${tx},${ty}`;
                    if (free.has(cell) && !seen.has(cell)) { seen.add(cell); todo.push([tx, ty]); }
                    const hit = world.interactionAt(tx, ty);
                    if (hit) got[kinds(hit)] = hit;
                }
            }
            assert.strictEqual(seen.size, free.size, `${room.name}: floor nobody can reach round the clerk`);
            return got;
        };
        const { world, config } = worldWith(false);
        const nobody = worldWith(false, (c) => { for (const r of Object.values(c.rooms)) if (r.shop) r.npcs = []; });
        for (const [key, room] of shops(config).filter(([, r]) => r.name in CLERKS)) {
            const got = bumps(world, key, room);
            assert.ok(got['npc/npc'], `${room.name}: the clerk cannot be talked to`);
            assert.deepStrictEqual([got['npc/npc'].npc.name, got['npc/npc'].npc.dialogue], [room.npcs[0].name, room.npcs[0].dialogue], room.name);
            assert.ok(Object.keys(got).some((k) => k.startsWith('shop/')), `${room.name}: the counter does not sell`);
            const before = bumps(nobody.world, key, nobody.config.rooms[key]);
            assert.deepStrictEqual(Object.keys(got).filter((k) => k !== 'npc/npc').sort(), Object.keys(before).sort(), `${room.name}: the clerk takes a bump away`);
        }
    });

    test('generate_houses.py refuses a clerk off the counter, on furniture, in the door\'s column or shutting floor off, a server off the floor or in the door\'s column, and builds nobody without a cell (#466, #540)', () => {
        const snippet = [
            'import json, sys',
            'import roomgen as rg', 'import generate_houses as gh',
            'rg.load_config()',
            'out = {}',
            'def build(layout, family="heiwa-shop-bakery", key="generic"):',
            '    old, oldc = gh.SHOP_LAYOUTS[key], dict(gh.SHOP_CLERKS)',
            '    gh.SHOP_LAYOUTS[key] = layout',
            '    try:',
            '        room, _ = gh.build_shop("T", "Asahikawa", (0, 0), family)',
            '        return [[n["gridX"], n["gridY"], n["name"]] for n in room["npcs"]]',
            '    except AssertionError as e:',
            '        return str(e)',
            '    finally:',
            '        gh.SHOP_LAYOUTS[key] = old',
            '        gh.SHOP_CLERKS.clear(); gh.SHOP_CLERKS.update(oldc)',
            'floor = lambda rows: dict(gh.SHOP, floor=rows)',
            'out["ok"] = build(gh.SHOP)',
            'out["furniture"] = build(dict(gh.SHOP, clerk=(1, 2, "Cc")))',
            'out["away"] = build(dict(gh.SHOP, clerk=(4, 3, "Cc")))',
            'out["door"] = build(dict(floor(["SS...SS", ".......", "..Cc...", ".......", "P.....P"]), clerk=(3, 1, "Cc")))',
            'out["shut"] = build(dict(floor(["SS...SS", ".......", "CcBbBb.", ".......", "P.....P"]), clerk=(6, 2, "CcBb")))',
            'gh.SHOP_CLERKS.pop("heiwa-shop-bakery"); out["norow"] = build(gh.SHOP)',
            'out["ramen"] = build(gh.SHOP_LAYOUTS["ramenya"], family="ramen-shoyu-front", key="ramenya")',
            // a clerk off free floor stands right above the counter (#540); a server is on free floor, off the door's column
            'ramen = gh.SHOP_LAYOUTS["ramenya"]',
            'out["closed"] = build(dict(ramen, clerk=(0, 1, "Kk")), family="ramen-shoyu-front", key="ramenya")',
            'out["kitchen"] = build(dict(ramen, clerk=(3, 0, "Kk")), family="ramen-shoyu-front", key="ramenya")',
            'out["serverOff"] = build(dict(ramen, server=(6, 2, "Kk")), family="ramen-shoyu-front", key="ramenya")',
            'out["serverDoor"] = build(dict(ramen, server=(3, 4, "Kk")), family="ramen-shoyu-front", key="ramenya")',
            'out["serverRow"] = build(dict(gh.SHOP, server=(4, 3, "Cc")), family="heiwa-shop-sake")',
            'print("\\n" + json.dumps(out))',
        ].join('\n');
        const run = spawnSync('python3', ['-c', snippet], { cwd: GV2, encoding: 'utf8', maxBuffer: 1 << 26, timeout: 60000,
            env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        assert.deepStrictEqual(out.ok, [[8, 6, 'Baker']]);
        assert.match(out.furniture, /not on free floor/);
        assert.match(out.away, /not behind the counter/);
        assert.match(out.door, /in line with the door/);
        assert.match(out.shut, /shuts off/);
        assert.match(out.norow, /no row in SHOP_CLERKS/);
        assert.deepStrictEqual(out.ramen, [[9, 6, 'Cook'], [12, 8, 'Server']]);
        assert.deepStrictEqual(out.closed, [[6, 6, 'Cook'], [12, 8, 'Server']], 'the aisle at the counter\'s west end');
        assert.match(out.kitchen, /not on free floor, nor behind the counter/);
        assert.match(out.serverOff, /server .* is not on free floor/);
        assert.match(out.serverDoor, /server .* stands in line with the door/);
        assert.match(out.serverRow, /no row in SHOP_SERVERS/);
    });
};
