// Townsfolk (issue #467): NPCs marked `local` that live in a town and wander its open ground. They wear the
// cast's sprite sets, so the places that list the cast leave them out, and a local steps out while a cast NPC
// of its look is in the room (castLooks).
module.exports = ({ test, assert, fs, path, GV2, game, load, realConfig }) => {
    const DAY = '2031-01-02', LATER = '2031-01-03';
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const local = (name, look, gridX, gridY) => ({ name, sprite: `${look}_front`, gridX, gridY, local: true, dialogue: ['hi', 'bye'] });

    test('castLooks: the looks of the cast present in a room on a date, never a local\'s (#467)', () => {
        const castLooks = game('castLooks'), T = game('Trips');
        const trips = T.of({ trips: [{ id: 't', start: '2031-01-01', end: '2031-01-05', members: ['julia'] },
            { id: 'u', start: '2031-03-01', end: '2031-03-05', members: ['bailey'] }] });
        const npcs = [
            { name: 'Bailey', sprite: 'bailey_front', gridX: 1, gridY: 1 },
            { name: 'Dylan', sprite: 'dylan_front', gridX: 2, gridY: 1, states: { [LATER]: { present: false } } },
            { name: 'Julia', sprite: 'julia_side', gridX: 3, gridY: 1, trip: 't' },
            local('Angler', 'khoi', 4, 1),
        ];
        assert.deepStrictEqual(plain([...castLooks(npcs, DAY, trips)].sort()), ['bailey', 'dylan', 'julia']);
        // absent on its date, or outside its trip: its look is free (on the next trip, an earlier trip's state is history)
        assert.deepStrictEqual(plain([...castLooks(npcs, LATER, trips)].sort()), ['bailey', 'julia']);
        assert.deepStrictEqual(plain([...castLooks(npcs, '2031-03-02', trips)].sort()), ['bailey', 'dylan']);
        assert.deepStrictEqual(plain([...castLooks([], DAY, trips)]), []);
        assert.deepStrictEqual(plain([...castLooks(undefined, DAY, trips)]), []);
    });

    test('a local is not cast: membersByRoom leaves it out and still lists the member beside it (#467)', () => {
        const T = game('Trips');
        const config = {
            game: { gridSize: 64, worldWidth: 640, worldHeight: 640 },
            trips: [{ id: 't', start: '2031-01-01', end: '2031-01-05', members: ['bailey', 'khoi'] }],
            rooms: {
                Town: { name: 'Town', npcs: [{ name: 'Bailey', sprite: 'bailey_front', gridX: 2, gridY: 3 }, local('Angler', 'khoi', 6, 6)] },
                Yard: { name: 'Yard', npcs: [local('Gardener', 'bailey', 1, 1)] },
            },
        };
        assert.deepStrictEqual(plain(T.membersByRoom(config, DAY)), [{ room: 'Town', name: 'Town', members: [{ name: 'Bailey', x: 2, y: 3 }] }]);
    });

    test('nobody meets a double: a local steps out while a cast NPC of its look is in the room (#467)', () => {
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const floor = { name: 'Floor', z: 0, collision: false, tiles: {} };
        const room = (npcs) => ({ name: 'R', objects: [], transporters: [], layers: [floor], npcs });
        const world = (rooms, state) => new (game('WorldModel'))({
            game: { gridSize: 64, worldWidth: 640, worldHeight: 640, npcWanderRadius: 2 },
            player: { startRoom: 'Town', startX: 0, startY: 0, sprite: 'james_front' },
            rooms,
        }, { exists: () => true, sizeOf: () => [1, 1] }, Object.assign({ date: DAY }, state));
        const names = (w, key) => plain(w.npcsIn(key).map((n) => n.name).sort());
        const bailey = { name: 'Bailey', sprite: 'bailey_front', gridX: 2, gridY: 2, states: { [LATER]: { present: false } } };
        const rooms = { Town: room([bailey, local('Gardener', 'bailey', 6, 6), local('Angler', 'khoi', 8, 8)]), Yard: room([]) };
        // Bailey is in town on DAY: the Gardener, who wears Bailey's look, is out; on LATER Bailey is not
        assert.deepStrictEqual(names(world(rooms), 'Town'), ['Angler', 'Bailey']);
        assert.deepStrictEqual(names(world(rooms, { date: LATER }), 'Town'), ['Angler', 'Gardener']);
        // playing as the look hides it whoever else is about
        assert.deepStrictEqual(names(world(rooms, { date: LATER, as: 'bailey' }), 'Town'), ['Angler']);
        // a cast NPC of that look in another room changes nothing
        const apart = { Town: room([local('Gardener', 'bailey', 6, 6)]), Yard: room([Object.assign({}, bailey, { states: {} })]) };
        assert.deepStrictEqual(names(world(apart), 'Town'), ['Gardener']);
        assert.deepStrictEqual(names(world(apart), 'Yard'), ['Bailey']);
    });

    test('every wandering local in config.json: outdoors, two undated lines, a cast look, a unique role name (#467)', () => {
        const raw = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const stations = raw.stations || {}, meta = raw.spriteMetadata || {};
        const looks = new Set(Object.keys(meta).map((k) => k.replace(/_(front|back|side)$/, '')));
        const names = new Map();
        for (const room of Object.values(raw.rooms)) for (const npc of room.npcs || []) names.set(npc.name, (names.get(npc.name) || 0) + 1);
        const banned = ['states', 'trip', 'stay', 'present', 'photo', 'voice', 'drinkingGameOpponent'];
        for (const [key, room] of Object.entries(raw.rooms)) {
            const locals = (room.npcs || []).filter((n) => n.local && !n.stationary);
            for (const n of locals) {
                const who = `${key} ${n.name}`;
                assert.ok(!room.interior && !stations[key], `${who} is not outdoors`);
                assert.ok(Number.isInteger(n.gridX) && Number.isInteger(n.gridY), `${who} has no cell`);
                assert.ok(Array.isArray(n.dialogue) && n.dialogue.length === 2, `${who} has ${(n.dialogue || []).length} lines`);
                for (const line of n.dialogue) assert.ok(typeof line === 'string' && line.trim() && line.length <= 100, `${who}: ${line}`);
                for (const k of banned) assert.ok(!(k in n), `${who} has ${k}`);
                const look = n.sprite.replace(/_front$/, '');
                assert.strictEqual(n.sprite, `${look}_front`, who);
                assert.ok(meta[`${look}_back`] && meta[`${look}_side`] && meta[`${look}_front`], `${who}: ${look} is no sprite set`);
                assert.notStrictEqual(look, 'james', `${who} wears the default player's look`);
                assert.deepStrictEqual(n.directionalSprites, { down: `${look}_front`, left: '', right: `${look}_side`, up: `${look}_back` }, who);
                assert.deepStrictEqual(n.autoFlip, { horizontal: true, vertical: false }, who);
                assert.ok(/^[A-Z][a-z]{2,8}$/.test(n.name), `${who}: not a role name`);
                assert.strictEqual(names.get(n.name), 1, `${who}: the name is used by another NPC`);
                assert.ok(!looks.has(n.name.toLowerCase()), `${who}: the name is a sprite set's`);
            }
            assert.strictEqual(new Set(locals.map((n) => n.sprite)).size, locals.length, `two locals of ${key} share a look`);
            for (const a of locals) for (const b of locals) {
                if (a !== b) assert.ok(Math.max(Math.abs(a.gridX - b.gridX), Math.abs(a.gridY - b.gridY)) >= 5, `${key}: ${a.name} and ${b.name} are too close`);
            }
        }
    });

    test('every outdoor town has two or three wandering locals (#467)', () => {
        const raw = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const towns = Object.entries(raw.rooms).filter(([key, room]) => !room.interior && !(raw.stations || {})[key]);
        assert.ok(towns.length >= 19, towns.length);
        for (const [key, room] of towns) {
            const n = (room.npcs || []).filter((npc) => npc.local && !npc.stationary).length;
            assert.ok(n >= 2 && n <= 3, `${key} has ${n} townsfolk`);
        }
    });

    // The page loads Trips as a class on window, not its methods as globals: a bare `baseOf(...)` in
    // GameScene.syncNpcPresence threw at boot and the game never started (#532). The terminal tools did not
    // see it, since tools/world-model.js has its own `baseOf`. `of`, `cell`, `cycle` and `list` are skipped:
    // they are common words (`for (... of (...))`, a local `cell(...)`) that do not mean Trips.
    test('no game script calls a Trips method bare, as if the page defined it globally (#532)', () => {
        const trips = fs.readFileSync(path.join(GV2, 'src', 'utils', 'Trips.js'), 'utf8');
        const names = [...trips.matchAll(/^\s*static\s+(\w+)\s*\(/gm)].map((m) => m[1])
            .filter((n) => !['of', 'cell', 'cycle', 'list'].includes(n));
        assert.ok(names.includes('baseOf'), 'Trips.baseOf is found');
        const files = [];
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.js') && e.name !== 'Trips.js') files.push(p);
        });
        walk(path.join(GV2, 'src'));
        const bare = [];
        for (const file of files) {
            const lines = fs.readFileSync(file, 'utf8').split('\n').map((l) => l.replace(/\/\/.*$/, ''));
            const text = lines.join('\n');
            for (const n of names) {
                const defined = new RegExp(`function\\s+${n}\\b|\\b(const|let|var)\\s+${n}\\b|^\\s*(static\\s+|async\\s+)?${n}\\s*\\([^)]*\\)\\s*\\{`, 'm');
                if (defined.test(text)) continue;
                const call = new RegExp(`(?<![.\\w$])${n}\\s*\\(`);
                lines.forEach((l, i) => { if (call.test(l)) bare.push(`${path.relative(GV2, file)}:${i + 1} ${n}(`); });
            }
        }
        assert.deepStrictEqual(bare, [], 'call these as Trips.<name>(...)');
    });
};
