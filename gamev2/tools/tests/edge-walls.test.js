// Walls on the line between two rows (#558): a tile whose sprite's metadata says `edge: 's'` shuts its cell's
// south edge (RoomManager.wallBetween), for every step (CollisionSystem.checkCollision), the seat step, the bump,
// the headless model, its lint and play.js's map. The Devhouses of Shiogama, Kita, Kanazawa and Fukuoka use them.
module.exports = ({ test, assert, fs, path, GV2, game, worldWith, require: need }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));

    test('edge walls: a move crosses a wall on a line when any column of its box has one on a line between two of its rows (#558)', () => {
        const between = game('RoomManager').wallBetween, edges = new Set(['2,3']);
        assert.strictEqual(between(edges, 2, 3, 2, 4), true, 'south across it');
        assert.strictEqual(between(edges, 2, 4, 2, 3), true, 'north across it');
        assert.strictEqual(between(edges, 2, 2, 2, 4), true, 'a two-cell move over it');
        assert.strictEqual(between(edges, 1, 3, 2, 4), true, 'a diagonal into the cell under it');
        assert.strictEqual(between(edges, 3, 4, 2, 3), true, 'a diagonal out from under it');
        assert.strictEqual(between(edges, 3, 3, 4, 4), false, 'a diagonal round its end');
        assert.strictEqual(between(edges, 1, 3, 3, 3), false, 'along the band, north of it');
        assert.strictEqual(between(edges, 1, 4, 3, 4), false, 'along the band, south of it');
        assert.strictEqual(between(edges, 2, 4, 2, 5), false, 'a line further south');
        assert.strictEqual(between(new Set(), 2, 3, 2, 4), false);
        // the game reads it from the sprite's metadata, as it loads a layer
        assert.ok(/edge: metadata\?\.edge \|\| null/.test(fs.readFileSync(path.join(GV2, 'src', 'systems', 'SpriteSystem.js'), 'utf8')));
        assert.ok(/spriteConfig\.edge === 's'\) this\.blockedEdges\.add\(key\)/.test(fs.readFileSync(path.join(GV2, 'src', 'systems', 'RoomManager.js'), 'utf8')));
    });

    test('edge walls: in a Devhouse you cannot step, sit or bump through a band, and you walk through the doorway beside it; noclip walks through (#558)', () => {
        const { world } = worldWith(false);
        world.unpeopled = true;
        world.enter('DevhouseFukuoka1F', 9, 7);
        const cs = world.collisionSystem;
        assert.ok(world.roomManager.blockedEdges.has('9,7') && !world.roomManager.blockedEdges.has('10,7'));
        // the lower bedroom's wall is a band on the line under the corridor: the bed is behind it
        assert.strictEqual(cs.checkCollision(world.player, 9, 8, 9, 7), false);
        assert.strictEqual(cs.checkSeatStep(world.player, world.seatAt(9, 8), 9, 8, 9, 7), false, 'no getting onto the bed through the wall');
        const r = world.step('s');
        assert.deepStrictEqual(plain([r.moved, r.interaction]), [false, null]);
        assert.deepStrictEqual([world.player.gridX, world.player.gridY], [9, 7]);
        // the doorway beside it
        world.enter('DevhouseFukuoka1F', 10, 7);
        assert.strictEqual(world.step('s').moved, true);
        assert.deepStrictEqual([world.player.gridX, world.player.gridY], [10, 8]);
        // ...and from inside, back north and onto the bed from beside it
        assert.strictEqual(cs.checkCollision(world.player, 10, 7, 10, 8), true);
        assert.strictEqual(cs.checkCollision(world.player, 9, 7, 10, 8), false, 'not diagonally round the post either');
        // a band's cell is not blocked: you walk along it
        world.enter('DevhouseFukuoka1F', 9, 7);
        assert.strictEqual(world.step('e').moved, true);
        // noclip goes through, as it goes through tiles
        world.enter('DevhouseFukuoka1F', 9, 7);
        world.debugManager = { on: (k) => k === 'noclip' };
        try {
            assert.strictEqual(cs.checkCollision(world.player, 9, 8, 9, 7), true);
        } finally {
            delete world.debugManager;
        }
        // the bump is not asked for in the game either (Character.startMovement)
        const character = fs.readFileSync(path.join(GV2, 'src', 'Character.js'), 'utf8');
        assert.ok(/this\.isPlayer && !this\.scene\.roomManager\.wallBetween\(this\.gridX, this\.gridY, targetGridX, targetGridY\)/.test(character));
    });

    test('edge walls: the bed lying east-west is got into at its pillow end only (#558)', () => {
        const { world } = worldWith(false);
        world.unpeopled = true;
        world.enter('DevhouseFukuoka1F', 9, 5);
        const pillow = world.seatAt(9, 4);
        assert.deepStrictEqual(plain(pillow && [pillow.kind, pillow.key, pillow.x, pillow.y]), ['bed', 'devhouse-bed-h_0_0', 9, 4]);
        assert.strictEqual(world.seatAt(10, 4), null, 'the foot is no seat');
        assert.strictEqual(world.canSit(10, 5, 10, 4), false);
        const r = world.step('n');
        assert.ok(r.moved && r.seat && r.seat.key === 'devhouse-bed-h_0_0', JSON.stringify(plain(r)));
        const rule = game('Seats').match('devhouse-bed-h_0_0');
        assert.deepStrictEqual(plain([rule.kind, rule.at]), ['bed', [[0, 0]]]);
    });

    test('edge walls: the model forgets a room\'s bands on the next room, lint sees a floor sealed by them, and play.js shows them (#558)', () => {
        const { world } = worldWith(false);
        world.unpeopled = true;
        world.enter('DevhouseKanazawa1F', 6, 8);
        assert.ok(world.roomManager.blockedEdges.size >= 8, `${world.roomManager.blockedEdges.size} bands`);
        world.enter('DevhouseTokyo3F', 6, 6);
        assert.strictEqual(world.roomManager.blockedEdges.size, 0, 'Tokyo has no band: none carried over');
        // a scratch room: bands round a cell of the Fukuoka floor, and lint calls it sealed
        const sealed = worldWith(false, (config) => {
            const room = config.rooms.DevhouseFukuoka1F, nc = room.layers.find((l) => l.name === 'Non-Collidables');
            nc.tiles['15,7'] = 'devhouse-wall-edge_0_0';          // across the way from the corridor into the passage at 15,8-10
        }).world.lint('DevhouseFukuoka1F');
        // (15,8 is under the band's own sprite, so it is not bare floor: lint's rule for a lantern's head; the loft bed beside
        // the passage is bumped from it only)
        assert.deepStrictEqual(plain(sealed.errors), { 'flavour-no-front': ['devhouse-bunk @16,9 (no reachable side)'], 'house-sealed-floor': ['15,10', '15,9'] });
        assert.deepStrictEqual(plain(worldWith(false).world.lint('DevhouseFukuoka1F').errors), {});
        // play.js: `_` for a cell you stand on with a wall on its south edge, and `inspect` says so
        const { spawnSync } = need('child_process'), os = need('os');
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gamev2-edge-'));
        let run;
        try {
            run = spawnSync(process.execPath, [path.join(GV2, 'tools', 'play.js')], { encoding: 'utf8', maxBuffer: 1 << 26,
                input: 'warp DevhouseFukuoka1F 10 7\nlook 3\ninspect 9 7\n', env: { ...process.env, TMPDIR: tmp, TMP: tmp, TEMP: tmp } });
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
        assert.strictEqual(run.status, 0, run.stdout + run.stderr);
        const row = run.stdout.split('\n').find((l) => /^\s+7 /.test(l));
        assert.ok(row && /_@/.test(row), `row 7: ${row}`);
        assert.ok(/a wall on its south edge/.test(run.stdout) && /_ walkable, a wall on its south edge/.test(fs.readFileSync(path.join(GV2, 'tools', 'play.js'), 'utf8')));
    });
};
