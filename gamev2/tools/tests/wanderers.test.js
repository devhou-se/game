module.exports = ({ test, assert, fs, path, GV2, game, load, worldWith, require }) => {
    // A made-up room from a picture: '#' a wall (a collider), '.' floor, 'T' a transporter (into the
    // room's own first floor cell), 'V' a vending machine on a collider. The player starts on the
    // first floor cell; `npcs` are [name, x, y, extra].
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
    const found = (rows, npcs) => Object.fromEntries(roomFrom(rows, npcs).wanderers([DAY]).map(q => [q.name, q.why]));

    test('a wanderer in a doorway is in the way, one in open ground is not (#465)', () => {
        const yard = [
            '###T####',
            '........',
            '........',
            '........',
            '........',
            '........',
        ];
        const got = found(yard, [['Door', 3, 1], ['Open', 4, 4], ['Below', 3, 3]]);
        assert.deepStrictEqual(Object.keys(got), ['Door'], JSON.stringify(got));
        assert.ok(got.Door.startsWith('stands in the doorway at 3,0'), got.Door);
        assert.ok(got.Door.includes('shuts the way through 3,1'), got.Door);
        // stationary keeps an NPC on its cell: it is the survey's, not the wanderers'
        assert.deepStrictEqual(found(yard, [['Door', 3, 1, { stationary: true }]]), {});
        // two cells under the door its box takes in the door's front cell, but it never steps onto it
        assert.deepStrictEqual(found(yard, [['Below', 3, 2]]), {});
        const [q] = roomFrom(yard, [['Door', 3, 1]]).wanderers([DAY]);
        assert.strictEqual(q.key, 'Yard 3,1 Door');
        assert.strictEqual(q.text, `Door can get in the way (${DAY}): ${q.why}`);
    });

    test('a wanderer who can shut a gap, take a counter\'s only front cell, or is walled in (#465)', () => {
        const gap = [
            '....#....',
            '....#....',
            '....#....',
            '.........',
            '....#....',
            '....#....',
        ];
        const near = found(gap, [['Near', 2, 3]]);
        assert.ok(/^shuts the way through .*\b4,3\b/.test(near.Near), JSON.stringify(near));
        // the cell before the gap shuts it too (whatever is beyond is reached through it), so four cells off
        assert.deepStrictEqual(found(gap, [['Far', 0, 3]]), {});
        const shop = [
            '..###',
            '..#V#',
            '.....',
            '.....',
            '.....',
        ];
        const at = found(shop, [['Shopper', 3, 4]]);
        assert.strictEqual(at.Shopper, 'takes 3,2, the only cell the vending at 3,1 is used from');
        const open = shop.slice();
        open[1] = '...V#';
        assert.deepStrictEqual(found(open, [['Shopper', 3, 4]]), {}, 'a second front cell: nobody is kept from the machine');
        const sealed = [
            '.....',
            '..#..',
            '.#.#.',
            '..#..',
            '.....',
        ];
        const world = roomFrom(sealed, [['Inside', 2, 2]]);
        assert.strictEqual(world.wanderers([DAY]).length, 0, 'one nobody can walk up to is the survey\'s');
        assert.ok(world.survey([DAY]).problems.some(p => p.text === `Inside cannot be walked up to (${DAY})`));
    });

    test('wanderCells, inTheWay and shopFronts on hand-made cells (#465)', () => {
        const WorldModel = game('WorldModel');
        const set = (s) => new Set(s.split(' '));
        const sorted = (cells) => [...cells].sort().join(' ');
        // a 4x1 corridor 0,0..3,0 and a cell 0,1 below it; box x 0..2; a doorway at 0,1
        const free = set('0,0 1,0 2,0 3,0 0,1');
        const box = { minGridX: 0, maxGridX: 2, minGridY: 0, maxGridY: 1 };
        assert.strictEqual(sorted(WorldModel.wanderCells([1, 0], box, free, (x, y) => x === 0 && y === 1)), '0,0 1,0 2,0',
            'the box edge stops it at 2,0 and the doorway at 0,1');
        assert.strictEqual(sorted(WorldModel.wanderCells([1, 0], box, set('1,0 2,0'), () => false)), '1,0 2,0', 'a wall stops it');
        // the pipeline's own cases (walls_in in tools/blog_to_npc.py)
        const lane = set('0,0 1,0 2,0');
        assert.strictEqual(WorldModel.inTheWay(1, 0, lane), true, 'the middle of a one-cell lane');
        const open = new Set();
        for (let x = 0; x < 5; x++) for (let y = 0; y < 5; y++) open.add(x + ',' + y);
        assert.strictEqual(WorldModel.inTheWay(2, 2, open), false, 'open ground');
        assert.strictEqual(WorldModel.inTheWay(0, 2, open), false, 'beside a wall (the room edge)');
        const deadEnd = new Set(open);
        deadEnd.add('5,2');
        deadEnd.add('6,2');   // a two-cell dead end off the east side
        assert.strictEqual(WorldModel.inTheWay(5, 2, deadEnd), true, 'the mouth of a dead end');
        assert.strictEqual(WorldModel.inTheWay(9, 9, open), true, 'no free neighbour at all');
        // two touching machines are one fixture, used from the cells round both
        const machines = [{ kind: 'vending', group: 'shop', x: 1, y: 0, w: 1, h: 1 }, { kind: 'vending', group: 'shop', x: 2, y: 0, w: 1, h: 1 },
            { kind: 'clock', group: 'clock', x: 4, y: 0, w: 1, h: 1 }];
        const fronts = WorldModel.shopFronts(machines, set('0,0 1,1 2,1 3,0 4,1'));
        assert.strictEqual(fronts.length, 1);
        assert.deepStrictEqual([fronts[0].kind, fronts[0].x, fronts[0].y, sorted(fronts[0].cells)], ['vending', 1, 0, '0,0 1,1 2,1 3,0']);
    });

    test.slow('the committed world holds only the recorded wanderers in the way (#465)', () => {
        const { world, run, config } = worldWith(true);
        const findings = world.wanderers(run('WorldModel').surveyDates(config));
        const known = JSON.parse(fs.readFileSync(path.join(GV2, 'tools', 'wanderers_known.json'), 'utf8')).known;
        // a new offender and a stale line both fail: move the NPC to open ground, or take its line out
        assert.deepStrictEqual(Object.fromEntries(findings.map(q => [q.key, q.why])), known);
        const stationary = new Set();
        for (const [room, r] of Object.entries(config.rooms)) for (const n of r.npcs || []) if (n.stationary) stationary.add(`${room} ${n.name}`);
        for (const q of findings) assert.ok(!stationary.has(`${q.key.split(' ')[0]} ${q.name}`), q.key);
    });

    test('play.js check and wanderers name a wanderer beside its door, and --no-wanderers leaves it out (#465)', () => {
        const { spawnSync } = require('child_process');
        const os = require('os');
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gamev2-wanderers-'));
        // open ground with a door in the middle (the survey's own reach has the NPCs in it, so a door
        // in a wall with Doorman in front would be reported as cut off too)
        const file = path.join(tmp, 'config.json');
        fs.writeFileSync(file, JSON.stringify({
            game: { gridSize: 64, worldWidth: 384, worldHeight: 320, npcWanderRadius: 2 },
            player: { startRoom: 'Yard', startX: 4, startY: 3, sprite: 'james_front' },
            rooms: { Yard: { name: 'Yard', objects: [], layers: [],
                transporters: [{ gridX: 2, gridY: 2, targetRoom: 'Yard', targetX: 4, targetY: 3 }],
                npcs: [{ name: 'Doorman', sprite: 'bailey_front', gridX: 2, gridY: 3, dialogue: ['hi'] }] } },
        }));
        const play = (...args) => spawnSync(process.execPath, [path.join(GV2, 'tools', 'play.js'), '--config=' + file, ...args],
            { encoding: 'utf8', env: { ...process.env, TMPDIR: tmp, TMP: tmp, TEMP: tmp } });
        try {
            const check = play('check');
            assert.strictEqual(check.status, 1, check.stdout + check.stderr);
            assert.ok(check.stdout.includes('Yard 2,3: Doorman can get in the way ('), check.stdout);
            assert.ok(check.stdout.includes('stands in the doorway at 2,2'), check.stdout);
            const quiet = play('check', '--no-wanderers');
            assert.strictEqual(quiet.stdout.trim(), 'no problems found', quiet.stdout + quiet.stderr);
            assert.strictEqual(quiet.status, 0);
            const list = play('wanderers');
            assert.strictEqual(list.status, 1, list.stdout + list.stderr);
            assert.ok(/Doorman can get in the way/.test(list.stdout) && !/\(known\)/.test(list.stdout), list.stdout);
            assert.ok(list.stdout.includes('1 in the way, 0 known (tools/wanderers_known.json)'), list.stdout);
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
    });
};
