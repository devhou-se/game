// The people who are not the cast (issue #540): staff and townsfolk. They talk through the toast, have
// no name label and fade no scenery (src/systems/NPCManager.js, src/systems/Occlusion.js); a staff NPC
// who tends a counter or desk answers for it (`tends`); tools/world-model.js judges them by what they tend.
module.exports = ({ test, assert, fs, path, vm, GV2, ctx, game, load, realConfig, worldWith, require }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));   // out of the vm's realm
    const src = (f) => fs.readFileSync(path.join(GV2, 'src', f), 'utf8');
    // src/ShrineVisit.js (the held-bump rule) and src/systems/Seating.js (FACE) are not in the runner's list
    const ready = () => {
        if (!game('typeof ShrineVisit !== "undefined"')) vm.runInContext(src('ShrineVisit.js'), ctx, { filename: 'ShrineVisit.js' });
        if (!game('typeof Seating !== "undefined"')) vm.runInContext(src('systems/Seating.js'), ctx, { filename: 'Seating.js' });
        return game('NPCManager');
    };

    // A scene to spawn and bump people in: one room 'R'; `at` (x, y, group) is the room's interactions
    const sceneWith = (at) => {
        const toasts = [], shown = [], texts = [];
        const scene = {
            config: { game: { npcWanderRadius: 2 } }, GRID_SIZE: 64, WORLD_WIDTH: 1024, MOVE_DURATION: 200,
            add: { text: (x, y, t) => { texts.push(t); return { setOrigin() {}, setDepth() {}, setResolution() {} }; } },
            time: { now: 1000 },
            player: { gridX: 4, gridY: 5, facingX: 1, facingY: 0 },
            shop: { toast: (m) => toasts.push(m) },
            dialogueManager: { isVisible: () => false, show: (n) => shown.push(n.name) },
            roomManager: { currentRoom: 'R', rooms: { R: { npcs: [], transporters: [] } }, interactionAt: at || (() => null) },
        };
        return { scene, toasts, shown, texts };
    };
    // a Character with nothing behind it: where it is, which way it faces, what it was asked to do
    const people = () => {
        ctx.Character = class {
            constructor(scene, x, y, key, config) {
                Object.assign(this, { scene, gridX: x, gridY: y, key, config, name: config.name, facingX: 0, facingY: 0, isMoving: false, steps: [] });
            }
            face(dx, dy) { this.facingX = dx; this.facingY = dy; }
            startMovement(dx, dy, pace) { this.steps.push([dx, dy, pace]); }
        };
    };
    const spawn = (mgr, x, y, name, options) => {
        const npc = mgr.spawnNPC(x, y, 'bailey_front', name, options);
        mgr.scene.roomManager.rooms.R.npcs.push(npc);
        return npc;
    };

    test('NPCManager.isExtra, line and tends: not the cast, a line in quotes round again, one fixture (#540)', () => {
        const NPCManager = ready();
        assert.strictEqual(NPCManager.isExtra({ staff: true }), true);
        assert.strictEqual(NPCManager.isExtra({ local: true }), true);
        assert.strictEqual(NPCManager.isExtra({ name: 'Bailey' }), false);
        assert.strictEqual(NPCManager.isExtra(null), false);
        assert.deepStrictEqual(plain(NPCManager.line(['One.', 'Two.'], 0)), { text: '"One."', next: 1 });
        assert.deepStrictEqual(plain(NPCManager.line(['One.', 'Two.'], 1)), { text: '"Two."', next: 0 });
        assert.deepStrictEqual(plain(NPCManager.line(['One.'], 0)), { text: '"One."', next: 0 });
        const desk = { group: 'career', kind: 'desk' };
        assert.strictEqual(NPCManager.tends(desk, { group: 'career', kind: 'desk', x: 9 }), true);
        assert.strictEqual(NPCManager.tends(desk, { group: 'career', kind: 'lift' }), false);
        assert.strictEqual(NPCManager.tends(desk, { group: 'shop', kind: 'desk' }), false);
        assert.strictEqual(NPCManager.tends(null, desk), false);
        assert.strictEqual(NPCManager.tends(desk, null), false);
    });

    test('a bump on a townsperson is one line in the toast, not the panel; the cast still open it (#540)', () => {
        ready();
        people();
        try {
            const { scene, toasts, shown } = sceneWith();
            const mgr = game('(s) => new NPCManager(s)')(scene);
            const cast = spawn(mgr, 5, 3, 'Bailey', { dialogue: ['Hi!'] });
            const local = spawn(mgr, 5, 5, 'Angler', { dialogue: ['line 1', 'line 2'], local: true });
            assert.strictEqual(mgr.checkInteraction(5, 3), null, 'the cast: the bump is spent');
            assert.deepStrictEqual([shown, toasts], [['Bailey'], []]);
            assert.strictEqual(mgr.checkInteraction(5, 5), null, 'a townsperson: the bump is spent');
            assert.deepStrictEqual([shown, toasts], [['Bailey'], ['"line 1"']]);
            assert.deepStrictEqual([local.facingX, local.facingY], [-1, 0], 'they turn to the player');
            assert.strictEqual(local.restUntil, 1000 + game('Shop.toastMs')('"line 1"'), 'and stop wandering while it is up');
            // the key still held: the same bump, nothing more said
            mgr.hold({ x: 1, y: 0 });
            mgr.checkInteraction(5, 5);
            assert.deepStrictEqual(toasts, ['"line 1"']);
            // let go and bumped again: the next line, then round again
            mgr.hold({ x: 0, y: 0 });
            mgr.checkInteraction(5, 5);
            mgr.hold({ x: 0, y: 0 });
            mgr.checkInteraction(5, 5);
            assert.deepStrictEqual(toasts, ['"line 1"', '"line 2"', '"line 1"']);
            // nobody there: the cell is handed on to the rest of the bump table
            assert.deepStrictEqual(plain(mgr.checkInteraction(7, 7)), { x: 7, y: 7 });
            // a stationary townsperson is not turned
            const still = spawn(mgr, 6, 9, 'Reader', { dialogue: ['Shh.'], local: true, stationary: true });
            mgr.hold({ x: 0, y: 0 });
            mgr.checkInteraction(6, 9);
            assert.deepStrictEqual([still.facingX, still.facingY], [0, 0]);
            // while saying it, a wanderer does not wander
            ctx.Phaser = { Math: { Between: () => 2 } };
            mgr.handleWander();
            assert.deepStrictEqual(local.steps, [], 'wandered off mid-sentence');
            scene.time.now = 1e9;
            mgr.handleWander();
            assert.deepStrictEqual(plain(local.steps), [[1, 0, null]]);
        } finally {
            delete ctx.Character;
            delete ctx.Phaser;
        }
    });

    test('spawnNPC labels the cast only: staff and townsfolk have no name label (#540)', () => {
        ready();
        people();
        try {
            const { scene, texts } = sceneWith();
            const mgr = game('(s) => new NPCManager(s)')(scene);
            assert.ok(spawn(mgr, 1, 1, 'Bailey', {}).nameLabel);
            assert.strictEqual(spawn(mgr, 2, 1, 'Clerk', { staff: true }).nameLabel, null);
            assert.strictEqual(spawn(mgr, 3, 1, 'Angler', { local: true }).nameLabel, null);
            assert.deepStrictEqual(texts, ['Bailey']);
        } finally {
            delete ctx.Character;
        }
    });

    test('a staff NPC tends a fixture: a bump on them or on any cell of it is their line and it (#540)', () => {
        ready();
        people();
        try {
            // a desk over 3..5,6 and a lift at 1,6 (both career), a flavour line on the desk's first cell too
            const desk = { group: 'career', kind: 'desk', x: 3, y: 6, w: 3, h: 1 };
            const lift = { group: 'career', kind: 'lift', x: 1, y: 6, w: 1, h: 1 };
            const sign = { group: 'flavour', kind: 'sign', x: 3, y: 6, w: 1, h: 1 };
            const at = (x, y, group) => [sign, desk, lift].find(i => (!group || i.group === group) &&
                x >= i.x && x < i.x + i.w && y >= i.y && y < i.y + i.h) || null;
            const { scene, toasts } = sceneWith(at);
            const mgr = game('(s) => new NPCManager(s)')(scene);
            const recept = spawn(mgr, 4, 5, 'Receptionist', { dialogue: ['Welcome.', 'Pick one.'], staff: true, stationary: true, tends: { x: 3, y: 6 } });
            assert.strictEqual(mgr.served(recept), desk, 'asked by group, not the first thing on the cell');
            // bumped themselves: they speak, and the bump goes on to the desk
            assert.deepStrictEqual(plain(mgr.checkInteraction(4, 5)), { x: 3, y: 6 });
            assert.deepStrictEqual(toasts, ['"Welcome."']);
            // another cell of the desk: they speak, the cell goes on as it is
            mgr.hold({ x: 0, y: 0 });
            assert.deepStrictEqual(plain(mgr.checkInteraction(5, 6)), { x: 5, y: 6 });
            assert.deepStrictEqual(toasts, ['"Welcome."', '"Pick one."']);
            assert.strictEqual(mgr.tending(5, 6), recept);
            // the lift beside it is not theirs
            mgr.hold({ x: 0, y: 0 });
            assert.deepStrictEqual(plain(mgr.checkInteraction(1, 6)), { x: 1, y: 6 });
            assert.strictEqual(mgr.tending(1, 6), null);
            assert.strictEqual(toasts.length, 2);
        } finally {
            delete ctx.Character;
        }
    });

    test('Career.check judges a held key by the cell bumped: the receptionist from the side opens the desk once (#540)', () => {
        ready();
        if (!game('typeof DesignerLayout !== "undefined"')) vm.runInContext(src('DesignerLayout.js'), ctx, { filename: 'DesignerLayout.js' });
        const career = game('Object.create(Career.prototype)');
        let opened = 0;
        Object.assign(career, {
            state: null, bump: null, isActive() { return !!this.state; }, read() {}, render() { opened++; },
            scene: { roomManager: { isTransitioning: false, interactionAt: (x, y, g) => (g === 'career' && x === 4 && y === 6 ? { group: 'career', kind: 'desk' } : null) },
                dialogueManager: { isVisible: () => false }, shop: { isVisible: () => false, career: null },
                player: { gridX: 3, gridY: 5 } },
        });
        // the receptionist stands at 4,5 behind the desk at 4,6; the player, west of them, holds right
        assert.strictEqual(career.check(4, 6, { x: 4, y: 5 }), true);
        assert.strictEqual(opened, 1);
        career.state = null;     // the choice closed, the key still down
        career.hold({ x: 1, y: 0 });
        assert.ok(career.bump, 'the key held toward the receptionist is still that bump');
        career.check(4, 6, { x: 4, y: 5 });
        assert.strictEqual(opened, 1, 'opened again with the key never let go');
        career.hold({ x: 0, y: 0 });
        career.check(4, 6, { x: 4, y: 5 });
        assert.strictEqual(opened, 2);
    });

    test('GameScene.checkNPCInteraction stops at a townsperson and goes on with a tended cell (#540)', () => {
        const scene = src('GameScene.js');
        const body = scene.slice(scene.indexOf('    checkNPCInteraction(targetGridX, targetGridY) {'), scene.indexOf('    checkTransporter() {'));
        ctx.__check = body.replace('checkNPCInteraction(targetGridX, targetGridY) {', 'function (targetGridX, targetGridY) {');
        const check = vm.runInContext('(' + ctx.__check + ')', ctx);
        delete ctx.__check;
        const asked = [];
        const stub = {
            dialogueManager: { isVisible: () => false },
            tramRide: { check: (x, y) => { asked.push(`tram ${x},${y}`); return false; } },
            career: { check: (x, y, b) => asked.push(`career ${x},${y} from ${b.x},${b.y}`) },
            shop: { isVisible: () => false, checkShopInteraction: (x, y) => asked.push(`shop ${x},${y}`), toastText: () => null },
            roomManager: { interactionAt: () => null },
            npcManager: { checkInteraction: () => null },
        };
        check.call(stub, 5, 5);
        assert.deepStrictEqual(asked, [], 'a townsperson on a tram stop was talked to and the tram boarded');
        stub.npcManager.checkInteraction = () => ({ x: 4, y: 6 });
        check.call(stub, 4, 5);
        assert.deepStrictEqual(asked, ['tram 4,6', 'shop 4,6', 'career 4,6 from 4,5']);
    });

    test('Occlusion fades scenery for the player and the cast, not for staff or townsfolk (#540)', () => {
        const { run } = worldWith(false);
        const Occlusion = run('Occlusion');
        assert.deepStrictEqual([{}, { staff: true }, { local: true }].map(n => Occlusion.fadesFor(n)), [true, false, false]);
        const occ = Object.create(Occlusion.prototype);
        const sprite = { visible: true, x: 100, y: 100 };
        const npcs = [{ name: 'Bailey', sprite, nameLabel: 'b' }, { name: 'Clerk', staff: true, sprite }, { name: 'Angler', local: true, sprite }];
        occ.scene = { GRID_SIZE: 64, player: null, cameras: { main: { worldView: { x: 0, y: 0, right: 1000, bottom: 1000 } } },
            roomManager: { currentRoom: 'R', rooms: { R: { npcs } } } };
        assert.deepStrictEqual(plain(occ.characters().map(([c]) => c.name)), ['Bailey']);
    });

    // A made-up room from a picture (as wanderers.test.js): '#' a wall, '.' floor, 'V' a vending machine
    // on a collider, 'T' a transporter. NPCs are [name, x, y, extra].
    const DAY = '2031-01-02';
    const roomFrom = (rows, npcs) => {
        const walls = {}, transporters = [];
        let first = null;
        rows.forEach((row, y) => [...row].forEach((c, x) => {
            if (c === '#') walls[x + ',' + y] = 'wall';
            if (c === 'V') walls[x + ',' + y] = 'white-vending-machine';
            if (c === 'T') transporters.push({ gridX: x, gridY: y });
            if (c === '.' && !first) first = [x, y];
        }));
        for (const t of transporters) Object.assign(t, { targetRoom: 'Yard', targetX: first[0], targetY: first[1] });
        const config = {
            game: { gridSize: 64, worldWidth: 64 * rows[0].length, worldHeight: 64 * rows.length, npcWanderRadius: 2 },
            player: { startRoom: 'Yard', startX: first[0], startY: first[1], sprite: 'james_front' },
            rooms: { Yard: { name: 'Yard', objects: [], transporters, layers: [{ name: 'walls', z: 1, collision: true, tiles: walls }],
                npcs: npcs.map(([name, gridX, gridY, extra]) => Object.assign({ name, sprite: 'bailey_front', gridX, gridY, dialogue: ['hi'] }, extra)) } },
        };
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');   // once: other tests load it too
        return new (game('WorldModel'))(config, { exists: () => true, sizeOf: () => [1, 1] }, { date: DAY });
    };
    const surveyed = (rows, npcs) => plain(roomFrom(rows, npcs).survey([DAY]).problems.filter(p => p.date).map(p => p.text));

    test('play.js judges a tending staff NPC by what it tends: behind a counter is fine, tending nothing is not (#540)', () => {
        const shop = [
            '#####',
            '#V#V#',
            '#...#',
            '#.T.#',
        ];
        const staff = { staff: true, stationary: true };
        // behind the machine at 1,1, on the wall: it is bumped from 1,2
        assert.deepStrictEqual(surveyed(shop, [['Clerk', 1, 0, Object.assign({ tends: [1, 1] }, staff)]]), []);
        // without `tends`, the same cell is a problem
        assert.deepStrictEqual(surveyed(shop, [['Clerk', 1, 0, staff]]), [`Clerk stands on a collider (${DAY})`]);
        assert.deepStrictEqual(surveyed(shop, [['Clerk', 1, 0, Object.assign({ tends: [2, 2] }, staff)]]), [`Clerk tends nothing at 2,2 (${DAY})`]);
        const shut = [
            '#####',
            '#V###',
            '#####',
            '#.T.#',
        ];
        assert.deepStrictEqual(surveyed(shut, [['Clerk', 1, 0, Object.assign({ tends: [1, 1] }, staff)]]), [`Clerk tends a vending nobody can reach (${DAY})`]);
        // the terminal's bump: the clerk serves the machine, and the machine is theirs
        const w = roomFrom(shop, [['Clerk', 1, 0, Object.assign({ tends: [1, 1] }, staff)]]);
        w.enter('Yard', 1, 2);
        const them = w.interactionAt(1, 0), it = w.interactionAt(3, 1);
        assert.deepStrictEqual([them.kind, them.serves.kind, it.kind, it.staff.name], ['npc', 'vending', 'vending', 'Clerk']);
        assert.ok(w.describe(it).startsWith('Clerk says a line; opens the '), w.describe(it));
        assert.ok(w.describe(them).startsWith('Clerk says:\n  "hi"\n  and opens the '), w.describe(them));
    });

    test('shipped staff who tend: staff and standing still, a till or a desk on the cell, one in every lobby (#540)', () => {
        const config = realConfig();
        let lobbies = 0;
        for (const [key, room] of Object.entries(config.rooms)) {
            for (const n of room.npcs || []) {
                if (!n.tends) continue;
                assert.ok(n.staff && n.stationary, `${key} ${n.name}: tends and is not standing staff`);
                assert.ok(Array.isArray(n.tends) && n.tends.length === 2 && n.tends.every(Number.isInteger), `${key} ${n.name}: ${JSON.stringify(n.tends)}`);
            }
            if (!/^Lobby/.test(key)) continue;
            lobbies++;
            const staff = room.npcs.filter(n => n.staff);
            assert.strictEqual(staff.length, 1, key);
            assert.ok(staff[0].tends, `${key}: the receptionist tends nothing`);
        }
        assert.ok(lobbies >= 20, `${lobbies} lobbies`);
        // what they tend is a till or the desk, in the world as the terminal sees it
        const { world } = worldWith(false);
        const bad = [];
        for (const [key, room] of Object.entries(config.rooms)) {
            if (!(room.npcs || []).some(n => n.tends)) continue;
            world.enter(key, room.transporters[0].gridX, room.transporters[0].gridY);
            for (const n of world.room.npcs.filter(n => n.tends)) {
                const own = world.served(n);
                if (!own || !(own.group === 'shop' || (own.group === 'career' && own.kind === 'desk'))) bad.push(`${key} ${n.name}`);
            }
        }
        assert.deepStrictEqual(bad, []);
    });

    test('NPCManager.walkStep and routeBox: a step at a time to the end it heads for, the line its box (#540)', () => {
        const NPCManager = ready();
        const route = { from: [4, 6], to: [8, 6] };
        assert.deepStrictEqual(plain(NPCManager.walkStep([4, 6], route, 'to')), { dx: 1, dy: 0 });
        assert.deepStrictEqual(plain(NPCManager.walkStep([8, 6], route, 'to')), { arrived: true });
        assert.deepStrictEqual(plain(NPCManager.walkStep([8, 6], route, 'from')), { dx: -1, dy: 0 });
        const up = { from: [3, 9], to: [3, 5] };
        assert.deepStrictEqual(plain(NPCManager.walkStep([3, 9], up, 'to')), { dx: 0, dy: -1 });
        assert.deepStrictEqual(plain(NPCManager.walkStep([3, 6], up, 'from')), { dx: 0, dy: 1 });
        assert.deepStrictEqual(plain(NPCManager.routeBox([3, 9], [3, 5])), { minGridX: 3, maxGridX: 3, minGridY: 5, maxGridY: 9 });
        assert.deepStrictEqual(plain(NPCManager.routeBox([4, 6], [8, 6])), { minGridX: 4, maxGridX: 8, minGridY: 6, maxGridY: 6 });
        assert.strictEqual(NPCManager.REST_MS, 2500);
    });

    test('a routine: one who stands faces their way and is not turned by a bump; a walker walks its line and back (#540)', () => {
        const NPCManager = ready();
        people();
        try {
            const { scene, toasts } = sceneWith();
            const mgr = game('(s) => new NPCManager(s)')(scene);
            const snapper = spawn(mgr, 5, 5, 'Snapper', { dialogue: ['Look.'], local: true, routine: { kind: 'stand', face: 'up' } });
            assert.deepStrictEqual([snapper.facingX, snapper.facingY], [0, -1]);
            mgr.checkInteraction(5, 5);
            assert.deepStrictEqual([toasts, snapper.facingX, snapper.facingY], [['"Look."'], 0, -1], 'turned from what they look at');
            ctx.Phaser = { Math: { Between: () => 2 } };
            scene.time.now = 1e9;
            mgr.handleWander();
            assert.deepStrictEqual(snapper.steps, [], 'a routine does not wander');
            delete ctx.Phaser;
            // a walker from 2,8 to 5,8: its box is the line, it walks, rests at the end and comes back
            const runner = spawn(mgr, 2, 8, 'Runner', { dialogue: ['Hi.'], local: true, routine: { kind: 'walk', to: [5, 8], pace: 1.5 } });
            const box = runner.config;
            assert.deepStrictEqual([box.minGridX, box.maxGridX, box.minGridY, box.maxGridY], [2, 5, 8, 8]);
            let open = true;
            // a step that is taken is a move until the next frame, when its tween is done; a refused one is none
            runner.startMovement = function (dx, dy, pace) { this.steps.push([dx, dy, pace]); if (open) { this.gridX += dx; this.gridY += dy; this.isMoving = true; } };
            const tick = () => { runner.isMoving = false; mgr.update(); };
            for (let i = 0; i < 3; i++) tick();
            assert.deepStrictEqual(plain(runner.steps), [[1, 0, 1.5], [1, 0, 1.5], [1, 0, 1.5]]);
            assert.deepStrictEqual([runner.gridX, runner.toward], [5, 'to']);
            tick();
            assert.deepStrictEqual([runner.toward, runner.restUntil, runner.facingX], ['from', scene.time.now + NPCManager.REST_MS, -1], 'turned round to rest');
            tick();
            assert.strictEqual(runner.steps.length, 3, 'walked on while resting');
            scene.time.now += NPCManager.REST_MS;
            tick();
            assert.deepStrictEqual([runner.gridX, plain(runner.steps.pop())], [4, [-1, 0, 1.5]]);
            // somebody in the way: it waits half a second each time, and the third time it turns back
            open = false;
            for (let i = 0; i < 3; i++) {
                tick();
                assert.strictEqual(runner.restUntil, scene.time.now + 500);
                scene.time.now += 500;
            }
            assert.deepStrictEqual([runner.gridX, runner.toward, runner.blocked], [4, 'to', 0]);
            // a walker who is talked to turns to the player and waits out the line
            mgr.hold({ x: 0, y: 0 });
            mgr.checkInteraction(4, 8);
            assert.deepStrictEqual([runner.facingX, runner.facingY, runner.restUntil], [-1, 0, scene.time.now + game('Shop.toastMs')('"Hi."')]);
        } finally {
            delete ctx.Character;
            delete ctx.Phaser;
        }
    });

    test('play.js judges a routine by its spot or its line: a stand in a doorway, a walk through a wall or a door (#540)', () => {
        const yard = [
            '###T#####',
            '.........',
            '.........',
            '....#....',
            '.........',
            '.........',
        ];
        const found = (npcs) => Object.fromEntries(plain(roomFrom(yard, npcs).wanderers([DAY]).map(q => [q.name, q.why])));
        const local = (routine) => ({ local: true, routine });
        // standing: only the home is judged
        assert.deepStrictEqual(found([['Snapper', 4, 1, local({ kind: 'stand', face: 'up' })]]), {});
        assert.match(found([['Snapper', 3, 1, local({ kind: 'stand', face: 'up' })]]).Snapper, /^stands in the doorway at 3,0/);
        assert.deepStrictEqual(found([['Runner', 0, 5, local({ kind: 'walk', to: [6, 5] })]]), {});
        assert.match(found([['Runner', 4, 5, local({ kind: 'walk', to: [4, 1] })]]).Runner, /walks off the ground at 4,3/);
        assert.match(found([['Runner', 1, 1, local({ kind: 'walk', to: [6, 1] })]]).Runner, /walks through the doorway at 3,1/);
        assert.match(found([['Runner', 1, 4, local({ kind: 'walk', to: [3, 5] })]]).Runner, /its walk is not a straight line/);
    });

    // the shop tills that have nobody, by what they are: a machine, a kiosk, a bar or a stall drawn whole with
    // the space behind its counter inside the sprite, and a konbini's self-service shelves and coolers
    const UNSTAFFED = /^(.*vending-machine|station-kiosk|airport-bar|sfb-afloat-bar|chika-shop-|snowfest-stall-drinks|susukino-ramen-stall|yatai-ramen|office-(shelf|fridge|freezer)|konbini-(coffee|chiller|gondola))/;

    test('every till in a room is tended by its staff, but for machines, kiosks and stalls drawn whole; ramen bars have a cook and a server (#540)', () => {
        const { world, config } = worldWith(false);
        const untended = [];
        for (const [key, room] of Object.entries(config.rooms)) {
            if (!room.transporters || !room.transporters.length) continue;
            world.enter(key, room.transporters[0].gridX, room.transporters[0].gridY);
            const tills = world.interactions().filter(i => i.group === 'shop' && !UNSTAFFED.test(i.key));
            if (!tills.length) continue;
            const staff = world.room.npcs.filter(n => n.staff && n.tends);
            for (const i of tills) {
                if (!staff.some(n => game('NPCManager').tends(world.served(n), i))) untended.push(`${key} ${i.key} ${i.x},${i.y}`);
            }
        }
        assert.deepStrictEqual(plain(untended), []);
        const ramen = Object.values(config.rooms).filter(r => r.shopMenu === 'ramenya');
        assert.ok(ramen.length >= 2);
        for (const r of ramen) assert.deepStrictEqual(r.npcs.map(n => n.name).sort(), ['Cook', 'Server'], r.name);
    });

    test('townsfolk routines are one of two shapes, on locals who are not stationary, and 43 have one (#540)', () => {
        const config = realConfig();
        let n = 0;
        for (const [key, room] of Object.entries(config.rooms)) {
            for (const npc of room.npcs || []) {
                if (!npc.routine) continue;
                n++;
                const r = npc.routine, at = `${key} ${npc.name}`;
                assert.ok(npc.local && !npc.stationary && !npc.states, at);
                if (r.kind === 'stand') {
                    assert.deepStrictEqual(Object.keys(r).sort(), ['face', 'kind'], at);
                    assert.ok(['up', 'down', 'left', 'right'].includes(r.face), at);
                    continue;
                }
                assert.strictEqual(r.kind, 'walk', at);
                assert.ok(Object.keys(r).every(k => ['kind', 'to', 'pace'].includes(k)), at);
                const [tx, ty] = r.to, far = Math.abs(tx - npc.gridX) + Math.abs(ty - npc.gridY);
                assert.ok((tx === npc.gridX || ty === npc.gridY) && far >= 2 && far <= 8, `${at}: ${JSON.stringify(r.to)}`);
                assert.ok(r.pace === undefined || [0.5, 1, 1.5].includes(r.pace), at);
            }
        }
        assert.strictEqual(n, 43);
    });

    test('the konbini clerk is out of the counter: a sprite of their own, and the nook drawn clear (#540)', () => {
        const png = (key) => {
            const b = fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png'));
            return [b.readUInt32BE(16), b.readUInt32BE(20)];
        };
        assert.deepStrictEqual(png('konbini-clerk_0_0'), [64, 64]);
        assert.deepStrictEqual(png('mos-in-crew_0_0'), [64, 64]);
        // the nook: west of the hot-snack case, above the front arm (x < 60, y < 108) - every pixel clear
        const { width, data } = require('./png').decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'konbini-counter-w_0_0.png')));
        let drawn = 0;
        for (let y = 0; y < 108; y++) for (let x = 0; x < 60; x++) if (data[(y * width + x) * 4 + 3]) drawn++;
        assert.strictEqual(drawn, 0);
        const config = realConfig();
        const konbinis = Object.entries(config.rooms).filter(([k]) => /^Konbini/.test(k));
        assert.ok(konbinis.length >= 15);
        for (const [key, room] of konbinis) {
            assert.deepStrictEqual(plain(room.npcs.map(n => [n.name, n.sprite, n.staff, n.stationary, !!n.tends])), [['Clerk', 'konbini-clerk_0_0', true, true, true]], key);
        }
    });

    test('no staff NPC wears the look of a cast member in the same room on a content day (#540)', () => {
        const config = realConfig();
        const resolveNpc = game('resolveNpc'), isCast = game('Trips.isCast'), baseOf = game('Trips.baseOf'), trips = game('Trips.of')(config);
        const dates = [...game('contentChangeDates')(config)];
        const doubles = [];
        for (const [key, room] of Object.entries(config.rooms)) {
            const staff = (room.npcs || []).filter(n => n.staff).map(n => baseOf(n.sprite));
            if (!staff.length) continue;
            for (const date of dates) {
                for (const raw of room.npcs) {
                    const npc = resolveNpc(raw, date, trips);
                    if (npc && isCast(npc) && staff.includes(baseOf(npc.sprite))) doubles.push(`${key} ${date} ${npc.name}`);
                }
            }
        }
        assert.deepStrictEqual([...new Set(doubles)], []);
    });
};

