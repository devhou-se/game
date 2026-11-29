// Hokkaido (issue #444; part 1 of #439): Sapporo and Asahikawa, stitched into a fourth city, HokkaidoCity
// (tools/hokkaido.py). Asahikawa touches Sapporo's east edge with their tops level: one railway runs across both,
// and Asahikawa's trodden path crosses the seam to the end of Minami-Odori. The train to Asahikawa still runs.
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

    test('Hokkaido: the path and the railway carry straight across the seam, and each seam cell has its ?stitch=0 transporter both ways (#444)', () => {
        const plain = (room) => seams(room).map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY]);
        assert.deepStrictEqual(plain('Sapporo'), [[55, 28, 'Asahikawa', 3, 28], [55, 29, 'Asahikawa', 3, 29]]);
        assert.deepStrictEqual(plain('Asahikawa'), [[0, 28, 'Sapporo', 53, 28], [0, 29, 'Sapporo', 53, 29]]);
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
        across(28, 'dirt-snow-autotile_edge-n'); across(29, 'dirt-snow-autotile_edge-s');
        across(3, 'gravel-snow-autotile_edge-n'); across(4, 'gravel-snow-autotile_center'); across(5, 'gravel-snow-autotile_edge-s');
        // one railway: the track on the same city row both sides, nothing standing on the corridor at the seam
        assert.strictEqual(name(layer('Sapporo', 'Over Floor')[`${sw - 1},4`]), 'train-track_0_0');
        assert.strictEqual(name(layer('Asahikawa', 'Over Floor')['0,4']), 'train-track_0_0');
        assert.strictEqual(4 + offset.Sapporo.y, 4 + offset.Asahikawa.y, 'the two rails are one city row');
        for (const y of [3, 4, 5]) {
            assert.ok(!name(layer('Sapporo', 'Collidables')[`${sw - 1},${y}`]).startsWith('shrub'), `a shrub on Sapporo's line at ${sw - 1},${y}`);
            assert.ok(!name(layer('Asahikawa', 'Collidables')[`0,${y}`]).startsWith('shrub'), `a shrub on Asahikawa's line at 0,${y}`);
        }
        // the north fence runs on over the seam: no end post either side
        assert.strictEqual(name(layer('Sapporo', 'Collidables')[`${sw - 1},2`]), name(layer('Asahikawa', 'Collidables')['0,2']));
        // Minami-Odori runs on to Sapporo's edge, capped there
        assert.deepStrictEqual([31, 32, 33].map((y) => floorAt('Sapporo', sw - 1, y)), ['road-corner-ne_0_0', 'road-edge-right_0_0', 'road-corner-se_0_0']);
    });

    test('Hokkaido: each district is closed but for the seam - the edge cells walked to from its doors are the seam cells and Minami-Odori\'s end (#444)', () => {
        const reach = (room) => {                     // the cells that can be walked to from the district's ways in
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
        const edge = (room) => {
            const [w, h] = size(room);
            return reach(room).filter(([x, y]) => x === 0 || y === 0 || x === w - 1 || y === h - 1).map((c) => c.join()).sort();
        };
        assert.deepStrictEqual(edge('Sapporo'), ['55,28', '55,29', '55,30', '55,31', '55,32', '55,33']);
        assert.deepStrictEqual(edge('Asahikawa'), ['0,28', '0,29']);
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
            if (!stitch) {
                assert.ok(landed[0][0] === 'Asahikawa' && landed[0][1] === 3 && [28, 29].includes(landed[0][2]), `landed at ${landed[0]}`);
                assert.ok(landed[1][0] === 'Sapporo' && landed[1][1] === 53 && [28, 29].includes(landed[1][2]), `landed at ${landed[1]}`);
            }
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
