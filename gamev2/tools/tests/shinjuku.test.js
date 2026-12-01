// Shinjuku, the skyscraper district (issue #94; rebuilt by #505, part 3 of #484): a district of the stitched TokyoCity
// directly west of Tokyo on Tokyo's rows, whose avenue is Tokyo's south road carried west to the Karuizawa gate, with a
// promenade from Tokyo's west zebra and nine towers. It is data tools/generate_shinjuku.py writes (and
// generate_houses.py --lobbies Shinjuku, sync_cities.py, districts.py); tools/tokyo.py holds the layout and the seams.
module.exports = ({ test, assert, fs, path, GV2, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const room = cfg.rooms.Shinjuku;
    const layer = (n, r = room) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const size = (r) => [r.worldWidth / 64, r.worldHeight / 64];
    const [W, H] = size(room);
    const solid = (x, y, r = room) => `${x},${y}` in layer('Colliders', r);
    const floor = (x, y, r = room) => name(layer('Floor', r)[`${x},${y}`]);
    const open = (x, y, r = room) => !!floor(x, y, r) && !solid(x, y, r);
    const at = (key, n = 'Collidables') => Object.entries(layer(n)).filter(([, t]) => name(t) === key).map(([xy]) => xy.split(',').map(Number));
    const doorAt = (x, y, r = room) => r.transporters.find((t) => t.gridX === x && t.gridY === y);
    const seam = (x, y, targetRoom, targetX, targetY) => ({ gridX: x, gridY: y, hidden: true, targetRoom, targetX, targetY });
    const brick = (x, y) => /^flat-grey-brick-autotile/.test(floor(x, y));
    const prefab = (key) => {
        const p = JSON.parse(fs.readFileSync(path.join(GV2, 'tiled', 'prefabs', key + '.tmj'), 'utf8'));
        const doors = p.layers.find((l) => l.name === 'Meta').objects.map((o) => [Math.floor(o.x / 64), Math.floor(o.y / 64)]);
        return { w: p.width, h: p.height, doors };
    };
    // tools/tokyo.py is where the generators agree on the layout: plain literals, read from its text
    const py = fs.readFileSync(path.join(GV2, 'tools', 'tokyo.py'), 'utf8');
    const table = (v) => Object.fromEntries([...py.match(new RegExp(`^${v} = \\{(.*)\\}`, 'm'))[1].matchAll(/'(\w+)': \((-?\d+), (-?\d+)\)/g)]
        .map((m) => [m[1], [Number(m[2]), Number(m[3])]]));
    const AT = table('AT'), SIZE = table('SIZE');
    const ORIGIN = py.match(/^ORIGIN = \((-?\d+), (-?\d+)\)/m).slice(1).map(Number);
    const KERB = 36, AVE = [41, 42, 43], GATE = [41, 42];
    // the towers: the prefab and its top-left cell, in the order of their doors (the promenade's, then the avenue's)
    const TOWERS = [['highrise-apartment', 7, 13], ['highrise-glass', 14, 11], ['highrise-blue', 20, 10], ['highrise-yellow', 27, 13],
        ['midrise-apartment', 5, 33], ['highrise-blue', 11, 28], ['highrise-glass', 17, 29], ['highrise-apartment', 22, 31],
        ['highrise-yellow', 28, 31]];
    const lobbyDoors = () => TOWERS.map(([key, x, y]) => {
        const doors = prefab(key).doors.map(([dx, dy]) => [x + dx, y + dy]);
        return { lobby: `LobbyShinjuku_${doors[0][0]}_${doors[0][1]}`, key, x, y, doors };     // keyed by its first door (#487)
    });

    test('Shinjuku is 37x46 directly west of Tokyo on Tokyo\'s rows, east of Karuizawa, as tools/tokyo.py lays it out (#505)', () => {
        assert.strictEqual(room.name, 'Shinjuku');
        assert.deepStrictEqual([W, H], [37, 46]);
        const members = cfg.cities.TokyoCity.rooms;
        assert.deepStrictEqual(members, [{ room: 'Tokyo', x: 34, y: 1 }, { room: 'Market', x: 92, y: 0 }, { room: 'Palace', x: 92, y: 47 },
            { room: 'Park', x: 37, y: 42 }, { room: 'Karuizawa', x: -48, y: 8 }, { room: 'Shinjuku', x: 0, y: 1 }], 'Shinjuku listed last: it owns its own cells');
        // tokyo.py's table: its cells less ORIGIN are the config's offsets, and its sizes the rooms'
        assert.deepStrictEqual(Object.keys(AT).sort(), members.map((m) => m.room).sort());
        for (const m of members) {
            assert.deepStrictEqual([AT[m.room][0] + ORIGIN[0], AT[m.room][1] + ORIGIN[1]], [m.x, m.y], m.room);
            assert.deepStrictEqual(SIZE[m.room], size(cfg.rooms[m.room]), m.room);
        }
        // devhouse.world places them there too, in 64px cells
        const world = JSON.parse(fs.readFileSync(path.join(GV2, '..', 'devhouse.world'), 'utf8')).maps;
        const map = (k) => world.find((m) => m.fileName === `gamev2/tiled/${k.toLowerCase()}.tmj`);
        for (const m of members) assert.deepStrictEqual([map(m.room).x / 64, map(m.room).y / 64], [m.x, m.y], m.room);
        assert.deepStrictEqual([map('Shinjuku').width, map('Shinjuku').height], [room.worldWidth, room.worldHeight]);
        const off = Object.fromEntries(members.map((m) => [m.room, m]));
        assert.deepStrictEqual([off.Shinjuku.x + 34, off.Shinjuku.y], [off.Tokyo.x, off.Tokyo.y], 'its last three columns are Tokyo\'s first three');
        assert.strictEqual(off.Karuizawa.x + 48, off.Shinjuku.x, 'Karuizawa\'s east edge meets its west edge');
        // it overlaps no district but Tokyo
        const rect = (m) => { const [w, h] = size(cfg.rooms[m.room]); return [m.x, m.y, m.x + w - 1, m.y + h - 1]; };
        const mine = rect(off.Shinjuku);
        const over = members.filter((m) => m.room !== 'Shinjuku').filter((m) => {
            const r = rect(m);
            return !(r[0] > mine[2] || r[2] < mine[0] || r[1] > mine[3] || r[3] < mine[1]);
        }).map((m) => m.room);
        assert.deepStrictEqual(over, ['Tokyo']);
        const { world: model } = worldWith(true);
        const city = model.roomManager.cities.TokyoCity;
        assert.deepStrictEqual([city.width, city.height], [199, 86]);
        assert.deepStrictEqual(city.members.map((m) => m.key), ['Tokyo', 'Market', 'Palace', 'Park', 'Karuizawa', 'Shinjuku']);
    });

    test('Shinjuku\'s east columns are Tokyo\'s west pavement and kerb, drawn the same, with the kerb line unbroken along the avenue (#505)', () => {
        const kerb = (y) => (y === 2 ? 'road-corner-nw_0_0' : AVE.includes(y) ? 'road-plain_0_0' : y < 2 ? null : 'road-edge-left_0_0');
        assert.deepStrictEqual([floor(KERB, 0), floor(KERB, 1)], ['flat-grey-brick-autotile_edge-n', 'flat-grey-brick-autotile_edge-s']);
        for (let y = 0; y < H; y++) {
            if (kerb(y)) assert.strictEqual(floor(KERB, y), kerb(y), `column ${KERB}, row ${y}`);
            assert.ok(open(KERB, y), `column ${KERB}, row ${y} is solid`);
        }
        assert.deepStrictEqual(at('crossing-v-left_0_0', 'Over Floor').sort(), [[KERB, 22], [KERB, 23]]);
        // Tokyo's own column 2, which this column lies over, is the same road
        for (let y = 2; y <= 40; y++) assert.strictEqual(floor(2, y, cfg.rooms.Tokyo), kerb(y), `Tokyo 2,${y}`);
        // columns 34-35: open brick but the signal's foot, road where the avenue runs through
        for (const x of [34, 35]) {
            for (let y = 0; y < H; y++) {
                if (AVE.includes(y)) assert.ok(/^road-/.test(floor(x, y)) && open(x, y), `${x},${y}`);
                else if (y <= 40 || y === 44) assert.ok(brick(x, y) && (open(x, y) || (x === 35 && y === 21)), `${x},${y}`);
            }
        }
        assert.ok(solid(35, 21), 'the west-crossing signal\'s foot');
        // the kerb line along both sides of the avenue is unbroken, and turns at column 35 into the west road's
        for (let x = 2; x <= 34; x++) {
            assert.strictEqual(floor(x, 40), 'flat-grey-brick-autotile_edge-s', `${x},40`);
            assert.strictEqual(floor(x, 44), 'flat-grey-brick-autotile_edge-n', `${x},44`);
        }
        assert.deepStrictEqual([floor(35, 40), floor(35, 44)], ['flat-grey-brick-autotile_corner-se', 'flat-grey-brick-autotile_corner-ne']);
    });

    test('Shinjuku\'s avenue runs from Tokyo\'s south road to a turning box, past a zebra under two signals (#505)', () => {
        for (const y of AVE) for (let x = 2; x <= KERB; x++) assert.ok(/^road-|^crossing-/.test(floor(x, y)) && open(x, y), `${x},${y} is ${floor(x, y)}`);
        assert.deepStrictEqual(AVE.map((y) => floor(2, y)), ['road-corner-nw_0_0', 'road-edge-left_0_0', 'road-corner-sw_0_0']);
        // no centre line into the turning box, nor under the stripes
        for (const x of [3, 4, 22, 23]) assert.strictEqual(floor(x, 42), 'road-plain_0_0', `${x},42`);
        assert.deepStrictEqual(at('bus-stop_0_0'), [[4, 40]]);
        assert.deepStrictEqual(Object.entries(layer('Over Floor')).filter(([, t]) => /^crossing-h/.test(name(t))).map(([xy]) => xy).sort(),
            ['22,41', '22,42', '22,43', '23,41', '23,42', '23,43']);
        // a signal is 1x3 with its base on the bottom cell
        const feet = at('traffic-light_0_0').map(([x, y]) => [x, y + 2]).sort((a, b) => a[1] - b[1]);
        assert.deepStrictEqual(feet, [[35, 21], [21, 40], [24, 45]]);
        for (const [x, y] of feet) assert.ok(solid(x, y) && brick(x, y), `${x},${y}`);
        for (let x = 2; x <= KERB; x++) assert.ok(open(x, 44), `row 44 is blocked at ${x}`);
        for (const x of [22, 23]) for (let y = 39; y <= 44; y++) assert.ok(open(x, y), `${x},${y}`);
        // no track tile (the city's train runs the topmost track row) and no bin
        for (const l of room.layers) for (const [xy, t] of Object.entries(l.tiles)) {
            assert.ok(!/^train-track/.test(name(t)), `${name(t)} at ${xy}`);
            assert.ok(!/rubbish-bin/.test(name(t)), `a rubbish bin at ${xy}`);
        }
    });

    test('Shinjuku\'s west gate is the way to Karuizawa: Tokyo\'s brick, lantern pair and barrier on this side now (#505)', () => {
        for (const y of GATE) assert.strictEqual(floor(0, y), 'flat-grey-brick-autotile_center', `0,${y}`);
        const openWest = []; for (let y = 0; y < H; y++) if (open(0, y)) openWest.push(y);
        assert.deepStrictEqual(openWest, GATE, 'the gate is the only open cells of column 0');
        assert.deepStrictEqual(at('red-lanterns_6_3', 'Tops').sort((a, b) => a[1] - b[1]), [[1, 39], [1, 43]]);
        assert.deepStrictEqual(at('red-lanterns_4_1').sort((a, b) => a[1] - b[1]), [[1, 40], [1, 44]]);
        for (const y of [41, 42]) assert.ok(open(1, y), `1,${y}`);
        const fence = (x, y) => name(layer('Collidables')[`${x},${y}`]);
        for (const y of [39, 40, 43, 44]) assert.ok(fence(0, y) === 'fence-barriers_0_2' && solid(0, y), `0,${y}`);
        assert.ok(fence(0, 45) === 'fence-barriers_0_3' && solid(0, 45));
        for (let x = 1; x < KERB; x++) {
            if (x === 24) continue;                       // the signal's foot
            assert.ok(fence(x, 45) === 'fence-barriers_1_2' && solid(x, 45), `${x},45`);
        }
        assert.ok(open(KERB, 45), 'the kerb cell is left open: Park\'s west road runs on south from it, its kerb drawn by the woods (#506)');
    });

    test('Shinjuku\'s seams: the avenue into Tokyo, the gate into Karuizawa, and back, with no way between Tokyo and Karuizawa or Palace (#505)', () => {
        // (the towers' lobby doors and the Kita Devhouse's street door, #552, are doors, not seams)
        const seams = room.transporters.filter((t) => !/^LobbyShinjuku_\d+_\d+$/.test(t.targetRoom) && t.targetRoom !== 'DevhouseKita1F');
        assert.deepStrictEqual(seams, [...AVE.map((y) => seam(KERB, y, 'Tokyo', 3, y)), ...GATE.map((y) => seam(0, y, 'Karuizawa', 44, y - 7))]);
        assert.deepStrictEqual(cfg.rooms.Tokyo.transporters.filter((t) => t.targetRoom === 'Shinjuku'), GATE.map((y) => seam(0, y, 'Shinjuku', 33, y)));
        assert.deepStrictEqual(cfg.rooms.Karuizawa.transporters.filter((t) => t.targetRoom === 'Shinjuku'), GATE.map((y) => seam(47, y - 7, 'Shinjuku', 3, y)));
        for (const [a, b] of [['Tokyo', 'Karuizawa'], ['Karuizawa', 'Tokyo'], ['Palace', 'Shinjuku'], ['Shinjuku', 'Palace']]) {
            assert.deepStrictEqual(cfg.rooms[a].transporters.filter((t) => t.targetRoom === b), [], `${a} -> ${b}`);
        }
        for (const from of ['Shinjuku', 'Tokyo', 'Karuizawa']) {
            for (const t of cfg.rooms[from].transporters.filter((s) => ['Shinjuku', 'Tokyo', 'Karuizawa'].includes(s.targetRoom))) {
                const to = cfg.rooms[t.targetRoom];
                assert.ok(open(t.gridX, t.gridY, cfg.rooms[from]) && open(t.targetX, t.targetY, to) && !doorAt(t.targetX, t.targetY, to), `${from} ${JSON.stringify(t)}`);
            }
        }
        // not stitched (?stitch=0), each seam is a teleport onto the next cell past the edge
        const legacy = worldWith(false).world;
        const hop = (room, x, y, dir, want) => {
            legacy.enter(room, x, y);
            const r = legacy.step(dir);
            assert.ok(r.moved && r.transported, `${room} ${x},${y} ${dir}`);
            assert.deepStrictEqual([legacy.here().room, legacy.here().x, legacy.here().y], want, `${room} ${x},${y} ${dir}`);
        };
        hop('Tokyo', 1, 41, 'w', ['Shinjuku', 33, 41]);
        hop('Shinjuku', 1, 41, 'w', ['Karuizawa', 44, 34]);
        hop('Karuizawa', 46, 35, 'e', ['Shinjuku', 3, 42]);
        hop('Shinjuku', 35, 42, 'e', ['Tokyo', 3, 42]);
    });

    test('Shinjuku\'s nine towers stand on the promenade and the avenue, each kept its lobby\'s kind, and every one opens into its lobby (#505)', () => {
        const towers = lobbyDoors();
        const standing = Object.entries(layer('Collidables')).filter(([, t]) => /^(highrise|midrise)-/.test(name(t)))
            .map(([xy, t]) => [name(t).replace('_0_0', ''), ...xy.split(',').map(Number)]);
        const order = (a, b) => (a[2] > 20) - (b[2] > 20) || a[1] - b[1];        // the promenade west to east, then the avenue
        assert.deepStrictEqual(standing.sort(order), TOWERS);
        assert.deepStrictEqual(TOWERS.map(([key, , y]) => y + prefab(key).h - 1), [20, 20, 20, 20, 38, 38, 38, 38, 38]);
        for (const { lobby, doors } of towers) {
            const inside = cfg.rooms[lobby];
            assert.ok(inside && inside.lobby && inside.lobby.host === 'Shinjuku', lobby);
            assert.deepStrictEqual(inside.lobby.doors, doors, lobby);
            for (const [x, y] of doors) {
                const t = doorAt(x, y);
                assert.ok(t && t.targetRoom === lobby && t.hidden && !solid(x, y), `${lobby}: no way in at ${x},${y}`);
                assert.ok(brick(x, y + 1) && open(x, y + 1) && !doorAt(x, y + 1), `${lobby}: no pavement in front of ${x},${y}`);
            }
            // the way out is the pavement cell below the first door; the other exit is the lift up to the office floor (#464)
            assert.strictEqual(inside.transporters.length, 2, lobby);
            assert.strictEqual(inside.transporters[1].targetRoom, 'Office' + lobby.slice('Lobby'.length), lobby);
            const mat = inside.transporters[0];
            assert.deepStrictEqual([mat.targetRoom, mat.targetX, mat.targetY], ['Shinjuku', doors[0][0], doors[0][1] + 1], lobby);
        }
        assert.strictEqual(room.transporters.filter((t) => /^Lobby/.test(t.targetRoom)).length, towers.reduce((n, t) => n + t.doors.length, 0));
        assert.deepStrictEqual(Object.keys(cfg.rooms).filter((k) => /^LobbyShinjuku/.test(k)).sort(), towers.map((t) => t.lobby).sort());
    });

    test.slow('in the stitched city you walk Karuizawa to Tokyo along the avenue, Tokyo onto the promenade, and into every tower (#505)', () => {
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
        world.enter('Karuizawa', 44, 34);
        assert.strictEqual(rm.currentRoom, 'TokyoCity');
        // the avenue runs on east as Shiba Park's north road, in front of the palace (#506), and the palace
        // crossing leads up to Tokyo's pavement
        assert.deepStrictEqual(walk('Park', 3, 1), ['Karuizawa>Shinjuku', 'Shinjuku>Park']);
        assert.deepStrictEqual(walk('Tokyo', 6, 40), ['Park>Tokyo']);
        world.enter('Tokyo', 5, 23);
        assert.deepStrictEqual(walk('Shinjuku', 16, 23), ['Tokyo>Shinjuku'], 'over the west zebra onto the promenade');
        walk('Shinjuku', 3, 40);                          // down the west walk to the avenue
        assert.strictEqual(JSON.stringify(world.lint('Shinjuku').errors), '{}');
        assert.strictEqual(JSON.stringify(world.lint('Shinjuku').warns), '{}');
        assert.strictEqual(JSON.stringify(world.lint('TokyoCity').errors), '{}');
        assert.strictEqual(JSON.stringify(world.lint('TokyoCity').warns), '{}');
        const reach = world.reachByRoom(world.survey(null, { npcs: false }).reach).Shinjuku;
        const walkable = [];
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (open(x, y)) walkable.push(`${x},${y}`);
        assert.deepStrictEqual([...reach].sort(), walkable.sort(), 'every open cell of Shinjuku can be walked to');
        for (const { lobby, doors } of lobbyDoors()) {
            for (const [x, y] of doors) {
                walk('Shinjuku', x, y + 1);
                assert.strictEqual(JSON.stringify(world.step('n').transported), JSON.stringify({ from: 'Shinjuku', to: lobby }));
                assert.strictEqual(JSON.stringify(world.step('s').transported), JSON.stringify({ from: lobby, to: 'Shinjuku' }));
                assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], ['Shinjuku', doors[0][0], doors[0][1] + 1], lobby);
            }
        }
    });

    test('the Shinjuku generator is checked before the districts are written, and the district has its stand and its sakura (#505)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'check_generators.py'), 'utf8');
        const listed = src.indexOf("'generate_shinjuku'"), last = src.indexOf("GENERATORS += ['districts']");
        assert.ok(listed > 0 && listed < last, 'tools/check_generators.py does not run generate_shinjuku.py before districts.py');
        assert.strictEqual(cfg.districts.Shinjuku.length, 1);
        const d = cfg.districts.Shinjuku[0];
        assert.deepStrictEqual([d.key, d.name, d.bounds, d.stand], ['shinjuku', 'Shinjuku', [2, 21, 33, 40], [16, 23]]);
        assert.ok(open(...d.stand) && brick(...d.stand), 'the stand is not on open pavement');
        assert.deepStrictEqual(at('sakura-small_0_0', 'Tops').sort((a, b) => a[0] - b[0]), [5, 9, 13, 17, 21, 25, 29].map((x) => [x, 23]));
    });
};
