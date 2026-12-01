// The station interiors (issue #206): one template in tools/generate_stations.py, checked here on
// every station of the shipped registry - including ones added after this file was written.
module.exports = ({ test, assert, fs, path, GV2, load, game, realConfig }) => {
    const K = (x, y) => x + ',' + y;
    // values from the game's vm realm compare by content (deepStrictEqual also compares prototypes)
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const same = (a, b, msg) => assert.deepStrictEqual(plain(a), plain(b), msg);
    const SIZES = { small: { w: 24, h: 15, gates: 2 }, large: { w: 36, h: 20, gates: 4 } };
    const layer = (room, name) => (room.layers.find((l) => l.name === name) || { tiles: {} }).tiles;
    // the room as cells: what is solid, where a sprite family stands, what can be walked to from a cell
    const model = (room) => {
        const solid = new Set(Object.keys(layer(room, 'Colliders')));
        const w = room.worldWidth / 64, h = room.worldHeight / 64;
        const free = (x, y) => x >= 0 && y >= 0 && x < w && y < h && !solid.has(K(x, y));
        const where = (re) => room.layers.flatMap((l) => Object.entries(l.tiles || {})
            .filter(([, key]) => re.test(key)).map(([xy]) => xy.split(',').map(Number)));
        const reach = (from, blocked = new Set()) => {
            const seen = new Set([K(...from)]), queue = [from];
            while (queue.length) {
                const [x, y] = queue.shift();
                for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
                    if (seen.has(K(nx, ny)) || !free(nx, ny) || blocked.has(K(nx, ny))) continue;
                    seen.add(K(nx, ny));
                    queue.push([nx, ny]);
                }
            }
            return seen;
        };
        return { w, h, free, where, reach };
    };
    const each = (fn) => {
        const config = realConfig();
        const keys = Object.keys(config.stations);
        assert.ok(keys.length >= 6, 'the registry lists the stations');
        for (const key of keys) fn(key, config.stations[key], config.rooms[key], model(config.rooms[key]), config);
    };

    test('a station is its size: small by default, the five city stations large, each with its row of gates (#206)', () => {
        each((key, st, room, m) => {
            const size = SIZES[st.size];
            assert.ok(size, `${key}: size "${st.size}" is not a station size`);
            same([m.w, m.h], [size.w, size.h], `${key} is not the size its registry entry says`);
            // the gate row is closed but for the gates, and the gates are side by side
            const gates = m.where(/^station-gate_/).map(([x, y]) => [x, y + 1]);    // a gate stands on the row below its tile
            assert.strictEqual(gates.length, size.gates, `${key}: gates`);
            const row = gates[0][1];
            const open = [];
            for (let x = 0; x < m.w; x++) if (m.free(x, row)) open.push(x);
            same(open, gates.map(([x]) => x).sort((a, b) => a - b), `${key}: the gate row is open only at the gates`);
            assert.strictEqual(open[open.length - 1] - open[0], open.length - 1, `${key}: the gates stand in one row`);
        });
        const { stations } = realConfig();
        for (const key of ['TokyoStation', 'OsakaStation', 'SendaiStation', 'SapporoStation', 'FukuokaStation']) assert.strictEqual(stations[key].size, 'large', key);
        for (const key of ['HanedaStation']) assert.strictEqual(stations[key].size, 'small', key);
    });

    test('the train contract: door cells on the track, the platform under them, the only way there through the gates (#206)', () => {
        each((key, st, room, m) => {
            const [tx, ty] = st.trainCell;
            assert.strictEqual(st.board.length, 2, `${key}: two doors`);
            // the doors of both liveries: one and eight cells along the ten-cell train, on its bottom row
            same(st.board, [[tx + 1, ty - 1], [tx + 8, ty - 1]], `${key}: board cells are the train's doors`);
            assert.ok(tx >= 1 && tx + 10 <= m.w - 1, `${key}: the train stands inside the room`);
            for (const [bx, by] of st.board) {
                assert.ok(m.free(bx, by), `${key}: door cell ${bx},${by} is walled`);
                assert.ok(m.free(bx, by + 1), `${key}: no platform under door ${bx}`);
                assert.strictEqual(layer(room, 'Over Floor')[K(bx, by)], 'station-track-s_0_0', `${key}: the door cell is on the track`);
                assert.strictEqual(layer(room, 'Floor')[K(bx, by + 1)], 'station-platform-edge_0_0', `${key}: you step off onto the platform edge`);
                assert.strictEqual(layer(room, 'Over Floor')[K(bx, by + 2)], 'station-door-mark_0_0', `${key}: the door is marked on the platform`);
            }
            // the rest of the track is solid: both rows, wall to wall
            for (let x = 0; x < m.w; x++) {
                for (const y of [ty - 2, ty - 1]) {
                    const door = st.board.some(([bx, by]) => bx === x && by === y);
                    assert.strictEqual(m.free(x, y), door, `${key}: track cell ${x},${y}`);
                    assert.ok(/^station-track-[ns]_/.test(layer(room, 'Over Floor')[K(x, y)]), `${key}: no rail at ${x},${y}`);
                }
            }
            // from where the town door puts you, both doors can be walked to - and not round the gates
            const from = m.reach(st.entry);
            for (const [bx, by] of st.board) assert.ok(from.has(K(bx, by)), `${key}: door ${bx},${by} cannot be walked to from ${st.entry}`);
            assert.ok(from.has(K(...st.arrive)), `${key}: arrive cell`);
            const gates = new Set(m.where(/^station-gate_/).map(([x, y]) => K(x, y + 1)));
            const round = m.reach(st.entry, gates);
            assert.ok(!st.board.some(([bx, by]) => round.has(K(bx, by))), `${key}: the platform can be reached without passing a gate`);
            assert.ok(st.arrive[1] < [...gates][0].split(',')[1], `${key}: arrive is on the platform side`);
        });
    });

    test('every station door works both ways: the town door lands on the entry cell, the exit beside the town door (#206)', () => {
        each((key, st, room, m, config) => {
            const town = config.rooms[st.town];
            assert.ok(town, `${key}: town ${st.town}`);
            assert.ok(m.free(...st.entry), `${key}: entry cell ${st.entry} is blocked`);
            const into = town.transporters.filter((t) => t.targetRoom === key);
            // an airport's rail stop (#218): its "town" is the airport hall, whose way out (two mats, like a
            // station's own) is the door, and the station's exit lands on the hall's entry cell
            const hall = (config.airports || {})[st.town];
            if (hall) {
                assert.strictEqual(into.length, 2, `${key}: the hall's two exit mats lead here`);
                for (const t of into) same([t.targetX, t.targetY], st.entry, `${key}: the hall's way out misses the entry cell`);
                const hallSolid = new Set(Object.keys(layer(town, 'Colliders')));
                assert.strictEqual(room.transporters.length, 2, `${key}: exit mats`);
                for (const t of room.transporters) {
                    same([t.targetRoom, t.targetX, t.targetY], [st.town, ...hall.entry], `${key}: exit target`);
                    assert.ok(!hallSolid.has(K(t.targetX, t.targetY)), `${key}: the exit lands on a blocked cell of ${st.town}`);
                    assert.ok(m.reach(st.entry).has(K(t.gridX, t.gridY)), `${key}: the exit cannot be walked to`);
                }
                same(into.map((t) => t.gridX).sort(), [hall.entry[0], hall.entry[0] + 1], `${key}: the hall's mats are below its entry cell`);
                return;
            }
            // one door cell, or a pair side by side (Sapporo's station front, #219): the first is the west one
            into.sort((a, b) => a.gridX - b.gridX);
            assert.ok(into.length === 1 || (into.length === 2 && key === 'SapporoStation'), `${key}: ${into.length} doors in ${st.town}`);
            if (into.length === 2) same([into[1].gridX, into[1].gridY], [into[0].gridX + 1, into[0].gridY], `${key}: the pair of doors is not side by side`);
            for (const t of into) same([t.targetX, t.targetY], st.entry, `${key}: the town door misses the entry cell`);
            // the exit: two mats under the front wall, straight below the entry cell, out to the cell in front of the door
            const mats = room.transporters;
            assert.strictEqual(mats.length, 2, `${key}: exit mats`);
            same(mats.map((t) => [t.gridX, t.gridY]), [[st.entry[0], m.h - 1], [st.entry[0] + 1, m.h - 1]], `${key}: mats`);
            const townSolid = new Set(Object.keys(layer(town, 'Colliders')));
            for (const t of mats) {
                same([t.targetRoom, t.targetX, t.targetY], [st.town, into[0].gridX, into[0].gridY + 1], `${key}: exit target`);
                assert.ok(!townSolid.has(K(t.targetX, t.targetY)), `${key}: the exit lands on a blocked cell of ${st.town}`);
                assert.ok(m.reach(st.entry).has(K(t.gridX, t.gridY)), `${key}: the exit cannot be walked to`);
            }
            for (let y = st.entry[1]; y < m.h; y++) assert.ok(m.free(st.entry[0], y), `${key}: the way from the entry cell down to the exit is blocked at row ${y}`);
            for (const t of into) assert.ok(!townSolid.has(K(t.gridX, t.gridY)), `${key}: the town door is sealed`);
        });
    });

    test('the in-station 7-Eleven kiosk is one booth whose counter sells the konbini list, bumped from the concourse (#206)', () => {
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const Interactions = game('Interactions'), venues = game('Shop.VENUES');
        const sizeOf = (key) => (/^station-kiosk/.test(key) ? [4, 3] : [1, 1]);
        each((key, st, room, m, config) => {
            const roomConfig = config.rooms[key];
            assert.ok(!roomConfig.interior, `${key}: a station is not an interior (the blog pipeline and the night grade rely on it)`);
            const booths = m.where(/^station-kiosk/);
            assert.strictEqual(booths.length, 1, `${key}: one kiosk`);
            const [kx, ky] = booths[0];
            const from = m.reach(st.entry);
            for (let dx = 0; dx < 4; dx++) {
                for (let dy = 0; dy < 3; dy++) {
                    assert.ok(!m.free(kx + dx, ky + dy), `${key}: kiosk cell ${kx + dx},${ky + dy} can be walked into`);
                    const hit = Interactions.find(room, roomConfig, kx + dx, ky + dy, { sizeOf, venues, group: 'shop' });
                    same(hit && [hit.kind, hit.group], ['counter', 'shop'], `${key}: kiosk cell ${kx + dx},${ky + dy} sells nothing`);
                }
                assert.ok(from.has(K(kx + dx, ky + 3)), `${key}: the cell in front of the counter (${kx + dx},${ky + 3}) cannot be walked to from the door`);
            }
            // nothing else in the station became a shop by it: only the kiosk and the vending machines sell
            const kinds = new Set(Interactions.all(room, roomConfig, { sizeOf, venues, group: 'shop' }).map((i) => i.kind));
            same([...kinds].sort(), ['counter', 'vending'], key);
        });
        // the rule is the kiosk's own: a konbini counter still sells only inside a konbini
        assert.strictEqual(Interactions.match('office-counter_0_0', {}, venues), null);
        assert.strictEqual(Interactions.match('station-kiosk_0_0', {}, venues).kind, 'counter');
        assert.strictEqual(game('Shop.VENUES').counter.buys, true, 'the kiosk buys your catch like any konbini till');
    });

    test('a station keeps the west end of its platform for the blog cast, by its one white vending machine (#206, #73)', () => {
        each((key, st, room, m) => {
            same(m.where(/^white-vending-machine-top/), [[2, 6]], `${key}: the platform's white machine`);
            const from = m.reach(st.entry);
            for (const [x, y] of [[1, 5], [1, 6], [1, 7], [2, 5], [0, 6], [2, 8]]) {
                assert.ok(from.has(K(x, y)), `${key}: ${x},${y} at the west end of the platform cannot be stood on`);
            }
            // nobody stood there is under a hanging sign
            const tops = Object.keys(layer(room, 'Tops')).map((xy) => xy.split(',').map(Number));
            assert.ok(!tops.some(([x]) => x <= 3), `${key}: a sign hangs over the west end`);
        });
    });

    test('every station is signed: name boards drawn for it, the departures board, the exit, a clock, benches (#206)', () => {
        const art = (key) => fs.existsSync(path.join(GV2, 'assets', 'sprites', key + '.png'));
        const ja = { TokyoStation: '東京', OsakaStation: '大阪', SapporoStation: '札幌', SendaiStation: '仙台', FukuokaStation: '博多' };
        each((key, st, room, m, config) => {
            const board = `station-name-${key.replace(/Station$/, '').toLowerCase()}_0_0`;
            assert.ok(art(board), `${key}: no name board art (${board}) - run tools/generate_station_art.py`);
            assert.ok(config.spriteMetadata[board], `${key}: ${board} is not registered`);
            const boards = m.where(/^station-name-/);
            assert.ok(boards.length >= 2, `${key}: name boards`);
            const others = room.layers.flatMap((l) => Object.values(l.tiles || {})).filter((k) => /^station-name-/.test(k) && k !== board);
            same(others, [], `${key} shows another station's name`);
            // clear of the parked train (ten cells from trainCell), so they can be read
            for (const [x] of boards) assert.ok(x + 2 < st.trainCell[0] || x > st.trainCell[0] + 10, `${key}: a name board at ${x} is behind the train`);
            for (const [re, what] of [[/^station-departures/, 'departures board'], [/^station-exit-sign/, 'exit sign'], [/^station-clock/, 'clock'],
                [/^station-bench/, 'bench'], [/^station-ticket-machines/, 'ticket machines'], [/^station-lamp-post/, 'platform lamp'],
                [/^station-tactile-/, 'tactile path'], [/^(red|white)-vending-machine-top/, 'vending machine']]) {
                assert.ok(m.where(re).length >= 1, `${key}: no ${what}`);
            }
            if (ja[key]) assert.strictEqual(st.ja, ja[key], `${key}: Japanese name`);
            // the wall is in the line's colour: orange main line, green branch
            const wall = layer(room, 'Collidables')['0,0'];
            assert.strictEqual(wall, st.train === 'train-green' ? 'station-wall-green_0_0' : 'station-wall-orange_0_0', `${key}: wall`);
            // none of the old placeholder platform is left
            const old = room.layers.flatMap((l) => Object.values(l.tiles || {})).filter((k) => /^(train-track|castle-wall|pavers|blue-shrine-platform|light-concrete|gravel-autotile)/.test(k));
            same(old, [], `${key}: old platform tiles`);
        });
    });

    test('stepping back from the departures board takes you off the train, and the day trips are not indented', () => {
        const stepBack = game('StationPicker.stepBack'), plain = (v) => (v ? Array.from(v) : v);
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        for (const [key, st] of Object.entries(cfg.stations)) {
            for (const [x, y] of st.board) assert.deepStrictEqual(plain(stepBack(st.board, { x, y }, [0, -1])), [0, 1], key);
            const [bx, by] = st.board[0];
            assert.strictEqual(stepBack(st.board, { x: bx, y: by + 1 }, [0, -1]), null, `${key}: not on the train`);
            assert.strictEqual(stepBack(st.board, { x: bx, y: by }, [0, 0]), null);
        }
        assert.strictEqual(stepBack(undefined, { x: 1, y: 1 }, [0, -1]), null);
        const src = fs.readFileSync(path.join(GV2, 'src', 'StationPicker.js'), 'utf8');
        assert.ok(/JD\(k\.esc\)\) return this\.cancel\(\)/.test(src) && !/INDENT/.test(src));
    });

    test.slow('station art: a rerun of generate_station_art.py leaves the committed PNGs byte for byte (#404)', () => {
        // In a scratch copy of gamev2 (the committed station sprites and config; fonts and tools linked): a file whose
        // pixels are unchanged is left as it is, even in another encoding; a missing file or one with other pixels is
        // drawn back with the committed pixels (not bytes: the committed files came from another encoder).
        const snippet = [
            'import contextlib, io, json, os, shutil, sys, tempfile',
            'try:',
            '    from PIL import Image',
            'except ImportError:',
            '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_station_art as s',
            'keys = sorted(name + "_0_0" for name in s.sprites())',
            'home, tmp = os.getcwd(), tempfile.mkdtemp()',
            'try:',
            '    os.makedirs(os.path.join(tmp, "assets", "sprites"))',
            '    for key in keys:',
            '        shutil.copy("assets/sprites/%s.png" % key, os.path.join(tmp, "assets", "sprites"))',
            '    shutil.copy("config.json", tmp)',
            '    for d in ("fonts", "tools"):',
            '        os.symlink(os.path.join(home, d), os.path.join(tmp, d))',
            '    p = lambda key: os.path.join(tmp, "assets", "sprites", key + ".png")',
            '    gone, other, reenc = keys[0], keys[1], keys[2]',
            '    os.remove(p(gone))',
            '    Image.new("RGBA", (64, 64), (255, 0, 0, 255)).save(p(other))',
            '    Image.open(p(reenc)).convert("RGBA").save(p(reenc), compress_level=0)',
            '    stamp = open(p(reenc), "rb").read()',
            '    os.chdir(tmp); sys.argv = ["generate_station_art.py"]',
            '    with contextlib.redirect_stdout(io.StringIO()):',
            '        s.main()',
            '    os.chdir(home)',
            '    rewritten = [key for key in keys if key not in (gone, other, reenc) and open(p(key), "rb").read() != open("assets/sprites/%s.png" % key, "rb").read()]',
            '    px = lambda f: Image.open(f).convert("RGBA").tobytes()',
            '    redrawn = [key for key in (gone, other) if px(p(key)) != px("assets/sprites/%s.png" % key)]',
            '    print(json.dumps({"pillow": True, "rewritten": rewritten, "redrawn": redrawn, "reenc_kept": open(p(reenc), "rb").read() == stamp}))',
            'finally:',
            '    os.chdir(home)',
            '    shutil.rmtree(tmp)',
        ].join('\n');
        const { spawnSync } = require('child_process');
        const run = spawnSync('python3', ['-c', snippet], { cwd: GV2, encoding: 'utf8',
            timeout: 120000, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const out = JSON.parse(run.stdout.trim().split('\n').pop());
        if (!out.pillow) return;
        assert.ok(out.reenc_kept, 'a file with the same pixels in another encoding was rewritten');
        assert.deepStrictEqual(out.rewritten, [], 'files differ from the committed ones after a run');
        assert.deepStrictEqual(out.redrawn, [], 'a missing file or one with other pixels is not drawn back as committed');
    });

    test('the station kit is in the pack\'s colours at the sizes the stations place it by (#327)', () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const cfg = realConfig();
        const SIZES = { 'station-wall-orange': [1, 2], 'station-wall-green': [1, 2], 'station-wall-front': [1, 2],
            'station-concourse': [1, 1], 'station-gate': [1, 2], 'station-gate-end-w': [1, 2], 'station-gate-end-e': [1, 2],
            'station-ticket-machines': [3, 2], 'station-kiosk': [4, 3], 'station-pillar': [1, 2], 'station-lamp-post': [1, 2],
            'station-clock': [1, 1], 'station-departures': [4, 1], 'station-exit-sign': [2, 1], 'station-platform-sign': [2, 1],
            'station-door-mark': [1, 1], 'station-lockers': [2, 2],
            // a hall where no train stops (#502): a shut gate, a board with no service, the town's board
            'station-gate-shut': [1, 2], 'station-departures-none': [4, 1], 'station-name-asahikawa': [3, 1] };
        for (const key of Object.keys(cfg.stations)) SIZES['station-name-' + key.replace(/Station$/, '').toLowerCase()] = [3, 1];
        const PALETTE = new Set(('172459 080d16 0a1627 d4c9f4 fafcfd dae2e4 bcc7cc a4b0b5 e4cecc d7b6ab be9e8c '
            + 'ecfaff adb2c2 848295 646e86 78768a 5f6177 47485d f3d890 c6a663 a7843b 7db9fa 588cc6 425faa 314b8e '
            + 'e78d7b d16b56 aa4d31 8a3a22 93c297 508582 4a6262 83af6f 2c2d51 2a3151 4b6396 1b1e2a 3c3a4c b7c3e3 '
            + 'ef9c78 c66347 8d3d29 b2ad73 718a45 506d33').split(' '));
        const img = {};
        for (const name of Object.keys(SIZES)) {
            const key = name + '_0_0';
            const im = img[name] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            const [w, h] = SIZES[name];
            assert.deepStrictEqual([im.width, im.height], [w * 64, h * 64], key);
            const meta = cfg.spriteMetadata[key];
            assert.deepStrictEqual([meta.frameCount, meta.anchorX, meta.anchorY], [1, 32 / im.width, 32 / im.height], key);
            const opaque = /^station-(wall|concourse)/.test(name), count = {};
            for (let p = 0; p < im.data.length; p += 4) {
                const a = im.data[p + 3], hex = im.data.toString('hex', p, p + 3);
                if (a === 0) { assert.ok(!opaque, `${key}: a see-through pixel`); continue; }
                if (a === 90 && hex === '2a3151') continue;
                assert.ok(a === 255 && PALETTE.has(hex), `${key}: ${hex} at alpha ${a} is not one of the pack's colours`);
                count[hex] = (count[hex] || 0) + 1;
            }
            assert.ok(Object.keys(count).length <= 24, `${key}: ${Object.keys(count).length} colours`);
            im.count = count;
        }
        // the glass is dark, the lamps are the dim gold, and nothing is lit
        for (const name of ['station-ticket-machines', 'station-kiosk']) assert.ok(img[name].count['2c2d51'], `${name}: no dark glass`);
        const exit = img['station-exit-sign'];
        assert.ok(exit.count.c6a663 > exit.width * exit.height / 4, 'the exit sign is not the pack\'s dim gold');
        assert.ok(img['station-lamp-post'].count.c6a663, 'the lamp is not the pack\'s dim gold');
        for (const hex of ['1b1e2a', 'c6a663', '83af6f']) assert.ok(img['station-departures'].count[hex], `the departures board has no ${hex}`);
        // the shut gate's lamps are the tool's red, not the go light's green, and the no-service board has no green either (#502)
        for (const name of ['station-gate-shut', 'station-departures-none']) assert.ok(!img[name].count['83af6f'], `${name} shows a go light`);
        assert.ok(img['station-gate-shut'].count.d16b56 && img['station-departures-none'].count.aa4d31);
        // the gate ends carry the pack railing's rails, on its rows
        const px = (im, x, y) => im.data.toString('hex', (y * im.width + x) * 4, (y * im.width + x) * 4 + 4);
        const rail = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'station-railing-mid_0_0.png')));
        for (const y of [...Array(12).keys()].flatMap((i) => [20 + i, 40 + i])) {
            assert.strictEqual(px(img['station-gate-end-w'], 0, 64 + y), px(rail, 0, y), `west end, row ${y}`);
            assert.strictEqual(px(img['station-gate-end-e'], 63, 64 + y), px(rail, 0, y), `east end, row ${y}`);
        }
        // the two walls differ only in the line's band
        const [orange, green] = [img['station-wall-orange'], img['station-wall-green']];
        for (let y = 0; y < 128; y++) {
            const row = (im) => im.data.toString('hex', y * 256, (y + 1) * 256);
            if (y < 56 || y > 71) assert.strictEqual(row(orange), row(green), `the walls differ on row ${y}`);
        }
    });
};
