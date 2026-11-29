// Hokkaido (issue #444; part 1 of #439): Sapporo and Asahikawa, stitched into a fourth city, HokkaidoCity
// (tools/hokkaido.py). Asahikawa touches Sapporo's east edge with their tops level: one railway runs across both,
// Minami-Odori turns north at its end and runs over the seam (rows 28-30) into Asahikawa as a street (#494), and
// Asahikawa's ramen alley runs over it (rows 14-15) into Sapporo's Clock Tower block as a lane of its setts (#513);
// the rest of the seam is a ploughed snowbank. The train to Asahikawa still runs.
module.exports = ({ test, assert, fs, path, GV2, game, load, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const DISTRICTS = ['Sapporo', 'Asahikawa'];
    const layer = (room, n) => ((cfg.rooms[room].layers || []).find((l) => l.name === n) || {}).tiles || {};
    const size = (room) => [cfg.rooms[room].worldWidth / 64, cfg.rooms[room].worldHeight / 64];
    const solid = (room, x, y) => `${x},${y}` in layer(room, 'Colliders');
    const floorAt = (room, x, y) => name(layer(room, 'Floor')[`${x},${y}`]);
    const offset = Object.fromEntries(((cfg.cities.HokkaidoCity || {}).rooms || []).map((m) => [m.room, m]));
    // tools/hokkaido.py is where the two generators agree on the layout: plain literals, read from its text
    const py = fs.readFileSync(path.join(GV2, 'tools', 'hokkaido.py'), 'utf8');
    const table = (v) => Object.fromEntries([...py.match(new RegExp(`^${v} = \\{(.*)\\}`, 'm'))[1].matchAll(/'(\w+)': \((-?\d+), (-?\d+)\)/g)]
        .map((m) => [m[1], [Number(m[2]), Number(m[3])]]));
    const AT = table('AT'), SIZE = table('SIZE');
    const ORIGIN = [4, -59];                              // the city's own (0,0) in devhouse.world cells: Sapporo's
    const seams = (room) => cfg.rooms[room].transporters.filter((t) => DISTRICTS.includes(t.targetRoom));
    const reach = (room) => {                         // the cells that can be walked to from the district's ways in
        const [w, h] = size(room), todo = cfg.rooms[room].transporters.map((t) => [t.gridX, t.gridY]);
        const seen = new Set(todo.map((c) => c.join()));
        while (todo.length) {
            const [x, y] = todo.pop();
            for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
                if (nx < 0 || ny < 0 || nx >= w || ny >= h || solid(room, nx, ny) || seen.has(`${nx},${ny}`)) continue;
                seen.add(`${nx},${ny}`); todo.push([nx, ny]);
            }
        }
        return [...seen].map((xy) => xy.split(',').map(Number));
    };

    test('Hokkaido is a fourth stitched city: Sapporo and Asahikawa side by side, tops level, as tools/hokkaido.py lays them out (#444)', () => {
        const city = cfg.cities.HokkaidoCity;
        assert.ok(city, 'config cities has no HokkaidoCity');
        assert.deepStrictEqual(city.rooms.map((m) => m.room), DISTRICTS);
        assert.strictEqual(city.name, 'Hokkaido');
        assert.deepStrictEqual(AT, { Sapporo: [0, 0], Asahikawa: [56, 0] });
        const world = JSON.parse(fs.readFileSync(path.join(GV2, '..', 'devhouse.world'), 'utf8')).maps;
        const key = (m) => path.basename(m.fileName, '.tmj');
        const map = JSON.parse(fs.readFileSync(path.join(GV2, 'assets', 'map', 'world-map.json'), 'utf8'));
        for (const r of DISTRICTS) {
            assert.deepStrictEqual(size(r), SIZE[r], `${r} is not the size hokkaido.py says`);
            assert.deepStrictEqual([offset[r].x, offset[r].y], [AT[r][0] + ORIGIN[0], AT[r][1] + ORIGIN[1]], `${r} is not where hokkaido.py puts it: devhouse.world / sync_cities.py`);
            const m = world.find((w) => key(w) === r.toLowerCase());
            assert.deepStrictEqual([m.x, m.y, m.width, m.height], [offset[r].x * 64, offset[r].y * 64, SIZE[r][0] * 64, SIZE[r][1] * 64], `${r} in devhouse.world`);
            assert.deepStrictEqual(map.rooms[r] && map.rooms[r].cells, SIZE[r], `world-map.json has no ${r}: run make_worldmap.py`);
        }
        // the Map draws the city over its whole box, the wood included: nothing else may sit in it
        const box = { x: ORIGIN[0] * 64, y: ORIGIN[1] * 64, width: (AT.Asahikawa[0] + SIZE.Asahikawa[0]) * 64, height: SIZE.Sapporo[1] * 64 };
        const apart = (a, b) => a.x + a.width <= b.x || b.x + b.width <= a.x || a.y + a.height <= b.y || b.y + b.height <= a.y;
        for (const m of world) if (!DISTRICTS.map((d) => d.toLowerCase()).includes(key(m))) assert.ok(apart(box, m), `${key(m)} is inside Hokkaido's box`);
        const all = Object.values(cfg.cities).flatMap((c) => c.rooms.map((m) => m.room));
        assert.strictEqual(new Set(all).size, all.length, 'a room is in two cities');
        // the void south of Asahikawa is a snow wood
        assert.strictEqual(city.backdrop.floor, 'snow-autotile_center');
        assert.deepStrictEqual(city.backdrop.tree, { base: 'tree-3-base-shadow-snow_0_0', top: 'tree-3-top-snow_0_0' });
        assert.strictEqual(city.backdrop.shrub, 'shrub-small-circle-snow_0_0');
        const rm = worldWith(true).world.roomManager;
        assert.deepStrictEqual([rm.rooms.HokkaidoCity.worldWidth / 64, rm.rooms.HokkaidoCity.worldHeight / 64], [98, 51]);
        assert.strictEqual(rm.rooms.HokkaidoCity.depthScale, 1, 'the city is short enough that Y-sorted depths need no squeeze');
    });

    test('Hokkaido: the street, the lane and the railway carry straight across the seam, and each seam cell has its ?stitch=0 transporter both ways (#444, #494, #513)', () => {
        const plain = (room) => seams(room).map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY]);
        assert.deepStrictEqual(plain('Sapporo'), [...[28, 29, 30].map((y) => [55, y, 'Asahikawa', 3, y]), ...[14, 15].map((y) => [55, y, 'Asahikawa', 4, y])]);
        assert.deepStrictEqual(plain('Asahikawa'), [...[28, 29, 30].map((y) => [0, y, 'Sapporo', 53, y]), ...[14, 15].map((y) => [0, y, 'Sapporo', 53, y])]);
        for (const room of DISTRICTS) for (const t of seams(room)) {
            assert.ok(t.hidden, `${room} ${t.gridX},${t.gridY}: a seam is hidden`);
            assert.ok(!solid(room, t.gridX, t.gridY) && !solid(t.targetRoom, t.targetX, t.targetY), `${room} ${t.gridX},${t.gridY}: the seam or its target is solid`);
            const dx = t.gridX === 0 ? -1 : 1;
            const nx = t.gridX + offset[room].x + dx - offset[t.targetRoom].x, ny = t.gridY + offset[room].y - offset[t.targetRoom].y;
            const back = cfg.rooms[t.targetRoom].transporters.find((b) => b.gridX === nx && b.gridY === ny);
            assert.ok(back && back.targetRoom === room && back.hidden, `${room} ${t.gridX},${t.gridY}: the cell across the seam has no transporter back`);
        }
        const [sw] = SIZE.Sapporo;
        const across = (y, want) => {
            assert.strictEqual(floorAt('Sapporo', sw - 1, y), want, `Sapporo ${sw - 1},${y}`);
            assert.strictEqual(floorAt('Asahikawa', 0, y), want, `Asahikawa 0,${y}`);
        };
        // Minami-Odori (rows 31-33) ends in a box two cells wide that turns north and leaves on rows 28-30
        const BOX = [['corner-nw', 'edge-top'], ['edge-left', 'plain'], ['edge-left', 'plain'],
            ['plain', 'edge-right'], ['plain', 'edge-right'], ['edge-bottom', 'corner-se']];
        BOX.forEach((row, i) => row.forEach((piece, j) => assert.strictEqual(floorAt('Sapporo', sw - 2 + j, 28 + i), `road-${piece}_0_0`, `Sapporo ${sw - 2 + j},${28 + i}`)));
        // ...and runs on into Asahikawa as a three-row road to the foot of the bridge path, capped at column 22
        assert.deepStrictEqual([28, 29, 30].map((y) => floorAt('Asahikawa', 0, y)), ['road-edge-top_0_0', 'road-div-horizontal_0_0', 'road-edge-bottom_0_0']);
        assert.deepStrictEqual([28, 29, 30].map((y) => floorAt('Asahikawa', 22, y)), ['road-corner-ne_0_0', 'road-edge-right_0_0', 'road-corner-se_0_0']);
        for (let x = 0; x <= 22; x++) for (const y of [28, 29, 30]) assert.ok(floorAt('Asahikawa', x, y).startsWith('road-'), `Asahikawa ${x},${y} is not road`);
        for (const y of [28, 29]) assert.ok(floorAt('Asahikawa', 23, y).startsWith('dirt-snow-autotile'), `the trodden path does not carry on at Asahikawa 23,${y}`);
        // the ramen alley (rows 14-15) runs on as the Clock Tower block's setts: each district its own ground,
        // straight edges up to the seam line and the square's middle at column 53
        for (const [y, role] of [[14, 'edge-n'], [15, 'edge-s']]) {
            for (const x of [54, 55]) assert.strictEqual(floorAt('Sapporo', x, y), `flat-grey-brick-autotile_${role}`, `Sapporo ${x},${y}`);
            assert.strictEqual(floorAt('Sapporo', 53, y), 'flat-grey-brick-autotile_center', `Sapporo 53,${y}`);
            for (const x of [0, 1, 2]) assert.strictEqual(floorAt('Asahikawa', x, y), `ramen-alley-autotile_${role}`, `Asahikawa ${x},${y}`);
        }
        across(3, 'gravel-snow-autotile_edge-n'); across(4, 'gravel-snow-autotile_center'); across(5, 'gravel-snow-autotile_edge-s');
        // one railway: the track on the same city row both sides, nothing standing on the corridor at the seam
        assert.strictEqual(name(layer('Sapporo', 'Over Floor')[`${sw - 1},4`]), 'train-track_0_0');
        assert.strictEqual(name(layer('Asahikawa', 'Over Floor')['0,4']), 'train-track_0_0');
        assert.strictEqual(4 + offset.Sapporo.y, 4 + offset.Asahikawa.y, 'the two rails are one city row');
        for (const y of [3, 4, 5]) {
            assert.ok(!name(layer('Sapporo', 'Collidables')[`${sw - 1},${y}`]).startsWith('shrub'), `a shrub on Sapporo's line at ${sw - 1},${y}`);
            assert.ok(!name(layer('Asahikawa', 'Collidables')[`0,${y}`]).startsWith('shrub'), `a shrub on Asahikawa's line at 0,${y}`);
        }
        // both fences run on over the seam: no end post either side
        for (const y of [2, 6]) {
            assert.strictEqual(name(layer('Sapporo', 'Collidables')[`${sw - 1},${y}`]), name(layer('Asahikawa', 'Collidables')[`0,${y}`]), `the fence on row ${y}`);
        }
        assert.strictEqual(name(layer('Sapporo', 'Collidables')[`${sw - 1},6`]), 'fence-garden-outside_3_5');
    });

    test('Hokkaido: each district is closed but for the seam - the edge cells walked to from its doors are the seam cells and Minami-Odori\'s end (#444, #513)', () => {
        const edge = (room) => {
            const [w, h] = size(room);
            return reach(room).filter(([x, y]) => x === 0 || y === 0 || x === w - 1 || y === h - 1).map((c) => c.join()).sort();
        };
        assert.deepStrictEqual(edge('Sapporo'), ['55,14', '55,15', '55,28', '55,29', '55,30', '55,31', '55,32', '55,33']);
        assert.deepStrictEqual(edge('Asahikawa'), ['0,14', '0,15', '0,28', '0,29', '0,30']);
        for (const room of DISTRICTS) assert.ok(reach(room).every(([, y]) => y > 5), `${room}: the rail corridor can be walked to`);
    });

    test('Hokkaido: Sapporo Station to Asahikawa Station on foot and back, stitched and with ?stitch=0 (#444)', () => {
        const stops = [['Sapporo', 28, 11], ['Asahikawa', 32, 10], ['Sapporo', 28, 11]];
        for (const stitch of [true, false]) {
            const { world } = worldWith(stitch);
            const rm = world.roomManager, tag = stitch ? 'stitched' : '?stitch=0';
            world.enter(...stops[0]);
            assert.strictEqual(world.here().city, stitch ? 'HokkaidoCity' : null, tag);
            let fades = 0, crossings = 0;
            const landed = [];
            for (const [room, x, y] of stops.slice(1)) {
                if (!stitch && world.here().room !== room) {
                    const from = world.here().room;
                    const seam = seams(from).map((t) => ({ t, route: world.path(t.gridX, t.gridY) })).filter((s) => s.route)
                        .sort((a, b) => a.route.length - b.route.length)[0];
                    assert.ok(seam, `${tag}: no seam out of ${from} can be walked to`);
                    for (const dir of seam.route) {
                        const r = world.step(dir);
                        assert.ok(r.moved, `${tag}: blocked on the way to the seam`);
                        if (r.transported) { fades++; landed.push([world.here().room, world.here().x, world.here().y]); }
                    }
                    assert.strictEqual(world.here().room, room, `${tag}: the seam out of ${from} did not lead into ${room}`);
                }
                const to = rm.resolve(room, x, y);
                const route = world.path(to.x, to.y);
                assert.ok(route, `${tag}: no way on foot to ${room} ${x},${y} from ${world.here().room} ${world.here().x},${world.here().y}`);
                for (const dir of route) {
                    const r = world.step(dir);
                    assert.ok(r.moved, `${tag}: blocked on the way to ${room} ${x},${y}`);
                    assert.ok(!r.transported, `${tag}: a transporter fired on the way to ${room} ${x},${y}`);
                    if (r.crossed) crossings++;
                    if (stitch) assert.strictEqual(world.here().city, 'HokkaidoCity', `${tag}: left the city room`);
                }
                assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [room, x, y], tag);
            }
            assert.deepStrictEqual([fades, crossings], stitch ? [0, 2] : [2, 0], `${tag}: fades, crossings`);
            if (!stitch) {      // the nearest seam to either station is the lane (#513)
                assert.ok(landed[0][0] === 'Asahikawa' && landed[0][1] === 4 && [14, 15].includes(landed[0][2]), `landed at ${landed[0]}`);
                assert.ok(landed[1][0] === 'Sapporo' && landed[1][1] === 53 && [14, 15].includes(landed[1][2]), `landed at ${landed[1]}`);
            }
        }
    });

    test('Hokkaido: the seam is a ploughed bank, hedges only at the river\'s head and the street\'s mouth, heaps at the lane\'s (#494, #513)', () => {
        const at = (room, key, cells) => cells.filter(([x, y]) => name(layer(room, 'Collidables')[`${x},${y}`]) === key).map((c) => c.join()).sort();
        const cells = (xs, y0, y1) => xs.flatMap((x) => Array.from({ length: y1 - y0 + 1 }, (_, i) => [x, y0 + i]));
        const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
        const S = cells([54, 55], 7, 34), A = cells([0, 1], 7, 30);
        const bush = 'shrub-large-circle-snow_0_0', bank = 'snowbank-v_0_0', heap = 'snowbank-pile_0_0';
        assert.deepStrictEqual(at('Sapporo', bush, S), ['54,17', '54,19', '54,21', '54,26']);
        assert.deepStrictEqual(at('Asahikawa', bush, A), ['0,26']);
        assert.deepStrictEqual(at('Sapporo', bank, S), [...range(7, 12), ...range(23, 25)].map((y) => `55,${y}`).sort());
        assert.deepStrictEqual(at('Asahikawa', bank, A), [...range(7, 12), ...range(20, 25)].map((y) => `0,${y}`).sort());
        // the lane's mouth (rows 14-15) is open, a heap either side of it; Asahikawa's (1,13) shuts the yard
        assert.deepStrictEqual(at('Sapporo', heap, S), ['55,13', '55,16']);
        assert.deepStrictEqual(at('Asahikawa', heap, A), ['0,13', '0,16', '1,13']);
        // open snow inside each bank, walked to; the yard behind the ramen shops stays closed
        const s = new Set(reach('Sapporo').map((c) => c.join())), a = new Set(reach('Asahikawa').map((c) => c.join()));
        for (const y of [...range(7, 16), ...range(23, 25)]) assert.ok(s.has(`54,${y}`), `Sapporo 54,${y} cannot be walked to`);
        for (const y of [...range(14, 16), ...range(20, 25)]) assert.ok(a.has(`1,${y}`), `Asahikawa 1,${y} cannot be walked to`);
        for (const [x, y] of [...cells([1], 7, 12), ...cells(range(2, 10), 7, 9)]) assert.ok(!a.has(`${x},${y}`), `Asahikawa ${x},${y}, in the yard, can be walked to`);
    });

    test('Hokkaido: both streets are walked over the seam and back on their own ground, nothing standing on them (#513)', () => {
        const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
        const box = (x0, y0, x1, y1) => range(x0, x1).flatMap((x) => range(y0, y1).map((y) => [x, y]));
        // nothing stands on either street at the seam: no tile on the layers that stand or shut
        for (const [room, cells] of [['Sapporo', [...box(43, 14, 55, 15), ...box(54, 28, 55, 33)]],
            ['Asahikawa', [...box(0, 14, 1, 15), ...box(0, 28, 22, 30)]]]) {
            for (const [x, y] of cells) for (const l of ['Collidables', 'Tops', 'Colliders']) {
                assert.ok(!(`${x},${y}` in layer(room, l)), `${room} ${x},${y}: something on ${l}`);
            }
        }
        // each street: its two ends, its rows at the seam (as hokkaido.py lays them), the ground each district has on it
        const STREETS = [
            { name: 'the street', ends: [['Sapporo', 55, 33], ['Asahikawa', 5, 29]], rows: [28, 29, 30], land: { Asahikawa: 3, Sapporo: 53 },
                ground: () => true, floor: { Sapporo: /^road-/, Asahikawa: /^road-/ } },
            { name: 'the lane', ends: [['Sapporo', 47, 15], ['Asahikawa', 5, 15]], rows: [14, 15], land: { Asahikawa: 4, Sapporo: 53 },
                ground: (y) => y === 14 || y === 15, floor: { Sapporo: /^flat-grey-brick-autotile_/, Asahikawa: /^ramen-alley-autotile_/ } },
        ];
        for (const st of STREETS) for (const stitch of [true, false]) {
            const { world } = worldWith(stitch);
            const rm = world.roomManager, tag = `${st.name}, ${stitch ? 'stitched' : '?stitch=0'}`;
            const legs = [[st.ends[0], st.ends[1]], [st.ends[1], st.ends[0]]];
            world.enter(...st.ends[0]);
            for (const [[from], [room, x, y]] of legs) {
                let fades = 0, crossings = 0;
                const onGround = () => {
                    const h = world.here();
                    if (!stitch) return;
                    assert.ok(st.ground(h.y), `${tag}: off the street at ${h.room} ${h.x},${h.y}`);
                    assert.ok(st.floor[h.room].test(floorAt(h.room, h.x, h.y)), `${tag}: ${h.room} ${h.x},${h.y} is ${floorAt(h.room, h.x, h.y)}`);
                };
                if (!stitch) {
                    // to the nearest seam cell of this street, never the other's, and over it with one fade
                    const seam = seams(from).filter((t) => st.rows.includes(t.gridY)).map((t) => ({ t, route: world.path(t.gridX, t.gridY) }))
                        .filter((s) => s.route).sort((a, b) => a.route.length - b.route.length)[0];
                    assert.ok(seam, `${tag}: no seam of the street out of ${from} can be walked to`);
                    for (const dir of seam.route) {
                        const r = world.step(dir);
                        assert.ok(r.moved, `${tag}: blocked on the way to the seam`);
                        if (r.transported) {
                            fades++;
                            const h = world.here();
                            assert.ok(h.room === room && h.x === st.land[room] && st.rows.includes(h.y), `${tag}: landed at ${h.room} ${h.x},${h.y}`);
                        }
                    }
                }
                const to = rm.resolve(room, x, y);
                const route = world.path(to.x, to.y);
                assert.ok(route, `${tag}: no way on foot to ${room} ${x},${y}`);
                for (const dir of route) {
                    const r = world.step(dir);
                    assert.ok(r.moved, `${tag}: blocked on the way to ${room} ${x},${y}`);
                    assert.ok(!r.transported, `${tag}: a transporter fired on the way to ${room} ${x},${y}`);
                    if (r.crossed) crossings++;
                    onGround();
                }
                assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [room, x, y], tag);
                assert.deepStrictEqual([fades, crossings], stitch ? [0, 1] : [1, 0], `${tag}: fades, crossings from ${from}`);
            }
        }
    });

    test('Hokkaido: the city is Sapporo at world cell (4,-59) and Asahikawa at (60,-59), and Sapporo Station walks to Asahikawa\'s west edge (#447)', () => {
        // pinned as literals, so a change to hokkaido.py or sync_cities.py that moves either town shows here
        assert.deepStrictEqual(cfg.cities.HokkaidoCity.rooms, [{ room: 'Sapporo', x: 4, y: -59 }, { room: 'Asahikawa', x: 60, y: -59 }]);
        assert.deepStrictEqual(DISTRICTS.map(size), [[56, 51], [42, 32]]);
        const { world } = worldWith(true);
        const rm = world.roomManager;
        world.enter('Sapporo', 28, 11);
        for (const y of [28, 29]) {
            const to = rm.resolve('Asahikawa', 0, y);
            assert.deepStrictEqual([to.room, to.x, to.y], ['HokkaidoCity', 56, y], `Asahikawa 0,${y} is not city cell 56,${y}`);
            const route = world.path(to.x, to.y);
            assert.ok(route, `no way on foot from Sapporo Station to Asahikawa 0,${y}`);
            for (const dir of route) assert.ok(world.step(dir).moved, `blocked on the way to Asahikawa 0,${y}`);
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y, world.here().city], ['Asahikawa', 0, y, 'HokkaidoCity']);
            world.enter('Sapporo', 28, 11);
        }
    });

    test('Hokkaido: Susukino\'s streetcar runs through the wood to the city\'s east edge, open at both ends (#444)', () => {
        const { world, run } = worldWith(true);
        if (run('typeof AmbientTrams') === 'undefined') run(fs.readFileSync(path.join(GV2, 'src', 'AmbientTrams.js'), 'utf8'));
        const lines = world.tramways('HokkaidoCity');
        assert.strictEqual(lines.length, 1);
        const [line] = lines;
        assert.deepStrictEqual([line.room, line.row, line.from, line.to, [...line.open], line.shuttle], ['Sapporo', 48, 0, 97, [true, true], false]);
        // the train, likewise, runs the one track row from edge to edge
        const track = world.roomManager.rooms.HokkaidoCity.layers.flatMap((l) => Object.entries(l.tiles || {}))
            .filter(([, t]) => /^train-track/.test(t)).map(([xy]) => xy.split(',').map(Number));
        const top = Math.min(...track.map(([, y]) => y));
        const xs = new Set(track.filter(([, y]) => y === top).map(([x]) => x));
        assert.strictEqual(top, 4);
        for (let x = 0; x < 98; x++) assert.ok(xs.has(x), `no track at ${x},4`);
    });
};
