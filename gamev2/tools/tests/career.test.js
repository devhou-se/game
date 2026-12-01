// The job in the office towers (issue #226): src/Career.js, its three rules in src/utils/Interactions.js,
// the `career` field and the `focus` effect kind in src/Shop.js, the two achievements, and how
// tools/world-model.js describes and lints the desk, the lifts and the computers.
module.exports = ({ test, assert, fs, path, vm, GV2, ctx, game, realConfig, shopWith, worldWith }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));   // out of the vm's realm
    const src = (f) => fs.readFileSync(path.join(GV2, 'src', f), 'utf8');
    // src/Career.js is in the runner's list; src/ShrineVisit.js (its bump rule) and src/DesignerLayout.js (the
    // Designer's shift) are not: load them once, here
    const career = () => {
        if (!game('typeof ShrineVisit !== "undefined"')) vm.runInContext(src('ShrineVisit.js'), ctx, { filename: 'ShrineVisit.js' });
        if (!game('typeof DesignerLayout !== "undefined"')) vm.runInContext(src('DesignerLayout.js'), ctx, { filename: 'DesignerLayout.js' });
        return game('Career');
    };
    // a rand that walks a list of numbers in 0..1, round and round
    const seeded = (list) => { let i = 0; return () => list[i++ % list.length]; };
    const KEYS = ['w', 'a', 's', 'd', 'up', 'down', 'left', 'right', 'space', 'enter', 'esc'];
    // Phaser's Key and JustDown, as far as Career.read uses them: a press raises _justDown until it is read
    const keyboard = () => {
        const keys = {};
        for (const name of KEYS) keys[name] = { isDown: false, _justDown: false };
        const justDown = (k) => { if (k._justDown) { k._justDown = false; return true; } return false; };
        const down = (...names) => names.forEach((n) => { if (!keys[n].isDown) { keys[n].isDown = true; keys[n]._justDown = true; } });
        const up = (...names) => names.forEach((n) => { keys[n].isDown = false; });
        return { keys, justDown, down, up };
    };
    // a made-up tower of two floors for the lift (#452): the lobby's doors let out on the office at 7,4, the
    // office's on the lobby at 6,8; `rooms` are the rooms with transporters, `configRooms` carry the markers
    const tower = () => ({
        configRooms: { Town: {}, LobbyT: { lobby: { host: 'Town' } }, OfficeT: { office: { host: 'Town', lobby: 'LobbyT', floor: 2 } } },
        rooms: {
            Town: { transporters: [{ gridX: 1, gridY: 1, targetRoom: 'LobbyT', targetX: 5, targetY: 8 }] },
            LobbyT: { transporters: [{ gridX: 5, gridY: 9, targetRoom: 'Town', targetX: 1, targetY: 2 }, { gridX: 4, gridY: 3, targetRoom: 'OfficeT', targetX: 7, targetY: 4 }] },
            OfficeT: { transporters: [{ gridX: 4, gridY: 3, targetRoom: 'LobbyT', targetX: 6, targetY: 8 }] },
        },
    });
    // the lift's rows as render() builds them afresh for the floors shown
    const floorRowsOf = (floors, text) => floors.map(() => ({ hit: { alpha: 0, visible: false, setFillStyle(c, a) { this.alpha = a; }, setVisible(v) { this.visible = v; } }, name: text() }));
    // A Career on the ready screen with no Phaser behind it: `record` is the saved one of `job`, the job
    // held, `focus` the coffee's seconds. `tap(...keys)` is one frame with those keys pressed (and let go
    // after it); `type()` taps the arrow the row wants; `ticket()` types a row to its end, in the Designer's shift plays
    // the layout from DesignerLayout.solve, and in an architect's shift plays ArchitectDiagram.solve with the keys
    // (arrows and WASD, SPACE and ENTER, in turn).
    const shiftWith = (record, focus, touch, job = 'engineer') => {
        const saved = record ? { job, jobs: { [job]: record } } : null;
        const Career = career();
        const text = () => ({ text: '', visible: true, x: 0, y: 0, setText(v) { this.text = v; }, setVisible(v) { this.visible = v; }, setFill() {},
            setPosition(x, y) { this.x = x; this.y = y; } });
        const row = { clear() {}, fillStyle() {}, fillTriangle() {}, fillRect() {}, lineStyle() {}, strokeRect() {}, lineBetween() {} };
        const board = keyboard(), toasts = [], timers = [];
        const timer = (extra) => { const t = Object.assign({ removed: false, remove() { this.removed = true; } }, extra); timers.push(t); return t; };
        const shop = { money: 1000, career: saved, saves: 0, save() { this.saves++; }, fmt: (n) => '¥' + n,
            buff: (k) => (k === 'focus' ? (focus || 0) : 0), toast: (m) => toasts.push(m), isVisible: () => false };
        // a lobby of two cells for check(): the desk at 5,6 and a lift at 5,3, the player at 5,5
        const cells = { '5,6': { kind: 'desk', group: 'career' }, '5,3': { kind: 'lift', group: 'career' } };
        const t = tower(), switched = [];
        const scene = { shop, updateHUD() {}, touchControls: { enabled: !!touch }, player: { gridX: 5, gridY: 5, facingX: 0, facingY: 0 },
            dialogueManager: { isVisible: () => false }, config: { rooms: t.configRooms },
            roomManager: { isTransitioning: false, interactionAt: (x, y, group) => (group === 'career' && cells[`${x},${y}`]) || null,
                rooms: t.rooms, currentRoom: 'LobbyT', switchRoom: (...a) => switched.push(a) },
            time: { now: 0, addEvent: (o) => timer(o), delayedCall: (delay, callback) => timer({ delay, callback }) },
            achievementManager: game('Object.create(AchievementManager.prototype)') };
        scene.achievementManager.scene = scene;
        const g = game('Object.create(Career.prototype)');
        Object.assign(g, { scene, keys: board.keys, justDown: board.justDown, objs: [], bump: null, state: saved ? 'ready' : 'idle',
            level: Career.LEVELS[0], merged: 0, names: [], seq: [], at: 0, flashUntil: 0, outcome: null, layout: null, layouts: null,
            row, rowGeometry: { x: 640, y: 400 }, tickets: null, board: null, origin: { x: 260, y: 235 } });
        for (const name of ['head', 'name', 'terms', 'rules', 'coffee', 'clock', 'status', 'pay', 'bonus', 'next', 'hint', 'note']) g[name + 'Text'] = text();
        // render() builds the desk's three rows afresh each time the overlay opens; leave() drops them
        const rows = () => Career.JOBS.map(() => ({ hit: { alpha: 0, visible: false, setFillStyle(c, a) { this.alpha = a; }, setVisible(v) { this.visible = v; } },
            name: text(), line: text() }));
        // ...and, for the architect, the diagram's labels and a cell rectangle a board cell
        const A = game('ArchitectDiagram'), most = (k) => Math.max(...A.SHAPES.map((x) => x[k]));
        const diagram = () => (Career.jobOf(shop.career).game !== 'diagram' ? null : {
            spec: Array.from({ length: most('boxes') }, text), boxes: Array.from({ length: most('boxes') }, text),
            tray: Array.from({ length: most('defects') }, text), specTitle: text(), trayTitle: text(),
            cells: A.cells(A.COLS, A.ROWS).map(() => ({ visible: false, setVisible(v) { this.visible = v; } })) });
        g.jobRows = rows();
        g.diagram = diagram();
        g.job = Career.JOBS[0]; g.pick = 0;
        g.render = () => { g.jobRows = g.state === 'lift' ? null : rows(); g.floorRows = g.state === 'lift' ? floorRowsOf(g.floors, text) : null; g.diagram = diagram(); g.paint(); };
        if (saved) g.paint();
        const tap = (...names) => { board.down(...names); g.handleInput(); board.up(...names); };
        const type = (wasd) => tap(Career.KEYS[g.seq[g.at]][wasd ? 1 : 0]);
        const solve = () => plain(game('DesignerLayout').solve(g.layout));
        const play = (input, i) => tap(input === 'snap' ? (i % 2 ? 'enter' : 'space') : Career.KEYS[input][i % 2]);
        const playDiagram = (inputs) => {
            let dir = 0, act = 0;
            for (const input of inputs) tap(input === 'act' ? ['space', 'enter'][act++ % 2] : Career.KEYS[input][dir++ % 2]);
        };
        const ticket = () => {
            if (g.layout) return solve().forEach(play);
            if (g.board) return playDiagram(A.solve(g.tickets[g.merged].spec, g.board));
            const n = g.seq.length - g.at; for (let i = 0; i < n; i++) type(i % 2);
        };
        const wrong = () => Career.KEYS[Career.DIRS.find((d) => d !== g.seq[g.at] && d !== g.seq[g.at - 1] && d !== Career.OPPOSITE[g.seq[g.at]])][0];
        // the shift's own clock: the one delayedCall that is still pending
        const timeUp = () => timers.filter((t) => t.callback && t.delay && !t.loop).slice(-1)[0];
        return { g, shop, board, toasts, timers, tap, type, ticket, play, playDiagram, wrong, timeUp, solve, Career, A, switched };
    };

    test('the ladder is six titles by lifetime tickets merged, and every step pays more a key press (#226)', () => {
        const Career = career(), L = plain(Career.LEVELS);
        assert.deepStrictEqual(L.map((l) => l.title), ['Intern', 'Junior Engineer', 'Engineer', 'Senior Engineer', 'Staff Engineer', 'Principal Engineer']);
        assert.deepStrictEqual(L.map((l) => [l.at, l.len, l.pay, l.bonus]),
            [[0, 3, 10, 30], [10, 4, 20, 50], [25, 5, 35, 75], [50, 6, 55, 100], [90, 7, 80, 125], [150, 8, 110, 200]]);
        const title = (n) => Career.levelOf(n).title;
        assert.deepStrictEqual([0, 9, 10, 149, 150, 9999].map(title),
            ['Intern', 'Intern', 'Junior Engineer', 'Staff Engineer', 'Principal Engineer', 'Principal Engineer']);
        assert.deepStrictEqual(plain([0, 9, 10, 149].map((n) => Career.next(n))), [
            { title: 'Junior Engineer', left: 10 }, { title: 'Junior Engineer', left: 1 },
            { title: 'Engineer', left: 15 }, { title: 'Principal Engineer', left: 1 }]);
        assert.strictEqual(Career.next(150), null);
        assert.strictEqual(Career.next(9999), null);
        for (let i = 1; i < L.length; i++) {
            const a = L[i - 1], b = L[i];
            assert.ok(b.at > a.at && b.len > a.len && b.pay > a.pay, b.title);
            assert.ok(b.pay / b.len > a.pay / a.len, `${b.title}: a ticket's key presses pay less than ${a.title}'s`);
            assert.ok((5 * b.pay + b.bonus) / (5 * b.len) > (5 * a.pay + a.bonus) / (5 * a.len), `${b.title}: a clean shift pays less a press than ${a.title}'s`);
        }
        assert.strictEqual(Career.TICKETS, 5);
    });

    test('the balance model is pinned: an Intern earns under ¥800 a minute on a keyboard, a Principal under ¥3,000 (#226)', () => {
        const Career = career(), L = plain(Career.LEVELS), T = Career.TICKETS;
        // docs/shop-and-economy.md: a clean shift is T x len presses at 3 a second, plus 2 s of result and ready screens
        const perMinute = (l) => (T * l.pay + l.bonus) / (T * l.len / 3 + 2) * 60;
        assert.deepStrictEqual(L.map((l) => T * l.pay + l.bonus), [80, 150, 250, 375, 525, 750]);
        assert.ok(perMinute(L[0]) < 800 && perMinute(L[0]) > 600, String(perMinute(L[0])));
        assert.ok(perMinute(L[5]) < 3000 && perMinute(L[5]) > 2500, String(perMinute(L[5])));
        // the way up: 150 tickets in clean shifts
        let paid = 0;
        for (let merged = 0; merged < 150; merged += T) { const l = Career.levelOf(merged); paid += T * l.pay + l.bonus; }
        assert.strictEqual(paid, 11160);
    });

    test('a shift\'s clock is one second an arrow, never under twenty, and a coffee adds its seconds (#226)', () => {
        const Career = career();
        assert.strictEqual(Career.clockMs(3, 0), 20000);
        assert.strictEqual(Career.clockMs(4), 20000);
        assert.strictEqual(Career.clockMs(5, 0), 25000);
        assert.strictEqual(Career.clockMs(8, 0), 40000);
        assert.strictEqual(Career.clockMs(8, 5), 45000);
        assert.deepStrictEqual(plain(Career.LEVELS).map((l) => Career.clockMs(l.len, 0) / 1000), [20, 20, 25, 30, 35, 40]);
        const fmt = (n) => '¥' + n;
        assert.strictEqual(Career.terms(Career.LEVELS[0], 0, fmt), '5 tickets · 20s · ¥10 a ticket · +¥30 for a clean shift');
        assert.strictEqual(Career.terms(Career.LEVELS[5], 5, fmt), '5 tickets · 45s · ¥110 a ticket · +¥200 for a clean shift');
    });

    test('a row is the right length, only the four directions, never three the same running, and the same for the same rand (#226)', () => {
        const Career = career(), DIRS = plain(Career.DIRS);
        assert.deepStrictEqual(DIRS, ['up', 'down', 'left', 'right']);
        const rands = [seeded([0]), seeded([0.999999]), seeded([1]), seeded([0.1, 0.1, 0.1, 0.6, 0.6, 0.6, 0.6]), seeded([0.3, 0.9, 0.3, 0.3, 0.3])];
        let n = 7;
        const lcg = () => { n = (n * 1103515245 + 12345) % 2147483648; return n / 2147483648; };
        for (const rand of rands.concat(Array(40).fill(lcg))) {
            for (const len of [3, 4, 5, 6, 7, 8, 30]) {
                const seq = plain(Career.sequence(len, rand));
                assert.strictEqual(seq.length, len);
                assert.ok(seq.every((d) => DIRS.includes(d)), seq.join(' '));
                assert.ok(!seq.some((d, i) => i >= 2 && d === seq[i - 1] && d === seq[i - 2]), seq.join(' '));
            }
        }
        const list = [0.05, 0.3, 0.55, 0.8, 0.8, 0.8, 0.05];
        assert.deepStrictEqual(plain(Career.sequence(8, seeded(list))), plain(Career.sequence(8, seeded(list))));
        assert.deepStrictEqual(plain(Career.sequence(8, seeded(list))), ['up', 'down', 'left', 'right', 'right', 'left', 'up', 'up']);
    });

    test('a shift\'s five ticket names are all different, and every name is a short lower-case ASCII commit line (#226)', () => {
        const Career = career(), all = plain(Career.TICKET_NAMES);
        assert.ok(all.length >= 16);
        assert.strictEqual(new Set(all).size, all.length);
        for (const name of all) {
            assert.ok(name.length <= 40 && /^[a-z]+: [ -~]+$/.test(name) && name === name.toLowerCase(), name);
        }
        for (const rand of [seeded([0]), seeded([0.999999]), seeded([1]), seeded([0.5, 0.5, 0.2]), Math.random]) {
            const names = plain(Career.names(rand));
            assert.strictEqual(names.length, 5);
            assert.strictEqual(new Set(names).size, 5, names.join(' | '));
            assert.ok(names.every((name) => all.includes(name)));
        }
    });

    test('a press is judged as directions: the five rules, one case each side of them (#226)', () => {
        const press = career().press, seq = ['up', 'right', 'down'];
        // 1. nothing went down
        assert.strictEqual(press(seq, 0, []), null);
        assert.strictEqual(press(seq, 1, [], ['up']), null);
        // 3. the one wanted, alone; the last one merges the ticket
        assert.strictEqual(press(seq, 0, ['up']), 'step');
        assert.strictEqual(press(seq, 1, ['right']), 'step');
        assert.strictEqual(press(seq, 2, ['down']), 'merged');
        assert.strictEqual(press(['left'], 0, ['left']), 'merged');
        // 5. a wrong one
        assert.strictEqual(press(seq, 0, ['left']), 'miss');
        assert.strictEqual(press(seq, 1, ['up']), 'miss');
        // 3. a touch on a diagonal is a perpendicular pair: it scores when it holds the one wanted...
        assert.strictEqual(press(seq, 0, ['up', 'right']), 'step');
        assert.strictEqual(press(seq, 2, ['down', 'left']), 'merged');
        // ...and misses when it does not
        assert.strictEqual(press(seq, 0, ['down', 'left']), 'miss');
        // 2. two opposite directions are a miss even when one is wanted; so are three or four
        assert.strictEqual(press(seq, 0, ['up', 'down']), 'miss');
        assert.strictEqual(press(seq, 1, ['left', 'right']), 'miss');
        assert.strictEqual(press(seq, 0, ['up', 'left', 'right']), 'miss');
        assert.strictEqual(press(seq, 0, ['up', 'down', 'left', 'right']), 'miss');
        assert.strictEqual(press(seq, 0, ['up', 'down', 'left', 'right'], ['up']), 'miss');
        // 4. the arrow just typed (up) is still held and the thumb rolls into the diagonal beside it: not a press
        const row = ['up', 'down', 'up'];
        assert.strictEqual(press(row, 1, ['left'], ['up']), null);
        assert.strictEqual(press(row, 1, ['right'], ['up']), null);
        // ...but with nothing held, at the start of the row, or under a held key that is not the arrow just typed, it is a miss
        assert.strictEqual(press(row, 1, ['left']), 'miss');
        assert.strictEqual(press(row, 1, ['left'], []), 'miss');
        assert.strictEqual(press(row, 0, ['left'], ['up']), 'miss');
        assert.strictEqual(press(row, 1, ['left'], ['right']), 'miss');
        assert.strictEqual(press(row, 1, ['left'], ['down']), 'miss');
        // the forgiveness is for a direction across the held arrow only: its own axis is a press
        assert.strictEqual(press(['up', 'left', 'left'], 1, ['down'], ['up']), 'miss');
        assert.strictEqual(press(['up', 'left', 'left'], 1, ['up'], ['up']), 'miss');
        // the one wanted under a held key is a step all the same
        assert.strictEqual(press(seq, 1, ['right'], ['up']), 'step');
        assert.strictEqual(press(row, 1, ['down'], ['up']), 'step');
    });

    test('settling a shift adds its tickets, pays the bonus only when clean, and promotes exactly on a threshold (#226)', () => {
        const Career = career(), L = Career.LEVELS;
        const before = { merged: 3, shifts: 1, earned: 30 }, frozen = JSON.stringify(before);
        assert.deepStrictEqual(plain(Career.settle(before, L[0], 5, true)),
            { record: { merged: 8, shifts: 2, earned: 110 }, pay: 50, bonus: 30, promoted: null });
        assert.strictEqual(JSON.stringify(before), frozen, 'settle changed the record it was given');
        assert.deepStrictEqual(plain(Career.settle(before, L[0], 3, false)),
            { record: { merged: 6, shifts: 2, earned: 60 }, pay: 30, bonus: 0, promoted: null });
        // nothing merged: nothing paid, and it was still a shift
        assert.deepStrictEqual(plain(Career.settle(before, L[0], 0, false)),
            { record: { merged: 3, shifts: 2, earned: 30 }, pay: 0, bonus: 0, promoted: null });
        // 9 -> 10 is the promotion; 8 -> 9 is not; the pay is the level the shift was played at
        assert.strictEqual(Career.settle({ merged: 8, shifts: 0, earned: 0 }, L[0], 1, false).promoted, null);
        const up = plain(Career.settle({ merged: 9, shifts: 4, earned: 100 }, L[0], 1, false));
        assert.deepStrictEqual(up, { record: { merged: 10, shifts: 5, earned: 110 }, pay: 10, bonus: 0, promoted: 'Junior Engineer' });
        assert.strictEqual(Career.settle({ merged: 145, shifts: 0, earned: 0 }, L[4], 5, true).promoted, 'Principal Engineer');
        assert.strictEqual(Career.settle({ merged: 150, shifts: 0, earned: 0 }, L[5], 5, true).promoted, null);
        assert.deepStrictEqual(plain(Career.settle({ merged: 150, shifts: 0, earned: 0 }, L[5], 5, true)).record, { merged: 155, shifts: 1, earned: 750 });
    });

    test('three jobs, each a ladder of six titles on the same thresholds and rows; a clean shift pays the same in each (#459)', () => {
        const Career = career(), J = plain(Career.JOBS);
        assert.deepStrictEqual(J.map((j) => [j.id, j.name, j.floor]), [
            ['engineer', 'Software Engineer', 'engineering'], ['designer', 'Designer', 'design'], ['architect', 'Software Architect', 'architecture']]);
        assert.strictEqual(Career.JOBS[0].levels, Career.LEVELS);
        const levels = (id) => J.find((j) => j.id === id).levels;
        assert.deepStrictEqual(levels('designer').map((l) => l.title),
            ['Design Intern', 'Junior Designer', 'Designer', 'Senior Designer', 'Lead Designer', 'Art Director']);
        assert.deepStrictEqual(levels('architect').map((l) => l.title),
            ['Trainee Architect', 'Junior Architect', 'Architect', 'Senior Architect', 'Principal Architect', 'Chief Architect']);
        assert.deepStrictEqual(levels('designer').map((l) => [l.at, l.len, l.pay, l.bonus]),
            [[0, 3, 8, 40], [10, 4, 16, 70], [25, 5, 30, 100], [50, 6, 45, 150], [90, 7, 65, 200], [150, 8, 90, 300]]);
        assert.deepStrictEqual(levels('architect').map((l) => [l.at, l.len, l.pay, l.bonus]),
            [[0, 3, 12, 20], [10, 4, 24, 30], [25, 5, 40, 50], [50, 6, 62, 65], [90, 7, 90, 75], [150, 8, 125, 125]]);
        const T = Career.TICKETS, titles = [];
        for (const job of J) {
            const L = job.levels;
            assert.deepStrictEqual(L.map((l) => [l.at, l.len]), plain(Career.LEVELS).map((l) => [l.at, l.len]), job.id);
            assert.deepStrictEqual(L.map((l) => T * l.pay + l.bonus), [80, 150, 250, 375, 525, 750], job.id);
            for (let i = 1; i < L.length; i++) {
                const a = L[i - 1], b = L[i];
                assert.ok(b.at > a.at && b.len > a.len && b.pay > a.pay, b.title);
                assert.ok(b.pay / b.len > a.pay / a.len, `${b.title}: a ticket's key presses pay less than ${a.title}'s`);
                assert.ok((T * b.pay + b.bonus) / (T * b.len) > (T * a.pay + a.bonus) / (T * a.len), `${b.title}: a clean shift pays less a press than ${a.title}'s`);
            }
            let paid = 0;
            for (let merged = 0; merged < 150; merged += T) { const l = Career.levelOf(merged, Career.job(job.id).levels); paid += T * l.pay + l.bonus; }
            assert.strictEqual(paid, 11160, job.id);
            titles.push(...L.map((l) => l.title));
        }
        assert.strictEqual(new Set(titles).size, 18, 'two jobs share a title');
        // a job is found by id; anything else is the engineer
        assert.strictEqual(Career.job('designer').name, 'Designer');
        for (const id of [undefined, null, 'x', 'toString']) assert.strictEqual(Career.job(id).id, 'engineer', String(id));
        assert.strictEqual(Career.jobOf(null).id, 'engineer');
        assert.strictEqual(Career.recordOf(null), null);
        assert.strictEqual(Career.levelOf(30, Career.job('designer').levels).title, 'Designer');
        assert.deepStrictEqual(plain(Career.next(149, Career.job('architect').levels)), { title: 'Chief Architect', left: 1 });
    });

    test('the desk\'s choice: three rows, what each starts as or where it stands, the cursor on the job held and round both ways (#459)', () => {
        const Career = career();
        assert.deepStrictEqual(plain(Career.desk(null)), { pick: 0, rows: [
            { id: 'engineer', name: 'Software Engineer', line: 'new · starts as Intern', current: false },
            { id: 'designer', name: 'Designer', line: 'new · starts as Design Intern', current: false },
            { id: 'architect', name: 'Software Architect', line: 'new · starts as Trainee Architect', current: false }] });
        const held = { job: 'designer', jobs: { engineer: { merged: 14, shifts: 3, earned: 300 }, designer: { merged: 1, shifts: 1, earned: 8 } } };
        assert.deepStrictEqual(plain(Career.desk(held)), { pick: 1, rows: [
            { id: 'engineer', name: 'Software Engineer', line: 'Junior Engineer · 14 tickets merged', current: false },
            { id: 'designer', name: 'Designer', line: 'Design Intern · 1 ticket merged · your job', current: true },
            { id: 'architect', name: 'Software Architect', line: 'new · starts as Trainee Architect', current: false }] });
        const choose = Career.choose;
        assert.strictEqual(choose(0, ['down']), 1);
        assert.strictEqual(choose(1, ['down']), 2);
        assert.strictEqual(choose(2, ['down']), 0);
        assert.strictEqual(choose(1, ['up']), 0);
        assert.strictEqual(choose(0, ['up']), 2);
        assert.strictEqual(choose(0, ['down', 'right']), 1);
        for (const dirs of [[], ['up', 'down'], ['left'], ['right'], ['left', 'right']]) assert.strictEqual(choose(1, dirs), 1, dirs.join(' '));
    });

    test('the desk hires a job the first time and goes back to its record every other time, never resetting it (#459)', () => {
        const Career = career();
        const first = plain(Career.signOn(null, 'engineer'));
        assert.deepStrictEqual(first, { fresh: true, career: { job: 'engineer', jobs: { engineer: { merged: 0, shifts: 0, earned: 0 } } },
            line: 'You fill in a form. Staff pass: Intern. Take the lift up and sit at a computer.' });
        // a bare null id is the engineer, as before
        assert.deepStrictEqual(plain(Career.signOn(null)), first);
        const worked = { job: 'engineer', jobs: { engineer: { merged: 14, shifts: 3, earned: 300 } } }, frozen = JSON.stringify(worked);
        // the job held: nothing to save, the status read back
        assert.deepStrictEqual(plain(Career.signOn(worked, 'engineer')), { fresh: false, line: 'Junior Engineer · 14 tickets merged · 11 more to Engineer' });
        // a new job: its own record at zero beside the engineer's, which is kept as it was
        const design = plain(Career.signOn(worked, 'designer'));
        assert.deepStrictEqual(design, { fresh: true,
            career: { job: 'designer', jobs: { engineer: { merged: 14, shifts: 3, earned: 300 }, designer: { merged: 0, shifts: 0, earned: 0 } } },
            line: 'You fill in a form. Staff pass: Design Intern. Take the lift up and sit at a computer.' });
        // back to the engineer: the same records, the job switched, the title as it was left
        const back = plain(Career.signOn(design.career, 'engineer'));
        assert.deepStrictEqual(back, { fresh: false, career: { job: 'engineer', jobs: design.career.jobs },
            line: 'Junior Engineer · 14 tickets merged · 11 more to Engineer' });
        assert.strictEqual(JSON.stringify(worked), frozen, 'signOn changed the career it was given');
        assert.strictEqual(plain(Career.signOn(worked, 'architect')).line, 'You fill in a form. Staff pass: Trainee Architect. Take the lift up and sit at a computer.');
        assert.strictEqual(Career.status({ merged: 1, shifts: 1, earned: 10 }), 'Intern · 1 ticket merged · 9 more to Junior Engineer');
        assert.strictEqual(Career.status({ merged: 60, shifts: 12, earned: 2000 }), 'Senior Engineer · 60 tickets merged · 30 more to Staff Engineer');
        assert.strictEqual(Career.status({ merged: 150, shifts: 30, earned: 11160 }), 'Principal Engineer · 150 tickets merged · nowhere left to go but meetings');
        assert.strictEqual(Career.status({ merged: 150 }, Career.job('designer').levels), 'Art Director · 150 tickets merged · nowhere left to go but meetings');
        // a toast, like the other visits' lines: nothing in it a phone has to wrap twice
        for (const job of Career.JOBS) {
            for (const merged of [0, 9, 89, 150, 99999]) assert.ok(Career.status({ merged }, job.levels).length <= 80, `${job.id} ${merged}`);
            assert.ok(Career.signOn(null, job.id).line.length <= 100, job.id);
        }
    });

    test('settling a designer\'s shift promotes on the designer\'s ladder (#459)', () => {
        const Career = career(), L = Career.job('designer').levels;
        assert.deepStrictEqual(plain(Career.settle({ merged: 9, shifts: 4, earned: 100 }, L[0], 5, true, L)),
            { record: { merged: 14, shifts: 5, earned: 180 }, pay: 40, bonus: 40, promoted: 'Junior Designer' });
        assert.strictEqual(Career.settle({ merged: 0, shifts: 0, earned: 0 }, L[0], 5, true, L).promoted, null);
        const booked = plain(Career.booked({ job: 'designer', jobs: { engineer: { merged: 3, shifts: 1, earned: 30 }, designer: { merged: 0, shifts: 0, earned: 0 } } },
            { merged: 5, shifts: 1, earned: 80 }));
        assert.deepStrictEqual(booked, { job: 'designer', jobs: { engineer: { merged: 3, shifts: 1, earned: 30 }, designer: { merged: 5, shifts: 1, earned: 80 } } });
    });

    test('the career is saved in the shop\'s blob once hired, a record a job; an old single record is the Software Engineer\'s (#226, #459)', () => {
        const none = shopWith({ money: 700, items: {} });
        assert.strictEqual(none.shop.career, null);
        none.shop.save();
        assert.ok(!('career' in none.saved()), 'a player who was never hired saves no career');
        assert.strictEqual(none.saved().v, 4);

        // a save from before #459: one record, which becomes the engineer's and is saved in the new shape
        const old = shopWith({ v: 4, money: 700, items: {}, career: { merged: 12, shifts: 3, earned: 240 } });
        const engineer = { job: 'engineer', jobs: { engineer: { merged: 12, shifts: 3, earned: 240 } } };
        assert.deepStrictEqual(plain(old.shop.career), engineer);
        assert.strictEqual(old.shop.money, 700);
        old.shop.save();
        assert.deepStrictEqual(old.saved().career, engineer);
        assert.deepStrictEqual(plain(shopWith(old.saved()).shop.career), engineer);

        const three = { job: 'architect', jobs: { engineer: { merged: 12, shifts: 3, earned: 240 }, designer: { merged: 0, shifts: 0, earned: 0 },
            architect: { merged: 60, shifts: 12, earned: 2000 } } };
        const all = shopWith({ v: 4, money: 700, items: {}, career: three });
        assert.deepStrictEqual(plain(all.shop.career), three);
        all.shop.save();
        assert.deepStrictEqual(plain(shopWith(all.saved()).shop.career), three);

        const careerOf = (raw) => plain(shopWith({ money: 700, items: {}, career: raw }).shop.career);
        for (const junk of ['x', -1, {}, { merged: 'x' }, { merged: -1 }, { merged: null, shifts: 3 }, [], true,
            { jobs: {} }, { job: 'engineer', jobs: { engineer: 'x' } }, { job: 'pilot', jobs: { pilot: { merged: 3 } } }]) {
            const { shop } = shopWith({ money: 700, items: {}, career: junk });
            assert.strictEqual(shop.career, null, JSON.stringify(junk));
            assert.strictEqual(shop.money, 700);
        }
        // an unknown job is dropped, and so is a dented record; the others are kept
        assert.deepStrictEqual(careerOf({ job: 'designer', jobs: { designer: { merged: 4, shifts: 1, earned: 40 }, pilot: { merged: 9 }, engineer: { merged: 'x' } } }),
            { job: 'designer', jobs: { designer: { merged: 4, shifts: 1, earned: 40 } } });
        // a job held with no record falls to the first kept
        assert.deepStrictEqual(careerOf({ job: 'engineer', jobs: { architect: { merged: 2 }, designer: { merged: 4 } } }),
            { job: 'designer', jobs: { designer: { merged: 4, shifts: 0, earned: 0 }, architect: { merged: 2, shifts: 0, earned: 0 } } });
        assert.deepStrictEqual(careerOf({ jobs: { architect: { merged: 2 } } }), { job: 'architect', jobs: { architect: { merged: 2, shifts: 0, earned: 0 } } });
        // the tickets are the title: a damaged counter beside them reads as nothing and does not cost the ladder
        for (const dented of [{ merged: 40 }, { merged: 40, shifts: null, earned: -3 }, { merged: 40.9, shifts: 'x', earned: {} }]) {
            assert.deepStrictEqual(careerOf(dented), { job: 'engineer', jobs: { engineer: { merged: 40, shifts: 0, earned: 0 } } }, JSON.stringify(dented));
            assert.deepStrictEqual(careerOf({ job: 'designer', jobs: { designer: dented } }), { job: 'designer', jobs: { designer: { merged: 40, shifts: 0, earned: 0 } } });
        }
    });

    test('at the desk: a bump opens the choice, ESC leaves it, ↓ and SPACE hire the Designer, a tapped row takes its job (#459)', () => {
        const { g, shop, board, tap, toasts } = shiftWith(null);
        const bump = () => { g.scene.time.now += 1000; g.hold({ x: 0, y: 0 }); return g.check(5, 6); };
        const names = () => plain(g.jobRows.map((r) => r.name.text)), lines = () => plain(g.jobRows.map((r) => r.line.text));
        board.down('s');    // the key that bumped the desk
        assert.strictEqual(bump(), true);
        assert.deepStrictEqual([g.state, shop.saves, toasts.length, shop.career], ['desk', 0, 0, null]);
        assert.ok(Object.values(board.keys).every((k) => !k._justDown), 'the bump\'s key was left as a press in the choice');
        board.up('s');
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.noteText.text],
            ['RECEPTION', 'which job would you like?', 'each job keeps its own tickets, shifts and pay']);
        assert.deepStrictEqual(names(), ['[ Software Engineer ]', 'Designer', 'Software Architect']);
        assert.deepStrictEqual(lines(), ['new · starts as Intern', 'new · starts as Design Intern', 'new · starts as Trainee Architect']);
        assert.deepStrictEqual(plain(g.jobRows.map((r) => [r.hit.alpha, r.hit.visible])), [[0.08, true], [0, true], [0, true]]);
        assert.strictEqual(g.hintText.text, '↑/↓ to choose    SPACE to take the job    ESC to leave');
        // the shift's lines are not on the desk's screen
        for (const name of ['terms', 'rules', 'coffee', 'clock', 'status', 'pay', 'bonus', 'next']) assert.strictEqual(g[name + 'Text'].visible, false, name);
        // ESC: closed, nothing saved, nothing said
        tap('esc');
        assert.deepStrictEqual([g.state, shop.saves, toasts.length, shop.career], ['idle', 0, 0, null]);
        // ↓ then SPACE: the Designer, saved once, the hire line, closed
        assert.strictEqual(bump(), true);
        tap('down');
        assert.strictEqual(g.pick, 1);
        assert.deepStrictEqual(names(), ['Software Engineer', '[ Designer ]', 'Software Architect']);
        tap('left'); tap('right');
        assert.strictEqual(g.pick, 1, 'sideways moved the cursor');
        tap('space');
        assert.deepStrictEqual([g.state, shop.saves], ['idle', 1]);
        assert.deepStrictEqual(toasts.splice(0), ['You fill in a form. Staff pass: Design Intern. Take the lift up and sit at a computer.']);
        assert.deepStrictEqual(plain(shop.career), { job: 'designer', jobs: { designer: { merged: 0, shifts: 0, earned: 0 } } });
        // the direction still held against the desk is the same bump: it does not open again
        g.hold({ x: 0, y: 1 });
        assert.strictEqual(g.check(5, 6), true);
        assert.strictEqual(g.state, 'idle');
        // the next bump opens on the job held; a tapped row takes its job at once
        assert.strictEqual(bump(), true);
        assert.strictEqual(g.pick, 1);
        assert.deepStrictEqual(lines(), ['new · starts as Intern', 'Design Intern · 0 tickets merged · your job', 'new · starts as Trainee Architect']);
        g.take(2);
        assert.deepStrictEqual([g.state, shop.saves, plain(shop.career).job], ['idle', 2, 'architect']);
        assert.deepStrictEqual(Object.keys(plain(shop.career).jobs).sort(), ['architect', 'designer']);
        assert.deepStrictEqual(toasts.splice(0), ['You fill in a form. Staff pass: Trainee Architect. Take the lift up and sit at a computer.']);
        // back to the Designer: its record as it was, and the status
        assert.strictEqual(bump(), true);
        tap('up'); tap('enter');
        assert.deepStrictEqual([plain(shop.career).job, shop.saves], ['designer', 3]);
        assert.deepStrictEqual(toasts.splice(0), ['Design Intern · 0 tickets merged · 10 more to Junior Designer']);
        // an arrow pressed at the desk is the desk's: nothing is left raised for the world as it closes
        assert.strictEqual(bump(), true);
        board.down('up', 'w');
        g.handleInput();
        board.down('esc', 'a');
        g.handleInput();
        assert.strictEqual(g.state, 'idle');
        assert.ok(Object.values(board.keys).every((k) => !k._justDown), 'a press was left for the world');
    });

    test('each job keeps its own record: a designer\'s shift plays the designer\'s ladder and pays into that record only (#459)', () => {
        const { g, shop, tap, ticket, Career } = shiftWith({ merged: 14, shifts: 3, earned: 300 });
        assert.strictEqual(g.nameText.text, 'Junior Engineer');
        shop.career = Career.signOn(shop.career, 'designer').career;
        g.paint();
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.termsText.text],
            ['DESIGN', 'Design Intern', '5 tickets · 20s · ¥8 a ticket · +¥40 for a clean shift']);
        tap('space');
        assert.deepStrictEqual([g.job.id, g.level.title, g.layout.targets.length, g.seq.length], ['designer', 'Design Intern', 1, 0]);
        for (let n = 0; n < 5; n++) ticket();
        assert.strictEqual(shop.money, 1080);
        assert.deepStrictEqual(plain(shop.career), { job: 'designer', jobs: {
            engineer: { merged: 14, shifts: 3, earned: 300 }, designer: { merged: 5, shifts: 1, earned: 80 } } });
        assert.deepStrictEqual([g.payText.text, g.bonusText.text, g.nextText.text], ['+¥40', 'clean shift +¥40', '5 more to Junior Designer']);
        // back at the engineer, the title is the one left
        shop.career = Career.signOn(shop.career, 'engineer').career;
        tap('enter');
        assert.deepStrictEqual([g.state, g.headText.text, g.nameText.text], ['ready', 'ENGINEERING', 'Junior Engineer']);
        shop.career = Career.signOn(shop.career, 'architect').career;
        g.paint();
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.termsText.text],
            ['ARCHITECTURE', 'Trainee Architect', '5 tickets · 20s · ¥12 a ticket · +¥20 for a clean shift']);
    });

    test('a canned coffee is five seconds more on the work clock while it lasts (#226)', () => {
        const { shop, toasts } = shopWith({ money: 1000, items: { 'canned-coffee': 1 } });
        shop.scene.player = { sprite: { setTint() {}, clearTint() {}, setScale() {}, scale: 1 } };
        shop.scene.tweens = { add: () => ({ stop() {} }) };
        shop.scene.time = { delayedCall() {} };
        const coffee = shop.itemById('canned-coffee');
        assert.strictEqual(shop.effectSummary(coffee), 'speed +30%, work clock +5s for 1:30');
        assert.strictEqual(coffee.desc, 'the long haul: speed +30% and 5s more on the work clock, for 90s.');
        const longest = Math.max(...Array.from(game('Shop.DEFAULT_ITEMS')).map((i) => (i.desc || '').length));
        assert.ok(longest <= 66, `an item's description is ${longest} characters`);
        assert.strictEqual(shop.buff('focus'), 0);
        shop.use('canned-coffee');
        assert.ok(/work clock \+5s/.test(toasts.pop()));
        assert.strictEqual(shop.buff('focus'), 5);
        assert.strictEqual(shop.buff('speed'), 1.3);
        shop.clockOffset += 91000;
        assert.strictEqual(shop.buff('focus'), 0);
        assert.strictEqual(game('Shop.EFFECT_KINDS.focus.additive'), true);
    });

    test('the keys are read as directions, each press once, and W with ↑ is one up (#226)', () => {
        const Career = career(), { keys, justDown, down, up } = keyboard();
        const read = () => plain(Career.read(keys, justDown));
        assert.deepStrictEqual(read(), { dirs: [], held: [], confirm: false, esc: false });
        down('left');
        assert.deepStrictEqual(read(), { dirs: ['left'], held: [], confirm: false, esc: false });
        assert.deepStrictEqual(read(), { dirs: [], held: ['left'], confirm: false, esc: false }, 'still down: held, not pressed again');
        up('left');
        assert.deepStrictEqual(read(), { dirs: [], held: [], confirm: false, esc: false });
        // an arrow and its WASD key are one direction, and neither is left raised for the next read
        down('w', 'up');
        assert.deepStrictEqual(read(), { dirs: ['up'], held: [], confirm: false, esc: false });
        assert.deepStrictEqual(read(), { dirs: [], held: ['up'], confirm: false, esc: false });
        // the d-pad's diagonal: the second key of the pair goes down under the first
        down('d');
        assert.deepStrictEqual(read(), { dirs: ['right'], held: ['up'], confirm: false, esc: false });
        up('w', 'up', 'd');
        // a tap that came and went between two frames is still a press, once
        down('s'); up('s');
        assert.deepStrictEqual(read(), { dirs: ['down'], held: [], confirm: false, esc: false });
        assert.deepStrictEqual(read(), { dirs: [], held: [], confirm: false, esc: false });
        for (const name of ['space', 'enter']) {
            down(name);
            assert.strictEqual(read().confirm, true, name);
            assert.strictEqual(read().confirm, false, name);
            up(name);
        }
        down('space', 'enter', 'esc');
        assert.deepStrictEqual(read(), { dirs: [], held: [], confirm: true, esc: true });
        assert.ok(Object.values(keys).every((k) => !k._justDown), 'a key was left raised');
        // every one of the eleven keys is read on every call
        const seen = new Set();
        Career.read(keys, (k) => { seen.add(k); return false; });
        assert.strictEqual(seen.size, KEYS.length);
        // the class has the one reader: nothing else in the file asks Phaser what was just pressed
        const body = src('Career.js');
        assert.strictEqual((body.match(/Phaser\.Input\.Keyboard\.JustDown/g) || []).length, 1);
        assert.ok(body.includes('read() { return Career.read(this.keys, this.justDown); }'));
        assert.ok(body.includes('handleInput() { this.act(this.read()); }'));
    });

    test('a clean shift pays five tickets and the bonus into the wallet once, and counts one shift (#226)', () => {
        const { g, shop, tap, type, ticket, timers, timeUp, toasts } = shiftWith({ merged: 0, shifts: 0, earned: 0 });
        assert.strictEqual(g.isActive(), true);
        assert.strictEqual(g.headText.text, 'ENGINEERING');
        assert.strictEqual(g.nameText.text, 'Intern');
        assert.strictEqual(g.termsText.text, '5 tickets · 20s · ¥10 a ticket · +¥30 for a clean shift');
        assert.strictEqual(g.coffeeText.visible, false);
        tap('space');
        assert.strictEqual(g.state, 'playing');
        assert.strictEqual(g.clockMs, 20000);
        assert.strictEqual(timeUp().delay, 20000);
        assert.strictEqual(g.clockText.text, '20.0s');
        assert.strictEqual(g.headText.text, 'TICKET 1/5');
        assert.strictEqual(g.seq.length, 3);
        assert.strictEqual(new Set(g.names).size, 5);
        for (let n = 0; n < 5; n++) {
            assert.strictEqual(g.nameText.text, g.names[n]);
            assert.strictEqual(g.headText.text, `TICKET ${n + 1}/5`);
            type(); assert.strictEqual(g.at, 1);
            type(true); assert.strictEqual(g.at, 2);
            assert.strictEqual(shop.money, 1000, 'paid before the shift ended');
            type();
            if (n < 4) assert.deepStrictEqual([g.merged, g.at, g.statusText.text], [n + 1, 0, 'MERGED']);
        }
        assert.strictEqual(g.state, 'result');
        assert.strictEqual(shop.money, 1080);
        assert.deepStrictEqual(plain(shop.career.jobs.engineer), { merged: 5, shifts: 1, earned: 80 });
        assert.strictEqual(shop.saves, 1, 'saved once, as the shift ended');
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.payText.text, g.bonusText.text, g.nextText.text],
            ['SHIFT COMPLETE', '5/5 merged', '+¥50', 'clean shift +¥30', '5 more to Junior Engineer']);
        assert.ok(timers.every((t) => t.removed), 'a timer outlived the shift');
        assert.deepStrictEqual(toasts, ['★ achievement: First Paycheck']);
        // the clock's own finish landing after the fifth merge pays nothing more
        timeUp().callback();
        g.finish(false);
        g.finish(true);
        assert.strictEqual(shop.money, 1080);
        assert.strictEqual(shop.career.jobs.engineer.shifts, 1);
        // another shift from the result screen: the ready screen again, then a second pay packet and no second toast
        tap('enter');
        assert.strictEqual(g.state, 'ready');
        assert.strictEqual(g.headText.text, 'ENGINEERING');
        tap('space');
        for (let n = 0; n < 5; n++) ticket();
        assert.strictEqual(shop.money, 1160);
        assert.deepStrictEqual(plain(shop.career.jobs.engineer), { merged: 10, shifts: 2, earned: 160 });
        assert.strictEqual(g.nextText.text, 'PROMOTED: Junior Engineer');
        assert.strictEqual(toasts.length, 1);
        // ESC leaves: the overlay is gone and no press is left for the world
        tap('esc');
        assert.strictEqual(g.state, 'idle');
        assert.strictEqual(g.isActive(), false);
    });

    test('a wrong arrow fails the build and the row starts again; the ticket and the pay are not lost (#226)', () => {
        const { g, shop, tap, type, ticket, wrong } = shiftWith({ merged: 30, shifts: 6, earned: 900 });
        tap('enter');
        assert.strictEqual(g.level.title, 'Engineer');
        assert.strictEqual(g.seq.length, 5);
        assert.strictEqual(g.clockMs, 25000);
        ticket();
        assert.strictEqual(g.merged, 1);
        type(); type(); type();
        assert.strictEqual(g.at, 3);
        const row = plain(g.seq);
        tap(wrong());
        assert.deepStrictEqual([g.at, g.merged, g.statusText.text], [0, 1, 'BUILD FAILED']);
        assert.deepStrictEqual(plain(g.seq), row, 'the row changed under the player');
        // the line comes down by itself, 600 ms on
        g.scene.time.now += 599; g.updateClock();
        assert.strictEqual(g.statusText.text, 'BUILD FAILED');
        g.scene.time.now += 1; g.updateClock();
        assert.strictEqual(g.statusText.text, '');
        // every key at once is a miss, not five steps
        type();
        tap('up', 'down', 'left', 'right');
        assert.strictEqual(g.at, 0);
        // a frame with nothing pressed is nothing
        type();
        g.handleInput();
        assert.strictEqual(g.at, 1);
        ticket();
        assert.strictEqual(g.merged, 2);
        assert.strictEqual(shop.money, 1000);
    });

    test('ESC mid-shift clocks off with what is merged and no bonus; the clock running out does the same (#226)', () => {
        const quit = shiftWith({ merged: 0, shifts: 0, earned: 0 });
        quit.tap('space');
        quit.ticket(); quit.ticket(); quit.type();
        quit.tap('esc');
        assert.strictEqual(quit.g.state, 'result');
        assert.strictEqual(quit.shop.money, 1020);
        assert.deepStrictEqual(plain(quit.shop.career.jobs.engineer), { merged: 2, shifts: 1, earned: 20 });
        assert.deepStrictEqual([quit.g.headText.text, quit.g.nameText.text, quit.g.payText.text, quit.g.bonusText.visible],
            ['CLOCKED OFF', '2/5 merged', '+¥20', false]);
        quit.tap('esc');
        assert.strictEqual(quit.g.state, 'idle');

        const slow = shiftWith({ merged: 0, shifts: 0, earned: 0 });
        slow.tap('space');
        slow.g.scene.time.now += 20000;
        slow.timeUp().callback();
        assert.strictEqual(slow.g.state, 'result');
        assert.deepStrictEqual([slow.g.headText.text, slow.g.nameText.text, slow.g.payText.text], ['TIME\'S UP', '0/5 merged', '+¥0']);
        assert.strictEqual(slow.shop.money, 1000);
        assert.deepStrictEqual(plain(slow.shop.career.jobs.engineer), { merged: 0, shifts: 1, earned: 0 });
        assert.deepStrictEqual(slow.toasts, [], 'nothing merged is no paycheck');
        // ESC and the fifth merge on one frame: the ESC is the frame's answer and nothing is paid twice
        const both = shiftWith({ merged: 0, shifts: 0, earned: 0 });
        both.tap('space');
        for (let n = 0; n < 4; n++) both.ticket();
        both.type(); both.type();
        both.tap(both.Career.KEYS[both.g.seq[2]][0], 'esc');
        assert.strictEqual(both.g.state, 'result');
        assert.strictEqual(both.shop.money, 1040);
        assert.strictEqual(both.shop.career.jobs.engineer.shifts, 1);
    });

    test('a player nine tickets in is promoted on the result, and plays the next shift at the new title (#226)', () => {
        const { g, shop, tap, ticket } = shiftWith({ merged: 9, shifts: 3, earned: 90 });
        tap('space');
        assert.strictEqual(g.level.title, 'Intern');
        ticket();
        // promoted in the middle of a shift: the rows and the pay stay the Intern's until it ends
        assert.strictEqual(g.seq.length, 3);
        for (let n = 0; n < 4; n++) ticket();
        assert.strictEqual(shop.money, 1080);
        assert.deepStrictEqual(plain(shop.career.jobs.engineer), { merged: 14, shifts: 4, earned: 170 });
        assert.strictEqual(g.nextText.text, 'PROMOTED: Junior Engineer');
        tap('space');
        assert.deepStrictEqual([g.state, g.nameText.text, g.termsText.text],
            ['ready', 'Junior Engineer', '5 tickets · 20s · ¥20 a ticket · +¥50 for a clean shift']);
        tap('space');
        assert.strictEqual(g.seq.length, 4);
        // the top of the ladder has nothing under its result
        const top = shiftWith({ merged: 150, shifts: 30, earned: 11160 });
        top.tap('space');
        assert.strictEqual(top.g.seq.length, 8);
        assert.strictEqual(top.g.clockMs, 40000);
        for (let n = 0; n < 5; n++) top.ticket();
        assert.strictEqual(top.shop.money, 1750);
        assert.deepStrictEqual([top.g.nextText.text, top.g.nextText.visible], ['', false]);
        assert.deepStrictEqual(top.toasts, [], 'the top was reached before this shift');
        // ...and getting there says so, once
        const nearly = shiftWith({ merged: 149, shifts: 30, earned: 0 });
        nearly.tap('space');
        nearly.ticket();
        nearly.tap('esc');
        assert.deepStrictEqual(nearly.toasts, ['★ achievement: Principal Engineer']);
        assert.strictEqual(nearly.g.nextText.text, 'PROMOTED: Principal Engineer');
    });

    test('no press outlives its screen: an arrow on the ready screen is not typed, SPACE while typing does not skip the result (#226)', () => {
        const { g, board, tap, type, ticket } = shiftWith({ merged: 0, shifts: 0, earned: 0 });
        // every arrow tapped on the ready screen, then SPACE: the row is untouched
        tap('up'); tap('left'); tap('s'); tap('d');
        assert.strictEqual(g.state, 'ready');
        tap('space');
        assert.deepStrictEqual([g.state, g.at, g.statusText.text], ['playing', 0, '']);
        // an arrow pressed with the SPACE that starts the shift is used up on that frame
        g.finish(false); tap('space');
        assert.strictEqual(g.state, 'ready');
        tap('space', 'up', 'left');
        g.handleInput();
        assert.deepStrictEqual([g.state, g.at, g.statusText.text], ['playing', 0, '']);
        // SPACE and ENTER tapped while typing are nothing, then and later
        type();
        tap('space'); tap('enter');
        assert.strictEqual(g.at, 1);
        for (let n = 0; n < 5; n++) ticket();
        assert.strictEqual(g.state, 'result');
        g.handleInput();
        assert.strictEqual(g.state, 'result', 'a SPACE from the shift skipped the result');
        // an arrow on the result screen is not the first press of the next shift
        tap('down'); tap('w');
        tap('space'); tap('space');
        assert.deepStrictEqual([g.state, g.at], ['playing', 0]);
        // leaving swallows what is pending: nothing raised goes back to the world
        board.down('esc', 'up', 'space');
        g.handleInput();
        board.down('enter', 'a');
        g.leave();
        assert.ok(Object.values(board.keys).every((k) => !k._justDown), 'a press was left for the world');
    });

    test('a coffee\'s seconds are on the ready screen and on the clock, locked in as the shift starts (#226)', () => {
        const { g, tap, timeUp } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 5);
        assert.strictEqual(g.termsText.text, '5 tickets · 25s · ¥10 a ticket · +¥30 for a clean shift');
        assert.deepStrictEqual([g.coffeeText.text, g.coffeeText.visible], ['coffee: +5s on the clock', true]);
        tap('space');
        assert.strictEqual(g.clockMs, 25000);
        assert.strictEqual(timeUp().delay, 25000);
        assert.strictEqual(g.clockText.text, '25.0s');
        g.scene.time.now += 1234; g.updateClock();
        assert.strictEqual(g.clockText.text, '23.8s');
    });

    test('the shift\'s three hints are worded for the touch pad: A, B and the d-pad, no key names left (#226)', () => {
        const lines = (touch) => {
            const { g, tap } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, touch);
            const out = [g.hintText.text];
            tap('space'); out.push(g.hintText.text);
            tap('esc'); out.push(g.hintText.text);
            return out;
        };
        const keyboardLines = lines(false);
        // the desk's line, both ways (#459)
        const desk = (touch) => { const { g } = shiftWith(null, 0, touch); g.check(5, 6); return g.hintText.text; };
        assert.strictEqual(desk(false), '↑/↓ to choose    SPACE to take the job    ESC to leave');
        assert.strictEqual(desk(true), 'd-pad to choose    A to take the job    B to leave');
        // the lift's line, both ways (#452)
        const lift = (touch) => { const { g } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, touch); g.leave(); g.scene.player.gridY = 4; g.check(5, 3); return g.hintText.text; };
        assert.strictEqual(lift(false), '↑/↓ to choose    SPACE to go    ESC to leave');
        assert.strictEqual(lift(true), 'd-pad to choose    A to go    B to leave');
        assert.deepStrictEqual(keyboardLines, ['SPACE to start    ESC to leave', 'arrows to type    ESC to clock off', 'SPACE for another shift    ESC to leave']);
        assert.deepStrictEqual(lines(true), ['A to start    B to leave', 'd-pad to type    B to clock off', 'A for another shift    B to leave']);
        const Hints = game('Hints');
        for (const line of keyboardLines) {
            const touch = Hints.word(line);
            assert.ok(!/ARROWS|arrows|SPACE|ENTER|ESC/.test(touch), touch);
            assert.ok(Hints.isHint(line) && Hints.isHint(touch), line);
        }
        // the rules line is not a hint: "the arrows" in it are the ones on the screen
        assert.ok(src('Career.js').includes("'press the arrows in order. a wrong one fails the build and the ticket starts again'"));
        // the architect's shift (#491) has its own playing line, both ways
        const architect = (touch) => { const { g, tap } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, touch, 'architect'); tap('space'); return g.hintText.text; };
        assert.strictEqual(architect(false), 'arrows to move    SPACE or click two boxes to link or cut    ESC to clock off');
        assert.strictEqual(architect(true), 'd-pad to move    A or tap two boxes to link or cut    B to clock off');
        assert.ok(Hints.isHint(architect(false)) && Hints.isHint(architect(true)));
        // the Designer's three lines, both ways, and each job's rules on its ready screen (#460)
        const designer = (touch) => {
            const { g, tap, Career } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, touch, 'designer');
            const out = [g.hintText.text, g.rulesText.text];
            tap('space'); out.push(g.hintText.text);
            tap('esc'); out.push(g.hintText.text);
            assert.strictEqual(Career.job('designer').game, 'layout');
            return out;
        };
        const RULES = game('DesignerLayout.RULES');
        assert.deepStrictEqual(designer(false), ['SPACE to start    ESC to leave', RULES, 'arrows to move    SPACE to snap    ESC to clock off', 'SPACE for another shift    ESC to leave']);
        assert.deepStrictEqual(designer(true), ['A to start    B to leave', RULES, 'd-pad to move    A to snap    B to clock off', 'A for another shift    B to leave']);
        assert.ok(!Hints.isHint(RULES));
        for (const job of ['engineer']) {
            const { g } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, job);
            assert.strictEqual(g.rulesText.text, 'press the arrows in order. a wrong one fails the build and the ticket starts again', job);
        }
    });

    test('who is hiring is every room with a lobby, under its town\'s name (#226)', () => {
        const Career = career(), config = realConfig();
        const where = plain(Career.where(config));
        const lobbies = Object.keys(config.rooms).filter((k) => config.rooms[k].lobby).sort();
        assert.ok(lobbies.length >= 5);
        assert.deepStrictEqual(where.map((w) => w.room), lobbies);
        for (const w of where) assert.strictEqual(w.name, game('hudName')(config.rooms[config.rooms[w.room].lobby.host].name), w.room);
        const towns = Array.from(new Set(where.map((w) => w.name)));
        for (const t of ['Osaka', 'Sapporo']) assert.ok(towns.includes(t), t);
        assert.deepStrictEqual(plain(Career.where({ rooms: { A: {}, L: { lobby: { host: 'Gone' } } } })), [{ room: 'L', name: 'Gone' }]);
        assert.deepStrictEqual(plain(Career.where({})), []);
    });

    test('the two career achievements: the first ticket, and the top of the ladder (#226)', () => {
        const rows = (saved) => {
            const { shop } = shopWith({ money: 100, items: {}, career: saved });
            return plain(shop.scene.achievementManager.careerProgress()).map((a) => [a.name, a.value, a.total, a.complete]);
        };
        assert.deepStrictEqual(rows(undefined), [['First Paycheck', 0, 1, false], ['Principal Engineer', 0, 5, false]]);
        assert.deepStrictEqual(rows({ merged: 0, shifts: 2, earned: 0 }), [['First Paycheck', 0, 1, false], ['Principal Engineer', 0, 5, false]]);
        assert.deepStrictEqual(rows({ merged: 1, shifts: 1, earned: 10 }), [['First Paycheck', 1, 1, true], ['Principal Engineer', 0, 5, false]]);
        assert.deepStrictEqual(rows({ merged: 60, shifts: 1, earned: 10 }), [['First Paycheck', 1, 1, true], ['Principal Engineer', 3, 5, false]]);
        assert.deepStrictEqual(rows({ merged: 150, shifts: 30, earned: 11160 }), [['First Paycheck', 1, 1, true], ['Principal Engineer', 5, 5, true]]);
        // First Paycheck is a ticket in any job; Principal Engineer is the engineer's ladder whatever job is held (#459)
        assert.deepStrictEqual(rows({ job: 'designer', jobs: { designer: { merged: 1, shifts: 1, earned: 8 } } }),
            [['First Paycheck', 1, 1, true], ['Principal Engineer', 0, 5, false]]);
        assert.deepStrictEqual(rows({ job: 'designer', jobs: { designer: { merged: 150, shifts: 30, earned: 11160 } } }),
            [['First Paycheck', 1, 1, true], ['Principal Engineer', 0, 5, false]]);
        assert.deepStrictEqual(rows({ job: 'architect', jobs: { engineer: { merged: 150, shifts: 30, earned: 11160 }, architect: { merged: 0, shifts: 0, earned: 0 } } }),
            [['First Paycheck', 1, 1, true], ['Principal Engineer', 5, 5, true]]);
        const { shop } = shopWith({ money: 100, items: {} });
        const all = plain(shop.scene.achievementManager.itemProgress());
        assert.deepStrictEqual(all.slice(-2).map((a) => a.desc), ['Merge a ticket at work', 'Reach the top of the ladder']);
        for (const a of all) assert.deepStrictEqual(Object.keys(a).sort(), ['complete', 'desc', 'name', 'total', 'value'], a.name);
    });

    test.slow('in every lobby the desk and the right-hand lift are the job and the directory says a line; the lint is clean (#226, #464)', () => {
        const { world, config } = worldWith(false);
        const lobbies = Object.entries(config.rooms).filter(([, r]) => r.lobby);
        assert.ok(lobbies.length >= 5);
        for (const [key, room] of lobbies) {
            const mat = room.transporters[0];
            world.enter(key, mat.gridX, mat.gridY - 1);
            const found = { 'lobby-desk_0_0': [], 'lobby-lift_0_0': [], 'lobby-directory_0_0': [] };
            for (const layer of room.layers) {
                for (const [cell, sprite] of Object.entries(layer.tiles)) if (sprite in found) found[sprite].push(cell.split(',').map(Number));
            }
            assert.deepStrictEqual(Object.values(found).map((cells) => cells.length), [1, 2, 1], key);
            const kinds = {};
            // every cell of each one's footprint answers, not only its anchor
            for (let y = 0; y < 15; y++) {
                for (let x = 0; x < 20; x++) {
                    const hit = world.interactionAt(x, y);
                    if (hit) (kinds[`${hit.group}/${hit.kind}`] = kinds[`${hit.group}/${hit.kind}`] || []).push([x, y]);
                }
            }
            assert.deepStrictEqual(Object.keys(kinds).sort(), ['career/desk', 'career/lift', 'flavour/directory', 'npc/npc'], key);
            // the receptionist behind the desk is somebody to talk to (#468), not a second desk
            assert.deepStrictEqual(kinds['npc/npc'].map(([x, y]) => world.interactionAt(x, y).npc.name), ['Receptionist'], key);
            for (const [x, y] of found['lobby-desk_0_0']) assert.strictEqual(world.interactionAt(x, y).kind, 'desk', key);
            // both lift sprites answer (the rule matches the sprite), but the left one's lower row is its doors, up to
            // the office floor (#464): only the right one, on the street door's column, is ever bumped
            for (const [x, y] of found['lobby-lift_0_0']) assert.strictEqual(world.interactionAt(x, y).kind, 'lift', key);
            const doors = new Set(room.transporters.map((t) => `${t.gridX},${t.gridY}`));
            const bumped = new Set();
            for (const cell of world.reachable()) {
                if (doors.has(cell)) continue;
                const [x, y] = cell.split(',').map(Number);
                for (const [tx, ty] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
                    const hit = world.interactionAt(tx, ty);
                    if (hit && hit.kind === 'lift' && !world.canStep(x, y, tx, ty)) bumped.add(`${hit.x},${hit.y}`);
                }
            }
            const right = found['lobby-lift_0_0'].reduce((a, b) => (b[0] > a[0] ? b : a));
            world.enter(key, right[0] - 1, right[1] + 2);
            const wall = world.step('n');
            assert.ok(wall.bumped && !wall.interaction, `${key}: plain wall beside the job lift`);
            assert.deepStrictEqual([...bumped], [right.join(',')], `${key}: the lifts bumped`);
            assert.strictEqual(right[0], mat.gridX, `${key}: the job's lift is on the street door's column`);
            assert.ok(kinds['career/desk'].length >= 2 && kinds['career/lift'].length === 4, `${key}: ${JSON.stringify(kinds)}`);
            assert.strictEqual(world.describe(world.interactionAt(...kinds['career/desk'][0])),
                'Receptionist says a line; the reception desk: asks which of three jobs you want (free; each job keeps its own record)');
            assert.strictEqual(world.describe(world.interactionAt(...kinds['career/lift'][0])),
                'the lift: asks which floor of the tower to take, the lobby or an office floor (needs the staff pass from the reception desk)');
            assert.strictEqual(world.describe(world.interactionAt(...kinds['flavour/directory'][0])),
                'says: "three teams are hiring, the directory says. ask at the desk"');
            const lint = world.lint(key);
            assert.strictEqual(JSON.stringify([lint.errors, lint.warns]), '[{},{}]', key);
        }
        // tools/play.js draws the job's cells with a glyph of their own, and says so in its legend
        const play = fs.readFileSync(path.join(GV2, 'tools', 'play.js'), 'utf8');
        assert.ok(/const GLYPH = \{[^}]*career: 'J'/.test(play));
        assert.ok(play.includes('D drinking game  J job  letters are NPCs'));
    });

    test('a bump at the desk or a lift: the desk asks, a pass asked for, one answer a bump, and the floor list only with the pass (#226, #452)', () => {
        const Career = career(), board = keyboard(), t = tower(), switched = [];
        const toasts = [], cells = { '5,6': { kind: 'desk', group: 'career' }, '5,3': { kind: 'lift', group: 'career' } };
        const shop = { money: 1000, career: null, saves: 0, save() { this.saves++; }, fmt: (n) => '¥' + n, buff: () => 0,
            toast: (m) => toasts.push(m), isVisible: () => false };
        const scene = { shop, time: { now: 1000 }, player: { gridX: 5, gridY: 4 }, dialogueManager: { isVisible: () => false },
            config: { rooms: t.configRooms }, touchControls: { enabled: false },
            roomManager: { isTransitioning: false, interactionAt: (x, y, group) => (group === 'career' && cells[`${x},${y}`]) || null,
                rooms: t.rooms, currentRoom: 'LobbyT', switchRoom: (...a) => switched.push(a) } };
        const g = game('Object.create(Career.prototype)');
        const text = () => ({ text: '', visible: true, setText(v) { this.text = v; }, setVisible(v) { this.visible = v; }, setFill() {} });
        let rendered = 0;
        Object.assign(g, { scene, keys: board.keys, justDown: board.justDown, objs: [], bump: null, state: 'idle', floors: [], render() { rendered++; } });
        assert.strictEqual(g.check(9, 9), false, 'floor is not the job');
        // the lift before the desk: no pass, no overlay
        assert.strictEqual(g.check(5, 3), true);
        assert.deepStrictEqual(toasts.splice(0), ['the lift wants a pass. the reception desk hands them out']);
        assert.deepStrictEqual([g.state, rendered, shop.career, shop.saves], ['idle', 0, null, 0]);
        g.paint = () => {};
        // the key still held against it is the same bump: no second toast
        scene.time.now += 5000; g.hold({ x: 0, y: -1 });
        assert.strictEqual(g.check(5, 3), true);
        assert.deepStrictEqual(toasts, []);
        // the desk asks which job: the choice is open, nothing saved, no toast; SPACE takes the first, and saves
        scene.time.now += 1000; g.hold({ x: 0, y: 0 });
        scene.player = { gridX: 5, gridY: 5 };
        assert.strictEqual(g.check(5, 6), true);
        assert.deepStrictEqual([g.state, rendered, toasts.length, shop.saves], ['desk', 1, 0, 0]);
        board.down('space'); g.handleInput(); board.up('space');
        assert.deepStrictEqual(toasts.splice(0), ['You fill in a form. Staff pass: Intern. Take the lift up and sit at a computer.']);
        assert.deepStrictEqual([g.state, plain(shop.career), shop.saves], ['idle', { job: 'engineer', jobs: { engineer: { merged: 0, shifts: 0, earned: 0 } } }, 1]);
        // a second bump, the same job taken: the title read back and nothing saved
        scene.time.now += 1000; g.hold({ x: 0, y: 0 });
        assert.strictEqual(g.check(5, 6), true);
        board.down('enter'); g.handleInput(); board.up('enter');
        assert.deepStrictEqual(toasts.splice(0), ['Intern · 0 tickets merged · 10 more to Junior Engineer']);
        assert.strictEqual(shop.saves, 1);
        // the lift with the pass: the floor list (never the ready screen), and the key held to bump it is not a press in it
        delete g.paint;
        g.render = function () { rendered++; this.floorRows = this.state === 'lift' ? floorRowsOf(this.floors, text) : null; this.paint(); };
        for (const name of ['head', 'name', 'terms', 'rules', 'coffee', 'clock', 'status', 'pay', 'bonus', 'next', 'hint', 'note']) g[name + 'Text'] = text();
        g.row = null;
        const open = () => { scene.time.now += 1000; g.hold({ x: 0, y: 0 }); board.down('up', 'w'); const r = g.check(5, 3); board.up('up', 'w'); return r; };
        scene.player = { gridX: 5, gridY: 4 };
        assert.strictEqual(open(), true);
        assert.deepStrictEqual([g.state, rendered, toasts.length], ['lift', 3, 0]);
        assert.ok(Object.values(board.keys).every((k) => !k._justDown));
        const names = () => plain(g.floorRows.map((r) => r.name.text));
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.hintText.text], ['LIFT', 'which floor?', '↑/↓ to choose    SPACE to go    ESC to leave']);
        assert.deepStrictEqual(names(), ['[ 2F  Office ]', '1F  Lobby · you are here']);
        assert.deepStrictEqual(plain(g.floorRows.map((r) => [r.hit.visible, r.hit.alpha])), [[true, 0.08], [true, 0]]);
        // open: a bump is not answered twice; ESC leaves and goes nowhere
        assert.strictEqual(g.check(5, 6), false);
        board.down('esc'); g.handleInput(); board.up('esc');
        assert.deepStrictEqual([g.state, switched.length, g.floorRows], ['idle', 0, null]);
        // ↓ to the lobby and round to the office; SPACE on the floor you are on closes it and moves nobody
        open();
        const tap = (...k) => { board.down(...k); g.handleInput(); board.up(...k); };
        tap('down');
        assert.deepStrictEqual([g.pick, names()], [1, ['2F  Office', '[ 1F  Lobby · you are here ]']]);
        tap('s');
        assert.strictEqual(g.pick, 0);
        tap('up');
        tap('space');
        assert.deepStrictEqual([g.state, switched.length], ['idle', 0]);
        // SPACE on the office: the door fade to its lift stop, once
        open();
        tap('enter');
        assert.deepStrictEqual([g.state, plain(switched.splice(0))], ['idle', [['OfficeT', 7, 4]]]);
        // a tapped row does the same
        open();
        g.go(0);
        assert.deepStrictEqual([g.state, plain(switched.splice(0))], ['idle', [['OfficeT', 7, 4]]]);
        g.state = 'idle';
        scene.time.now += 1000; g.hold({ x: 0, y: 0 });
        for (const block of [() => { scene.roomManager.isTransitioning = true; }, () => { scene.dialogueManager.isVisible = () => true; }, () => { shop.isVisible = () => true; }]) {
            block();
            assert.strictEqual(g.check(5, 6), false);
            scene.roomManager.isTransitioning = false; scene.dialogueManager.isVisible = () => false; shop.isVisible = () => false;
        }
        assert.deepStrictEqual(toasts, []);
        // leaving with the direction still held against the lift does not open it again: the arrows pressed
        // in the overlay were the list's, and the bump that opened it waited (#251)
        const before = rendered;
        const lift = { cell: '5,3', dx: 0, dy: -1 };
        g.state = 'lift'; g.clockEvent = null; g.finishEvent = null;
        g.bump = lift;
        for (const arrow of [{ x: -1, y: 0 }, { x: 0, y: 0 }, { x: 0, y: 1 }]) { scene.time.now += 5000; g.hold(arrow); }
        assert.strictEqual(g.bump, lift);
        g.leave();
        g.hold({ x: 0, y: -1 });
        assert.strictEqual(g.check(5, 3), true);
        assert.deepStrictEqual([g.state, rendered], ['idle', before]);
        // let go once it is closed, the bump is over: the next one opens the lift again
        g.hold({ x: 0, y: 0 });
        assert.strictEqual(g.bump, null);
        assert.strictEqual(g.check(5, 3), true);
        assert.deepStrictEqual([g.state, rendered], ['lift', before + 1]);
    });

    test('the lift\'s list on made-up floors: the pass asked for in the lobby only, top floor first, the cursor on the first floor you are not on (#452)', () => {
        const Career = career(), pass = { job: 'engineer', jobs: { engineer: { merged: 0, shifts: 0, earned: 0 } } };
        const PASS = 'the lift wants a pass. the reception desk hands them out';
        const two = (here) => [{ room: 'O', floor: 2, here: here === 2, x: 7, y: 4 }, { room: 'L', floor: 1, here: here === 1, x: 6, y: 8 }];
        assert.deepStrictEqual([Career.floorName(1), Career.floorName(2), Career.floorName(4)], ['1F  Lobby', '2F  Office', '4F  Office']);
        assert.deepStrictEqual(plain(Career.lift(null, two(1))), { line: PASS });
        // upstairs the lift answers without a pass, so nobody is shut in
        const up = plain(Career.lift(null, two(2)));
        assert.deepStrictEqual([up.rows.map((r) => r.name), up.pick], [['2F  Office', '1F  Lobby'], 1]);
        const down = plain(Career.lift(pass, two(1)));
        assert.deepStrictEqual(down, { rows: [{ room: 'O', floor: 2, here: false, x: 7, y: 4, name: '2F  Office' }, { room: 'L', floor: 1, here: true, x: 6, y: 8, name: '1F  Lobby' }], pick: 0 });
        const three = [{ room: 'T', floor: 3, here: false, x: 1, y: 1 }, { room: 'O', floor: 2, here: true, x: 7, y: 4 }, { room: 'L', floor: 1, here: false, x: 6, y: 8 }];
        assert.strictEqual(Career.lift(pass, three).pick, 0);
        assert.deepStrictEqual(plain(Career.lift(pass, [{ room: 'L', floor: 1, here: true, x: 6, y: 8 }])), { line: 'the lift has nowhere else to go' });
        assert.deepStrictEqual([plain(Career.lift(null, [])), plain(Career.lift(null, null))], [{ line: PASS }, { line: PASS }]);
    });

    test('every tower\'s lift lists its office floor then its lobby, each on the cell the other floor\'s doors name (#452)', () => {
        const { world, config } = worldWith(false), RM = game('RoomManager'), rooms = world.roomManager.rooms;
        const lobbies = Object.keys(config.rooms).filter((k) => config.rooms[k].lobby);
        assert.ok(lobbies.length >= 24);
        for (const key of lobbies) {
            const up = 'Office' + key.slice('Lobby'.length);
            const upDoor = config.rooms[key].transporters.find((t) => t.targetRoom === up), downDoor = config.rooms[up].transporters.find((t) => t.targetRoom === key);
            const fromLobby = plain(RM.liftFloors(rooms, config.rooms, key)), fromOffice = plain(RM.liftFloors(rooms, config.rooms, up));
            assert.deepStrictEqual(fromLobby, [{ room: up, floor: 2, here: false, x: upDoor.targetX, y: upDoor.targetY }, { room: key, floor: 1, here: true, x: downDoor.targetX, y: downDoor.targetY }], key);
            assert.deepStrictEqual(fromOffice, fromLobby.map((f) => ({ ...f, here: !f.here })), up);
            // the panel holds four floors at most (the desk's height)
            assert.ok(fromLobby.length <= 4, key);
        }
    });

    test('stepped into the lift\'s doors: no pass is one toast, the pass opens the list, and the key held in is not a second answer (#452)', () => {
        const { g, shop, board, toasts, switched } = shiftWith(null);
        g.state = 'idle';
        const walkIn = () => { g.scene.time.now += 1000; g.hold({ x: 0, y: 0 }); Object.assign(g.scene.player, { gridX: 4, gridY: 3, facingX: 0, facingY: -1 }); return g.boardLift(); };
        assert.strictEqual(walkIn(), true);
        assert.deepStrictEqual([toasts.splice(0), g.state], [['the lift wants a pass. the reception desk hands them out'], 'idle']);
        // the key held on bumps the wall ahead: the same answer, not a second toast
        g.hold({ x: 0, y: -1 });
        g.scene.roomManager.interactionAt = (x, y, group) => (group === 'career' && x === 4 && y === 2 ? { kind: 'lift', group } : null);
        assert.strictEqual(g.check(4, 2), true);
        assert.deepStrictEqual(toasts, []);
        // with the pass the list opens, and ESC with the key still held does not reopen it
        shop.career = { job: 'engineer', jobs: { engineer: { merged: 0, shifts: 0, earned: 0 } } };
        assert.strictEqual(walkIn(), true);
        assert.strictEqual(g.state, 'lift');
        board.down('esc'); g.handleInput(); board.up('esc');
        g.hold({ x: 0, y: -1 });
        assert.strictEqual(g.check(4, 2), true);
        assert.deepStrictEqual([g.state, toasts, switched], ['idle', [], []]);
        // open, a step in is nothing more
        walkIn();
        assert.strictEqual(g.boardLift(), false);
        g.leave();
        // on the office floor without a pass the list opens with the cursor on the lobby
        shop.career = null;
        g.scene.roomManager.currentRoom = 'OfficeT';
        walkIn();
        assert.deepStrictEqual([g.state, g.pick, plain(g.floorRows.map((r) => r.name.text))], ['lift', 1, ['2F  Office · you are here', '[ 1F  Lobby ]']]);
        board.down('space'); g.handleInput(); board.up('space');
        assert.deepStrictEqual(plain(switched), [['LobbyT', 6, 8]]);
    });

    test('the computer: no pass points at the desk, standing says to sit, from its chair the ready screen, one answer a bump (#454)', () => {
        const Career = career(), pass = { job: 'engineer', jobs: { engineer: { merged: 0, shifts: 0, earned: 0 } } };
        const NOPASS = 'the computer wants a staff pass. the reception desk downstairs hands them out', SIT = 'the screen faces the chair. sit down to log on';
        // the three answers, and no pass wins over standing
        assert.deepStrictEqual(plain([Career.computer(null, true), Career.computer(null, false), Career.computer(pass, false), Career.computer(pass, true)]),
            [{ line: NOPASS }, { line: NOPASS }, { line: SIT }, { open: true }]);
        const { g, shop, board, toasts, tap } = shiftWith(null);
        g.state = 'idle';
        // an office: a computer at 5,4, its chair below on the player's 5,5
        let seated = true;
        const rm = g.scene.roomManager, lookup = rm.interactionAt;
        rm.interactionAt = (x, y, group) => (group === 'career' && x === 5 && y === 4 ? { kind: 'computer', group } : lookup(x, y, group));
        rm.seatAt = (x, y) => (seated && x === 5 && y === 5 ? { key: 'office-chair_0_0', x, y } : null);
        const bump = () => { g.scene.time.now += 1000; g.hold({ x: 0, y: 0 }); board.down('up', 'w'); const r = g.check(5, 4); board.up('up', 'w'); return r; };
        // no pass, seated: the one toast, no overlay; the key held on is no second toast
        assert.strictEqual(bump(), true);
        assert.deepStrictEqual([toasts.splice(0), g.state], [[NOPASS], 'idle']);
        g.hold({ x: 0, y: -1 });
        assert.strictEqual(g.check(5, 4), true);
        assert.deepStrictEqual(toasts, []);
        // the pass, standing: the sit-down line
        shop.career = pass; seated = false;
        assert.strictEqual(bump(), true);
        assert.deepStrictEqual([toasts.splice(0), g.state], [[SIT], 'idle']);
        // the pass, seated: the ready screen, and the key that bumped is not a press in it
        seated = true;
        assert.strictEqual(bump(), true);
        assert.deepStrictEqual([g.state, g.headText.text, toasts.length], ['ready', 'ENGINEERING', 0]);
        assert.ok(Object.values(board.keys).every((k) => !k._justDown));
        // open, a bump is not answered
        assert.strictEqual(g.check(5, 4), false);
        tap('space');
        assert.strictEqual(g.state, 'playing');
        tap('esc');
        tap('esc');
        assert.strictEqual(g.state, 'idle');
        // left with the bump's direction still held, it does not open again; let go, it does
        g.bump = { cell: '5,4', dx: 0, dy: -1 };
        g.hold({ x: 0, y: -1 });
        assert.strictEqual(g.check(5, 4), true);
        assert.strictEqual(g.state, 'idle');
        g.hold({ x: 0, y: 0 });
        assert.strictEqual(g.check(5, 4), true);
        assert.strictEqual(g.state, 'ready');
    });

    test('the lift opens only the floor list, bumped or stepped into, on either floor (#454)', () => {
        const { g, shop, board, switched } = shiftWith(null);
        shop.career = { job: 'engineer', jobs: { engineer: { merged: 0, shifts: 0, earned: 0 } } };
        const states = [], paint = g.paint.bind(g);
        g.paint = function () { states.push(this.state); paint(); };
        const space = () => { board.down('space'); g.handleInput(); board.up('space'); };
        for (const [room, other] of [['LobbyT', 'OfficeT'], ['OfficeT', 'LobbyT']]) {
            for (const open of [() => g.check(5, 3), () => g.boardLift()]) {
                g.state = 'idle'; g.bump = null;
                g.scene.roomManager.currentRoom = room;
                Object.assign(g.scene.player, { gridX: 5, gridY: 4, facingX: 0, facingY: -1 });
                assert.strictEqual(open(), true);
                assert.strictEqual(g.state, 'lift', room);
                space();
                assert.deepStrictEqual([g.state, switched.splice(0).map((a) => a[0])], ['idle', [other]], room);
            }
        }
        assert.ok(states.length && states.every((s) => s !== 'ready' && s !== 'playing'), states.join());
        // in the source the ready screen is opened once, by the computer
        const code = src('Career.js');
        assert.ok(!/state = 'ready'|clockOn\(\)/.test(code.slice(code.indexOf('    callLift()'), code.indexOf('    go(i'))));
        assert.strictEqual(code.split('this.clockOn()').length, 2);
        const i = code.indexOf('this.clockOn()');
        assert.ok(code.lastIndexOf("hit.kind === 'computer'", i) > code.indexOf('    check(gridX, gridY)') && i < code.indexOf('    boardLift()'));
    });

    test.slow('in every office every desk is a computer sat at from its own chair (#454)', () => {
        const { world, config } = worldWith(false), RM = game('RoomManager'), rooms = world.roomManager.rooms;
        const offices = Object.keys(config.rooms).filter((k) => config.rooms[k].office);
        assert.ok(offices.length >= 24);
        const LINE = 'an office computer: sat at from its chair, opens a shift of the job you hold: five tickets against a clock, paid at the end (needs the staff pass from the reception desk); bumped standing, it says to sit down';
        for (const key of offices) {
            const stop = RM.liftStop(rooms, config.rooms, key);
            assert.ok(stop, key);
            world.enter(key, stop.x, stop.y);
            const reach = world.reachable(), kinds = new Set(), desks = [];
            for (let y = 0; y < world.h; y++) {
                for (let x = 0; x < world.w; x++) {
                    const hit = world.interactionAt(x, y);
                    if (hit) kinds.add(`${hit.group}/${hit.kind}`);
                }
            }
            assert.deepStrictEqual([...kinds].sort(), ['career/computer', 'career/lift', 'flavour/beer-fridge', 'flavour/kitchenette',
                'flavour/office-view', 'flavour/ping-pong', 'water/water'], key);
            for (const layer of world.room.layers) {
                for (const [cell, sprite] of Object.entries(layer.tiles)) if (sprite === 'office-desk-computer_0_0') desks.push(cell.split(',').map(Number));
            }
            assert.strictEqual(desks.length, 10, key);
            for (const [x, y] of desks) {
                const hit = world.interactionAt(x, y);
                assert.deepStrictEqual([hit.group, hit.kind], ['career', 'computer'], `${key} ${x},${y}`);
                assert.strictEqual(world.describe(hit), LINE);
                // the chair below: a solid seat, sat on from a cell that can be walked to
                assert.ok(world.seatAt(x, y + 1) && world.blocked.has(`${x},${y + 1}`), `${key} ${x},${y + 1}: a chair`);
                const from = [[x - 1, y + 1], [x + 1, y + 1], [x, y + 2]].find(([fx, fy]) => reach.has(`${fx},${fy}`) && world.canSit(fx, fy, x, y + 1));
                assert.ok(from, `${key} ${x},${y + 1}: the chair is reached`);
                world.player.gridX = x; world.player.gridY = y + 1;
                const out = world.step('n');
                assert.deepStrictEqual(plain([out.moved, out.bumped, out.interaction && out.interaction.kind]), [false, [x, y], 'computer'], `${key} ${x},${y}`);
            }
            const lint = world.lint(key);
            assert.strictEqual(JSON.stringify([lint.errors, lint.warns]), '[{},{}]', key);
        }
        const office = { floor: 2, host: 'Town', lobby: 'LobbyT' };
        assert.deepStrictEqual(plain(game('Interactions').match('office-desk-computer_0_0', { interior: true, shopEnabled: false, office }, game('Shop').VENUES)),
            { kind: 'computer', group: 'career', footprint: true });
    });

    // ------------------------------------------------------------------ the Software Architect's shift (#491)
    const architect = (record = { merged: 0, shifts: 0, earned: 0 }, touch) => shiftWith(record, 0, touch, 'architect');
    const cellOf = (g, kind) => g.board.boxes.find((b) => b.kind === kind);
    const tapLink = (g, A, key) => { for (const kind of A.ends(key)) { const c = cellOf(g, kind); g.tapCell(c.x, c.y); } };

    test('the architect plays the diagram game and the engineer the arrow row: a JOBS row says which (#491)', () => {
        const Career = career();
        assert.strictEqual(Career.job('architect').game, 'diagram');
        assert.strictEqual(Career.job('engineer').game, undefined);
        assert.strictEqual(Career.job('designer').game, 'layout');
        const { g, tap } = shiftWith({ merged: 0, shifts: 0, earned: 0 });
        assert.strictEqual(g.rulesText.text, 'press the arrows in order. a wrong one fails the build and the ticket starts again');
        assert.strictEqual(g.diagram, null);
        tap('space');
        assert.deepStrictEqual([g.board, g.tickets, g.seq.length], [null, null, 3]);
        assert.strictEqual(g.hintText.text, 'arrows to type    ESC to clock off');
    });

    test('a Trainee Architect\'s clean shift: five diagrams fixed, paid once at the end with the bonus (#491)', () => {
        const { g, shop, tap, ticket, timers, toasts, A } = architect();
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.rulesText.text], ['ARCHITECTURE', 'Trainee Architect', A.RULES]);
        assert.strictEqual(g.termsText.text, '5 tickets · 20s · ¥12 a ticket · +¥20 for a clean shift');
        assert.ok(g.diagram.cells.every((c) => !c.visible), 'the board takes taps on the ready screen');
        tap('space');
        assert.strictEqual(g.state, 'playing');
        assert.deepStrictEqual([g.tickets.length, g.seq.length, g.clockMs], [5, 0, 20000]);
        assert.strictEqual(g.board, g.tickets[0].board);
        assert.ok(g.diagram.cells.every((c) => c.visible));
        for (let n = 0; n < 5; n++) {
            const t = g.tickets[n];
            assert.deepStrictEqual([g.headText.text, g.nameText.text], [`TICKET ${n + 1}/5`, t.spec.name]);
            assert.strictEqual(g.noteText.text, A.progress(t.spec, t.board));
            assert.ok(/^\d+ of \d+ drawn$/.test(g.noteText.text), g.noteText.text);
            // the spec's boxes are labelled in their plan cells, the board's on theirs
            assert.deepStrictEqual(g.diagram.spec.filter((o) => o.visible).map((o) => o.text), plain(t.plan).map((p) => p.kind));
            assert.deepStrictEqual(g.diagram.boxes.filter((o) => o.visible).map((o) => o.text), plain(t.board.boxes).map((b) => b.kind));
            ticket();
            if (n < 4) {
                assert.deepStrictEqual([g.merged, g.statusText.text], [n + 1, 'MERGED']);
                assert.strictEqual(g.board, g.tickets[n + 1].board);
                assert.strictEqual(shop.money, 1000, 'paid before the shift ended');
            }
        }
        assert.strictEqual(g.state, 'result');
        assert.strictEqual(shop.money, 1080);
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.payText.text, g.bonusText.text],
            ['SHIFT COMPLETE', '5/5 merged', '+¥60', 'clean shift +¥20']);
        assert.deepStrictEqual(plain(shop.career.jobs.architect), { merged: 5, shifts: 1, earned: 80 });
        assert.strictEqual(shop.saves, 1, 'saved once, as the shift ended');
        assert.deepStrictEqual(toasts, ['★ achievement: First Paycheck']);
        assert.ok(timers.every((t) => t.removed), 'a timer outlived the shift');
        const d = g.diagram, labels = d.spec.concat(d.boxes, d.tray, [d.specTitle, d.trayTitle]);
        assert.ok(labels.every((o) => !o.visible) && d.cells.every((c) => !c.visible), 'the diagram is still up on the result');
        // another shift from the result: a new board, and ESC leaves
        tap('space'); tap('space');
        assert.deepStrictEqual([g.state, g.merged], ['playing', 0]);
        assert.strictEqual(g.board, g.tickets[0].board);
        tap('esc'); tap('esc');
        assert.deepStrictEqual([g.state, g.board, g.tickets, g.diagram], ['idle', null, null, null]);
    });

    test('a link that is not in the spec is no miss: the progress line says so, and undone the ticket merges (#491)', () => {
        const { g, shop, tap, ticket, A } = architect();
        tap('space');
        const t = g.tickets[0], kinds = plain(t.board.boxes).map((b) => b.kind);
        const pairs = [];
        for (let i = 0; i < kinds.length; i++) for (let j = i + 1; j < kinds.length; j++) pairs.push(A.link(kinds[i], kinds[j]));
        const wrong = pairs.find((k) => !t.spec.links.includes(k) && !t.board.links.includes(k));
        assert.ok(wrong, 'no pair to draw a wrong link between');
        const before = g.noteText.text;
        tapLink(g, A, wrong);
        assert.ok(g.board.links.includes(wrong));
        assert.deepStrictEqual([g.merged, g.statusText.text, shop.money], [0, '', 1000]);
        assert.strictEqual(g.noteText.text, before + ' · 1 too many');
        tapLink(g, A, wrong);
        assert.ok(!g.board.links.includes(wrong));
        assert.strictEqual(g.noteText.text, before);
        // every arrow at once moves nothing
        const at = plain(g.board.cursor);
        tap('up', 'down', 'left', 'right');
        assert.deepStrictEqual(plain(g.board.cursor), at);
        ticket();
        assert.strictEqual(g.merged, 1);
    });

    test('the touch pad: a direction pressed while one across it is held is dropped; a diagonal moves diagonally (#491)', () => {
        for (const touch of [true, false]) {
            const { g, board, tap, A } = architect(undefined, touch);
            tap('space');
            const home = plain(A.HOME);
            assert.deepStrictEqual(plain(g.board.cursor), home);
            board.down('w'); g.handleInput();
            assert.deepStrictEqual(plain(g.board.cursor), { x: home.x, y: home.y - 1 });
            board.down('d'); g.handleInput();
            assert.deepStrictEqual(plain(g.board.cursor), touch ? { x: home.x, y: home.y - 1 } : { x: home.x + 1, y: home.y - 1 }, `touch ${touch}`);
            board.up('w', 'd'); g.handleInput();
            const diag = architect(undefined, touch);
            diag.tap('space');
            diag.tap('w', 'd');
            assert.deepStrictEqual(plain(diag.g.board.cursor), { x: home.x + 1, y: home.y - 1 }, `touch ${touch}`);
        }
    });

    test('a click or tap on a board cell moves there and acts: two taps draw a link; nothing off shift (#491)', () => {
        const { g, tap, A } = architect();
        g.tapCell(0, 0);
        assert.deepStrictEqual([g.state, g.board], ['ready', null]);
        tap('space');
        const t = g.tickets[0];
        const missing = t.spec.links.filter((l) => !t.board.links.includes(l));
        assert.strictEqual(missing.length, 1, 'a Trainee\'s ticket is one link not drawn');
        const [p] = A.ends(missing[0]).map((k) => cellOf(g, k));
        g.tapCell(p.x, p.y);
        assert.deepStrictEqual(plain(g.board.cursor), { x: p.x, y: p.y });
        assert.strictEqual(g.board.held, cellOf(g, A.ends(missing[0])[0]).kind);
        const q = cellOf(g, A.ends(missing[0])[1]);
        g.tapCell(q.x, q.y);
        assert.deepStrictEqual([g.merged, g.statusText.text], [1, 'MERGED']);
        assert.strictEqual(g.board, g.tickets[1].board);
        // outside the grid is nothing
        g.tapCell(-1, 0); g.tapCell(9, 9);
        assert.strictEqual(g.board, g.tickets[1].board);
        tap('esc');
        assert.strictEqual(g.state, 'result');
        const left = g.board;
        g.tapCell(0, 0); g.tapCell(1, 1);
        assert.deepStrictEqual([g.state, g.board === left, g.merged], ['result', true, 1]);
    });

    test('an architect\'s shift ends by ESC or the clock with the merged tickets paid and no bonus (#491)', () => {
        const quit = architect();
        quit.tap('space');
        quit.ticket(); quit.ticket(); quit.tap('up');
        quit.tap('esc');
        assert.deepStrictEqual([quit.g.state, quit.shop.money], ['result', 1024]);
        assert.deepStrictEqual([quit.g.headText.text, quit.g.nameText.text, quit.g.payText.text, quit.g.bonusText.visible],
            ['CLOCKED OFF', '2/5 merged', '+¥24', false]);
        assert.deepStrictEqual(plain(quit.shop.career.jobs.architect), { merged: 2, shifts: 1, earned: 24 });
        // ESC and SPACE on one frame: the ESC
        const both = architect();
        both.tap('space');
        const A = both.A, t = both.g.tickets[0], key = t.spec.links.find((l) => !t.board.links.includes(l));
        const [p, q] = A.ends(key).map((k) => cellOf(both.g, k));
        both.g.tapCell(p.x, p.y);
        both.g.board = Object.assign({}, both.g.board, { cursor: { x: q.x, y: q.y } });
        both.tap('space', 'esc');
        assert.deepStrictEqual([both.g.state, both.g.merged, both.g.headText.text], ['result', 0, 'CLOCKED OFF']);
        // the clock running out after two merges
        const slow = architect();
        slow.tap('space');
        slow.ticket(); slow.ticket();
        slow.g.scene.time.now += 20000;
        slow.timeUp().callback();
        assert.deepStrictEqual([slow.g.headText.text, slow.g.nameText.text, slow.g.payText.text, slow.g.bonusText.visible],
            ['TIME\'S UP', '2/5 merged', '+¥24', false]);
        assert.deepStrictEqual([slow.shop.money, slow.shop.saves], [1024, 1]);
        assert.deepStrictEqual(plain(slow.shop.career.jobs.architect), { merged: 2, shifts: 1, earned: 24 });
    });

    test('no press outlives its screen in an architect\'s shift: the ready screen\'s keys and the last SPACE (#491)', () => {
        const { g, tap, ticket } = architect();
        tap('up'); tap('left'); tap('s'); tap('d'); tap('enter', 'esc');
        assert.strictEqual(g.state, 'idle');
        g.state = 'ready'; g.render();
        tap('up'); tap('a');
        tap('space');
        assert.strictEqual(g.board, g.tickets[0].board);
        g.finish(false); tap('space');
        assert.strictEqual(g.state, 'ready');
        tap('space', 'up', 'left');
        g.handleInput();
        assert.deepStrictEqual([g.state, g.board === g.tickets[0].board], ['playing', true]);
        for (let n = 0; n < 5; n++) ticket();
        assert.strictEqual(g.state, 'result');
        g.handleInput();
        assert.strictEqual(g.state, 'result', 'the SPACE that drew the last link skipped the result');
    });

    test('a Design Intern\'s clean shift: three presses a ticket, MERGED after each, paid once at the end (#460)', () => {
        const { g, shop, tap, ticket, solve, play, timers, toasts } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, 'designer');
        assert.deepStrictEqual([g.headText.text, g.nameText.text], ['DESIGN', 'Design Intern']);
        tap('space');
        assert.strictEqual(g.state, 'playing');
        assert.strictEqual(g.clockMs, 20000);
        assert.strictEqual(g.layouts.length, 5);
        assert.strictEqual(g.layout, g.layouts[0]);
        assert.deepStrictEqual(plain(g.seq), []);
        assert.strictEqual(new Set(g.names).size, 5);
        for (let n = 0; n < 5; n++) {
            assert.deepStrictEqual([g.headText.text, g.nameText.text], [`TICKET ${n + 1}/5`, g.layouts[n].name]);
            const inputs = solve();
            assert.strictEqual(inputs.length, 3);
            inputs.slice(0, 2).forEach(play);
            assert.strictEqual(shop.money, 1000, 'paid before the shift ended');
            assert.strictEqual(g.merged, n);
            play(inputs[2], 2);
            if (n < 4) assert.deepStrictEqual([g.merged, g.layout === g.layouts[n + 1], g.statusText.text], [n + 1, true, 'MERGED']);
        }
        assert.strictEqual(g.state, 'result');
        assert.strictEqual(shop.money, 1080);
        assert.deepStrictEqual([g.headText.text, g.nameText.text, g.payText.text, g.bonusText.text], ['SHIFT COMPLETE', '5/5 merged', '+¥40', 'clean shift +¥40']);
        assert.deepStrictEqual(plain(shop.career.jobs.designer), { merged: 5, shifts: 1, earned: 80 });
        assert.strictEqual(shop.saves, 1);
        assert.deepStrictEqual(toasts, ['★ achievement: First Paycheck']);
        assert.ok(timers.every((t) => t.removed), 'a timer outlived the shift');
        // the SPACE that snapped the last guide did not skip the result
        g.handleInput();
        assert.strictEqual(g.state, 'result');
        // another shift from the result plays new layouts
        tap('enter'); tap('space');
        assert.deepStrictEqual([g.state, g.merged, g.layout === g.layouts[0]], ['playing', 0, true]);
        for (let n = 0; n < 5; n++) ticket();
        assert.deepStrictEqual(plain(shop.career.jobs.designer), { merged: 10, shifts: 2, earned: 160 });
        tap('esc');
        assert.deepStrictEqual([g.state, g.layout, g.layouts], ['idle', null, null]);
    });

    test('a wrong snap is MISALIGNED: the layout starts again and nothing is lost; every arrow at once moves nothing (#460)', () => {
        const { g, shop, tap, ticket, play, solve } = shiftWith({ merged: 50, shifts: 10, earned: 2000 }, 0, false, 'designer');
        tap('space');
        assert.strictEqual(g.level.title, 'Senior Designer');
        assert.strictEqual(g.clockMs, 30000);
        ticket();
        assert.strictEqual(g.merged, 1);
        const layout = g.layout, start = plain(layout.start);
        assert.strictEqual(layout.targets.length, 2);
        // the first guide snapped, then SPACE again on it: it is not the lit one any more
        const first = solve().slice(0, solve().indexOf('snap') + 1);
        first.forEach(play);
        assert.strictEqual(g.layout.done, 1);
        tap('space');
        assert.deepStrictEqual([g.layout.x, g.layout.y, g.layout.done, g.statusText.text], [start.x, start.y, 0, 'MISALIGNED']);
        assert.deepStrictEqual(plain(g.layout.targets), plain(layout.targets), 'the layout changed under the player');
        assert.strictEqual(g.layout.name, layout.name);
        assert.deepStrictEqual([g.merged, shop.money], [1, 1000]);
        g.scene.time.now += 599; g.updateClock();
        assert.strictEqual(g.statusText.text, 'MISALIGNED');
        g.scene.time.now += 1; g.updateClock();
        assert.strictEqual(g.statusText.text, '');
        // every arrow at once moves nothing, and a frame with nothing pressed is nothing
        const before = g.layout;
        tap('up', 'down', 'left', 'right');
        g.handleInput();
        assert.strictEqual(g.layout, before);
        ticket();
        assert.strictEqual(g.merged, 2);
        assert.strictEqual(shop.money, 1000);
    });

    test('ESC in a Designer\'s shift clocks off with what is merged; ESC with a snap is the ESC; the clock runs out the same (#460)', () => {
        const quit = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, 'designer');
        quit.tap('space');
        quit.ticket(); quit.ticket(); quit.play(quit.solve()[0], 0);
        quit.tap('esc');
        assert.deepStrictEqual([quit.g.state, quit.shop.money, quit.g.headText.text, quit.g.nameText.text, quit.g.payText.text, quit.g.bonusText.visible],
            ['result', 1016, 'CLOCKED OFF', '2/5 merged', '+¥16', false]);
        assert.deepStrictEqual(plain(quit.shop.career.jobs.designer), { merged: 2, shifts: 1, earned: 16 });

        const both = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, 'designer');
        both.tap('space');
        for (let n = 0; n < 4; n++) both.ticket();
        both.solve().slice(0, -1).forEach(both.play);
        both.tap('space', 'esc');
        assert.deepStrictEqual([both.g.state, both.g.headText.text, both.shop.money], ['result', 'CLOCKED OFF', 1032]);

        const slow = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, 'designer');
        slow.tap('space');
        slow.ticket();
        slow.timeUp().callback();
        assert.deepStrictEqual([slow.g.headText.text, slow.g.nameText.text, slow.shop.money], ['TIME\'S UP', '1/5 merged', 1008]);
    });

    test('no press outlives its screen in a Designer\'s shift: the ready screen\'s keys and the SPACE that starts it move nothing (#460)', () => {
        const { g, tap } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, 'designer');
        tap('up'); tap('left'); tap('s'); tap('d');
        assert.strictEqual(g.state, 'ready');
        tap('space');
        assert.deepStrictEqual([g.state, g.layout === g.layouts[0], g.statusText.text], ['playing', true, '']);
        g.finish(false); tap('space');
        tap('space', 'up', 'left');
        g.handleInput();
        assert.deepStrictEqual([g.state, g.layout === g.layouts[0], g.statusText.text], ['playing', true, '']);
    });

    test('the engineer\'s shift still types rows: no layout, a row of len, the arrows\' hint (#460)', () => {
        const Career = career();
        assert.strictEqual(Career.job('designer').game, 'layout');
        assert.strictEqual(Career.job('engineer').game, undefined);
        for (const job of ['engineer']) {
            const { g, tap } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, job);
            tap('space');
            assert.deepStrictEqual([g.layout, g.layouts, g.seq.length, g.hintText.text], [null, null, 3, 'arrows to type    ESC to clock off'], job);
        }
    });

    test('the Designer\'s grid is drawn with the stub\'s calls only, centred on the row\'s spot, the block last (#460)', () => {
        const { g, tap } = shiftWith({ merged: 0, shifts: 0, earned: 0 }, 0, false, 'designer');
        const calls = [];
        g.row = new Proxy({}, { get: (_, name) => (...args) => calls.push([name, ...args]) });
        tap('space');
        const names = new Set(calls.map((c) => c[0]));
        assert.ok([...names].every((n) => ['clear', 'fillStyle', 'fillRect', 'lineStyle', 'strokeRect'].includes(n)), [...names].join());
        const cells = calls.filter((c) => c[0] === 'strokeRect' && c[3] === 48);
        assert.strictEqual(cells.length, 15);
        assert.deepStrictEqual(cells[0].slice(1), [640 - 120, 400 - 72, 48, 48]);
        const L = g.layout, last = calls[calls.length - 1];
        assert.deepStrictEqual(last, ['fillRect', 520 + L.x * 48 + 12, 328 + L.y * 48 + 12, 24, 24]);
    });
};
