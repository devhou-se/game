// Shop clerks (issue #466): one staff NPC standing still at the counter of the shop floors whose layout has a
// `clerk` cell (tools/generate_houses.py: the layout's `clerk`, the front's row in SHOP_CLERKS). Rooms are found
// by their `shop` marker and display name, never by key: shop keys renumber when a front is opened.
module.exports = ({ test, assert, fs, path, GV2, worldWith }) => {
    const { spawnSync } = require('child_process');
    const tiles = (room, layer) => (room.layers.find((l) => l.name === layer) || { tiles: {} }).tiles;
    // the shops with a clerk: display name -> [the name over their head, the sprite set]
    const CLERKS = {
        'Souvenirs · Sapporo': ['Shopkeeper', 'sam'], 'Crab shop · Sapporo': ['Fishmonger', 'khoi'],
        'Drugstore · Sapporo': ['Pharmacist', 'xander'],
        'Sake bar · Asahikawa': ['Bartender', 'khoi'], 'Bakery · Asahikawa': ['Baker', 'xander'],
        'Woodcraft · Asahikawa': ['Shopkeeper', 'sam'],
        'Bakery · Karuizawa': ['Baker', 'sam'], 'Souvenirs · Karuizawa': ['Shopkeeper', 'khoi'],
        'Lounge · Karuizawa': ['Bartender', 'xander'],
        'Crab house · Osaka': ['Chef', 'xander'], 'Kushikatsu · Osaka': ['Cook', 'khoi'], 'Stand bar · Osaka': ['Bartender', 'sam'],
        // the floors opened since that have a free cell at the till (#528)
        'Bookshop · Asahikawa': ['Bookseller', 'sam'], 'Shooting gallery · Osaka': ['Keeper', 'xander'],
    };
    const shops = (config) => Object.entries(config.rooms).filter(([, r]) => r.shop);
    const kinds = (hit) => hit.group === 'npc' ? 'npc/npc' : `${hit.group}/${hit.kind}`;

    test('the fourteen shops with a free cell at the counter have one staff clerk there, and every other shop has nobody (#466, #528)', () => {
        const { world, config } = worldWith(false);
        const named = new Set();
        const rows = {};
        for (const [key, room] of shops(config)) {
            if (!(room.name in CLERKS)) {
                assert.deepStrictEqual(room.npcs, [], `${room.name}: somebody works here`);
                continue;
            }
            named.add(room.name);
            const [who, base] = CLERKS[room.name];
            assert.strictEqual(room.npcs.length, 1, room.name);
            const n = room.npcs[0];
            assert.strictEqual(n.staff, true, room.name);
            assert.strictEqual(n.stationary, true, room.name);
            assert.ok(!n.states && !n.trip, `${room.name}: the clerk is dated`);
            assert.deepStrictEqual([n.name, n.sprite], [who, `${base}_front`], room.name);
            assert.ok(['khoi', 'sam', 'xander'].includes(base), base);
            for (const dir of ['down', 'right', 'up']) assert.ok(config.spriteMetadata[n.directionalSprites[dir]], `${room.name}: ${dir}`);
            assert.strictEqual(n.dialogue.length, 2, room.name);
            for (const line of n.dialogue) assert.ok(typeof line === 'string' && line.length > 0 && line.length <= 60, `"${line}"`);
            // the clerk's cell: lit floor, nothing solid, out of the door's column, at a till
            const cell = `${n.gridX},${n.gridY}`;
            const floor = tiles(room, 'Floor');
            assert.ok(floor[cell] && floor[cell] !== 'office-void-autotile_center', `${room.name}: the clerk is off the floor`);
            assert.ok(!(cell in tiles(room, 'Colliders')), `${room.name}: the clerk stands on a collider`);
            assert.ok(room.transporters.every((t) => t.gridX !== n.gridX), `${room.name}: the clerk stands in line with the door`);
            world.enter(key, room.transporters[0].gridX, room.transporters[0].gridY - 1);
            const till = [[0, 1], [-1, 0], [1, 0]].some(([dx, dy]) => {
                const hit = world.interactionAt(n.gridX + dx, n.gridY + dy);
                return hit && hit.group === 'shop';
            });
            assert.ok(till, `${room.name}: the clerk is not at the counter`);
            const row = `${room.shop.host}:${room.shop.door[1]}`;
            (rows[row] = rows[row] || []).push([room.shop.door[0], base]);
        }
        assert.deepStrictEqual([...named].sort(), Object.keys(CLERKS).sort(), 'a shop with a clerk is missing');
        // three sprite sets and four clerked doors on Heiwa-dori: the next clerk along a row never looks alike (#528)
        for (const [row, doors] of Object.entries(rows)) {
            const bases = doors.sort((a, b) => a[0] - b[0]).map(([, base]) => base);
            for (let i = 1; i < bases.length; i++) assert.notStrictEqual(bases[i], bases[i - 1], `${row}: neighbouring clerks look alike`);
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

    test('generate_houses.py refuses a clerk off the counter, on furniture, in the door\'s column or shutting floor off, and builds nobody without a clerk cell (#466)', () => {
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
        assert.deepStrictEqual(out.ramen, []);
    });
};
