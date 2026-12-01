// An office floor up a tower (issues #463, #464): tools/generate_houses.py's OFFICE layout and build_office (built
// in memory by `--office`), and the Office<Town><n> floor every tower has above its lobby, reached by the lobby's
// left-hand lift (RoomManager.liftFor).
module.exports = ({ test, assert, fs, path, GV2, game, rerun, worldWith }) => {
    const cfg = () => JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const RM = game('RoomManager');
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));   // out of the vm's realm
    const officeOf = (lobby) => 'Office' + lobby.slice('Lobby'.length);
    const towers = (c) => Object.keys(c.rooms).filter((k) => c.rooms[k].lobby);
    const DIRS = { n: [0, -1], s: [0, 1], e: [1, 0], w: [-1, 0] };
    let built = null;
    const office = () => {
        if (!built) {
            const run = rerun('tools/generate_houses.py', '--office');
            assert.strictEqual(run.status, 0, run.stderr);
            built = JSON.parse(run.stdout);
        }
        return built;
    };
    const tiles = (room, layer) => (room.layers.find((l) => l.name === layer) || { tiles: {} }).tiles;

    test('office: the open-plan layout fits its OW x OH floor over the lobby\'s shaft, and every desk has one chair in front of it (#463, #551)', () => {
        const { layout, size: [OW, OH], origin: [OX, OY] } = office();
        assert.deepStrictEqual([OW, OH], [16, 7]);
        assert.strictEqual(layout.wall.length, OW);
        assert.strictEqual(layout.floor.length, OH);
        for (const row of layout.floor) assert.strictEqual(row.length, OW, row);
        // the lift is the lobby's: its column and floor row, read from a lobby's way up
        const c = cfg(), lobby = c.rooms[towers(c)[0]], up = lobby.transporters[1];
        assert.deepStrictEqual([OX + layout.lift, OY], [up.gridX, up.gridY + 1]);
        assert.deepStrictEqual([layout.wall[layout.lift - 1], layout.wall[layout.lift], layout.wall[layout.lift + 1]], ['p', 'L', 'p']);
        const at = (c, r) => (layout.floor[r] || '')[c];
        let desks = 0;
        layout.floor.forEach((row, r) => [...row].forEach((ch, c) => {
            if (ch === 'D') {
                desks++;
                // the chair faces up at its desk: the cell below, and no other chair touching the desk
                assert.strictEqual(at(c, r + 1), 'c', `the desk at ${c},${r} has no chair in front of it`);
                const others = [[c - 1, r], [c + 1, r], [c, r - 1]].filter(([x, y]) => at(x, y) === 'c');
                assert.deepStrictEqual(others, [], `the desk at ${c},${r} has another chair beside it`);
            } else if (ch === 'c') {
                assert.strictEqual(at(c, r - 1), 'D', `the chair at ${c},${r} has no desk in front of it`);
                // got on by a straight step from a free cell beside or below it
                assert.ok([[c - 1, r], [c + 1, r], [c, r + 1]].some(([x, y]) => at(x, y) === '.'), `the chair at ${c},${r} cannot be got on`);
            } else if ('SBGH'.includes(ch)) {
                // a sofa or a beanbag is a seat: one beside a desk would be taken for sitting at the computer
                const near = [[c - 1, r], [c + 1, r], [c, r - 1], [c, r + 1], [c + 2, r]].filter(([x, y]) => at(x, y) === 'D');
                assert.deepStrictEqual(near, [], `the seat at ${c},${r} touches a desk`);
            } else {
                assert.ok('.PFKkCNnTtsb'.includes(ch), `${ch} at ${c},${r}`);
            }
        }));
        assert.strictEqual(desks, 10, 'two benches of five desks');
        // the walk along the glass: row 0 is free under every pane
        [...layout.wall].forEach((ch, c) => { if ('Ww'.includes(ch)) assert.strictEqual(at(c, 0), '.', `the pane over ${c},0`); });
        assert.strictEqual([...layout.wall].filter((ch) => ch === 'W').length, 5);
    });

    test('office: build_office lays every piece of the open plan, the panes in order, and the lift is the only way out (#463, #551)', () => {
        const { tilePalette: pal, room, arrive, lobby, layout, origin: [LX, LY] } = office();
        const things = tiles(room, 'Collidables');
        const FLOOR = { D: 'office-desk-computer_0_0', c: 'office-chair_0_0', P: 'lobby-plant_0_0', C: 'office-watercooler_0_0',
            S: 'lobby-sofa_0_0', B: 'lobby-sofa-back_0_0', T: 'lobby-table_0_0', G: 'openplan-beanbag-w_0_0',
            H: 'openplan-beanbag-e_0_0', N: 'openplan-pingpong_0_0' };
        // against the wall, standing on row 0 with its top over the wall's lower row: drawn one row up
        const WALL = { F: 'openplan-beer-fridge_0_0', K: 'home-kitchen_0_0' };
        layout.floor.forEach((row, r) => [...row].forEach((ch, c) => {
            if (WALL[ch]) assert.strictEqual(pal[things[`${LX + c},${LY + r - 1}`]], WALL[ch], `${ch} at ${c},${r}`);
            else assert.strictEqual(pal[things[`${LX + c},${LY + r}`]], FLOOR[ch], `${ch} at ${c},${r}`);
        }));
        // the back wall: panelling, the lift, and the n-th W pane n
        let pane = 0;
        [...layout.wall].forEach((ch, c) => {
            if (ch === 'W') pane++;
            const want = { p: 'lobby-wall_0_0', L: 'lobby-lift_0_0', W: `openplan-window-${pane}_0_0` }[ch];
            if (want) assert.strictEqual(pal[things[`${LX + c},${LY - 2}`]], want, `${ch} at wall ${c}`);
            else assert.strictEqual(things[`${LX + c},${LY - 2}`], undefined, `${ch} at wall ${c}`);
        });
        // nothing stands on a desk
        assert.ok(!Object.values(tiles(room, 'Tops')).length);
        // the lift on the back wall: its threshold leads down to the lobby, and you arrive on the floor in front
        const lift = layout.lift;
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom]),
            [[LX + lift, LY - 1, lobby]]);
        assert.ok(room.transporters.every((t) => t.hidden));
        assert.deepStrictEqual(arrive, [LX + lift, LY]);
        assert.ok(!(`${LX + lift},${LY - 1}` in tiles(room, 'Colliders')), 'the lift\'s doors are walked onto');
        // timber boards on every floor cell and nowhere else; the rug over the lounge
        const laid = Object.entries(tiles(room, 'Floor')).filter(([, i]) => pal[i] === 'home-wood-floor_0_0').map(([xy]) => xy.split(',').map(Number));
        assert.strictEqual(laid.length, 112);
        assert.ok(laid.every(([x, y]) => y >= LY && y < LY + layout.floor.length && x >= LX && x < LX + layout.wall.length), 'floor laid outside the office');
        const [rc, rr, rw, rh] = layout.rug;
        const rug = Object.entries(tiles(room, 'Over Floor')).filter(([, i]) => pal[i] === 'openplan-rug_0_0').map(([xy]) => xy).sort();
        const want = [];
        for (let c = rc; c < rc + rw; c++) for (let r = rr; r < rr + rh; r++) want.push(`${LX + c},${LY + r}`);
        assert.deepStrictEqual(rug, want.sort());
        assert.strictEqual(rug.length, 12);
        assert.ok(!Object.values(tiles(room, 'Over Floor')).some((i) => pal[i] === 'lobby-mat_0_0'), 'no doorway mat');
        assert.strictEqual(room.interior, true);
        assert.strictEqual(room.shopEnabled, false);
        // every chair is a seat facing its desk
        const rule = game('Seats').RULES.find((s) => s.pattern.test('office-chair_0_0'));
        assert.strictEqual(rule.kind, 'chair');
        assert.strictEqual(rule.pose.face, 'up');
    });

    test('office: every tower has its office floor, Office<Town><n>, marked with its lobby and floor 2, and nothing else leads into one (#464)', () => {
        const c = cfg(), keys = towers(c);
        assert.strictEqual(keys.length, 25);
        const looks = new Set();
        for (const key of keys) {
            const lobby = c.rooms[key], up = officeOf(key), room = c.rooms[up];
            assert.ok(room, `${key} has no office floor`);
            assert.deepStrictEqual(room.office, { host: lobby.lobby.host, lobby: key, floor: 2 }, up);
            assert.strictEqual(room.name, 'Office' + lobby.name.slice('Lobby'.length), up);
            assert.strictEqual(room.interior, true, up);
            assert.strictEqual(room.shopEnabled, false, up);
            assert.deepStrictEqual(room.npcs, [], up);
            assert.ok(!room.lobby && !room.house, up);
            assert.ok(fs.existsSync(path.join(GV2, 'tiled', up.toLowerCase() + '.tmj')), `${up} has no Tiled map`);
            looks.add(JSON.stringify(room.layers));
        }
        assert.strictEqual(looks.size, 1, 'the office floors are not identical');
        const offices = Object.keys(c.rooms).filter((k) => c.rooms[k].office);
        assert.deepStrictEqual(offices.sort(), keys.map(officeOf).sort());
        // reached by the lift only: no town, and no room but its own lobby, has a way into one
        for (const [key, room] of Object.entries(c.rooms)) {
            for (const t of room.transporters || []) {
                if (c.rooms[t.targetRoom] && c.rooms[t.targetRoom].office) assert.strictEqual(c.rooms[t.targetRoom].office.lobby, key, `${key} leads into ${t.targetRoom}`);
            }
        }
    });

    test('office: every desk on every floor has one chair in front of it and one computer, the desk itself (#464)', () => {
        const c = cfg(), name = (t) => c.tilePalette[t];
        for (const key of towers(c).map(officeOf)) {
            const room = c.rooms[key], things = tiles(room, 'Collidables');
            const at = (x, y) => name(things[`${x},${y}`]);
            let desks = 0, chairs = 0;
            for (const [cell, t] of Object.entries(things)) {
                const [x, y] = cell.split(',').map(Number);
                if (name(t) === 'office-desk-computer_0_0') {
                    desks++;
                    assert.strictEqual(at(x, y + 1), 'office-chair_0_0', `${key}: the desk at ${cell} has no chair`);
                    const others = [[x - 1, y], [x + 1, y], [x, y - 1]].filter(([ox, oy]) => at(ox, oy) === 'office-chair_0_0');
                    assert.deepStrictEqual(others, [], `${key}: the desk at ${cell} has another chair beside or above it`);
                } else if (name(t) === 'office-chair_0_0') {
                    chairs++;
                    assert.strictEqual(at(x, y - 1), 'office-desk-computer_0_0', `${key}: the chair at ${cell} has no desk`);
                }
            }
            assert.strictEqual(desks, chairs, key);
            assert.ok(desks >= 6, `${key}: ${desks} desks`);
            // the computer is the desk's own sprite: nothing stands on a desk
            assert.deepStrictEqual([Object.keys(tiles(room, 'Tops')).length, Object.keys(tiles(room, 'Other')).length], [0, 0], key);
        }
    });

    test('office: from every lobby the left lift goes up to its office floor and back, every chair there can be sat on, and a key held from the street still ends at the job\'s lift (#464)', () => {
        // the world's rooms carry sprite keys on their layers, not palette slots
        const { world, config } = worldWith(false);
        for (const key of towers(config)) {
            const lobby = config.rooms[key], up = officeOf(key), office = config.rooms[up];
            const mat = lobby.transporters[0];
            assert.strictEqual(mat.targetRoom, lobby.lobby.host, `${key}: the mat is not the first way out`);
            assert.strictEqual(lobby.transporters.length, 2, key);
            assert.strictEqual(office.transporters.length, 1, up);
            const toOffice = lobby.transporters[1], toLobby = office.transporters[0];
            for (const [from, to, t] of [[key, up, toOffice], [up, key, toLobby]]) {
                assert.deepStrictEqual([t.gridX, t.gridY, t.targetRoom, t.targetX, t.targetY, t.hidden], [6, 3, to, 7, 4, true], from);
                const wall = tiles(config.rooms[from], 'Collidables');
                assert.strictEqual(wall[`${t.gridX},${t.gridY - 1}`], 'lobby-lift_0_0', from);
                assert.strictEqual(wall[`${t.gridX - 1},${t.gridY - 1}`], 'lobby-wall_0_0', from);
                world.enter(from, t.gridX - 1, t.gridY + 1);
                assert.ok(world.step('n').bumped, `${from}: the former lift cell must block entry`);
            }
            assert.deepStrictEqual([RM.liftFor(config.rooms, key, up), RM.liftFor(config.rooms, up, key)], ['up', 'down']);
            assert.deepStrictEqual([RM.liftView(config.rooms, key, up), RM.liftView(config.rooms, up, key)], [false, false]);
            // in off the street, and onto the lift threshold: it asks which floor (#452), and takes you up
            const floorsOf = (list) => plain(list).map((f) => [f.room, f.floor, f.here]);
            world.enter(key, mat.gridX, mat.gridY - 1);
            assert.ok(world.reachable().has(`${toOffice.gridX},${toOffice.gridY + 1}`), `${key}: the lift's door ${toOffice.gridX},${toOffice.gridY} cannot be walked to`);
            world.enter(key, toOffice.gridX, toOffice.gridY + 1);
            const ride = world.step('n');
            assert.ok(ride.moved && !ride.transported, key);
            assert.deepStrictEqual(floorsOf(ride.lift), [[up, 2, false], [key, 1, true]], key);
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [key, toOffice.gridX, toOffice.gridY]);
            assert.deepStrictEqual([world.takeLift(1), world.takeLift(3)], [false, false], `${key}: the floor you are on, or none`);
            assert.strictEqual(world.takeLift(2), true, key);
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [up, toOffice.targetX, toOffice.targetY]);
            assert.strictEqual(world.lift(), null, `${up}: the lift stop is not at the lift`);
            assert.strictEqual(world.takeLift(1), false, `${up}: away from a lift`);
            // a key held from the street walks straight north from above the mat into the job's lift: a bump, never the way up,
            // and the lift asks from there too
            world.enter(key, mat.gridX, mat.gridY - 1);
            let r;
            for (let i = 0; i < 20 && !(r = world.step('n')).bumped; i++) assert.ok(!r.transported && !r.lift, `${key}: walking north from the mat left the lobby`);
            assert.ok(r.bumped && r.interaction && r.interaction.kind === 'lift' && r.interaction.group === 'career', `${key}: ${JSON.stringify(r)}`);
            assert.deepStrictEqual(floorsOf(world.lift()), [[up, 2, false], [key, 1, true]], key);
            assert.strictEqual(world.takeLift(2), true, key);
            assert.strictEqual(world.here().room, up, key);
            // the office floor: every chair is got on from a cell you can walk to, and faces its desk
            world.enter(up, toOffice.targetX, toOffice.targetY);
            const reach = world.reachable();
            const chairs = Object.entries(tiles(office, 'Collidables')).filter(([, t]) => t === 'office-chair_0_0').map(([cell]) => cell.split(',').map(Number));
            assert.ok(chairs.length >= 6, up);
            for (const [x, y] of chairs) {
                const from = [[x - 1, y], [x + 1, y], [x, y + 1]].find(([fx, fy]) => reach.has(`${fx},${fy}`) && world.canSit(fx, fy, x, y));
                assert.ok(from, `${up}: the chair at ${x},${y} cannot be sat on`);
                const seat = world.seatAt(x, y);
                assert.ok(seat && seat.kind === 'chair' && seat.pose.face === 'up', `${up}: ${x},${y}`);
            }
            // and down again by the office door, to the lobby cell it names
            world.enter(up, toLobby.gridX, toLobby.gridY + 1);
            assert.ok(reach.has(`${toLobby.gridX},${toLobby.gridY + 1}`), `${up}: ${toLobby.gridX},${toLobby.gridY + 1}`);
            assert.deepStrictEqual(floorsOf(world.step('n').lift), [[up, 2, true], [key, 1, false]], up);
            assert.strictEqual(world.takeLift(1), true, up);
            assert.deepStrictEqual([world.here().room, world.here().x, world.here().y], [key, toLobby.targetX, toLobby.targetY]);
            for (const k of [key, up]) {
                const lint = world.lint(k);
                assert.strictEqual(JSON.stringify([lint.errors, lint.warns]), '[{},{}]', k);
            }
        }
    });

    test('office: a key held through a lift does not ride it back, and on a landscape phone neither room is held with its lifts off screen (#464)', () => {
        const { world, config } = worldWith(false);
        const isExit = (room, x, y) => config.rooms[room].transporters.some((t) => t.gridX === x && t.gridY === y);
        let lifts = 0;
        for (const key of towers(config)) {
            for (const roomKey of [key, officeOf(key)]) {
                const room = config.rooms[roomKey];
                // in off the street above the mat, or out of the lift
                const lobby = config.rooms[key].transporters;
                const arrive = roomKey === key ? [lobby[0].gridX, lobby[0].gridY - 1] : [lobby[1].targetX, lobby[1].targetY];
                world.enter(roomKey, ...arrive);
                const reach = world.reachable();
                for (const t of room.transporters) {
                    const isLift = !room.lobby || t !== room.transporters[0];
                    let entered = 0;
                    for (const [dir, [dx, dy]] of Object.entries(DIRS)) {
                        const from = [t.gridX - dx, t.gridY - dy];
                        if (!reach.has(from.join(',')) || isExit(roomKey, ...from)) continue;
                        entered++;
                        world.enter(t.targetRoom, t.targetX, t.targetY);
                        const r = world.step(dir);
                        assert.ok(!r.transported && !r.lift, `${roomKey} ${t.gridX},${t.gridY} ${dir}: rides straight back`);
                        assert.ok(!isExit(t.targetRoom, t.targetX + dx, t.targetY + dy), `${roomKey} ${t.gridX},${t.gridY} ${dir}`);
                        if (isLift) {
                            assert.ok(!r.moved, `${roomKey} ${t.gridX},${t.gridY} ${dir}: a held key walks on from the lift`);
                            assert.strictEqual(world.interactionAt(t.targetX + dx, t.targetY + dy), null, `${roomKey} ${t.gridX},${t.gridY}: the wall beside the lift says something`);
                            lifts++;
                        }
                    }
                    assert.ok(entered >= 1, `${roomKey} ${t.gridX},${t.gridY} cannot be walked into`);
                }
                // the back wall is in the outline, and the room is too tall for a landscape phone to hold it with its
                // floor's top under the HUD bar (844x390: a view 480 px tall, the bar 34.4 px)
                const ys = room.boundary.map(([, y]) => y);
                if (room.office) assert.strictEqual(Math.min(...ys), 2, `${roomKey}: the back wall is not in the outline`);
                // (a room taller than the view is followed from the top of the map down to the foot of its outline, #481)
                const y1 = Math.max(...ys) * 64;
                const held = RM.heldRows({ y0: Math.min(...ys) * 64, y1 }, 480, 34.4);
                assert.strictEqual(held.y, 0, roomKey);
                assert.strictEqual(held.height, y1, roomKey);
            }
        }
        assert.strictEqual(lifts, 25 * 2);
    });

    test('office: liftFor, floorOf and liftView on made-up rooms - a tower\'s floors are a lift, only a deck has a view (#464)', () => {
        const rooms = {
            Town: {}, LobbyA: { lobby: { host: 'Town' } }, OfficeA: { office: { host: 'Town', lobby: 'LobbyA', floor: 2 } },
            TopA: { office: { host: 'Town', lobby: 'LobbyA', floor: 3 } }, LobbyB: { lobby: { host: 'Town' } },
            Plaza: {}, Deck: { deck: { host: 'Plaza' } },
        };
        assert.deepStrictEqual([RM.liftFor(rooms, 'LobbyA', 'OfficeA'), RM.liftFor(rooms, 'OfficeA', 'LobbyA'), RM.liftFor(rooms, 'OfficeA', 'TopA'), RM.liftFor(rooms, 'TopA', 'OfficeA')],
            ['up', 'down', 'up', 'down']);
        assert.deepStrictEqual([RM.liftFor(rooms, 'LobbyB', 'OfficeA'), RM.liftFor(rooms, 'Town', 'LobbyA'), RM.liftFor(rooms, 'LobbyA', 'Town'), RM.liftFor(rooms, 'LobbyA', 'LobbyA'), RM.liftFor(rooms, 'OfficeA', 'Nowhere')],
            [null, null, null, null, null]);
        assert.deepStrictEqual([RM.liftFor(rooms, 'Plaza', 'Deck'), RM.liftFor(rooms, 'Deck', 'Plaza')], ['up', 'down']);
        assert.deepStrictEqual([RM.floorOf(rooms, 'LobbyA'), RM.floorOf(rooms, 'TopA'), RM.floorOf(rooms, 'Town'), RM.floorOf(rooms, 'Nowhere'), RM.floorOf(null, 'LobbyA')].map((f) => f && { ...f }),
            [{ lobby: 'LobbyA', floor: 1 }, { lobby: 'LobbyA', floor: 3 }, null, null, null]);
        const view = [['Plaza', 'Deck'], ['Deck', 'Plaza'], ['LobbyA', 'OfficeA'], ['OfficeA', 'LobbyA'], ['Town', 'LobbyA']].map(([a, b]) => RM.liftView(rooms, a, b));
        assert.deepStrictEqual(view, [true, true, false, false, false]);
        for (const none of [null, {}]) {
            assert.deepStrictEqual([RM.liftFor(none, 'LobbyA', 'OfficeA'), RM.liftView(none, 'Plaza', 'Deck')], [null, false]);
        }
    });

    test('office: liftStop and liftFloors on made-up rooms - every floor of the tower top first, each on the cell a door names (#452)', () => {
        const configRooms = {
            Town: {}, LobbyA: { lobby: { host: 'Town' } }, OfficeA: { office: { host: 'Town', lobby: 'LobbyA', floor: 2 } },
            TopA: { office: { host: 'Town', lobby: 'LobbyA', floor: 3 } }, Shut: { office: { host: 'Town', lobby: 'LobbyA', floor: 4 } },
            LobbyB: { lobby: { host: 'Town' } }, OfficeB: { office: { host: 'Town', lobby: 'LobbyB', floor: 2 } },
        };
        const door = (targetRoom, targetX, targetY) => ({ gridX: 0, gridY: 0, targetRoom, targetX, targetY });
        const rooms = {
            Town: { transporters: [door('LobbyA', 9, 9), door('LobbyB', 9, 9)] },
            LobbyA: { transporters: [door('Town', 1, 1), door('OfficeA', 2, 2)] },
            OfficeA: { transporters: [door('LobbyA', 1, 4), door('TopA', 3, 3)] },
            TopA: { transporters: [door('OfficeA', 2, 5), door('LobbyA', 1, 6)] },
            Shut: { transporters: [door('LobbyA', 1, 7)] },
            LobbyB: { transporters: [door('OfficeB', 8, 8)] }, OfficeB: { transporters: [door('LobbyB', 7, 7)] },
        };
        const stop = (k) => plain(RM.liftStop(rooms, configRooms, k));
        // the doors from the top floor first: Shut's into the lobby before TopA's or OfficeA's; the town's mat is no lift
        assert.deepStrictEqual([stop('LobbyA'), stop('OfficeA'), stop('TopA'), stop('Shut'), stop('LobbyB')], [{ x: 1, y: 7 }, { x: 2, y: 5 }, { x: 3, y: 3 }, null, { x: 7, y: 7 }]);
        assert.deepStrictEqual([stop('Town'), stop('Nowhere'), plain(RM.liftStop(null, configRooms, 'LobbyA')), plain(RM.liftStop(rooms, null, 'LobbyA'))], [null, null, null, null]);
        const floors = (k) => plain(RM.liftFloors(rooms, configRooms, k)).map((f) => [f.room, f.floor, f.here, f.x, f.y]);
        // a floor no door leads into is left off, unless you are on it; another tower's floors never show
        assert.deepStrictEqual(floors('OfficeA'), [['TopA', 3, false, 3, 3], ['OfficeA', 2, true, 2, 5], ['LobbyA', 1, false, 1, 7]]);
        assert.deepStrictEqual(floors('Shut'), [['Shut', 4, true, null, null], ['TopA', 3, false, 3, 3], ['OfficeA', 2, false, 2, 5], ['LobbyA', 1, false, 1, 7]]);
        assert.deepStrictEqual(floors('LobbyB'), [['OfficeB', 2, false, 8, 8], ['LobbyB', 1, true, 7, 7]]);
        assert.deepStrictEqual([floors('Town'), floors('Nowhere'), plain(RM.liftFloors(null, null, 'LobbyA'))], [[], [], []]);
    });

    test.slow('office: the survey says where a tower\'s lift cannot let out or has nowhere to go (#452)', () => {
        // Osaka's tower by its old key, carried to today's through roomRenames (#487)
        const renames = cfg().roomRenames || {};
        const lobby = renames.LobbyOsaka1 || 'LobbyOsaka1', office = renames.OfficeOsaka1 || 'OfficeOsaka1';
        const lines = (edit) => {
            const { world } = worldWith(false, edit);
            return plain(world.survey().problems).filter((p) => /lift/.test(p.text)).map((p) => `${p.room}: ${p.text}`);
        };
        assert.deepStrictEqual(lines(), []);
        assert.deepStrictEqual(lines((c) => { c.rooms[office].transporters = []; }),
            [`${lobby}: the lift cannot let out here: no lift door on another floor of ${lobby} leads to this room`]);
        // an office floor that is no longer marked: the lobby is a tower of one floor, and no other floor's door leads in
        assert.deepStrictEqual(lines((c) => { delete c.rooms[office].office; }),
            [`${lobby}: the lift cannot let out here: no lift door on another floor of ${lobby} leads to this room`,
                `${lobby}: the tower's lift has no other floor to go to`]);
    });
};
