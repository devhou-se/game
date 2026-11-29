module.exports = ({ test, assert, fs, path, GV2, ctx, game, realConfig, castOn, worldWith }) => {
    test('a dated state that marks an NPC absent carries no placement', () => {
        // tools/blog_to_npc.py PLACEMENT_KEYS: a leftover photo is still preloaded, leftover dialogue reads as a post
        const placementKeys = ['gridX', 'gridY', 'dialogue', 'photo', 'voice', 'drunk', 'posts'];
        const rooms = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8')).rooms;
        const stale = [];
        for (const [key, room] of Object.entries(rooms)) {
            for (const npc of room.npcs || []) {
                for (const [date, st] of Object.entries(npc.states || {})) {
                    if (st.present !== false) continue;
                    const left = placementKeys.filter((k) => k in st);
                    if (left.length) stale.push(`${key} ${npc.name} ${date}: ${left.join(', ')}`);
                }
            }
        }
        assert.deepStrictEqual(stale, []);
    });

    test('a wandering NPC keeps off a doorway: a transporter and the cells beside it', () => {
        const mgr = game('Object.create(NPCManager.prototype)');
        const steps = [];
        const npc = { gridX: 4, gridY: 6, isMoving: false, startMovement: (dx, dy) => steps.push(`${dx},${dy}`) };
        const room = { npcs: [npc], transporters: [{ gridX: 5, gridY: 5 }] };   // a door at 5,5: 5,6 is in front of it
        mgr.scene = { dialogueManager: { isVisible: () => false },
            roomManager: { currentRoom: 'Market', rooms: { Market: room } } };
        assert.deepStrictEqual([[5, 5], [5, 6], [4, 5], [6, 5], [5, 4], [4, 6], [6, 6], [5, 7]].map(c => mgr.atDoorway(...c)),
            [true, true, true, true, true, false, false, false]);
        const roll = (direction) => { ctx.Phaser = { Math: { Between: () => direction } }; mgr.handleWander(); };
        try {
            roll(2);   // right, onto 5,6
            assert.deepStrictEqual(steps, [], 'stepped in front of the door');
            [1, 3, 4].forEach(roll);   // left, up (4,5 is beside the door), down
            assert.deepStrictEqual(steps, ['-1,0', '0,1']);
            room.transporters = [];
            roll(2);
            assert.deepStrictEqual(steps, ['-1,0', '0,1', '1,0'], 'no door, no restriction');
        } finally {
            delete ctx.Phaser;
        }
    });

    test('NPCManager.wanderBox and doorway: the two rules the game and play.js check share (#465)', () => {
        const NPCManager = game('NPCManager');
        const wanderBox = (...args) => ({ ...NPCManager.wanderBox(...args) });   // an object of this realm, for deepStrictEqual
        const plain = { minGridX: 8, maxGridX: 12, minGridY: 3, maxGridY: 7 };
        assert.deepStrictEqual(wanderBox(10, 5, 2), plain);
        assert.deepStrictEqual(wanderBox(10, 5, 2, { x: 0, y: 0, w: 100, h: 100 }), plain, 'a district round it all cuts nothing');
        assert.deepStrictEqual(wanderBox(10, 5, 2, { x: 9, y: 0, w: 100, h: 100 }), { ...plain, minGridX: 9 }, 'west edge');
        assert.deepStrictEqual(wanderBox(10, 5, 2, { x: 0, y: 0, w: 12, h: 100 }), { ...plain, maxGridX: 11 }, 'east edge');
        assert.deepStrictEqual(wanderBox(10, 5, 2, { x: 0, y: 4, w: 100, h: 100 }), { ...plain, minGridY: 4 }, 'north edge');
        assert.deepStrictEqual(wanderBox(10, 5, 2, { x: 0, y: 0, w: 100, h: 6 }), { ...plain, maxGridY: 5 }, 'south edge');
        const doors = [{ gridX: 5, gridY: 5 }];
        assert.deepStrictEqual([[5, 5], [5, 6], [4, 5], [6, 6], [5, 7]].map(c => NPCManager.doorway(doors, ...c)), [true, true, true, false, false]);
        assert.strictEqual(NPCManager.doorway(undefined, 5, 5), false, 'a room without transporters has no doorway');
    });

    test('spawnNPC gives the Character its wander box, cut down to a district when `within` is given (#465)', () => {
        const made = [];
        ctx.Character = class { constructor(scene, x, y, key, config) { made.push(config); } };
        const mgr = game(`new NPCManager({ config: { game: { npcWanderRadius: 2 } }, GRID_SIZE: 64, WORLD_WIDTH: 1024, MOVE_DURATION: 200,
            add: { text: () => ({ setOrigin() {}, setDepth() {}, setResolution() {} }) } })`);
        try {
            mgr.spawnNPC(10, 5, 'bailey_front', 'Bailey');
            mgr.spawnNPC(10, 5, 'bailey_front', 'Bailey', { within: { x: 9, y: 4, w: 3, h: 100 } });
            const box = (c) => [c.minGridX, c.maxGridX, c.minGridY, c.maxGridY];
            assert.deepStrictEqual(box(made[0]), [8, 12, 3, 7]);
            assert.deepStrictEqual(box(made[1]), [9, 11, 4, 7]);
            assert.strictEqual(made[1].name, 'Bailey');
            // a townsperson is marked as one (#467); anyone else is not
            const npc = (o) => { const n = mgr.spawnNPC(10, 5, 'bailey_front', 'Bailey', o); return n.local; };
            assert.strictEqual(npc({ local: true }), true);
            assert.strictEqual(npc({}), false);
        } finally {
            delete ctx.Character;
        }
    });

    test('base NPCs are trip-scoped: devhouse 3 stands in Sapporo then Asahikawa, and nowhere in 2025 (#131)', () => {
        const config = realConfig();
        const seven = ['Bailey', 'Damian', 'Dylan', 'Julia', 'Khoi', 'Sam', 'Xander'];
        for (const d of ['2027-02-18', '2027-02-20', '2027-02-24']) {
            assert.deepStrictEqual(castOn(config, d), seven.map(n => `Sapporo/${n}`), d);
        }
        for (const d of ['2027-02-25', '2027-02-26', '2027-02-28', '2027-03-15']) {
            assert.deepStrictEqual(castOn(config, d), seven.map(n => `Asahikawa/${n}`), d);
        }
        const days = [...game('contentChangeDates')(config)].filter(d => d < '2027').sort();
        assert.ok(days.length > 20);
        for (const d of days.concat('2025-09-01', '2026-11-25', '2027-01-18')) {
            const cast = castOn(config, d);
            assert.ok(!cast.some(c => /\/(Khoi|Sam|Xander)$/.test(c)), `${d}: ${cast}`);
            assert.ok(cast.some(c => /\/(Bailey|Damian|Dylan|Julia)$/.test(c)), `${d}: devhouse 2 is there`);
        }
        // the 30 days before devhouse 3 are its lead-in: devhouse 2 is history and nobody stands at the base yet
        for (const d of ['2027-01-19', '2027-02-04', '2027-02-10', '2027-02-17']) assert.deepStrictEqual(castOn(config, d), [], d);
        // the base lines are neutral: nobody is still waiting for a trip they are on
        const resolveNpc = game('resolveNpc'), trips = game('Trips.of')(config), isCast = game('Trips.isCast');
        for (const room of ['Sapporo', 'Asahikawa']) {
            for (const raw of config.rooms[room].npcs) {
                if (!isCast(raw)) continue;
                const npc = resolveNpc(raw, room === 'Sapporo' ? '2027-02-20' : '2027-02-26', trips);
                assert.ok(npc && npc.dialogue.length >= 2, `${room}/${raw.name} has lines`);
                assert.ok(!/can't wait|looking forward to devhouse/i.test(npc.dialogue.join(' ')), `${room}/${raw.name}: ${npc.dialogue}`);
            }
        }
        // James is the default player sprite, never a member; the credits are left alone
        for (const t of trips) assert.ok(!t.members.includes('james'), t.id);
        assert.ok(config.credits.includes('Audio: Gloria') && config.credits.includes('Slacker: Yashuk'));
    });

    test('a staff NPC is not the cast: out of the intro, the Map dots and the start, on every date (#492)', () => {
        const isCast = game('Trips.isCast'), spawns = game('Trips.spawns');
        assert.deepStrictEqual([{}, { staff: true }, { drinkingGameOpponent: true }, null].map(n => isCast(n)), [true, false, false, false]);
        const sam = { sprite: 'sam_front' }, clerk = { sprite: 'sam_front', staff: true };
        const damian = { sprite: 'damian_front', drinkingGameOpponent: true }, bailey = { sprite: 'bailey_front', drinkingGameOpponent: true };
        assert.deepStrictEqual([
            spawns(null, 'james', 'damian'), spawns(sam, 'sam', 'damian'), spawns(sam, 'james', 'damian'), spawns(clerk, 'sam', 'damian'),
            spawns(damian, 'james', 'damian'), spawns(bailey, 'james', 'damian'), spawns(damian, 'damian', 'bailey'), spawns(bailey, 'damian', 'bailey'),
        ], [false, false, true, true, true, false, false, true]);

        // the ticket's case: Sam's sprite at the desk of every tower lobby, with no trip
        const config = realConfig();   // shared: copied, not changed
        const lobbies = Object.keys(config.rooms).filter(k => k.startsWith('Lobby'));
        assert.ok(lobbies.length > 0);
        const receptionist = { name: 'Receptionist', sprite: 'sam_front', gridX: 1, gridY: 1, gridOffsetX: 0, gridOffsetY: 0,
            dialogue: ['Welcome.', 'The lift is at the back.'], stationary: true, staff: true };
        const withDesk = (npc) => {
            const rooms = { ...config.rooms };
            for (const key of lobbies) rooms[key] = { ...rooms[key], npcs: [...(rooms[key].npcs || []), npc] };
            return { ...config, rooms };
        };
        const staffed = withDesk(receptionist);
        const resolveNpc = game('resolveNpc'), trips = game('Trips.of')(config);
        const membersByRoom = game('Trips.membersByRoom'), startFor = game('Trips.startFor');
        for (const d of ['2025-11-11', '2027-02-10', '2027-02-20', '2027-02-26']) {
            for (const played of [undefined, 'sam']) {
                const same = (f) => assert.strictEqual(JSON.stringify(f(staffed)), JSON.stringify(f(config)), `${d} as ${played}`);
                same(c => membersByRoom(c, d, { played }));
                same(c => startFor(c, d, { played }));
            }
            assert.deepStrictEqual(castOn(staffed, d), castOn(config, d), d);
            const npc = resolveNpc(receptionist, d, trips);
            assert.ok(npc && npc.name === 'Receptionist' && npc.staff, `${d}: the receptionist is at the desk`);
        }
        const unflagged = withDesk({ ...receptionist, staff: false });
        assert.notStrictEqual(JSON.stringify(membersByRoom(unflagged, '2027-02-20', {})), JSON.stringify(membersByRoom(config, '2027-02-20', {})),
            'without the flag the receptionist is taken for Sam');

        // the shipped data: staff carry no dated states
        for (const [key, room] of Object.entries(config.rooms)) {
            for (const npc of room.npcs || []) {
                assert.ok(!npc.staff || !npc.states, `${key}/${npc.name}: a staff NPC's dated state would count as a blog day`);
            }
        }
    });

    test('play.js meets a staff NPC whoever it plays as, and still never its own cast NPC (#492)', () => {
        let lobby = null;
        const { world, config } = worldWith(false, (config) => {
            lobby = Object.keys(config.rooms).find(k => k.startsWith('Lobby'));
            assert.deepStrictEqual((config.rooms[lobby].npcs || []).map(n => [n.name, n.staff]), [['Receptionist', true]], `${lobby} has its receptionist (#468)`);
            const base = { sprite: 'sam_front', gridOffsetX: 0, gridOffsetY: 0, dialogue: ['Welcome.', 'The lift is at the back.'], stationary: true };
            config.rooms[lobby].npcs = [
                { ...base, name: 'Receptionist', gridX: 1, gridY: 1, staff: true },
                { ...base, name: 'Sam', gridX: 2, gridY: 1 },
            ];
        });
        assert.ok(config.rooms[lobby].npcs.length === 2);
        world.as = 'sam';
        assert.deepStrictEqual([...world.npcsIn(lobby)].map(n => n.name), ['Receptionist']);
        world.as = 'james';
        assert.deepStrictEqual([...world.npcsIn(lobby)].map(n => n.name), ['Receptionist', 'Sam']);
    });

    test('a post inside a trip still moves its author, and history from another trip or stay does not apply', () => {
        const resolveNpc = game('resolveNpc');
        const trips = game('Trips.of')({ trips: [
            { id: 'a', start: '2030-01-01', end: '2030-01-10', members: ['kim'] },
            { id: 'b', start: '2031-01-01', end: '2031-01-10', members: ['kim'],
                stays: [{ from: '2031-01-01', room: 'North' }, { from: '2031-01-06', room: 'South' }] },
        ] });
        const north = { name: 'Kim', sprite: 'kim_front', gridX: 1, gridY: 1, dialogue: ['base north'], trip: 'b', stay: 'North',
            states: { '2031-01-03': { present: true, gridX: 5, gridY: 5, dialogue: ['posted'] } } };
        const south = { name: 'Kim', sprite: 'kim_front', gridX: 2, gridY: 2, dialogue: ['base south'], trip: 'b', stay: 'South',
            states: { '2031-01-03': { present: false } } };
        const old = { name: 'Kim', sprite: 'kim_front', gridX: 9, gridY: 9, dialogue: ['base a'], trip: 'a',
            states: { '2030-01-04': { gridX: 8, dialogue: ['a post'] }, '2031-01-08': { present: true, gridX: 7, dialogue: ['back at a'] } } };
        const hidden = { name: 'Kim', sprite: 'kim_front', gridX: 3, gridY: 3, dialogue: [], present: false,
            states: { '2030-01-05': { present: true, dialogue: ['a hop'] } } };
        const at = (npc, d) => { const r = resolveNpc(npc, d, trips); return r && `${r.gridX},${r.gridY} ${r.dialogue[0]}`; };
        // trip a, and the gap after it: its own base and posts
        assert.strictEqual(at(old, '2030-01-02'), '9,9 base a');
        assert.strictEqual(at(old, '2030-06-01'), '8,9 a post');
        assert.strictEqual(at(hidden, '2030-01-06'), '3,3 a hop');
        assert.strictEqual(at(north, '2030-01-06'), null);
        // trip b before the post: base in the north, nothing of trip a
        assert.strictEqual(at(north, '2031-01-02'), '1,1 base north');
        assert.strictEqual(at(south, '2031-01-02'), null);
        assert.strictEqual(at(old, '2031-01-02'), null);
        assert.strictEqual(at(hidden, '2031-01-02'), null);
        // the post moves them, until the group moves base
        assert.strictEqual(at(north, '2031-01-04'), '5,5 posted');
        assert.strictEqual(at(north, '2031-01-06'), null);
        assert.strictEqual(at(south, '2031-01-06'), '2,2 base south');
        // a post from somewhere else entirely — even another trip's room — still places them
        assert.strictEqual(at(old, '2031-01-08'), '7,9 back at a');
        // with no trips configured nothing is scoped
        assert.strictEqual(resolveNpc(old, '2031-01-02', []).gridX, 8);
        assert.strictEqual(resolveNpc(north, '2030-01-06', []).gridX, 1);
    });
};
