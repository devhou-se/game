// Tokyo's and Asakusa's links to the new layout (issue #507, part 5 of #484): the palace's fence is open on the three
// cells under its zebra, with seams into Shiba Park, so `?stitch=0` crosses the palace crossing both ways; devhouse 2's
// four homes are on the palace pavement, off the avenue (Shiba Park's cells in the city since #506). Asakusa's map is
// not edited: both crossroads on the avenue already read as crossroads in the stitched city, and the tests here pin
// them. tools/tokyo.py holds the seams, which tools/generate_shinjuku.py pins.
module.exports = ({ test, assert, fs, path, GV2, game, realConfig, worldWith }) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const R = cfg.rooms, tokyo = R.Tokyo, park = R.Park;
    const layer = (n, r) => ((r.layers.find((l) => l.name === n) || {}).tiles) || {};
    const solid = (x, y, r) => `${x},${y}` in layer('Colliders', r);
    const floor = (x, y, r) => name(layer('Floor', r)[`${x},${y}`]);
    const open = (x, y, r) => !!floor(x, y, r) && !solid(x, y, r);
    const doorAt = (x, y, r) => r.transporters.find((t) => t.gridX === x && t.gridY === y);
    const seam = (x, y, targetRoom, targetX, targetY) => ({ gridX: x, gridY: y, hidden: true, targetRoom, targetX, targetY });
    const SIBLINGS = cfg.cities.TokyoCity.rooms.map((m) => m.room);
    const py = fs.readFileSync(path.join(GV2, 'tools', 'tokyo.py'), 'utf8');
    const CROSSING = py.match(/^CROSSING = \(([\d, ]+)\)/m)[1].split(',').map(Number);
    const BRICK = 'flat-grey-brick-autotile_';
    const HOMES = { Dylan: [16, 40], Bailey: [21, 40], Damian: [24, 40], Julia: [26, 40] };
    const TOKYO_PARK = CROSSING.map((x) => seam(x + 3, 45, 'Park', x, 3));
    const near = (a, b) => Math.abs(a[0] - b[0]) <= 1 && Math.abs(a[1] - b[1]) <= 1;
    const stands = (npc) => [[npc.gridX, npc.gridY], ...Object.values(npc.states || {}).filter((s) => 'gridX' in s).map((s) => [s.gridX, s.gridY])];
    const owner = (rm, room, x, y) => {
        const c = rm.resolve(room, x, y);
        return rm.districtsAt(c.x, c.y, 'TokyoCity')[0].room;
    };

    test('the palace fence is open on the three cells under its zebra, and whole either side (#507)', () => {
        const zebra = Object.entries(layer('Over Floor', tokyo)).filter(([xy, t]) => name(t) === 'crossing-h-top_0_0' && xy.endsWith(',41'))
            .map(([xy]) => Number(xy.split(',')[0])).sort((a, b) => a - b);
        assert.deepStrictEqual(zebra, CROSSING.map((x) => x + 3), 'the zebra\'s columns, read from the map');
        for (const x of zebra) {
            assert.strictEqual(floor(x, 45, tokyo), BRICK + 'edge-s', `${x},45`);
            assert.ok(!(`${x},45` in layer('Collidables', tokyo)), `${x},45: no barrier`);
            assert.ok(open(x, 45, tokyo), `${x},45`);
        }
        const fence = (x) => name(layer('Collidables', tokyo)[`${x},45`]);
        assert.strictEqual(fence(0), 'fence-barriers_0_3');
        assert.strictEqual(fence(54), 'fence-barriers_2_0');
        for (let x = 1; x <= 53; x++) {
            if (zebra.includes(x)) continue;
            assert.strictEqual(fence(x), 'fence-barriers_1_2', `${x},45`);
            assert.ok(solid(x, 45, tokyo), `${x},45`);
        }
    });

    test.slow('the palace crossing has a seam each way: Tokyo\'s fence gap to Shiba Park\'s pavement, Park\'s north road back (#507)', () => {
        const to = (r, room) => r.transporters.filter((t) => t.targetRoom === room);
        assert.deepStrictEqual(to(tokyo, 'Park'), TOKYO_PARK);
        assert.deepStrictEqual(to(park, 'Tokyo'), CROSSING.map((x) => seam(x, 0, 'Tokyo', x + 3, 40)), '#506\'s three');
        // listed before the hall's two doors, which generate_palace.py appends on a rebuild
        assert.deepStrictEqual(tokyo.transporters.slice(-5).map((t) => t.targetRoom), ['Park', 'Park', 'Park', 'PalaceHallTokyo1', 'PalaceHallTokyo1']);
        const { world } = worldWith(true);
        const rm = world.roomManager;
        for (const x of CROSSING) {
            const a = rm.resolve('Tokyo', x + 3, 45), b = rm.resolve('Park', x, 4);
            assert.deepStrictEqual([a.x, a.y], [b.x, b.y], `Tokyo ${x + 3},45 is Park ${x},4 in the city`);
        }
        assert.ok(solid(26, 4, park), 'Park 26,4 is the 7-Eleven\'s wall: why the landing is row 3');
        const cells = [...to(tokyo, 'Park'), ...to(park, 'Tokyo')]
            .flatMap((t) => {
                const from = t.targetRoom === 'Park' ? 'Tokyo' : 'Park';
                assert.ok(open(t.gridX, t.gridY, R[from]) && open(t.targetX, t.targetY, R[t.targetRoom]), `${from} ${JSON.stringify(t)}`);
                assert.ok(!doorAt(t.targetX, t.targetY, R[t.targetRoom]), `${from} ${JSON.stringify(t)}: lands on no transporter`);
                return [[from, [t.gridX, t.gridY]], [t.targetRoom, [t.targetX, t.targetY]]];
            });
        assert.strictEqual(cells.length, 12);
        for (const [room, cell] of cells) {
            for (const npc of R[room].npcs) assert.ok(!stands(npc).some((s) => near(s, cell)), `${npc.name} in ${room} beside the seam cell ${cell}`);
        }
        const legacy = worldWith(false).world;
        legacy.enter('Tokyo', 30, 44);
        let r = legacy.step('s');
        assert.ok(r.moved && r.transported, 'south through the gap');
        assert.deepStrictEqual([legacy.here().room, legacy.here().x, legacy.here().y], ['Park', 27, 3]);
        for (const dir of legacy.path(27, 1)) assert.ok(!legacy.step(dir).transported, 'back onto the zebra on foot');
        r = legacy.step('n');
        assert.ok(r.moved && r.transported, 'north over the zebra');
        assert.deepStrictEqual([legacy.here().room, legacy.here().x, legacy.here().y], ['Tokyo', 30, 40]);
        assert.strictEqual(game('Trips.hopsFrom')(realConfig(), 'Tokyo').Park, 1);
    });

    test.slow('every link of the six Tokyo districts is a seam each way, at least two cells wide (#507)', () => {
        const count = {}, by = {};
        for (const room of SIBLINGS) {
            for (const t of R[room].transporters.filter((s) => SIBLINGS.includes(s.targetRoom))) {
                const k = `${room}>${t.targetRoom}`;
                count[k] = (count[k] || 0) + 1;
                (by[k] = by[k] || []).push(t);
                assert.ok(t.hidden, `${k} ${t.gridX},${t.gridY}`);
                assert.ok(open(t.gridX, t.gridY, R[room]) && open(t.targetX, t.targetY, R[t.targetRoom]), `${k} ${JSON.stringify(t)}`);
            }
        }
        assert.strictEqual(Object.values(count).reduce((a, b) => a + b, 0), 35);
        const want = { 'Karuizawa>Shinjuku': 2, 'Shinjuku>Karuizawa': 2, 'Shinjuku>Tokyo': 3, 'Tokyo>Shinjuku': 2, 'Tokyo>Market': 2, 'Market>Tokyo': 2,
            'Tokyo>Park': 3, 'Park>Tokyo': 3, 'Market>Palace': 5, 'Palace>Market': 5, 'Palace>Park': 3, 'Park>Palace': 3 };
        assert.deepStrictEqual(Object.keys(count).sort(), Object.keys(want).sort());
        for (const k of Object.keys(want)) assert.strictEqual(count[k], want[k], k);
        assert.ok(!count['Market>Park'] && !count['Park>Market'], 'no seam between Asakusa and Shiba Park');
        // no one-cell lane: each seam cell has a neighbour seam cell of the same pair beside it
        for (const [k, list] of Object.entries(by)) {
            for (const t of list) assert.ok(list.some((u) => u !== t && Math.abs(u.gridX - t.gridX) + Math.abs(u.gridY - t.gridY) === 1), `${k} ${t.gridX},${t.gridY} is a lane of one`);
        }
        const legacy = worldWith(false).world, survey = legacy.survey(null, { npcs: false });
        assert.strictEqual(JSON.stringify(survey.problems), '[]', 'the survey with ?stitch=0');
        const reach = legacy.reachByRoom(survey.reach);
        for (const room of SIBLINGS) assert.ok(reach[room] && reach[room].length, `${room} is reached from Tokyo's start with ?stitch=0`);
    });

    test('both crossroads on the avenue read as crossroads in the stitched city, Asakusa\'s corner included (#507)', () => {
        const { world } = worldWith(true);
        const rm = world.roomManager;
        world.enter('Tokyo', 30, 40);
        const city = rm.rooms.TokyoCity, floors = {};
        for (const l of city.layers) if (l.z < 2 && !l.collision) for (const [xy, k] of Object.entries(l.tiles)) if (/^road-|^flat-grey-brick/.test(k)) floors[xy] = k;
        const own = (x, y) => rm.districtsAt(x, y, 'TokyoCity')[0].room;
        const V = ['road-edge-left_0_0', 'road-div-vertical_0_0', 'road-edge-right_0_0'], H = ['road-edge-top_0_0', 'road-div-horizontal_0_0', 'road-edge-bottom_0_0'];
        const crossroads = [
            [84, 42, { box: 'Shinjuku|Park', n: ['Shinjuku', 'Tokyo', 'Tokyo'], s: ['Shinjuku', 'Park', 'Park'], w: 'Shinjuku', e: 'Park', corners: ['Shinjuku', 'Tokyo', 'Shinjuku', 'Park'] }],
            [139, 42, { box: 'Park', n: ['Tokyo', 'Market', 'Market'], s: ['Park', 'Park', 'Park'], w: 'Park', e: 'Park', corners: ['Tokyo', 'Market', 'Park', 'Park'] }],
        ];
        for (const [x0, y0, o] of crossroads) {
            const at = (x, y, tile, who, walk = true) => {
                assert.strictEqual(floors[`${x},${y}`], tile, `city ${x},${y}`);
                assert.strictEqual(own(x, y), who, `city ${x},${y}: whose cell`);
                if (walk) assert.ok(!world.blocked.has(`${x},${y}`), `city ${x},${y} is open`);
            };
            for (let y = y0; y < y0 + 3; y++) {
                for (let x = x0; x < x0 + 3; x++) {
                    assert.strictEqual(floors[`${x},${y}`], 'road-plain_0_0', `city ${x},${y}`);
                    assert.ok(o.box.split('|').includes(own(x, y)), `city ${x},${y}: ${own(x, y)}`);
                }
            }
            for (let i = 0; i < 3; i++) {
                at(x0 + i, y0 - 1, V[i], o.n[i]);
                at(x0 + i, y0 + 3, V[i], o.s[i]);
                at(x0 - 1, y0 + i, H[i], o.w);
                at(x0 + 3, y0 + i, H[i], o.e);
            }
            const corner = [[x0 - 1, y0 - 1, 'corner-se'], [x0 + 3, y0 - 1, 'corner-sw'], [x0 - 1, y0 + 3, 'corner-ne'], [x0 + 3, y0 + 3, 'corner-nw']];
            corner.forEach(([x, y, p], i) => at(x, y, BRICK + p, o.corners[i], false));
        }
        // where Asakusa, Marunouchi and Shiba Park meet on the avenue's east pavement, the brick runs on unbroken (Shiba
        // Park's two columns, then Asakusa's last row; Marunouchi's square begins in its own paler brick)
        const pavement = [[142, 45], [143, 45], [144, 45], [144, 46]];
        for (let y = 46; y <= 48; y++) pavement.push([142, y], [143, y]);
        for (const [x, y] of pavement) {
            assert.ok(floors[`${x},${y}`].startsWith(BRICK), `city ${x},${y}`);
            assert.ok(!world.blocked.has(`${x},${y}`), `city ${x},${y} is open`);
        }
    });

    test('in the stitched city the palace and Asakusa are walked to every neighbour, and their maps lint clean (#507)', () => {
        const { world } = worldWith(true);
        const rm = world.roomManager;
        const walk = (room, x, y) => {
            const to = rm.resolve(room, x, y), route = world.path(to.x, to.y);
            assert.ok(route, `no way on foot to ${room} ${x},${y}`);
            for (const dir of route) assert.ok(!world.step(dir).transported, `walked to ${room} ${x},${y}, never teleported`);
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [room, x, y]);
        };
        for (const [room, x, y] of [['Park', 27, 5], ['Shinjuku', 16, 23], ['Market', 10, 40]]) {
            assert.ok(open(x, y, R[room]) && owner(rm, room, x, y) === room, `${room} ${x},${y}`);
            world.enter('Tokyo', 30, 40);
            walk(room, x, y);
        }
        for (const [room, x, y] of [['Palace', 10, 19], ['Park', 27, 5], ['Tokyo', 30, 40]]) {
            world.enter('Market', 10, 40);
            walk(room, x, y);
        }
        for (const room of ['Tokyo', 'Market', 'TokyoCity']) {
            assert.strictEqual(JSON.stringify(world.lint(room).errors), '{}', room);
            assert.strictEqual(JSON.stringify(world.lint(room).warns), '{}', room);
        }
    });

    test('devhouse 2\'s four homes are on the palace pavement, two near the trip home, so the start stays at the gate (#507)', () => {
        const base = tokyo.npcs.filter((n) => n.trip === 'devhouse2');
        assert.deepStrictEqual(base.map((n) => n.name).sort(), Object.keys(HOMES).sort());
        for (const n of base) assert.deepStrictEqual([n.gridX, n.gridY], HOMES[n.name], n.name);
        const { world } = worldWith(true);
        const rm = world.roomManager, [x0, y0, x1, y1] = cfg.districts.Tokyo[0].bounds;
        for (const [who, [x, y]] of Object.entries(HOMES)) {
            assert.strictEqual(floor(x, y, tokyo), BRICK + 'edge-s', who);
            assert.ok(open(x, y, tokyo), who);
            assert.ok(x >= x0 && x <= x1 && y >= y0 && y <= y1, `${who}: inside the palace district`);
            assert.strictEqual(owner(rm, 'Tokyo', x, y), 'Tokyo', `${who}: the palace's own cell in the city`);
            assert.ok(!tokyo.transporters.some((t) => near([t.gridX, t.gridY], [x, y])), `${who}: no transporter beside the home`);
        }
        const config = realConfig(), T = game('Trips');
        const home = T.homeFor(config, '2025-09-20');
        assert.deepStrictEqual({ ...home }, { room: 'Tokyo', x: 29, y: 38 });
        const close = Object.values(HOMES).filter(([x, y]) => Math.max(Math.abs(x - home.x), Math.abs(y - home.y)) <= T.NEAR);
        assert.ok(close.length >= 2, 'whoever is played, somebody is near the trip home');
        for (const played of [undefined, 'bailey', 'damian', 'dylan', 'julia']) {
            assert.deepStrictEqual({ ...T.startFor(config, '2025-09-20', { played }) }, { room: 'Tokyo', x: 29, y: 38 }, `played as ${played || 'nobody'}`);
        }
    });
};
