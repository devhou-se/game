// The Devhouses (issues #69, #552): Tokyo and Osaka, and devhouse 2's Shiogama, Kita, Kanazawa and Fukuoka.
// tools/generate_devhouses.py, tools/generate_devhouse_art.py, the Devhouse row of roomgen.OWNED_DOORS, and the
// flavour and glow rows of what stands in them.
module.exports = ({ test, assert, fs, path, vm, GV2, ctx, game, worldWith, require: need }) => {
    const { spawnSync } = need('child_process');
    const os = need('os');
    const cfg = () => JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const tiles = (room, layer) => (room.layers.find((l) => l.name === layer) || { tiles: {} }).tiles;
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));   // out of the vm's realm
    const src = (f) => fs.readFileSync(path.join(GV2, 'src', f), 'utf8');
    const tool = (f) => fs.readFileSync(path.join(GV2, 'tools', f), 'utf8');
    const VOID = 'office-void-autotile_center';
    const DROP = 'devhouse-drop_0_0';           // the void over Kita's courtyard, showing the floor below (#558)
    const isVoid = (c, id) => c.tilePalette[id] === VOID || c.tilePalette[id] === DROP;
    // city: its host room, the building's sprite, where it stands, its door, the door's column on the sprite
    // (roomgen.DEVHOUSE_DOORS), its floor labels bottom to top, which of them is the street's, the map's place
    const HOUSES = {
        Tokyo: { host: 'Park', sprite: 'devhouse-tokyo_0_0', at: [10, 9], door: [13, 16], col: 3,
            labels: ['1F', '2F', '3F', '4F', '5F', '6F'], ground: 0, place: 'TokyoCity' },
        Osaka: { host: 'Osaka', sprite: 'devhouse-osaka_0_0', at: [9, 10], door: [10, 16], col: 1,
            labels: ['1F', '2F', '3F', '4F'], ground: 0, place: 'Osaka' },
        Shiogama: { host: 'Sendai', sprite: 'devhouse-shiogama_0_0', at: [50, 39], door: [53, 43], col: 3,
            labels: ['1F', '2F'], ground: 0, place: 'Sendai' },
        Kita: { host: 'Shinjuku', sprite: 'devhouse-kita_0_0', at: [31, 16], door: [32, 20], col: 1,
            labels: ['B1', '1F', '2F', '3F'], ground: 1, place: 'TokyoCity' },
        Kanazawa: { host: 'Kanazawa', sprite: 'devhouse-kanazawa_0_0', at: [14, 44], door: [15, 48], col: 1,
            labels: ['1F', '2F'], ground: 0, place: 'Kanazawa' },
        Fukuoka: { host: 'Fukuoka', sprite: 'devhouse-fukuoka_0_0', at: [51, 8], door: [54, 10], col: 3,
            labels: ['1F'], ground: 0, place: 'Fukuoka' },
    };
    // floors are indexed bottom up, 0 to top(city); key(city, i) is floor i's room
    const key = (city, i) => `Devhouse${city}${HOUSES[city].labels[i]}`;
    const floors = (city) => HOUSES[city].labels.map((_, i) => i);
    const top = (city) => HOUSES[city].labels.length - 1;
    const ALL = Object.keys(HOUSES).flatMap((city) => floors(city).map((i) => key(city, i)));
    const NEW = ['Shiogama', 'Kita', 'Kanazawa', 'Fukuoka'];         // #552's four
    const DIRS = { n: [0, -1], s: [0, 1], e: [1, 0], w: [-1, 0] };
    // where every copy of a sprite stands in a room, whatever its layer: [[x, y], ...]
    const at = (room, c, sprite) => room.layers.flatMap((l) => Object.entries(l.tiles))
        .filter(([, id]) => c.tilePalette[id] === `${sprite}_0_0`).map(([cell]) => cell.split(',').map(Number));
    // a cell you can stand on, from the config alone: in the room, floored, nothing solid on it
    const free = (c, roomKey, x, y) => {
        const room = c.rooms[roomKey], floor = tiles(room, 'Floor')[`${x},${y}`];
        return x >= 0 && y >= 0 && x < room.worldWidth / 64 && y < room.worldHeight / 64 &&
            floor !== undefined && !isVoid(c, floor) && !(`${x},${y}` in tiles(room, 'Colliders'));
    };
    // a wall on a line between two rows (#558) between two cells of a room: a tile whose sprite's metadata has `edge`
    const walled = (c, roomKey, x, y, x2, y2) => {
        const edges = new Set();
        for (const l of c.rooms[roomKey].layers) {
            for (const [cell, id] of Object.entries(l.tiles)) if ((c.spriteMetadata[c.tilePalette[id]] || {}).edge === 's') edges.add(cell);
        }
        return game('RoomManager').wallBetween(edges, x, y, x2, y2);
    };
    const exit = (c, roomKey, x, y) => c.rooms[roomKey].transporters.some((t) => t.gridX === x && t.gridY === y);
    const stand = (c, roomKey, x, y) => free(c, roomKey, x, y) && !exit(c, roomKey, x, y);      // ...and stay on
    // the stair of floor i that leads to floor j, and the street mat (j = null)
    const way = (c, city, i, j) => c.rooms[key(city, i)].transporters.filter((t) => t.targetRoom === (j === null ? HOUSES[city].host : key(city, j)));
    /**
     * THE HELD-KEY RULE. A room change does not let go of a held key, so the step that took you through an exit
     * is taken again from the cell you arrive on. Every exit of `rooms`, entered in each direction it can be
     * entered from, whose repeated step lands on another exit: ["DevhouseTokyo1F 14,11 s -> DevhouseTokyo2F 13,11"].
     */
    const bounces = (c, rooms) => {
        const out = [], entered = {};
        for (const [roomKey, list] of rooms) {
            for (const t of list) {
                const id = `${roomKey} ${t.gridX},${t.gridY}`;
                entered[id] = 0;
                for (const [dir, [dx, dy]] of Object.entries(DIRS)) {
                    if (!stand(c, roomKey, t.gridX - dx, t.gridY - dy) || walled(c, roomKey, t.gridX - dx, t.gridY - dy, t.gridX, t.gridY)) continue;
                    entered[id]++;
                    if (exit(c, t.targetRoom, t.targetX + dx, t.targetY + dy)) out.push(`${id} ${dir} -> ${t.targetRoom} ${t.targetX + dx},${t.targetY + dy}`);
                }
            }
        }
        return { out, entered };
    };
    const exitsOf = (c) => ALL.map((k) => [k, c.rooms[k].transporters])
        .concat(Object.values(HOUSES).map((h) => [h.host, c.rooms[h.host].transporters.filter((t) => /^Devhouse/.test(t.targetRoom))]));
    // a scratch project a generator can be run in: its own config.json, everything else linked
    const scratch = (fn) => {
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gamev2-devhouse-'));
        try {
            for (const d of ['tools', 'assets', 'tiled']) fs.symlinkSync(path.join(GV2, d), path.join(tmp, d));
            fs.copyFileSync(path.join(GV2, 'config.json'), path.join(tmp, 'config.json'));
            return fn(tmp, () => fs.readFileSync(path.join(tmp, 'config.json'), 'utf8'));
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
    };
    const python = (args, cwd) => spawnSync('python3', args, { cwd: cwd || GV2, encoding: 'utf8', maxBuffer: 1 << 26,
        env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });

    test('the six Devhouses are a room a floor - Tokyo six, Osaka four, Kita four with a basement, Shiogama and Kanazawa two, Fukuoka one; only the street floor carries the street door, one door under the building (#69, #552)', () => {
        const c = cfg();
        assert.deepStrictEqual(Object.keys(c.rooms).filter((k) => /^Devhouse/.test(k)).sort(), ALL.slice().sort());
        assert.strictEqual(ALL.length, 19);
        for (const [city, h] of Object.entries(HOUSES)) {
            const host = c.rooms[h.host], solid = tiles(host, 'Colliders');
            for (const i of floors(city)) {
                const room = c.rooms[key(city, i)];
                assert.strictEqual(room.name, `Devhouse ${h.labels[i]} · ${city}`);
                // the street door is a kept door (roomgen.OWNED_DOORS) and the stairs are not: only the street floor says
                // `door`; a floor counts from the street, 1 there and -1 under it
                const floor = i >= h.ground ? i - h.ground + 1 : i - h.ground;
                assert.deepStrictEqual(room.devhouse, i === h.ground ? { door: h.door, floor, host: h.host } : { floor, host: h.host }, key(city, i));
                assert.deepStrictEqual([room.interior, room.shopEnabled, room.npcs], [true, false, []], key(city, i));
                assert.ok(!room.house && !room.lobby, 'not a house of the roll-out, not a lobby');
            }
            const street = key(city, h.ground);
            // the building stands once, on Collidables, and its door is the one cell of its front that is open
            assert.deepStrictEqual(at(host, c, h.sprite.replace('_0_0', '')), [h.at]);
            assert.strictEqual(c.tilePalette[tiles(host, 'Collidables')[h.at.join(',')]], h.sprite);
            const doors = host.transporters.filter((t) => /^Devhouse/.test(t.targetRoom));
            assert.deepStrictEqual(doors.map((t) => [t.gridX, t.gridY, t.targetRoom, t.hidden]), [[...h.door, street, true]]);
            const [dx, dy] = h.door;
            const { width, height } = need(path.join(GV2, 'tools', 'png')).decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', h.sprite + '.png')));
            assert.deepStrictEqual([dx, dy], [h.at[0] + h.col, h.at[1] + height / 64 - 1], 'the door is in the foot of the sprite');
            const open = [];
            for (let x = h.at[0]; x < h.at[0] + width / 64; x++) if (!(`${x},${dy}` in solid)) open.push(x);
            assert.deepStrictEqual(open, [dx], 'the rest of the front is sealed');
            assert.ok(stand(c, h.host, dx, dy + 1), 'a free cell outside the door');
            // you arrive beside the mat that leads back out (north of it, or west of Kita's, in its east wall, #558), it is
            // stepped onto from there, and it puts you on the cell outside the door
            const mat = way(c, city, h.ground, null);
            assert.deepStrictEqual(mat.map((t) => [t.targetX, t.targetY]), [[dx, dy + 1]]);
            const [bx, by] = city === 'Kita' ? [mat[0].gridX - 1, mat[0].gridY] : [mat[0].gridX, mat[0].gridY - 1];
            assert.deepStrictEqual([doors[0].targetX, doors[0].targetY], [bx, by]);
            assert.ok(stand(c, street, bx, by) && !walled(c, street, bx, by, mat[0].gridX, mat[0].gridY), `${street}: the mat is stepped onto from where you arrive`);
            assert.strictEqual(c.tilePalette[tiles(c.rooms[street], 'Over Floor')[`${mat[0].gridX},${mat[0].gridY}`]], 'home-doormat_0_0');
            // nobody stands on the door or in front of it on any date, and no blog spot is there
            const cells = [`${dx},${dy}`, `${dx},${dy + 1}`];
            const inWay = host.npcs.flatMap((n) => [['base', n], ...Object.entries(n.states || {})]
                .filter(([, s]) => cells.includes(`${s.gridX},${s.gridY}`)).map(([date]) => `${n.name} ${date}`));
            assert.deepStrictEqual(inWay, []);
            for (const d of (c.districts || {})[h.host] || []) assert.ok(!cells.includes(d.stand.join(',')), d.name);
        }
        // no other room has a door into a Devhouse
        const into = Object.entries(c.rooms).filter(([k, r]) => !/^Devhouse/.test(k) && (r.transporters || []).some((t) => /^Devhouse/.test(t.targetRoom)));
        assert.deepStrictEqual(into.map(([k]) => k).sort(), ['Fukuoka', 'Kanazawa', 'Osaka', 'Park', 'Sendai', 'Shinjuku']);
        // Osaka's Devhouse took the black townhouse's lot on Dotonbori, and Shinsekai's two went with its ground (#396)
        assert.deepStrictEqual(Object.keys(c.rooms).filter((k) => /^HouseOsaka/.test(k)), []);
        assert.ok(c.rooms.Osaka.transporters.every((t) => !(t.gridX === 10 && t.gridY === 16) || t.targetRoom === 'DevhouseOsaka1F'));
        assert.deepStrictEqual(fs.readdirSync(path.join(GV2, 'tiled')).filter((f) => /^houseosaka/.test(f)), [], 'the houses\' maps went with them');
        for (const k of ALL) assert.ok(fs.existsSync(path.join(GV2, 'tiled', k.toLowerCase() + '.tmj')), `${k} has its map`);
    });

    test('every Devhouse stair is a flight with two ends: up lands beside the way back down, down beside the way back up, and never on an exit (#69)', () => {
        const c = cfg();
        for (const [city, h] of Object.entries(HOUSES)) {
            for (const i of floors(city)) {
                const room = c.rooms[key(city, i)], floor = tiles(room, 'Floor');
                // exactly the exits a floor should have: the street on the street floor, a stair down above the bottom,
                // a stair up below the top
                const want = (i === h.ground ? [h.host] : []).concat(i > 0 ? [key(city, i - 1)] : [], i < top(city) ? [key(city, i + 1)] : []);
                assert.deepStrictEqual(room.transporters.map((t) => t.targetRoom).sort(), want.sort(), key(city, i));
                assert.ok(room.transporters.every((t) => t.hidden), 'a stair is a hidden exit, laid with its tile');
                if (i === top(city)) continue;
                const [up] = way(c, city, i, i + 1), [down] = way(c, city, i + 1, i);
                assert.ok(/^devhouse-stairs-up(-h)?_0_0$/.test(c.tilePalette[floor[`${up.gridX},${up.gridY}`]]), `${key(city, i)} up`);
                assert.ok(/^devhouse-stairs-down(-h)?_0_0$/.test(c.tilePalette[tiles(c.rooms[key(city, i + 1)], 'Floor')[`${down.gridX},${down.gridY}`]]), `${key(city, i + 1)} down`);
                for (const [stair, back, from, to] of [[up, down, i, i + 1], [down, up, i + 1, i]]) {
                    // the cell across the other end from a stairwell directly east or west of it (a flight run east-west,
                    // #558), else the one free cell north or south of it with no wall between
                    const k = key(city, to), well = (x) => at(c.rooms[k], c, 'devhouse-stairwell-h').some(([wx, wy]) => wx === x && wy === back.gridY);
                    const side = [-1, 1].find((dx) => well(back.gridX + dx));
                    const beside = side ? [[back.gridX - side, back.gridY]].filter(([x, y]) => stand(c, k, x, y))
                        : [-1, 1].map((dy) => [back.gridX, back.gridY + dy]).filter(([x, y]) => stand(c, k, x, y) && !walled(c, k, back.gridX, back.gridY, x, y));
                    assert.deepStrictEqual(beside, [[stair.targetX, stair.targetY]], `${key(city, from)} -> ${key(city, to)}`);
                }
            }
        }
        // Tokyo: the ground floor and the one above are the stair hall of the floors over them, on the same room
        // cells - a stair up at 14,11 and a stair down at 13,9 on every floor that has one, 1F's mat at 13,11
        for (const i of floors('Tokyo')) {
            const cells = (j) => way(c, 'Tokyo', i, j).map((t) => [t.gridX, t.gridY, t.targetX, t.targetY]);
            if (i < 5) assert.deepStrictEqual(cells(i + 1), [[14, 11, 13, 10]], `Tokyo ${i + 1}F up`);
            assert.deepStrictEqual(cells(i === 0 ? null : i - 1), i === 0 ? [[13, 11, 13, 17]] : [[13, 9, 14, 10]], `Tokyo ${i + 1}F down`);
            if (i > 0) assert.deepStrictEqual(at(c.rooms[key('Tokyo', i)], c, 'devhouse-stairwell'), [[13, 8]], 'the stairwell over the way down');
        }
        assert.deepStrictEqual(c.rooms.DevhouseTokyo1F.transporters.length + c.rooms.DevhouseTokyo2F.transporters.length, 4);
        // Kita: the basement is under the entrance end, its stair up in the south-east corner, on the same cells as 1F's way up
        const kita = (i, j) => way(c, 'Kita', i, j).map((t) => [t.gridX, t.gridY]);
        assert.deepStrictEqual([kita(0, 1), kita(1, 2)], [[[14, 8]], [[14, 8]]]);
        // every flight of Kita's runs east-west, and no other house has one so (#558)
        const h = (k) => ['devhouse-stairs-up-h', 'devhouse-stairs-down-h', 'devhouse-stairwell-h'].map((sprite) => at(c.rooms[k], c, sprite).length).reduce((a, b) => a + b);
        const v = (k) => ['devhouse-stairs-up', 'devhouse-stairs-down', 'devhouse-stairwell'].map((sprite) => at(c.rooms[k], c, sprite).length).reduce((a, b) => a + b);
        for (const k of ALL) {
            if (/^DevhouseKita/.test(k)) assert.ok(h(k) > 0 && v(k) === 0, `${k}: ${h(k)} east-west pieces, ${v(k)} north-south`);
            else assert.strictEqual(h(k), 0, k);
        }
        assert.deepStrictEqual(Object.keys(HOUSES).map((city) => way(c, city, top(city), top(city) + 1)), Object.keys(HOUSES).map(() => []), 'no stair up from the top');
        assert.deepStrictEqual(c.rooms.DevhouseFukuoka1F.transporters.map((t) => t.targetRoom), ['Fukuoka'], 'one floor: the street door and no stair');
    });

    test('a key held down through a Devhouse stair or its street door never bounces you back: the same step from where you arrive is not an exit (#69)', () => {
        const c = cfg();
        const { out, entered } = bounces(c, exitsOf(c));
        assert.deepStrictEqual(out, []);
        // every one of them was looked at: 6 street doors, 6 mats and 13 flights with two ends (Tokyo 5, Osaka 3, Shiogama 1,
        // Kita 3, Kanazawa 1, Fukuoka none), each walked into
        assert.strictEqual(Object.keys(entered).length, 6 + 6 + 2 * (5 + 3 + 1 + 3 + 1));
        for (const [id, n] of Object.entries(entered)) assert.ok(n >= 1, `${id} cannot be walked into`);
        // the rule has teeth: Tokyo's first draft had the way down on the front row beside the way up, so that
        // holding DOWN on 1F's stair took you up to 2F, straight back down, and so on for ever
        const draft = cfg(), two = draft.rooms.DevhouseTokyo2F, down = two.transporters.find((t) => t.targetRoom === 'DevhouseTokyo1F');
        const up = draft.rooms.DevhouseTokyo1F.transporters.find((t) => t.targetRoom === 'DevhouseTokyo2F');
        [down.gridX, down.gridY] = [13, 11];
        tiles(two, 'Floor')['13,11'] = tiles(two, 'Floor')['14,11'];
        [up.targetX, up.targetY] = [13, 10];
        assert.deepStrictEqual(bounces(draft, exitsOf(draft)).out, ['DevhouseTokyo1F 14,11 s -> DevhouseTokyo2F 13,11', 'DevhouseTokyo2F 13,11 s -> DevhouseTokyo1F 14,11']);
        // the generator says so where the stairs are drawn
        assert.ok(/THE HELD-KEY RULE/.test(tool('generate_devhouses.py')) && /devhouse\.test\.js/.test(tool('generate_devhouses.py')));
    });

    test('you walk in off the street, climb to the top floor of each Devhouse, down to its bottom (Kita\'s basement) and come back out on the cell you went in by (#69, #552)', () => {
        for (const stitch of [true, false]) {
            const { world, config } = worldWith(stitch);
            for (const [city, h] of Object.entries(HOUSES)) {
                const stairs = (i, j) => config.rooms[key(city, i)].transporters.find((t) => t.targetRoom === (j === null ? h.host : key(city, j)));
                const take = (t, to) => {
                    const steps = world.path(t.gridX, t.gridY);
                    assert.ok(steps && steps.length, `no way to the exit at ${t.gridX},${t.gridY} of ${world.here().room} (stitch ${stitch})`);
                    let last;
                    for (const dir of steps) last = world.step(dir);
                    assert.strictEqual(last.transported && last.transported.to, to);
                    const here = world.here();
                    assert.deepStrictEqual([here.room, here.x, here.y], [to, t.targetX, t.targetY]);
                    assert.ok(!world.room.transporters.some((x) => x.gridX === world.player.gridX && x.gridY === world.player.gridY), 'arrives off the exits');
                };
                world.enter(h.host, h.door[0], h.door[1] + 1);
                const inn = world.step('n');
                assert.strictEqual(inn.transported && inn.transported.to, key(city, h.ground), `${city} (stitch ${stitch})`);
                for (let i = h.ground; i < top(city); i++) take(stairs(i, i + 1), key(city, i + 1));
                assert.strictEqual(world.here().room, key(city, top(city)));
                for (let i = top(city); i > 0; i--) take(stairs(i, i - 1), key(city, i - 1));
                for (let i = 0; i < h.ground; i++) take(stairs(i, i + 1), key(city, i + 1));
                take(stairs(h.ground, null), h.host);
                assert.deepStrictEqual([world.here().x, world.here().y], [h.door[0], h.door[1] + 1]);
            }
        }
    });

    test('every cell of every Devhouse floor is walked to from where you arrive, and the maps lint clean, the hosts too (#69, #552)', () => {
        const { world, config } = worldWith(false);
        const c = cfg();
        for (const k of ALL) {
            const first = config.rooms[k].transporters[0];
            // (on all four sides: Kita 2F's flight to 3F stands in the glass line, glass north and south of it, #558)
            const beside = [[0, -1], [0, 1], [-1, 0], [1, 0]].map(([dx, dy]) => [first.gridX + dx, first.gridY + dy]).find(([x, y]) => stand(c, k, x, y));
            world.enter(k, ...beside);
            const seen = world.reachable();
            const room = c.rooms[k], lost = [];
            for (const cell of Object.keys(tiles(room, 'Floor'))) {
                const [x, y] = cell.split(',').map(Number);
                if (free(c, k, x, y) && !seen.has(cell)) lost.push(cell);
            }
            assert.deepStrictEqual(lost, [], `${k}: cells nobody can stand on`);
            // every flavour fixture can be bumped: it says its line from a cell you can get to
            for (const i of world.interactions().filter((x) => x.group === 'flavour')) {
                const sides = [];
                for (let x = i.x; x < i.x + i.w; x++) for (let y = i.y; y < i.y + i.h; y++) for (const [dx, dy] of Object.values(DIRS)) sides.push([x + dx, y + dy, x, y]);
                const side = sides.find(([x, y, fx, fy]) => seen.has(`${x},${y}`) && world.interactionAt(fx, fy) && world.interactionAt(fx, fy).kind === i.kind);
                assert.ok(side, `${k}: no way to bump the ${i.kind} at ${i.x},${i.y}`);
            }
        }
        for (const k of ALL.concat(['Park', 'Osaka'])) {
            const lint = world.lint(k);
            assert.deepStrictEqual(plain([lint.errors, lint.warns]), [{}, {}], `lint ${k}`);
        }
        for (const k of NEW.map((city) => HOUSES[city].host)) assert.deepStrictEqual(plain(world.lint(k).errors), {}, `lint ${k}`);
    });

    test('the Devhouse floors hold what their floor plans show: kitchens, tables and chairs, beds, baths, and nothing on the two floors that are not ours (#69)', () => {
        const c = cfg();
        const count = (k, sprite) => at(c.rooms[k], c, sprite).length;
        // floor: what must be there, by sprite key (design: docs/workshop/69-..., the fixture table)
        const PLAN = {
            DevhouseTokyo3F: { 'home-kitchen': 2, 'home-fridge': 1, 'devhouse-table-wide': 1, 'devhouse-chair-n': 4, 'devhouse-chair-s': 4, 'devhouse-sofa': 1,
                'devhouse-counter': 2, 'devhouse-stool': 4, 'devhouse-basin': 1, 'devhouse-toilet': 1 },
            DevhouseTokyo4F: { 'home-bed': 3, 'devhouse-bunk': 1, 'home-tansu': 1, 'lobby-sofa': 1, 'devhouse-basin': 1, 'devhouse-toilet': 1 },
            DevhouseTokyo5F: { 'home-futon-blue': 0, 'home-futon-rose': 0, 'devhouse-table-wide': 1, 'home-zabuton-indigo': 2, 'home-zabuton-red': 2,
                'home-zabuton-green': 2, 'home-tansu': 1, 'home-andon': 1,
                'devhouse-bath': 1, 'devhouse-basin': 1, 'devhouse-toilet': 1, 'devhouse-door': 1, 'home-wall-fusuma': 4 },
            DevhouseTokyo6F: { 'home-bed': 2, 'devhouse-table-small': 1, 'devhouse-chair-w': 2, 'devhouse-chair-e': 2, 'devhouse-counter': 3,
                'devhouse-basin': 1, 'devhouse-washer': 1 },
            DevhouseOsaka1F: { 'home-kitchen': 1, 'home-fridge': 1, 'devhouse-table-tall': 1, 'devhouse-chair-n': 1, 'devhouse-chair-s': 1, 'devhouse-chair-w': 3,
                'devhouse-chair-e': 3, 'devhouse-shower': 1, 'devhouse-basin': 1, 'devhouse-toilet': 1, 'home-getabako': 1, 'home-tansu': 1 },
            DevhouseOsaka2F: { 'home-bed': 2, 'devhouse-armchair': 2, 'devhouse-side-table': 1, 'devhouse-shower': 1, 'devhouse-basin': 1, 'devhouse-toilet': 1 },
            DevhouseOsaka3F: { 'home-bed': 2, 'devhouse-washer': 1, 'devhouse-shower': 1, 'devhouse-basin': 1, 'devhouse-toilet': 2 },
            DevhouseOsaka4F: { 'devhouse-rock': 1, 'devhouse-shrub': 4, 'devhouse-lantern': 1, 'devhouse-garden-seat': 2, 'devhouse-water-bowl': 1,
                'devhouse-fence': 9, 'home-bed': 3, 'devhouse-basin': 1, 'devhouse-clothes-rack': 1 },
            // #552 (design: docs/workshop/552-more-devhouses.md), re-laid in #558 (docs/workshop/558-devhouse-improvements.md)
            DevhouseShiogama1F: { 'home-bed': 5, 'home-kitchen': 1, 'home-fridge': 1, 'devhouse-counter': 1, 'devhouse-table-tall': 1,
                'devhouse-chair-w': 3, 'devhouse-chair-e': 3, 'devhouse-table-small': 0, 'home-table': 1, 'devhouse-bath': 1, 'devhouse-shower': 1,
                'devhouse-basin': 1, 'devhouse-toilet': 1, 'home-getabako': 1 },
            DevhouseShiogama2F: { 'home-bed': 4 },
            DevhouseKitaB1: { 'home-tv': 1, 'home-bookshelf': 1, 'lobby-sofa-back': 1, 'openplan-beanbag-w': 2, 'home-table': 1, 'home-plant': 2,
                'devhouse-table-wide': 0 },
            DevhouseKita1F: { 'home-bed': 2, 'devhouse-kitchen-v': 1, 'home-kitchen': 0, 'home-tansu': 1, 'devhouse-clothes-rack': 0, 'devhouse-bath': 1,
                'devhouse-toilet': 1, 'devhouse-basin': 1, 'devhouse-washer': 1, 'devhouse-garden-seat': 1, 'home-getabako': 1 },
            DevhouseKita2F: { 'home-bed': 2, 'devhouse-kitchen-v': 1, 'home-kitchen': 0, 'home-tansu': 1, 'lobby-sofa': 1, 'home-table': 1,
                'devhouse-glass-v': 3, 'devhouse-stairwell-h': 3, 'home-tv': 0 },
            DevhouseKita3F: { 'home-kitchen': 1, 'home-fridge': 1, 'devhouse-counter': 1, 'devhouse-table-small': 1, 'devhouse-chair-w': 2,
                'devhouse-chair-e': 2, 'home-bed': 3, 'devhouse-shower': 1, 'devhouse-toilet': 1, 'devhouse-basin': 1, 'home-tansu': 1 },
            DevhouseKanazawa1F: { 'home-kitchen': 1, 'home-fridge': 1, 'lobby-sofa': 1, 'home-tv': 1, 'devhouse-table-tall': 1, 'devhouse-chair-w': 3,
                'devhouse-chair-e': 3, 'devhouse-fence': 2, 'devhouse-rock': 1, 'devhouse-shrub': 2, 'devhouse-lantern': 1, 'devhouse-bath': 1,
                'devhouse-washer': 1, 'devhouse-toilet': 1, 'home-getabako': 1, 'devhouse-basin': 2 },
            DevhouseKanazawa2F: { 'home-bed': 4, 'devhouse-clothes-rack': 2, 'home-tokonoma': 1, 'home-table': 1, 'home-tansu': 2 },
            DevhouseFukuoka1F: { 'devhouse-kitchen-v': 1, 'home-kitchen': 0, 'home-fridge': 1, 'lobby-sofa': 1, 'home-tv': 1, 'devhouse-table-tall': 1,
                'devhouse-stool': 6, 'devhouse-bath': 1, 'devhouse-washer': 1, 'devhouse-basin': 3, 'devhouse-toilet': 1, 'devhouse-bed-h': 1,
                'devhouse-bunk': 1, 'home-bookshelf': 0, 'bookshop-in-wall-a': 1, 'home-bed': 2, 'home-futon-blue': 1, 'home-futon-rose': 1,
                'devhouse-garden-seat': 1, 'devhouse-side-table': 1 },
        };
        for (const [k, plan] of Object.entries(PLAN)) {
            for (const [sprite, n] of Object.entries(plan)) assert.strictEqual(count(k, sprite), n, `${k}: ${sprite}`);
        }
        // Tokyo 1F and 2F: the stairs, a locked door on the wall, a plant by the mat, and nothing else at all
        const things = (k) => {
            const n = {};
            for (const l of c.rooms[k].layers) {
                for (const id of Object.values(l.tiles)) {
                    const name = c.tilePalette[id].replace(/_0_0$/, '');
                    if (!/^(office-void|gk_blank|home-wood-floor|home-wall-sand)/.test(name)) n[name] = (n[name] || 0) + 1;
                }
            }
            return n;
        };
        assert.deepStrictEqual(things('DevhouseTokyo1F'), { 'home-genkan': 1, 'home-doormat': 1, 'devhouse-stairs-up': 1, 'devhouse-door': 1, 'home-plant': 1 });
        assert.deepStrictEqual(things('DevhouseTokyo2F'), { 'devhouse-stairs-down': 1, 'devhouse-stairs-up': 1, 'devhouse-door': 1, 'devhouse-stairwell': 1 });
        const stood = (k) => Object.keys(tiles(c.rooms[k], 'Floor')).filter((cell) => free(c, k, ...cell.split(',').map(Number))).length;
        assert.deepStrictEqual([stood('DevhouseTokyo1F'), stood('DevhouseTokyo2F')], [9, 8], 'a stair hall two cells wide, the mat and the stairs');
        // what lies on what: Tokyo's long table and its cushions and Osaka's beds on tatami, Tokyo's top-floor beds end to end down the west wall
        const floorAt = (k, [x, y]) => c.tilePalette[tiles(c.rooms[k], 'Floor')[`${x},${y}`]];
        const [[tx, ty]] = at(c.rooms.DevhouseTokyo5F, c, 'devhouse-table-wide');
        const cushions = ['indigo', 'red', 'green'].flatMap((colour) => at(c.rooms.DevhouseTokyo5F, c, `home-zabuton-${colour}`));
        for (const cell of [[tx, ty], ...cushions]) assert.ok(/^home-tatami-green_/.test(floorAt('DevhouseTokyo5F', cell)), `table or cushion ${cell}`);
        // six cushions round the table, three along each long side of its four cells (#488)
        for (const y of [ty - 1, ty + 1]) {
            assert.strictEqual(cushions.filter(([x, cy]) => cy === y && x >= tx && x < tx + 4).length, 3, `cushions on row ${y}`);
        }
        for (const k of ['DevhouseOsaka2F', 'DevhouseOsaka4F']) {
            for (const cell of at(c.rooms[k], c, 'home-bed')) assert.ok(/^home-tatami-green_/.test(floorAt(k, cell)), `${k} bed ${cell}`);
        }
        const rooms2F = at(c.rooms.DevhouseOsaka2F, c, 'home-bed').sort((a, b) => a[1] - b[1]);
        assert.ok(at(c.rooms.DevhouseOsaka2F, c, 'devhouse-wall-h').some(([, y]) => y > rooms2F[0][1] && y < rooms2F[1][1]), 'a wall between Osaka 2F\'s two bedrooms');
        assert.deepStrictEqual(at(c.rooms.DevhouseTokyo6F, c, 'home-bed').sort((a, b) => a[1] - b[1]), [[5, 4], [5, 6]]);
        // the wet rooms are tiled: the bath, the showers and the toilets stand on tile (Kita 1F is grey tile throughout, #558)
        for (const k of ALL) {
            const tile = k === 'DevhouseKita1F' ? 'devhouse-tile-grey_0_0' : 'devhouse-tile_0_0';
            for (const sprite of ['devhouse-bath', 'devhouse-shower', 'devhouse-toilet']) {
                for (const cell of at(c.rooms[k], c, sprite)) assert.strictEqual(floorAt(k, cell), tile, `${k} ${sprite} ${cell}`);
            }
        }
    });

    test('the four houses of #552 are the plans the owner drew, corrected by the owner: no floor more than 60% free to stand on, void only over Kita\'s courtyard, paper screens round Shiogama\'s tatami rooms, Kanazawa\'s garden behind its fence and its WC walled, Fukuoka a whole rectangle, and every floor running to the wall (#552, #558)', () => {
        const c = cfg();
        const name = (k, layer, x, y) => c.tilePalette[tiles(c.rooms[k], layer)[`${x},${y}`]];
        const solid = (k, x, y) => `${x},${y}` in tiles(c.rooms[k], 'Colliders');
        // a floor: the box round what is laid there, exits aside (a way out on the row below it is not the floor);
        // `laid` its cells that are not void (a stair on the floor is), `free` those you can stand on
        const plan = (k) => {
            const room = c.rooms[k], cells = Object.entries(tiles(room, 'Floor')).filter(([, id]) => !isVoid(c, id))
                .map(([cell]) => cell.split(',').map(Number));
            const core = cells.filter(([x, y]) => !exit(c, k, x, y)), xs = core.map(([x]) => x), ys = core.map(([, y]) => y);
            const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
            const laid = cells.filter(([x, y]) => x >= x0 && x <= x1 && y >= y0 && y <= y1);
            return { box: (x1 - x0 + 1) * (y1 - y0 + 1), laid: laid.length, free: laid.filter(([x, y]) => stand(c, k, x, y)).length };
        };
        const counts = {};
        for (const city of NEW) {
            for (const i of floors(city)) {
                const k = key(city, i), { box, laid, free } = plan(k);
                counts[k] = [laid, free];
                assert.ok(free <= 0.6 * laid, `${k}: ${free} of ${laid} cells to stand on`);
                // squared, as the owner asked: every floor a whole rectangle, but for the void over Kita's courtyard
                assert.strictEqual(box - laid, k === 'DevhouseKita2F' ? 10 : 0, `${k}: ${laid} cells laid in a ${box}-cell box`);
            }
        }
        // laid / free, as designed: a new piece goes on these footprints, not a wider one
        assert.deepStrictEqual(counts, {
            DevhouseShiogama1F: [98, 51], DevhouseShiogama2F: [36, 18], DevhouseKitaB1: [30, 17], DevhouseKita1F: [60, 34], DevhouseKita2F: [50, 29],
            DevhouseKita3F: [60, 31], DevhouseKanazawa1F: [81, 43], DevhouseKanazawa2F: [72, 42], DevhouseFukuoka1F: [98, 41],
        });
        // Kita 2F: the void over the courtyard (room cells 8-10, 4-7) shows the floor below, and nobody walks on it; the flight
        // to 3F stands in it on row 6, walked onto from the deck; the catwalk under it is walked, and the bedroom has no
        // wall to the void
        const k2 = 'DevhouseKita2F', drops = [];
        for (let y = 4; y <= 7; y++) for (let x = 8; x <= 10; x++) if (name(k2, 'Floor', x, y) === DROP) drops.push(`${x},${y}`);
        assert.deepStrictEqual(drops, ['8,4', '9,4', '10,4', '8,5', '9,5', '10,5', '8,6', '8,7', '9,7', '10,7']);
        assert.deepStrictEqual(at(c.rooms[k2], c, 'devhouse-drop').length, 10);
        assert.deepStrictEqual([at(c.rooms[k2], c, 'devhouse-stairwell-h').filter(([, y]) => y === 6).sort((p, q) => p[0] - q[0]), at(c.rooms[k2], c, 'devhouse-stairs-up-h')],
            [[[9, 6], [10, 6]], [[11, 6]]], 'the flight to 3F in the void');
        const { world } = worldWith(false);
        world.enter(k2, 9, 8);
        const seen2 = world.reachable();
        for (const cell of drops) assert.ok(!seen2.has(cell), `${cell} is walked on`);
        for (let x = 8; x <= 11; x++) assert.ok(seen2.has(`${x},8`), `the catwalk at ${x},8`);
        for (let y = 4; y <= 8; y++) for (let x = 5; x <= 8; x++) assert.ok(!/^devhouse-(wall|shoji|glass)-/.test(name(k2, 'Collidables', x, y) || ''), `no wall between the bedroom and the void at ${x},${y}`);
        assert.deepStrictEqual(at(c.rooms[k2], c, 'devhouse-glass-v').sort((p, q) => p[1] - q[1]), [[11, 4], [11, 5], [11, 7]], 'the landing behind glass');
        // Shiogama 1F: its two tatami rooms lie on tatami, a paper screen down their sides, and a paper band or a doorway on
        // every cell of the lines above and below them
        const s1 = 'DevhouseShiogama1F';
        const band = (k, x, y) => Object.values(tiles(c.rooms[k], 'Non-Collidables')).length && c.spriteMetadata[name(k, 'Non-Collidables', x, y)] &&
            c.spriteMetadata[name(k, 'Non-Collidables', x, y)].edge === 's' ? name(k, 'Non-Collidables', x, y) : null;
        for (const [x0, y0, x1, y1] of [[3, 7, 6, 9], [8, 7, 10, 9]]) {
            for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) assert.ok(/^home-tatami-green_/.test(name(s1, 'Floor', x, y)), `tatami ${x},${y}`);
            for (let y = y0; y <= y1; y++) assert.ok(/^devhouse-shoji-v/.test(name(s1, 'Collidables', x1 + 1, y) || ''), `a screen east of the room at ${x1 + 1},${y}`);
            for (let x = x0; x <= x1; x++) {
                for (const [ya, yb] of [[y0 - 1, y0], [y1, y1 + 1]]) {
                    const b = band(s1, x, ya);
                    assert.ok((b && /^devhouse-shoji-h/.test(b)) || (stand(c, s1, x, ya) && stand(c, s1, x, yb)), `the line between ${x},${ya} and ${x},${yb}: ${b}`);
                }
            }
        }
        assert.strictEqual(at(c.rooms[s1], c, 'home-kitchen').join(), '14,3', 'drawn from the wall row, its foot on row 4');
        // Kanazawa 1F: the tsuboniwa is gravel and stepping stones behind the fence; the WC is a room of its own, tiled to
        // its walls - a cell of floor, entered from the west, the toilet at its south end as the plan draws it, a strip west
        // of the toilet, a band north of the WC and one south of it - and the shoe shelf is by the door
        const k1 = 'DevhouseKanazawa1F';
        for (let y = 4; y <= 6; y++) for (const x of [12, 13]) assert.ok(/^devhouse-(gravel|stepping-stone)/.test(name(k1, 'Floor', x, y)), `garden ${x},${y}`);
        assert.deepStrictEqual(at(c.rooms[k1], c, 'devhouse-fence').sort((a, b) => a[0] - b[0]), [[12, 2], [13, 2]]);
        assert.deepStrictEqual(at(c.rooms[k1], c, 'devhouse-toilet'), [[13, 11]]);
        assert.deepStrictEqual([name(k1, 'Floor', 13, 10), name(k1, 'Floor', 13, 11)], ['devhouse-tile_0_0', 'devhouse-tile_0_0']);
        assert.ok(/^devhouse-wall-v/.test(name(k1, 'Collidables', 12, 11)), 'a strip west of the toilet');
        assert.ok(/^devhouse-wall-edge/.test(band(k1, 13, 9) || '') && /^devhouse-wall-edge/.test(band(k1, 13, 11) || ''), 'bands north and south of the WC');
        assert.ok(stand(c, k1, 12, 10) && stand(c, k1, 13, 10), 'the WC\'s doorway and its floor');
        assert.deepStrictEqual(at(c.rooms[k1], c, 'home-getabako'), [[12, 12]]);
        // Fukuoka 1F, as #552 and the plan have it (#558): the library's bed lies east-west along the back wall on its tatami,
        // the shelves under it; the corridor (row 7) runs on into bedroom 2 with no collider; one WC; bedroom 2 down the
        // east wall, plant, futon, futon, loft bed; the lower bedroom's two beds on boards; the kitchen down the west wall
        const f1 = 'DevhouseFukuoka1F';
        assert.deepStrictEqual(at(c.rooms[f1], c, 'devhouse-bed-h'), [[9, 4]]);
        assert.deepStrictEqual(at(c.rooms[f1], c, 'bookshop-in-wall-a'), [[10, 5]]);
        for (let x = 9; x <= 15; x++) assert.ok(stand(c, f1, x, 7), `the corridor at ${x},7`);
        assert.deepStrictEqual(at(c.rooms[f1], c, 'devhouse-toilet'), [[12, 4]]);
        assert.ok(/^devhouse-wall-edge/.test(band(f1, 13, 6) || ''), 'a band on the line under the WC');
        assert.deepStrictEqual(at(c.rooms[f1], c, 'home-bed').sort((a, b) => a[0] - b[0]), [[9, 8], [11, 8]]);
        assert.deepStrictEqual(at(c.rooms[f1], c, 'home-bed').map((cell) => name(f1, 'Floor', ...cell)), ['home-wood-floor_0_0', 'home-wood-floor_0_0']);
        assert.deepStrictEqual(['home-plant', 'home-futon-blue', 'home-futon-rose', 'devhouse-bunk'].map((sprite) => at(c.rooms[f1], c, sprite).filter(([x]) => x === 16)),
            [[[16, 4]], [[16, 5]], [[16, 7]], [[16, 9]]], 'bedroom 2: plant, futon, futon, loft bed');
        assert.ok(at(c.rooms[f1], c, 'devhouse-bed-h').every((cell) => /^home-tatami-green_/.test(name(f1, 'Floor', ...cell))));
        assert.deepStrictEqual(at(c.rooms[f1], c, 'devhouse-kitchen-v'), [[3, 4]]);
        // Kita, where the plan draws it (#558): 1F's wet room along the north wall of the entrance end (bath, basin, washer,
        // WC, west to east), its stairs along the south wall (down at the west end, up at the east), the mat in the east
        // wall, the kitchenette down the bedroom's west wall (and 2F's); B1's stair in the south-east corner; 3F's opening
        // in the middle row, its head at the DK end, no wall between the DK and the bedroom
        const one = (k, sprite) => at(c.rooms[k], c, sprite);
        assert.deepStrictEqual(['devhouse-bath', 'devhouse-basin', 'devhouse-washer', 'devhouse-toilet'].map((sprite) => one('DevhouseKita1F', sprite)),
            [[[12, 4]], [[13, 4]], [[14, 4]], [[15, 4]]]);
        assert.deepStrictEqual([one('DevhouseKita1F', 'devhouse-stairs-down-h'), one('DevhouseKita1F', 'devhouse-stairs-up-h')], [[[12, 8]], [[14, 8]]]);
        assert.deepStrictEqual(one('DevhouseKita1F', 'home-doormat'), [[16, 7]]);
        for (const k of ['DevhouseKita1F', 'DevhouseKita2F']) assert.deepStrictEqual(one(k, 'devhouse-kitchen-v'), [[4, 6]], k);
        assert.deepStrictEqual(one('DevhouseKitaB1', 'devhouse-stairs-up-h'), [[14, 8]]);
        assert.deepStrictEqual([one('DevhouseKita3F', 'devhouse-stairs-down-h'), one('DevhouseKita3F', 'devhouse-stairwell-h').filter(([x]) => x === 10)],
            [[[9, 6]], [[10, 6]]]);
        assert.deepStrictEqual(one('DevhouseKita3F', 'devhouse-wall-v').filter(([x]) => x === 10), []);
        // all four: no wall on a row of its own, and every floor runs to the wall - a north-south wall between two floors laid
        // differently carries the east one's half
        const kindOf = (n) => (n || '').replace(/^home-tatami-green_[we]$/, 'tatami');
        for (const city of NEW) {
            for (const i of floors(city)) {
                const k = key(city, i);
                assert.deepStrictEqual(at(c.rooms[k], c, 'devhouse-wall-h'), [], `${k}: a wall on a row of its own`);
                for (const [cell, id] of Object.entries(tiles(c.rooms[k], 'Collidables'))) {
                    if (!/^devhouse-(wall|shoji|glass)-v/.test(c.tilePalette[id])) continue;
                    const [x, y] = cell.split(',').map(Number), w = name(k, 'Floor', x - 1, y), e = name(k, 'Floor', x + 1, y);
                    // (a stair or a stepping stone is laid on its cell, not a floor's kind)
                    const laid = (n) => /^(home-wood-floor|devhouse-tile|devhouse-tile-grey|devhouse-gravel)_0_0$|^home-tatami-green_[we]$/.test(n || '');
                    if (!laid(w) || !laid(e) || kindOf(w) === kindOf(e)) continue;
                    assert.ok(/^devhouse-half-/.test(name(k, 'Over Floor', x, y) || ''), `${k} ${cell}: ${w} | ${e} and no half`);
                }
            }
        }
    });

    test('Tokyo\'s Devhouse floors are 10x7 in the middle of the room, with about half the walking space of the 14x8 ones: at most 48 cells to stand on (#228)', () => {
        const c = cfg();
        const bare = [];
        for (const i of [2, 3, 4, 5]) {
            const k = key('Tokyo', i), room = c.rooms[k];
            assert.deepStrictEqual([room.worldWidth / 64, room.worldHeight / 64], [20, 15], k);
            // the floor itself: what is laid, the stairs aside (the way up is on the row below it)
            const laid = Object.entries(tiles(room, 'Floor')).filter(([, id]) => c.tilePalette[id] !== VOID)
                .map(([cell]) => cell.split(',').map(Number)).filter(([x, y]) => !exit(c, k, x, y));
            const xs = laid.map(([x]) => x), ys = laid.map(([, y]) => y);
            assert.deepStrictEqual([Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)], [5, 14, 4, 10], `${k}: five cells of void either side`);
            assert.strictEqual(laid.length, 10 * 7 - 1, `${k}: every cell of it laid, one of them the stair down`);
            bare.push(laid.filter(([x, y]) => stand(c, k, x, y)).length);
        }
        // 30 / 47 / 42 / 39 today, 71 / 88 / 81 / 80 on the 14x8 floors: a new piece goes on this footprint, not a wider one
        assert.ok(bare.every((n) => n <= 48), `cells to stand on, 3F to 6F: ${bare}`);
    });

    test('the top of Osaka\'s Devhouse is a tatami room that opens onto a zen garden on the roof: gravel, stepping stones, a fence for a wall, and a night (#69)', () => {
        const c = cfg(), k = 'DevhouseOsaka4F', room = c.rooms[k], floor = tiles(room, 'Floor'), solid = tiles(room, 'Colliders');
        // the garden: the top four rows of the floor, nine cells wide
        const stones = [];
        for (let y = 4; y <= 7; y++) {
            for (let x = 5; x <= 13; x++) {
                const name = c.tilePalette[floor[`${x},${y}`]];
                assert.ok(name === 'devhouse-gravel_0_0' || name === 'devhouse-stepping-stone_0_0', `garden ${x},${y}: ${name}`);
                if (name === 'devhouse-stepping-stone_0_0') stones.push([x, y]);
            }
        }
        assert.strictEqual(stones.length, 9);
        for (const [x, y] of stones) assert.ok(!(`${x},${y}` in solid), `a stepping stone is stepped on: ${x},${y}`);
        assert.ok(!Object.entries(floor).some(([cell, id]) => /^devhouse-(gravel|stepping-stone)/.test(c.tilePalette[id]) && Number(cell.split(',')[1]) > 7), 'no gravel indoors');
        // its back wall is the garden fence, all nine columns of it, and no indoor wall piece
        assert.deepStrictEqual(at(room, c, 'devhouse-fence').sort((a, b) => a[0] - b[0]), Array.from({ length: 9 }, (_, i) => [5 + i, 2]));
        assert.ok(!room.layers.some((l) => Object.values(l.tiles).some((id) => /^home-wall-/.test(c.tilePalette[id]))));
        // a wall with one opening divides it from the tatami room, where the beds and the stair down are
        const gap = [];
        for (let x = 5; x <= 13; x++) if (!(`${x},8` in solid)) gap.push(x);
        assert.deepStrictEqual(gap, [6], 'one way out to the garden');
        const { world } = worldWith(false);
        const down = room.transporters[0];
        world.enter(k, down.gridX, down.gridY + 1);
        assert.deepStrictEqual([world.here().x, world.here().y], [13, 13], 'beside the stair down');
        const seen = world.reachable();
        for (const [x, y] of stones) assert.ok(seen.has(`${x},${y}`), `stone ${x},${y} is reached from the stair`);
        // the lantern, the bowl and the seats are in the garden, and you can stand beside each
        for (const sprite of ['devhouse-lantern', 'devhouse-water-bowl', 'devhouse-garden-seat', 'devhouse-rock']) {
            for (const [x, y] of at(room, c, sprite)) {
                assert.ok(y >= 4 && y <= 7 && `${x},${y}` in solid, `${sprite} ${x},${y}`);
                assert.ok(Object.values(DIRS).some(([dx, dy]) => seen.has(`${x + dx},${y + dy}`)), `${sprite} ${x},${y} is walked up to`);
            }
        }
        // it is the one floor with a night: it dims (DayNight) and its stone lantern is a light (Glows)
        assert.deepStrictEqual(ALL.filter((r) => c.rooms[r].lanternLight), [k]);
        if (!game('typeof Glows !== "undefined"')) vm.runInContext(src('utils/Glows.js'), ctx, { filename: 'Glows.js' });
        const spots = game('Glows').spotsFor('devhouse-lantern_0_0', c.spriteMetadata['devhouse-lantern_0_0']);
        assert.ok(spots.length === 1 && Number.isInteger(spots[0].color) && spots[0].r <= 2.5, JSON.stringify(spots));
    });

    test('what you can bump in a Devhouse says one dry line: the locked door, the bath, the washer, the goldfish, the bunk - not the chairs or the tables (#69)', () => {
        const I = game('Interactions');
        const hit = (sprite) => plain(I.match(sprite, { interior: true, shopEnabled: false, devhouse: { host: 'Park', floor: 3 } }));
        const kinds = { 'devhouse-door_0_0': 'locked-door', 'devhouse-bath_0_0': 'bath', 'devhouse-washer_0_0': 'washer',
            'devhouse-water-bowl_0_0': 'goldfish', 'devhouse-bunk_0_0': 'bunk' };
        const said = [];
        for (const [sprite, kind] of Object.entries(kinds)) {
            const rule = hit(sprite);
            assert.ok(rule && rule.kind === kind && rule.group === 'flavour' && rule.footprint === true, sprite);
            // the house voice: lowercase, one line, short enough for a toast
            assert.ok(rule.say && rule.say.length <= 100 && rule.say === rule.say.toLowerCase() && !/\n/.test(rule.say), rule.say);
            said.push(rule.say);
        }
        assert.strictEqual(new Set(said).size, said.length);
        // twenty chairs ring the tables you walk round: a line on each would toast again and again
        for (const sprite of ['devhouse-chair-n_0_0', 'devhouse-chair-s_0_0', 'devhouse-chair-e_0_0', 'devhouse-chair-w_0_0', 'devhouse-stool_0_0',
            'devhouse-table-wide_0_0', 'devhouse-table-tall_0_0', 'devhouse-table-small_0_0', 'devhouse-stairwell_0_0', 'devhouse-wall-h_0_0',
            'devhouse-tokyo_0_0', 'devhouse-osaka_0_0', 'devhouse-shiogama_0_0', 'devhouse-kita_0_0', 'devhouse-kanazawa_0_0', 'devhouse-fukuoka_0_0',
            'devhouse-shoji-h_0_0', 'devhouse-shoji-v_0_0', 'devhouse-shoji-v-end_0_0']) assert.strictEqual(hit(sprite), null, sprite);
        // on the floors themselves: the locked door on Tokyo's ground floor is what you bump there, and nothing is a shop
        const { world } = worldWith(false);
        const seen = {};
        // ...and the house guestbook (#561), which is social: online it opens the house's book
        const book = hit('devhouse-guestbook_0_0');
        assert.ok(book && book.kind === 'house-book' && book.group === 'social' && book.footprint && book.say === book.say.toLowerCase(), plain(book));
        for (const k of ALL) {
            world.enter(k, 0, 0);
            const all = world.interactions();
            assert.ok(all.every((i) => i.group === 'flavour' || i.kind === 'house-book'), `${k}: ${plain(all.map((i) => i.group))}`);
            seen[k] = plain(all.map((i) => i.kind)).sort();
        }
        assert.deepStrictEqual(seen.DevhouseTokyo1F, ['locked-door']);
        assert.deepStrictEqual(seen.DevhouseTokyo2F, ['locked-door']);
        assert.ok(seen.DevhouseTokyo5F.includes('bath') && seen.DevhouseTokyo5F.includes('locked-door'));
        assert.ok(seen.DevhouseTokyo4F.includes('bunk') && seen.DevhouseTokyo6F.includes('washer') && seen.DevhouseOsaka3F.includes('washer'));
        assert.ok(seen.DevhouseOsaka4F.includes('goldfish'));
        // one guestbook a house, on the floor everyone passes through
        const books = Object.keys(seen).filter((k) => seen[k].includes('house-book')).sort();
        assert.deepStrictEqual(books, ['DevhouseFukuoka1F', 'DevhouseKanazawa1F', 'DevhouseKita1F', 'DevhouseOsaka1F', 'DevhouseShiogama1F', 'DevhouseTokyo3F']);
        for (const k of books) assert.strictEqual(seen[k].filter((x) => x === 'house-book').length, 1, k);
    });

    test('a Devhouse floor is "Devhouse 3F" (or "Devhouse B1") on a phone\'s bar, beside the countdown, and the map knows which city every floor is in (#69, #552)', () => {
        const c = cfg(), hudName = game('hudName'), hudBrief = game('hudBrief');
        const names = ALL.map((k) => c.rooms[k].name);
        assert.strictEqual(new Set(names).size, names.length);
        for (const [city, h] of Object.entries(HOUSES)) {
            for (const i of floors(city)) {
                const name = c.rooms[key(city, i)].name;
                assert.strictEqual(hudName(name), `Devhouse ${h.labels[i]} | ${city}`);
                // hud-phone-layout.test.js's rule: a short form of 11 characters or fewer leaves room for
                // "devhouse 3 soon" on the one-row bar at 667x375, so the floor is always on the bar
                const brief = hudBrief(hudName(name));
                assert.strictEqual(brief, `Devhouse ${h.labels[i]}`);
                assert.ok(brief.length <= 11);
                assert.ok(10 + 16 * `${brief} | devhouse 3 soon | ¥5,000`.length + 10 + 64 + 10 <= 715);
            }
        }
        // six stairs and a street door from the district: Places.of follows that many doors
        if (!game('typeof Places !== "undefined"')) vm.runInContext(src('utils/Places.js'), ctx, { filename: 'Places.js' });
        const P = game('Places'), config = game('decodeConfig')(c);
        for (const [city, h] of Object.entries(HOUSES)) {
            for (const i of floors(city)) assert.strictEqual(P.of(config, key(city, i)), h.place, key(city, i));
        }
        // the name already says the city: "you are here" does not say it twice; it says the town where the name is the area's
        assert.strictEqual(P.whereText(config, 'DevhouseTokyo6F'), 'Devhouse 6F · Tokyo');
        assert.strictEqual(P.whereText(config, 'DevhouseOsaka4F'), 'Devhouse 4F · Osaka');
        assert.strictEqual(P.whereText(config, 'DevhouseShiogama1F'), 'Devhouse 1F · Shiogama (in Sendai)');
        assert.strictEqual(P.whereText(config, 'DevhouseKitaB1'), 'Devhouse B1 · Kita (in Tokyo)');
        assert.strictEqual(P.whereText(config, 'DevhouseKita3F'), 'Devhouse 3F · Kita (in Tokyo)');
        assert.strictEqual(P.whereText(config, 'DevhouseKanazawa1F'), 'Devhouse 1F · Kanazawa');
        assert.strictEqual(P.whereText(config, 'DevhouseFukuoka1F'), 'Devhouse 1F · Fukuoka');
    });

    test('the Devhouse generator and its art tool are checked, own the street door through roomgen, and no other generator knows the rooms (#69, #552)', () => {
        const check = tool('check_generators.py');
        for (const name of ['generate_devhouses', 'generate_devhouse_art']) assert.ok(check.includes(`'${name}'`), name);
        const rg = tool('roomgen.py'), gen = tool('generate_devhouses.py');
        assert.ok(/DEVHOUSE_PREFIX: \('devhouse', DEVHOUSE_DOORS\)/.test(rg), 'OWNED_DOORS');
        assert.ok(/DEVHOUSE_DOORS = \{'devhouse-tokyo_0_0': \[\(3, 7\)\], 'devhouse-osaka_0_0': \[\(1, 6\)\],\s+'devhouse-shiogama_0_0': \[\(3, 4\)\], 'devhouse-kita_0_0': \[\(1, 4\)\],\s+'devhouse-kanazawa_0_0': \[\(1, 4\)\], 'devhouse-fukuoka_0_0': \[\(3, 2\)\]\}/.test(rg));
        assert.ok(/rg\.DEVHOUSE_DOORS/.test(gen) && /rg\.DEVHOUSE_PREFIX/.test(gen), 'the generator has no door cells or room prefix of its own');
        assert.ok(gen.indexOf('rg.cli(__doc__') < gen.indexOf('rg.load_config()'), '--help runs nothing');
        // the town generator stamps the building and says nothing of what is inside it
        for (const f of fs.readdirSync(path.join(GV2, 'tools')).filter((n) => /^generate_.*\.py$/.test(n) && !/^generate_devhouse/.test(n))) {
            assert.ok(!/Devhouse[A-Z]|DEVHOUSE_/.test(tool(f)), f);
        }
        assert.ok(/b\.stamp\('devhouse-osaka', 9, 10\)/.test(tool('generate_osaka.py')));
        assert.ok(/b\.stamp\('devhouse-shiogama', 50, 39\)/.test(tool('generate_sendai.py')));
        assert.ok(/b\.stamp\('devhouse-kita', 31, FRONT_P - 4\)/.test(tool('generate_shinjuku.py')));
        assert.ok(/b\.stamp\('devhouse-kanazawa', 14, 44\)/.test(tool('generate_kanazawa.py')));
        assert.ok(/b\.stamp\('devhouse-fukuoka', 51, 8\)/.test(tool('generate_fukuoka.py')));
        const c = cfg();
        // the palette was appended to: every Devhouse sprite is in it once, after everything that was there before -
        // #69's 37 in one run, #552's seven in one run after them, #558's 21 in one run after those, and #561's guestbook
        const mine = c.tilePalette.map((k, i) => [k, i]).filter(([k]) => k.startsWith('devhouse-'));
        assert.ok(mine.length === 66 && new Set(mine.map(([k]) => k)).size === mine.length, `${mine.length} devhouse sprites`);
        assert.ok(mine[0][1] > c.tilePalette.indexOf('konbini-gondola-snacks_0_0'));
        const run = (list) => assert.deepStrictEqual(list.map(([, i]) => i), list.map((_, n) => list[0][1] + n), 'one run of new slots');
        run(mine.slice(0, 37)); run(mine.slice(37, 44)); run(mine.slice(44, 65));
        assert.deepStrictEqual(mine[65][0], 'devhouse-guestbook_0_0');
        assert.ok(mine[65][1] > mine[64][1]);
        assert.deepStrictEqual(mine.slice(37, 44).map(([k]) => k).sort(), ['devhouse-fukuoka_0_0', 'devhouse-kanazawa_0_0', 'devhouse-kita_0_0', 'devhouse-shiogama_0_0',
            'devhouse-shoji-h_0_0', 'devhouse-shoji-v-end_0_0', 'devhouse-shoji-v_0_0']);
        assert.deepStrictEqual(mine.slice(44, 65).map(([k]) => k.replace(/^devhouse-|_0_0$/g, '')).sort(), ['bed-h', 'drop', 'glass-v', 'half-gravel', 'half-tatami-e',
            'half-tatami-w', 'half-tile', 'half-wood', 'kitchen-v', 'shoji-h-arm-w', 'shoji-h-cap-e', 'shoji-h-cap-w', 'stairs-down-h', 'stairs-up-h', 'stairwell-h',
            'tile-grey', 'wall-edge', 'wall-edge-arm-e', 'wall-edge-arm-w', 'wall-edge-cap-e', 'wall-edge-cap-w']);
        // every sprite the art tool draws is on disk at a whole number of cells, has its name, and is placed
        const png = need(path.join(GV2, 'tools', 'png'));
        const used = new Set(Object.values(c.rooms).flatMap((r) => (r.layers || []).flatMap((l) => Object.values(l.tiles))).map((id) => c.tilePalette[id]));
        const keys = Object.keys(c.spriteMetadata).filter((k) => k.startsWith('devhouse-'));
        assert.deepStrictEqual(keys.sort(), mine.map(([k]) => k).sort());
        for (const k of keys) {
            const { width, height } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            assert.ok(width % 64 === 0 && height % 64 === 0, `${k}: ${width}x${height}`);
            assert.ok(c.tileNames[k] && used.has(k), `${k} is drawn but not named or not placed`);
        }
        for (const prefab of Object.values(HOUSES).map((h) => h.sprite.replace('_0_0', ''))) assert.ok(fs.existsSync(path.join(GV2, 'tiled', 'prefabs', prefab + '.tmj')), prefab);
        // roomgen keeps the street door of each house and is not asked to keep a stair
        const asked = python(['-c', [
            'import json, sys', "sys.path.insert(0, 'tools')", 'import roomgen as rg', 'cfg = rg.load_config()',
            "print(json.dumps({k: [[t['gridX'], t['gridY'], rg.owned_door(cfg, t) is not None] for t in r.get('transporters', [])",
            "    if t['targetRoom'].startswith(rg.DEVHOUSE_PREFIX)] for k, r in cfg['rooms'].items()}))"].join('\n')]);
        assert.strictEqual(asked.status, 0, asked.stderr);
        const kept = Object.entries(JSON.parse(asked.stdout)).flatMap(([k, list]) => list.filter(([, , own]) => own).map(([x, y]) => `${k} ${x},${y}`));
        assert.deepStrictEqual(kept.sort(), ['Fukuoka 54,10', 'Kanazawa 15,48', 'Osaka 10,16', 'Park 13,16', 'Sendai 53,43', 'Shinjuku 32,20']);
    });

    test('rebuilding a host keeps its Devhouse door, and a re-run of the Devhouse generator changes nothing - nor from a sealed house (#69, #552)', () => {
        scratch((tmp, read) => {
            const before = read();
            const run = python(['tools/generate_devhouses.py'], tmp);
            assert.strictEqual(run.status, 0, run.stderr);
            assert.ok(read() === before, 'generate_devhouses.py changed config.json on a re-run');
            // each town generator rebuilds its town from nothing: the building is stamped sealed and the door comes back
            for (const gen of ['generate_osaka', 'generate_sendai', 'generate_shinjuku', 'generate_kanazawa', 'generate_fukuoka']) {
                const town = python([`tools/${gen}.py`], tmp);
                assert.strictEqual(town.status, 0, town.stderr);
                assert.ok(read() === before, `${gen}.py changed config.json: the Devhouse door was not kept`);
            }
            // ...and with every house sealed and their floors gone, the generator builds the same world
            const sealed = JSON.parse(before), blank = sealed.tilePalette.indexOf('gk_blank');
            for (const h of Object.values(HOUSES)) {
                const host = sealed.rooms[h.host];
                tiles(host, 'Colliders')[h.door.join(',')] = blank;
                host.transporters = host.transporters.filter((t) => !/^Devhouse/.test(t.targetRoom));
            }
            for (const k of ALL) delete sealed.rooms[k];
            fs.writeFileSync(path.join(tmp, 'config.json'), JSON.stringify(sealed, null, 2));
            const again = python(['tools/generate_devhouses.py'], tmp);
            assert.strictEqual(again.status, 0, again.stderr);
            // (other interiors' doors may sit in the host too, so a host's transporters are compared as a set)
            const sorted = (c) => { for (const r of Object.values(c.rooms)) (r.transporters || []).sort((a, b) => JSON.stringify(a).localeCompare(JSON.stringify(b))); return c; };
            assert.deepStrictEqual(sorted(JSON.parse(read())), sorted(JSON.parse(before)));
            // --help says how to run it and runs nothing
            fs.writeFileSync(path.join(tmp, 'config.json'), before);
            const help = python(['tools/generate_devhouses.py', '--help'], tmp);
            assert.ok(help.status === 0 && /THE HELD-KEY RULE/.test(help.stdout) && read() === before);
        });
    });

    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    const LIT = ['f2c66a', 'fbe6a4', 'f9c22e', 'f0943a', 'e8623a'];
    // every opaque colour of the GuttyKreum sheets, read once
    let sheetColours = null;
    const sheets = () => {
        if (sheetColours) return sheetColours;
        const png = need(path.join(GV2, 'tools', 'png'));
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

    test('the six Devhouses seen from the street are in the house look: sheet colours, a navy edge, dark glass, nothing lit (#319, #552)', () => {
        const png = need(path.join(GV2, 'tools', 'png'));
        const GLASS = ['2c2d51', '4b6396'];
        const c = cfg();
        // sprite: [width, height, a roof pixel - or a row of kawara - and the tones it may be, a door pixel]
        const SLATE = ['5b6c79', '698592', '444f5e'], KAWARA = ['2e4040', '395050'];
        const STREET = {
            'devhouse-tokyo_0_0': [320, 512, [188, 62], SLATE, [220, 480]],
            'devhouse-osaka_0_0': [192, 448, 96, KAWARA, [80, 432]],
            'devhouse-shiogama_0_0': [320, 320, 40, KAWARA, [208, 280]],
            'devhouse-kita_0_0': [192, 320, [88, 72], SLATE, [88, 290]],
            'devhouse-kanazawa_0_0': [256, 320, 40, KAWARA, [80, 272]],
            'devhouse-fukuoka_0_0': [320, 192, [156, 32], SLATE, [216, 140]],
        };
        assert.deepStrictEqual(Object.keys(STREET), Object.values(HOUSES).map((h) => h.sprite));
        for (const [k, [W, Hh, roof, tones, door]] of Object.entries(STREET)) {
            const { width: w, height: h, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            assert.deepStrictEqual([w, h], [W, Hh], k);
            assert.deepStrictEqual(c.spriteMetadata[k], { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }, k);
            const at = (x, y) => (y * w + x) * 4;
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[at(x, y) + 3] === 0;
            const count = new Map();
            let opaque = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const i = at(x, y), a = data[i + 3];
                assert.ok(a === 0 || a === 255, `${k}: (${x},${y}) alpha ${a}`);
                if (x % 2 === 0 && y % 2 === 0) {
                    const v = data.readUInt32BE(i);
                    assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === v), `${k}: (${x},${y}) is not a 2x2 block`);
                }
                if (a === 0) continue;
                const col = hex(data, i);
                opaque++; count.set(col, (count.get(col) || 0) + 1);
                if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) assert.strictEqual(col, '172459', `${k}: (${x},${y}) edge is not navy`);
            }
            for (const [col, n] of count) {
                assert.ok(sheets().has(col), `${k}: ${col} is in no GuttyKreum sheet`);
                assert.ok(!LIT.includes(col), `${k}: ${col} is lit yellow`);
                assert.ok(n <= opaque / 4, `${k}: ${col} covers ${n} of ${opaque} pixels`);
            }
            for (const g of GLASS) assert.ok(count.has(g), `${k}: no ${g} glass`);
            // a roof seen from above
            if (Array.isArray(roof)) assert.ok(tones.includes(hex(data, at(...roof))), `${k}: ${hex(data, at(...roof))} at ${roof} is not the slate roof`);
            else assert.ok(Array.from({ length: w }, (_, x) => hex(data, at(x, roof))).some((col) => tones.includes(col)), `${k}: no kawara in row ${roof}`);
            // the door is dark glass or the hall's dark, not lit
            assert.ok(GLASS.includes(hex(data, at(...door))), `${k}: door ${door} is ${hex(data, at(...door))}`);
        }
    });

    test('what stands in the Devhouses is in the house look: sheet colours, a navy edge, nothing lit, sizes kept (#325, #552)', () => {
        const png = need(path.join(GV2, 'tools', 'png'));
        const c = cfg();
        // key (without _0_0): [width, height] in cells; the label is the key unless LABEL says otherwise
        // the bands on the lines between rows (#558): 1x2, drawn across the line, their metadata saying so
        const BANDS = ['wall-edge', 'wall-edge-cap-w', 'wall-edge-cap-e', 'wall-edge-arm-e', 'wall-edge-arm-w',
            'shoji-h', 'shoji-h-cap-w', 'shoji-h-cap-e', 'shoji-h-arm-w'];
        const HALVES = { 'half-wood': 'home-wood-floor_0_0', 'half-tile': 'devhouse-tile_0_0', 'half-gravel': 'devhouse-gravel_0_0',
            'half-tatami-w': 'home-tatami-green_w', 'half-tatami-e': 'home-tatami-green_e' };
        const STRIPS = ['wall-v', 'wall-v-end', 'shoji-v', 'shoji-v-end', 'glass-v'];
        const CELLS = {
            door: [1, 2], fence: [1, 2], 'table-small': [1, 2], bunk: [1, 2], bath: [1, 2], 'clothes-rack': [1, 2],
            'table-tall': [1, 3], sofa: [1, 3], counter: [2, 1], 'table-wide': [4, 1], 'bed-h': [2, 1], 'kitchen-v': [1, 3],
        };
        const ONE = ['stairs-up', 'stairs-down', 'tile', 'gravel', 'stepping-stone', 'wall-h', 'wall-v', 'wall-v-end',
            'stairwell', 'chair-n', 'chair-s', 'chair-e', 'chair-w', 'stool', 'armchair', 'side-table', 'basin',
            'toilet', 'shower', 'washer', 'rock', 'shrub', 'lantern', 'garden-seat', 'water-bowl',
            'shoji-v', 'shoji-v-end', 'tile-grey', 'drop', 'glass-v', 'stairs-up-h', 'stairs-down-h', 'stairwell-h', 'guestbook', ...Object.keys(HALVES)];
        const LABEL = {
            'table-wide': 'table', 'table-tall': 'table', 'table-small': 'table',
            'chair-n': 'chair', 'chair-s': 'chair', 'chair-e': 'chair', 'chair-w': 'chair',
            'stairs-up': 'stairs', 'stairs-down': 'stairs', 'wall-h': 'wall', 'wall-v': 'wall', 'wall-v-end': 'wall',
            'shoji-v': 'shoji', 'shoji-v-end': 'shoji', 'tile-grey': 'tile', 'glass-v': 'glass', 'stairs-up-h': 'stairs',
            'stairs-down-h': 'stairs', 'stairwell-h': 'stairwell', 'bed-h': 'bed', 'kitchen-v': 'kitchen',
        };
        for (const name of BANDS) LABEL[name] = name.startsWith('shoji') ? 'shoji' : 'wall';
        for (const name of Object.keys(HALVES)) LABEL[name] = 'floor';
        // floors and back-wall pieces, which have no edge of their own; a band's arm runs on into the strip it joins
        const UNEDGED = ['stairs-up', 'stairs-down', 'stairwell', 'tile', 'gravel', 'stepping-stone', 'wall-h', 'door', 'fence',
            'wall-edge-arm-e', 'wall-edge-arm-w', 'shoji-h-arm-w', 'tile-grey', 'drop', 'stairs-up-h', 'stairs-down-h', 'stairwell-h', ...Object.keys(HALVES)];
        // plain surfaces whose commonest colour covers more than half of them (no new shapes in #325)
        const FLAT = ['table-tall', 'table-small', 'table-wide', 'wall-v', 'tile', 'armchair', 'wall-h', 'tile-grey', 'drop',
            'wall-edge', 'wall-edge-cap-w', 'wall-edge-cap-e', 'wall-edge-arm-e', 'wall-edge-arm-w', ...Object.keys(HALVES)];
        for (const name of ONE) CELLS[name] = [1, 1];
        for (const name of BANDS) CELLS[name] = [1, 2];
        assert.strictEqual(Object.keys(CELLS).length, 60);
        const devhouse = Object.keys(c.spriteMetadata).filter((k) => k.startsWith('devhouse-'));
        assert.deepStrictEqual(devhouse.sort(), [...Object.keys(CELLS).map((n) => `devhouse-${n}_0_0`), ...Object.values(HOUSES).map((h) => h.sprite)].sort());
        for (const [name, [cw, ch]] of Object.entries(CELLS)) {
            const k = `devhouse-${name}_0_0`;
            const { width: w, height: h, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            assert.deepStrictEqual([w, h], [cw * 64, ch * 64], k);
            // the guestbook lies on a table and sorts over it, a tall one too (#561)
            const extra = BANDS.includes(name) ? { edge: 's', depthBias: -3 } : STRIPS.includes(name) ? { depthBias: -4 }
                : name === 'guestbook' ? { depthBias: 21 } : {};
            assert.deepStrictEqual(c.spriteMetadata[k], { frameCount: 1, anchorX: 32 / w, anchorY: 32 / h, ...extra }, k);
            assert.strictEqual(c.tileNames[k], `devhouse-${LABEL[name] || name}`, k);
            if (HALVES[name]) {
                // a half is the east half of the floor it is cut from, pixel for pixel, and clear to the west
                const src = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', HALVES[name] + '.png')));
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const i = (y * w + x) * 4;
                    if (x < w / 2) assert.strictEqual(data[i + 3], 0, `${k}: (${x},${y}) is not clear`);
                    else assert.strictEqual(data.readUInt32BE(i), src.data.readUInt32BE(i), `${k}: (${x},${y}) is not its floor's`);
                }
            }
            const at = (x, y) => (y * w + x) * 4;
            const clear = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[at(x, y) + 3] === 0;
            const count = new Map();
            let opaque = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const i = at(x, y), a = data[i + 3];
                assert.ok(a === 0 || a === 255, `${k}: (${x},${y}) alpha ${a}`);
                if (x % 2 === 0 && y % 2 === 0) {
                    const v = data.readUInt32BE(i);
                    assert.ok([[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => data.readUInt32BE(at(x + dx, y + dy)) === v), `${k}: (${x},${y}) is not a 2x2 block`);
                }
                if (a === 0) continue;
                const col = hex(data, i);
                opaque++; count.set(col, (count.get(col) || 0) + 1);
                if (!UNEDGED.includes(name) && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) {
                    assert.strictEqual(col, '172459', `${k}: (${x},${y}) edge is not navy`);
                }
            }
            for (const [col, n] of count) {
                assert.ok(sheets().has(col), `${k}: ${col} is in no GuttyKreum sheet`);
                assert.ok(!LIT.includes(col), `${k}: ${col} is lit yellow`);
                if (!FLAT.includes(name)) assert.ok(n <= opaque / 2, `${k}: ${col} covers ${n} of ${opaque} pixels`);
            }
            // the stone lantern is dim gold by day (Glows.js lights it at night)
            if (name === 'lantern') for (const g of ['c6a663', 'a7843b', 'f3d890']) assert.ok(count.has(g), `${k}: no ${g}`);
        }
    });
};
