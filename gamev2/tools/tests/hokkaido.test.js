// Hokkaido (issue #444; part 1 of #439): Sapporo, Route 12 and Asahikawa, stitched into a fourth city,
// HokkaidoCity (tools/hokkaido.py). Route 12 lies between the two towns with all three tops level: one railway
// runs across them, Minami-Odori runs out of Sapporo's east edge and gives out into the route's path, and that
// path leaves the route's east edge as Asahikawa's house street. Its frozen river runs on into the wood.
module.exports = ({ test, assert, fs, path, GV2, game, load, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const DISTRICTS = ['Sapporo', 'Route12', 'Asahikawa'];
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

    test('Hokkaido is a fourth stitched city: Sapporo, Route 12 and Asahikawa side by side, tops level, as tools/hokkaido.py lays them out (#444)', () => {
        const city = cfg.cities.HokkaidoCity;
        assert.ok(city, 'config cities has no HokkaidoCity');
        assert.deepStrictEqual(city.rooms.map((m) => m.room), DISTRICTS);
        assert.strictEqual(city.name, 'Hokkaido');
        assert.deepStrictEqual(AT, { Sapporo: [0, 0], Route12: [56, 0], Asahikawa: [84, 0] });
        assert.strictEqual(cfg.rooms.Route12.name, 'Route 12');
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
        // the void south of Route 12 and Asahikawa is a snow wood
        assert.strictEqual(city.backdrop.floor, 'snow-autotile_center');
        assert.deepStrictEqual(city.backdrop.tree, { base: 'tree-3-base-shadow-snow_0_0', top: 'tree-3-top-snow_0_0' });
        assert.strictEqual(city.backdrop.shrub, 'shrub-small-circle-snow_0_0');
        const rm = worldWith(true).world.roomManager;
        assert.deepStrictEqual([rm.rooms.HokkaidoCity.worldWidth / 64, rm.rooms.HokkaidoCity.worldHeight / 64], [126, 51]);
        assert.strictEqual(rm.rooms.HokkaidoCity.depthScale, 1, 'the city is short enough that Y-sorted depths need no squeeze');
    });

    test('Hokkaido: the railway carries straight across both seams, the road runs out into the route\'s path, and each seam cell has its ?stitch=0 transporter both ways (#444)', () => {
        const plain = (room) => seams(room).map((t) => [t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY]);
        assert.deepStrictEqual(plain('Sapporo'), [31, 32, 33].map((y) => [55, y, 'Route12', 3, y]));
        assert.deepStrictEqual(plain('Route12'), [...[31, 32, 33].map((y) => [0, y, 'Sapporo', 52, y]), ...[28, 29].map((y) => [27, y, 'Asahikawa', 3, y])]);
        assert.deepStrictEqual(plain('Asahikawa'), [28, 29].map((y) => [0, y, 'Route12', 24, y]));
        for (const room of DISTRICTS) for (const t of seams(room)) {
            assert.ok(t.hidden, `${room} ${t.gridX},${t.gridY}: a seam is hidden`);
            assert.ok(!solid(room, t.gridX, t.gridY) && !solid(t.targetRoom, t.targetX, t.targetY), `${room} ${t.gridX},${t.gridY}: the seam or its target is solid`);
            const dx = t.gridX === 0 ? -1 : 1;
            const nx = t.gridX + offset[room].x + dx - offset[t.targetRoom].x, ny = t.gridY + offset[room].y - offset[t.targetRoom].y;
            const back = cfg.rooms[t.targetRoom].transporters.find((b) => b.gridX === nx && b.gridY === ny);
            assert.ok(back && back.targetRoom === room && back.hidden, `${room} ${t.gridX},${t.gridY}: the cell across the seam has no transporter back`);
        }
        const tile = (room, n, x, y) => name(layer(room, n)[`${x},${y}`]);
        for (const [west, east] of [['Sapporo', 'Route12'], ['Route12', 'Asahikawa']]) {
            const edge = SIZE[west][0] - 1;
            // one railway: gravel, track and both fences the same either side, nothing standing on the line
            for (const [y, want] of [[3, 'gravel-snow-autotile_edge-n'], [4, 'gravel-snow-autotile_center'], [5, 'gravel-snow-autotile_edge-s']]) {
                assert.strictEqual(floorAt(west, edge, y), want, `${west} ${edge},${y}`);
                assert.strictEqual(floorAt(east, 0, y), want, `${east} 0,${y}`);
                assert.ok(!tile(west, 'Collidables', edge, y).startsWith('shrub') && !tile(east, 'Collidables', 0, y).startsWith('shrub'), `a shrub on the line at the ${west} / ${east} seam, row ${y}`);
            }
            assert.strictEqual(tile(west, 'Over Floor', edge, 4), 'train-track_0_0');
            assert.strictEqual(tile(east, 'Over Floor', 0, 4), 'train-track_0_0');
            assert.strictEqual(4 + offset[west].y, 4 + offset[east].y, 'the two rails are one city row');
            // both fences run on over the seam: a middle picket either side, no end post
            for (const y of [2, 6]) {
                assert.strictEqual(tile(west, 'Collidables', edge, y), 'fence-garden-outside_3_5', `${west} ${edge},${y}`);
                assert.strictEqual(tile(east, 'Collidables', 0, y), 'fence-garden-outside_3_5', `${east} 0,${y}`);
            }
        }
        // Minami-Odori runs out of Sapporo with no cap (the same three road tiles either side of the seam), is
        // whole for two cells of the route, and over the next four the asphalt runs out on top of the path
        // (road-path-snow, twelve tiles: generate_hokkaido.py). Nothing of the path is laid inside Sapporo
        const [sw] = SIZE.Sapporo, [rw] = SIZE.Route12;
        const ROAD = ['road-edge-top_0_0', 'road-div-horizontal_0_0', 'road-edge-bottom_0_0'];
        for (const [room, x] of [['Sapporo', sw - 1], ['Route12', 0], ['Route12', 1]]) assert.deepStrictEqual([31, 32, 33].map((y) => floorAt(room, x, y)), ROAD, `${room} ${x}`);
        for (let c = 0; c < 4; c++) assert.deepStrictEqual([31, 32, 33].map((y) => floorAt('Route12', 2 + c, y)), [0, 1, 2].map((r) => `road-path-snow_${c}_${r}`));
        assert.deepStrictEqual([31, 32, 33].map((y) => floorAt('Route12', 6, y)), ['dirt-snow-autotile_edge-n', 'dirt-snow-autotile_center', 'dirt-snow-autotile_edge-s']);
        assert.ok(!Object.values(layer('Sapporo', 'Floor')).some((t) => /^(dirt-snow|road-path)/.test(name(t))), 'a stub of the path is laid in Sapporo');
        // the join's tiles hold only the road's pixels, the path's and the path's own rim brown: nothing is blended
        const png = require(path.join(GV2, 'tools', 'png'));
        const colours = (key) => { const { data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`))); const out = new Set(); for (let i = 0; i < data.length; i += 4) out.add(data.readUInt32BE(i)); return out; };
        const PATHS = ['dirt-snow-autotile_edge-n', 'dirt-snow-autotile_center', 'dirt-snow-autotile_edge-s'];
        for (let r = 0; r < 3; r++) {
            const known = new Set([...colours(ROAD[r]), ...colours(PATHS[r]), ...colours('dirt-snow-autotile_edge-n')]);
            for (let c = 0; c < 4; c++) for (const col of colours(`road-path-snow_${c}_${r}`)) assert.ok(known.has(col), `road-path-snow_${c}_${r}: a colour of neither tile`);
        }
        // Sapporo ends in trees. At Asahikawa the view opens from the marker to the houses.
        const hedge = (room, x) => Object.entries(layer(room, 'Collidables')).filter(([xy, t]) => Number(xy.split(',')[0]) === x && name(t) === 'shrub-large-circle-snow_0_0').length;
        assert.deepStrictEqual([hedge('Sapporo', sw - 2), hedge('Asahikawa', 0)], [0, 0]);
        const trunks = (room, x) => Object.entries(layer(room, 'Collidables')).filter(([xy, t]) => Number(xy.split(',')[0]) === x && name(t) === 'tree-3-base-shadow-snow_0_0').length;
        assert.ok(trunks('Sapporo', sw - 2) >= 14, 'the wood at Sapporo’s edge');
        for (let x = 0; x <= 3; x++) {
            for (let y = 20; y <= 29; y++) assert.ok(!tile('Asahikawa', 'Tops', x, y), `a crown on the approach at ${x},${y}`);
            for (const y of [28, 29]) assert.ok(!tile('Asahikawa', 'Collidables', x, y) && !solid('Asahikawa', x, y), `the crossing at ${x},${y}`);
        }
        assert.strictEqual(tile('Asahikawa', 'Collidables', 1, 26), 'odori-lamp-post_0_0');
        for (let x = 2; x <= 16; x++) assert.ok(floorAt('Asahikawa', x, 27).startsWith('dirt-snow-autotile_') && !solid('Asahikawa', x, 27), `the house frontage at ${x},27`);
        // Asahikawa's frozen river runs on over the seam and ends in the wood
        for (const [y, want] of [[17, 'edge-n'], [18, 'center'], [19, 'edge-s']]) {
            assert.strictEqual(name(layer('Asahikawa', 'Water')[`0,${y}`]), `ice-pond-autotile_${want}`);
            assert.strictEqual(name(layer('Route12', 'Water')[`${rw - 1},${y}`]), `ice-pond-autotile_${want}`);
        }
        assert.deepStrictEqual([17, 18, 19].map((y) => name(layer('Route12', 'Water')[`24,${y}`])), ['ice-pond-autotile_corner-nw', 'ice-pond-autotile_edge-w', 'ice-pond-autotile_corner-sw']);
        assert.ok(!('23,18' in layer('Route12', 'Water')));
        // ...and leaves the route as Asahikawa's trodden path, the same two tiles either side
        for (const [y, want] of [[28, 'dirt-snow-autotile_edge-n'], [29, 'dirt-snow-autotile_edge-s']]) {
            assert.strictEqual(floorAt('Route12', rw - 1, y), want, `Route12 ${rw - 1},${y}`);
            assert.strictEqual(floorAt('Asahikawa', 0, y), want, `Asahikawa 0,${y}`);
        }
    });

    test('Route 12: one path from seam to seam through a wood that is solid throughout, a marker at each end that says where it goes (#444)', () => {
        const [w, h] = SIZE.Route12, room = cfg.rooms.Route12;
        const road = (xy) => /^road-/.test(name(layer('Route12', 'Floor')[xy]));
        const at = (key) => Object.entries(layer('Route12', 'Collidables')).filter(([, t]) => name(t) === key).map(([xy]) => xy.split(',').map(Number));
        // no door, no building: two locals wander it (#467), and the only transporters are the five seam cells
        assert.strictEqual(room.transporters.length, 5);
        assert.ok(room.transporters.every((t) => t.hidden && ['Sapporo', 'Asahikawa'].includes(t.targetRoom)));
        // the path is one piece from the trailhead to the way out
        const path = new Set(Object.entries(layer('Route12', 'Floor')).filter(([, t]) => name(t).startsWith('dirt-snow')).map(([xy]) => xy));
        const todo = ['6,32'], seen = new Set(todo);
        while (todo.length) {
            const [x, y] = todo.pop().split(',').map(Number);
            for (const c of [`${x + 1},${y}`, `${x - 1},${y}`, `${x},${y + 1}`, `${x},${y - 1}`]) if (path.has(c) && !seen.has(c)) { seen.add(c); todo.push(c); }
        }
        assert.strictEqual(seen.size, path.size, 'the path is in pieces');
        assert.ok(seen.has(`${w - 1},28`) && seen.has(`${w - 1},29`));
        for (const xy of path) assert.ok(!solid('Route12', ...xy.split(',').map(Number)), `the path is blocked at ${xy}`);
        // every open cell south of the line is within three cells of the path, or in the lay-by or round the pond:
        // the wood is solid, there is no field to wander off into
        const open = [];
        for (let y = 7; y < h; y++) for (let x = 0; x < w; x++) if (!solid('Route12', x, y)) open.push([x, y]);
        const way = [...path, ...Object.keys(layer('Route12', 'Floor')).filter(road)];
        const near = ([x, y]) => way.some((xy) => { const [px, py] = xy.split(',').map(Number); return Math.max(Math.abs(px - x), Math.abs(py - y)) <= 1; });
        const pocket = ([x, y]) => (x >= 3 && x <= 5 && y >= 22 && y <= 25) || (x >= 12 && x <= 16 && y >= 23 && y <= 30);
        for (const c of open) assert.ok(near(c) || pocket(c), `${c} is open, off the path`);
        // a marker at each end, on the verge (never on the path), with a line for a bump
        const signs = at('route12-sign_0_0').sort((a, b) => a[0] - b[0]);
        assert.deepStrictEqual(signs, [[4, 29], [24, 26]]);
        for (const [x, y] of signs) assert.ok(solid('Route12', x, y + 1) && !way.includes(`${x},${y + 1}`) && !way.includes(`${x},${y}`) && way.includes(`${x},${y + 2}`), `the marker at ${x},${y}`);
        const rule = game('Interactions').RULES.find((r) => r.pattern.test('route12-sign_0_0'));
        assert.ok(rule && rule.group === 'flavour' && /sapporo/.test(rule.say) && /asahikawa/.test(rule.say));
        // the lay-by's machines sell, and the pond is ice
        assert.deepStrictEqual(Object.entries(layer('Route12', 'Other')).filter(([, t]) => /vending-machine-bottom/.test(name(t))).map(([xy]) => xy).sort(), ['4,23', '5,23']);
        assert.ok(!solid('Route12', 4, 24) && !solid('Route12', 5, 24), 'nowhere to stand in front of the machines');
        const ice = Object.values(layer('Route12', 'Water'));
        assert.ok(ice.length === 24 && ice.every((t) => name(t).startsWith('ice-pond-autotile')));
    });

    test('Hokkaido: each district is closed but for the seam - the edge cells walked to from its doors are the seam cells (#444)', () => {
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
        assert.deepStrictEqual(edge('Sapporo'), ['55,31', '55,32', '55,33']);
        assert.deepStrictEqual(edge('Route12'), ['0,31', '0,32', '0,33', '27,28', '27,29']);
        assert.deepStrictEqual(edge('Asahikawa'), ['0,28', '0,29']);
        for (const room of DISTRICTS) assert.ok(reach(room).every(([, y]) => y > 5), `${room}: the rail corridor can be walked to`);
    });

    test('Hokkaido: Sapporo Station to Asahikawa Station on foot along Route 12 and back, stitched and with ?stitch=0 (#444)', () => {
        const stops = [['Sapporo', 28, 11], ['Asahikawa', 32, 10], ['Sapporo', 28, 11]];
        for (const stitch of [true, false]) {
            const { world } = worldWith(stitch);
            const rm = world.roomManager, tag = stitch ? 'stitched' : '?stitch=0';
            world.enter(...stops[0]);
            assert.strictEqual(world.here().city, stitch ? 'HokkaidoCity' : null, tag);
            let fades = 0, crossings = 0;
            const landed = [];
            for (const [room, x, y] of stops.slice(1)) {
                while (!stitch && world.here().room !== room) {       // two fades each way: onto the route, off it
                    const from = world.here().room;
                    const next = from === 'Route12' ? room : 'Route12';
                    const seam = seams(from).filter((t) => t.targetRoom === next).map((t) => ({ t, route: world.path(t.gridX, t.gridY) })).filter((s) => s.route)
                        .sort((a, b) => a.route.length - b.route.length)[0];
                    assert.ok(seam, `${tag}: no seam out of ${from} into ${next} can be walked to`);
                    for (const dir of seam.route) {
                        const r = world.step(dir);
                        assert.ok(r.moved, `${tag}: blocked on the way to the seam`);
                        if (r.transported) { fades++; landed.push([world.here().room, world.here().x, world.here().y]); }
                    }
                    assert.strictEqual(world.here().room, next, `${tag}: the seam out of ${from} did not lead into ${next}`);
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
            assert.deepStrictEqual([fades, crossings], stitch ? [0, 4] : [4, 0], `${tag}: fades, crossings`);
            if (!stitch) {
                const want = [['Route12', 3, [31, 32, 33]], ['Asahikawa', 3, [28, 29]], ['Route12', 24, [28, 29]], ['Sapporo', 52, [31, 32, 33]]];
                want.forEach(([room, x, rows], i) => assert.ok(landed[i][0] === room && landed[i][1] === x && rows.includes(landed[i][2]), `fade ${i + 1} landed at ${landed[i]}`));
            }
        }
    });

    test('Hokkaido: the city is Sapporo at world cell (4,-59), Route 12 at (60,-59) and Asahikawa at (88,-59), and Sapporo Station walks to Asahikawa\'s west edge (#447)', () => {
        // pinned as literals, so a change to hokkaido.py or sync_cities.py that moves a district shows here
        assert.deepStrictEqual(cfg.cities.HokkaidoCity.rooms, [{ room: 'Sapporo', x: 4, y: -59 }, { room: 'Route12', x: 60, y: -59 }, { room: 'Asahikawa', x: 88, y: -59 }]);
        assert.deepStrictEqual(DISTRICTS.map(size), [[56, 51], [28, 38], [42, 32]]);
        const { world } = worldWith(true);
        const rm = world.roomManager;
        world.enter('Sapporo', 28, 11);
        for (const y of [28, 29]) {
            const to = rm.resolve('Asahikawa', 0, y);
            assert.deepStrictEqual([to.room, to.x, to.y], ['HokkaidoCity', 84, y], `Asahikawa 0,${y} is not city cell 84,${y}`);
            const route = world.path(to.x, to.y);
            assert.ok(route, `no way on foot from Sapporo Station to Asahikawa 0,${y}`);
            for (const dir of route) assert.ok(world.step(dir).moved, `blocked on the way to Asahikawa 0,${y}`);
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y, world.here().city], ['Asahikawa', 0, y, 'HokkaidoCity']);
            world.enter('Sapporo', 28, 11);
        }
    });

    test('Hokkaido: Susukino\'s streetcar turns back at the town\'s hedges; the rails run on through the wood (#444, #550)', () => {
        const { world, run } = worldWith(true);
        if (run('typeof AmbientTrams') === 'undefined') run(fs.readFileSync(path.join(GV2, 'src', 'AmbientTrams.js'), 'utf8'));
        const lines = world.tramways('HokkaidoCity');
        assert.strictEqual(lines.length, 1);
        const [line] = lines;
        // a shuttle (#550): both ends are termini inside Sapporo, between its hedges, in the city's cells as in its own
        assert.deepStrictEqual([line.room, line.row, line.from, line.to, [...line.open], line.shuttle], ['Sapporo', 48, 2, 53, [false, false], true]);
        // the rails it no longer runs on still go from edge to edge of the city, as scenery
        const rails = new Set(world.roomManager.rooms.HokkaidoCity.layers.flatMap((l) => Object.entries(l.tiles || {}))
            .filter(([xy, t]) => /^tram-rail-(h|cross)/.test(t) && xy.endsWith(',48')).map(([xy]) => +xy.split(',')[0]));
        for (let x = 0; x < 126; x++) assert.ok(rails.has(x), `no rail at ${x},48`);
        // the train, likewise, runs the one track row from edge to edge
        const track = world.roomManager.rooms.HokkaidoCity.layers.flatMap((l) => Object.entries(l.tiles || {}))
            .filter(([, t]) => /^train-track/.test(t)).map(([xy]) => xy.split(',').map(Number));
        const top = Math.min(...track.map(([, y]) => y));
        const xs = new Set(track.filter(([, y]) => y === top).map(([x]) => x));
        assert.strictEqual(top, 4);
        for (let x = 0; x < 126; x++) assert.ok(xs.has(x), `no track at ${x},4`);
    });
};
