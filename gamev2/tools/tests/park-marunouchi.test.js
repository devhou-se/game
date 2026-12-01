// Shiba Park south of the palace and Marunouchi finished (issue #506, part 4 of #484): Park sits directly south of
// Tokyo in the stitched TokyoCity, by offset alone, and owns Tokyo's last five rows (the avenue in front of the
// palace, with the palace crossing) and Market's and Palace's first four columns (the avenue beside Marunouchi,
// where Marunouchi's south street ends in a T). Marunouchi (`Palace`) is 59x23: its line ends at Tokyo Station, its
// south pavement is two rows with the edge fence, its south-east corner a bend. Park and Palace are ported maps;
// tools/tokyo.py holds the layout and the seams, which tools/generate_shinjuku.py pins.
module.exports = ({ test, assert, fs, path, GV2, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const R = cfg.rooms, park = R.Park, palace = R.Palace;
    const layer = (n, r) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const size = (r) => [r.worldWidth / 64, r.worldHeight / 64];
    const solid = (x, y, r) => `${x},${y}` in layer('Colliders', r);
    const floor = (x, y, r) => name(layer('Floor', r)[`${x},${y}`]);
    const over = (x, y, r) => name(layer('Over Floor', r)[`${x},${y}`]);
    const open = (x, y, r) => !!floor(x, y, r) && !solid(x, y, r);
    const doorAt = (x, y, r) => r.transporters.find((t) => t.gridX === x && t.gridY === y);
    const seam = (x, y, targetRoom, targetX, targetY) => ({ gridX: x, gridY: y, hidden: true, targetRoom, targetX, targetY });
    const cells = (r, n, test) => Object.entries(layer(n, r)).filter(([, t]) => test(name(t))).map(([xy, t]) => [...xy.split(',').map(Number), name(t)]);
    const SIBLINGS = cfg.cities.TokyoCity.rooms.map((m) => m.room);
    // tools/tokyo.py is where the generators agree on the layout: plain literals, read from its text
    const py = fs.readFileSync(path.join(GV2, 'tools', 'tokyo.py'), 'utf8');
    const table = (v) => Object.fromEntries([...py.match(new RegExp(`^${v} = \\{(.*)\\}`, 'm'))[1].matchAll(/'(\w+)': \((-?\d+), (-?\d+)\)/g)]
        .map((m) => [m[1], [Number(m[2]), Number(m[3])]]));
    const tuple = (v) => py.match(new RegExp(`^${v} = \\(([\\d, ]+)\\)`, 'm'))[1].split(',').map(Number);
    const AT = table('AT'), SIZE = table('SIZE'), ORIGIN = py.match(/^ORIGIN = \((-?\d+), (-?\d+)\)/m).slice(1).map(Number);
    const CROSSING = tuple('CROSSING'), STREET = tuple('STREET');
    const ROAD = ['road-edge-top_0_0', 'road-div-horizontal_0_0', 'road-edge-bottom_0_0'];
    const BRICK = 'flat-grey-brick-autotile_';
    // the seams: Park's palace crossing into Tokyo, then the south street into Palace; Palace's south street into Park
    const PARK_SEAMS = [...CROSSING.map((x) => seam(x, 0, 'Tokyo', x + 3, 40)), ...STREET.map((y) => seam(58, y + 5, 'Palace', 4, y))];
    const PALACE_SEAMS = STREET.map((y) => seam(0, y, 'Park', 54, y + 5));
    const owner = (rm, room, x, y) => {
        const c = rm.resolve(room, x, y);
        return rm.districtsAt(c.x, c.y, 'TokyoCity')[0].room;
    };

    test('Shiba Park is directly south of the palace and Marunouchi is 59x23, as tools/tokyo.py lays them out (#506)', () => {
        assert.deepStrictEqual(cfg.cities.TokyoCity.rooms[3], { room: 'Park', x: 37, y: 42 });
        assert.deepStrictEqual(SIBLINGS, ['Tokyo', 'Market', 'Palace', 'Park', 'Karuizawa', 'Shinjuku']);
        const at = Object.fromEntries(cfg.cities.TokyoCity.rooms.map((m) => [m.room, [m.x, m.y]]));
        assert.deepStrictEqual([at.Park[0] - at.Tokyo[0], at.Park[1] - at.Tokyo[1]], [3, 41]);
        assert.deepStrictEqual([at.Palace[0] - at.Park[0], at.Palace[1] - at.Park[1]], [55, 5]);
        for (const [room, [x, y]] of Object.entries(at)) {
            assert.deepStrictEqual([x, y], [AT[room][0] + ORIGIN[0], AT[room][1] + ORIGIN[1]], `${room}: tools/tokyo.py agrees`);
            assert.deepStrictEqual(size(R[room]), SIZE[room], room);
        }
        assert.deepStrictEqual(size(palace), [59, 23]);
        assert.deepStrictEqual(size(park), [59, 44]);
        assert.deepStrictEqual(palace.boundary, [[0, 0], [59, 0], [59, 23], [0, 23]]);
        const world = JSON.parse(fs.readFileSync(path.join(GV2, '..', 'devhouse.world'), 'utf8'));
        for (const room of ['Park', 'Palace']) {
            const map = world.maps.find((m) => m.fileName === `gamev2/tiled/${room.toLowerCase()}.tmj`);
            assert.deepStrictEqual([map.x / 64, map.y / 64, map.width / 64, map.height / 64], [...at[room], ...size(R[room])], room);
        }
        const { world: model } = worldWith(true);
        const rm = model.roomManager, city = rm.cities.TokyoCity;
        assert.deepStrictEqual([city.width, city.height], [199, 86]);
        for (const [room, x, y, want] of [['Tokyo', 10, 42, 'Park'], ['Tokyo', 58, 45, 'Park'], ['Market', 2, 43, 'Park'], ['Palace', 2, 10, 'Park'],
            ['Tokyo', 10, 40, 'Tokyo'], ['Palace', 4, 10, 'Palace'], ['Market', 4, 43, 'Market'], ['Tokyo', 2, 44, 'Shinjuku']]) {
            assert.strictEqual(owner(rm, room, x, y), want, `${room} ${x},${y}`);
        }
    });

    test('the palace crossing is Shiba Park\'s: Tokyo\'s own zebra and signal, moved onto Park\'s north road, leading into the park (#506)', () => {
        const zebra = cells(park, 'Over Floor', (n) => /^crossing-h-/.test(n)).filter(([, y]) => y <= 2);
        assert.deepStrictEqual(zebra.sort((a, b) => a[0] - b[0] || a[1] - b[1]),
            CROSSING.flatMap((x) => ['top', 'mid', 'bottom'].map((p, y) => [x, y, `crossing-h-${p}_0_0`])));
        const tokyo = cells(R.Tokyo, 'Over Floor', (n) => /^crossing-h-/.test(n)).filter(([, y]) => y >= 41);
        assert.deepStrictEqual(tokyo.map(([x, y, n]) => [x - 3, y - 41, n]).sort((a, b) => a[0] - b[0] || a[1] - b[1]), zebra, 'Tokyo\'s zebra, moved');
        const signals = (r, test) => cells(r, 'Collidables', (n) => n === 'traffic-light_0_0').filter(([, y]) => test(y)).map(([x, y]) => [x, y]);
        assert.deepStrictEqual(signals(park, (y) => y <= 4), [[29, 1]]);
        assert.deepStrictEqual(signals(R.Tokyo, (y) => y >= 41).map(([x, y]) => [x - 3, y - 41]), [[29, 1]], 'Tokyo\'s signal, moved');
        assert.ok(solid(29, 3, park), 'the signal\'s foot');
        for (const x of CROSSING) assert.ok(open(x, 3, park), `${x},3`);
        for (const x of [27, 28]) assert.ok(open(x, 4, park), `${x},4: into the park between the 7-Eleven and the pagoda`);
    });

    test('Marunouchi\'s south street ends on Shiba Park\'s east road in a T, in both maps (#506)', () => {
        for (const [i, y] of [23, 24, 25].entries()) {
            assert.strictEqual(floor(54, y, park), 'road-edge-left_0_0', `54,${y}`);
            for (const x of [55, 56]) assert.strictEqual(floor(x, y, park), 'road-plain_0_0', `${x},${y}`);
            for (const x of [57, 58]) assert.strictEqual(floor(x, y, park), ROAD[i], `${x},${y}`);
            // the street is the same road in both maps
            for (const dx of [0, 1]) assert.strictEqual(floor(2 + dx, y - 5, palace), floor(57 + dx, y, park), `Palace ${2 + dx},${y - 5}`);
        }
        assert.deepStrictEqual([[58, 21], [57, 22], [58, 22], [57, 26], [58, 26], [58, 27]].map(([x, y]) => floor(x, y, park)),
            ['center', 'corner-sw', 'edge-s', 'corner-nw', 'edge-n', 'center'].map((p) => BRICK + p), 'the pavement turns into the street');
        assert.ok(solid(57, 22, park), 'the signal\'s foot');
        for (let y = 21; y <= 27; y++) for (const x of [57, 58]) if (!(x === 57 && y === 22)) assert.ok(open(x, y, park), `${x},${y}`);
    });

    test('Marunouchi: the line ends under Tokyo Station, the south pavement is two rows with the edge fence, the corner a bend (#506)', () => {
        const track = cells(palace, 'Over Floor', (n) => /^train-track/.test(n)).map(([x, y, n]) => `${x},${y} ${n}`).sort();
        const want = [];
        for (let x = 7; x <= 58; x++) want.push(`${x},3 train-track_0_0`);
        assert.deepStrictEqual(track, want.sort());
        const { world } = worldWith(true);
        const station = cells(palace, 'Collidables', (n) => n === 'tokyo-station_0_0');
        assert.deepStrictEqual(station.map(([x, y]) => [x, y]), [[7, 2]]);
        assert.strictEqual(world.cells('tokyo-station_0_0')[0], 41, 'the station is 41 wide: columns 7-47');
        for (let x = 0; x <= 6; x++) assert.ok(!solid(x, 3, palace), `${x},3: no track, no collider`);
        for (let x = 4; x <= 6; x++) assert.ok(open(x, 3, palace), `${x},3: the yard west of the end of the line`);
        assert.deepStrictEqual(cells(palace, 'Collidables', (n) => /^traffic-cone/.test(n)).filter(([x, y]) => x === 2 && y === 4), []);
        for (const n of ['Collidables', 'Tops']) {
            assert.deepStrictEqual(cells(palace, n, (k) => /^red-lanterns_/.test(k)).filter(([, y]) => y >= 20), [], n);
        }
        for (let x = 0; x < 59; x++) {
            if (x <= 1) {
                assert.ok(/^road-/.test(floor(x, 22, palace)) && open(x, 22, palace), `${x},22: the west road runs on`);
            } else if (x <= 3) {
                assert.ok(floor(x, 22, palace).startsWith(BRICK) && open(x, 22, palace), `${x},22`);
            } else {
                assert.ok(floor(x, 22, palace).startsWith(BRICK), `${x},22`);
                assert.strictEqual(name(layer('Collidables', palace)[`${x},22`]), 'fence-barriers_1_2', `${x},22`);
                assert.ok(solid(x, 22, palace), `${x},22`);
            }
        }
        // the bend: the east road turns west into the south street
        assert.deepStrictEqual([54, 55, 56].map((x) => [18, 19, 20].map((y) => floor(x, y, palace))), [
            ['road-plain_0_0', 'road-plain_0_0', 'road-edge-bottom_0_0'],
            ['road-plain_0_0', 'road-plain_0_0', 'road-edge-bottom_0_0'],
            ['road-edge-right_0_0', 'road-edge-right_0_0', 'road-corner-se_0_0']]);
        assert.deepStrictEqual([doorAt(27, 9, palace).targetRoom, doorAt(49, 13, palace).targetRoom, doorAt(42, 15, palace).targetRoom],
            ['TokyoStation', 'LobbyPalace_49_13', 'LobbyPalace_42_15']);
        assert.ok(palace.npcs.some((n) => n.gridX === 21 && n.gridY === 13), 'the home at 21,13');
    });

    test('nothing inside Shiba Park moved: its doors, the tower, the Devhouse, the torii and its homes (#506)', () => {
        const doors = park.transporters.filter((t) => !SIBLINGS.includes(t.targetRoom)).map((t) => [t.gridX, t.gridY, t.targetRoom]);
        assert.deepStrictEqual(doors, [[25, 7, 'KonbiniPark_25_7'], [34, 24, 'KonbiniPark_34_24'], [41, 13, 'ShrinePark_41_13'], [13, 16, 'DevhouseTokyo1F'],
            [34, 17, 'PagodaPark_34_17'], [35, 17, 'PagodaPark_34_17'],
            [11, 29, 'ShopPark_11_29'], [12, 29, 'ShopPark_11_29']]);    // and Tokyo Tower's two doors, after the seams (#500)
        const one = (n, key) => cells(park, n, (k) => k === key).map(([x, y]) => [x, y]);
        assert.deepStrictEqual(one('Collidables', 'tokyo-tower_0_0'), [[8, 17]]);
        assert.deepStrictEqual(one('Collidables', 'devhouse-tokyo_0_0'), [[10, 9]]);
        assert.ok(one('Tops', 'torii-red-top_0_0').some(([x, y]) => x === 36 && y === 0), 'the torii on the avenue');
        for (const [x, y] of [[23, 3], [23, 4]]) assert.ok(park.npcs.some((n) => n.gridX === x && n.gridY === y), `the home at ${x},${y}`);
    });

    test('the seams: Park to Tokyo over the palace crossing, Park and Marunouchi both ways along the south street, and no other (#506)', () => {
        const to = (r, rooms) => r.transporters.filter((t) => rooms.includes(t.targetRoom));
        assert.deepStrictEqual(to(park, SIBLINGS), PARK_SEAMS);
        assert.deepStrictEqual(to(palace, ['Park']), PALACE_SEAMS);
        assert.deepStrictEqual(park.transporters.slice(-8, -2), PARK_SEAMS, 'last but the tower\'s two doors (#500)');
        assert.deepStrictEqual(palace.transporters.slice(-3), PALACE_SEAMS, 'last in the list');
        for (const [r, x, y] of [[palace, 38, 21], [palace, 39, 21], [park, 38, 0], [park, 39, 0]]) assert.ok(!doorAt(x, y, r), `${x},${y}: the torii pair is gone`);
        const near = (a, b) => Math.abs(a[0] - b[0]) <= 1 && Math.abs(a[1] - b[1]) <= 1;
        for (const [from, list] of [['Park', PARK_SEAMS], ['Palace', PALACE_SEAMS]]) {
            for (const t of list) {
                const there = R[t.targetRoom];
                assert.ok(open(t.gridX, t.gridY, R[from]) && open(t.targetX, t.targetY, there) && !doorAt(t.targetX, t.targetY, there), `${from} ${JSON.stringify(t)}`);
                for (const [room, cell] of [[from, [t.gridX, t.gridY]], [t.targetRoom, [t.targetX, t.targetY]]]) {
                    for (const npc of R[room].npcs) {
                        const stands = [[npc.gridX, npc.gridY], ...Object.values(npc.states || {}).filter((s) => 'gridX' in s).map((s) => [s.gridX, s.gridY])];
                        assert.ok(!stands.some((s) => near(s, cell)), `${npc.name} in ${room} beside the seam cell ${cell}`);
                    }
                }
            }
        }
        // not stitched (?stitch=0), each seam is a teleport onto the next cell past the overlap
        const legacy = worldWith(false).world;
        const hop = (room, x, y, dir, want) => {
            legacy.enter(room, x, y);
            const r = legacy.step(dir);
            assert.ok(r.moved && r.transported, `${room} ${x},${y} ${dir}`);
            assert.deepStrictEqual([legacy.here().room, legacy.here().x, legacy.here().y], want, `${room} ${x},${y} ${dir}`);
        };
        hop('Palace', 1, 19, 'w', ['Park', 54, 24]);
        hop('Park', 57, 24, 'e', ['Palace', 4, 19]);
        hop('Park', 27, 1, 'n', ['Tokyo', 30, 40]);
        const reach = legacy.reachByRoom(legacy.survey(null, { npcs: false }).reach);
        for (const room of SIBLINGS) assert.ok(reach[room] && reach[room].length, `${room} is reached from Tokyo's start with ?stitch=0`);
    });

    test('the patch opens both crossroads on Park\'s north road, and the city\'s line ends at Tokyo Station (#506)', () => {
        const patch = cfg.cities.TokyoCity.patch.Park.Floor;
        const want = { '0,0': 'road-plain_0_0', '1,0': 'road-plain_0_0', '54,0': 'road-plain_0_0', '55,0': 'road-plain_0_0', '56,0': 'road-plain_0_0',
            '56,1': 'road-plain_0_0', '56,2': 'road-plain_0_0', '57,3': BRICK + 'corner-nw', '58,3': BRICK + 'edge-n', '58,4': BRICK + 'center' };
        for (const x of [57, 58]) ROAD.forEach((r, y) => { want[`${x},${y}`] = r; });
        assert.deepStrictEqual(patch, want);
        assert.deepStrictEqual(Object.keys(cfg.cities.TokyoCity.patch), ['Park']);
        assert.deepStrictEqual(Object.keys(cfg.cities.TokyoCity.backdrop).sort(), ['edges', 'floor', 'shrub', 'tree'], 'no extend*: no line reaches the wood (#508)');
        const { world } = worldWith(true);
        const city = world.roomManager.rooms.TokyoCity;
        const tiles = {};
        for (const l of city.layers) if (l.z < 2 && !l.collision) for (const [xy, k] of Object.entries(l.tiles)) if (/^road-/.test(k)) tiles[xy] = k;
        for (const [x0, y0] of [[84, 42], [139, 42]]) {
            for (let y = y0; y < y0 + 3; y++) for (let x = x0; x < x0 + 3; x++) assert.strictEqual(tiles[`${x},${y}`], 'road-plain_0_0', `city ${x},${y}`);
        }
        const track = [];
        for (const l of city.layers) {
            for (const [xy, k] of Object.entries(l.tiles)) {
                if (!/^train-track/.test(k)) continue;
                assert.ok(!/^Backdrop/.test(l.name), `${l.name} ${xy}: no line carried into the woods`);
                track.push(xy);
            }
        }
        const line = [];
        for (let x = 147; x <= 198; x++) line.push(`${x},50`);
        assert.deepStrictEqual([...new Set(track)].sort(), line.sort());
        // the woods give Park's west road its kerb, round the bend at the bottom
        for (let y = 47; y <= 82; y++) assert.strictEqual(tiles[`84,${y}`], 'road-edge-left_0_0', `city 84,${y}`);
        assert.strictEqual(tiles['84,83'], 'road-corner-sw_0_0');
    });

    test.slow('in the stitched city you walk Tokyo to Shiba Park over the crossing, and on to every door and every district (#506)', () => {
        const { world } = worldWith(true);
        const rm = world.roomManager;
        const walk = (room, x, y) => {
            const to = rm.resolve(room, x, y), route = world.path(to.x, to.y), crossings = [];
            assert.ok(route, `no way on foot to ${room} ${x},${y}`);
            for (const dir of route) {
                const r = world.step(dir);
                assert.ok(r.moved && !r.transported, `walked to ${room} ${x},${y}, never teleported`);
                if (r.crossed) crossings.push(r.crossed.from + '>' + r.crossed.to);
            }
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [room, x, y]);
            return crossings;
        };
        world.enter('Tokyo', 30, 40);
        assert.deepStrictEqual(walk('Park', 27, 5), ['Tokyo>Park'], 'straight over the palace crossing');
        walk('Palace', 10, 19);
        for (const [from, to] of [[['Palace', 6, 16], ['Park', 52, 20]], [['Shinjuku', 30, 44], ['Park', 0, 30]], [['Market', 10, 43], ['Park', 55, 10]]]) {
            world.enter(...from);
            walk(...to);
        }
        const doors = [];
        for (const room of ['Tokyo', 'Palace', 'Park']) {
            for (const t of R[room].transporters.filter((s) => !SIBLINGS.includes(s.targetRoom))) doors.push([room, t.gridX, t.gridY + 1, t.targetRoom]);
        }
        assert.deepStrictEqual(doors.filter(([room]) => room !== 'Park').map((d) => d[3]),
            ['ShrineTokyo_30_20', 'PalaceHallTokyo1', 'PalaceHallTokyo1', 'TokyoStation', 'LobbyPalace_49_13', 'LobbyPalace_42_15']);
        for (const [room, x, y, inside] of doors) {
            world.enter('Park', 27, 5);
            const to = rm.resolve(room, x, y);
            assert.ok(world.path(to.x, to.y), `from Park 27,5 on foot to the door of ${inside} (${room} ${x},${y - 1})`);
        }
        const reach = world.reachByRoom(world.survey(null, { npcs: false }).reach);
        for (const room of SIBLINGS) assert.ok(reach[room] && reach[room].length, `${room} is reached on foot`);
        for (const room of ['Park', 'Palace', 'TokyoCity']) {
            assert.strictEqual(JSON.stringify(world.lint(room).errors), '{}', room);
            assert.strictEqual(JSON.stringify(world.lint(room).warns), '{}', room);
        }
    });

    test('what the overlaps drop: only fences, a signal and lanterns of Tokyo, Market and Palace, and no object or sign on another\'s ground (#506)', () => {
        const { world } = worldWith(true);
        const rm = world.roomManager;
        const ownedBy = (room, x, y) => owner(rm, room, x, y);
        const dropped = new Set();
        for (const room of ['Tokyo', 'Market', 'Palace']) {
            for (const n of ['Collidables', 'Non-Collidables', 'Other', 'Tops']) {
                for (const [x, y, k] of cells(R[room], n, () => true)) if (ownedBy(room, x, y) === 'Park') dropped.add(k.replace(/_\d+_\d+$/, '_*').replace(/^traffic-light_\*$/, 'traffic-light_0_0'));
            }
        }
        assert.deepStrictEqual([...dropped].sort(), ['fence-barriers_*', 'red-lanterns_*', 'traffic-light_0_0']);
        for (const room of ['Tokyo', 'Market', 'Palace', 'Park']) {
            for (const list of ['objects', 'signage']) {
                for (const o of R[room][list] || []) {
                    const own = ownedBy(room, o.gridX, o.gridY);
                    assert.ok(room === 'Park' ? own === 'Park' : own !== 'Park', `${room} ${list} at ${o.gridX},${o.gridY} is drawn on ${own}'s ground`);
                }
            }
        }
    });

    test('the districts: Tokyo\'s and Marunouchi\'s bounds trimmed to their own cells, and every district\'s bounds its room\'s in the city (#506)', () => {
        assert.deepStrictEqual(cfg.districts.Palace[0].bounds, [4, 5, 52, 20]);
        assert.deepStrictEqual(cfg.districts.Tokyo[0].bounds, [6, 5, 54, 40]);
        assert.deepStrictEqual(cfg.districts.Park[0].bounds, [4, 3, 52, 37]);
        const { world } = worldWith(true);
        const rm = world.roomManager;
        for (const room of SIBLINGS) {
            for (const d of cfg.districts[room] || []) {
                const [x0, y0, x1, y1] = d.bounds, outside = [];
                for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (owner(rm, room, x, y) !== room) outside.push(`${x},${y}`);
                assert.deepStrictEqual(outside.slice(0, 5), [], `${room} ${d.key}: ${outside.length} cell(s) of its bounds are another district's`);
            }
        }
    });
};
