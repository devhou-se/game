// The saved place (#559): src/utils/SavedPlace.js, where a returning player starts.
module.exports = ({ test, assert, fs, path, vm, GV2, game, realConfig }) => {
    // GameScene.findWalkableNear, the `near` the game hands to SavedPlace.resolve, on the shipped world
    const sceneCtx = vm.createContext({ console, Phaser: { Scene: class {} } });
    vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'OnlineSeam.js'), 'utf8'), sceneCtx, { filename: 'OnlineSeam.js' });
    vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8'), sceneCtx, { filename: 'GameScene.js' });
    const nearIn = (config) => {
        const scene = { config, GRID_SIZE: config.game.gridSize };
        const find = vm.runInContext('GameScene.prototype.findWalkableNear', sceneCtx);
        return (room, x, y) => find.call(scene, room, x, y);
    };
    const resolve = (saved, config) => game('SavedPlace.resolve')(saved, config, nearIn(config));
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const cellsOf = (room, test) => {
        const out = [];
        for (const L of room.layers) if (test(L)) out.push(...Object.keys(L.tiles));
        return out;
    };
    // a store for the two storages SavedPlace reads, put in the game's context
    const storages = () => {
        const local = new Map(), session = new Map();
        const s = (m) => ({ getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k) });
        game('this').localStorage = s(local);
        game('this').sessionStorage = s(session);
        return { local, session };
    };

    test('saved place: a walkable cell comes back as it is, one under a collider or on a transporter moves to a walkable one', () => {
        const config = realConfig(), room = config.rooms.Market;
        const blocked = new Set(cellsOf(room, (L) => L.collision));
        const floor = cellsOf(room, (L) => L.name === 'Floor').filter((c) => !blocked.has(c));
        const portals = new Set((room.transporters || []).map((t) => `${t.gridX},${t.gridY}`));
        const open = floor.find((c) => !portals.has(c));
        const [x, y] = open.split(',').map(Number);
        assert.deepStrictEqual(plain(resolve({ room: 'Market', x, y }, config)), { room: 'Market', x, y });

        const wall = [...blocked].find((c) => floor.length && !portals.has(c));
        const [wx, wy] = wall.split(',').map(Number);
        const moved = resolve({ room: 'Market', x: wx, y: wy }, config);
        assert.ok(moved && !(moved.x === wx && moved.y === wy), `a saved cell under a collider (${wall}) moves`);
        assert.ok(floor.includes(`${moved.x},${moved.y}`) && !portals.has(`${moved.x},${moved.y}`));

        const door = (room.transporters || [])[0];
        const off = resolve({ room: 'Market', x: door.gridX, y: door.gridY }, config);
        assert.ok(off && `${off.x},${off.y}` !== `${door.gridX},${door.gridY}`, 'never back on a door');
    });

    test('saved place: a renamed room follows roomRenames; a gone room, junk and another version give nothing', () => {
        const config = realConfig();
        const [old, now] = Object.entries(config.roomRenames).find(([, to]) => config.rooms[to]);
        const room = config.rooms[now];
        const blocked = new Set(cellsOf(room, (L) => L.collision));
        const cell = cellsOf(room, (L) => L.name === 'Floor').find((c) => !blocked.has(c));
        const [x, y] = cell.split(',').map(Number);
        const at = resolve({ room: old, x, y }, config);
        assert.strictEqual(at && at.room, now);
        assert.strictEqual(resolve({ room: 'NoSuchRoom', x: 1, y: 1 }, config), null);
        assert.strictEqual(resolve(null, config), null);
        const clean = game('SavedPlace.clean');
        assert.strictEqual(clean({ v: 2, room: 'Market', x: 1, y: 1 }), null);
        assert.strictEqual(clean({ v: 1, room: 'Market', x: 1.5, y: 1 }), null);
        assert.strictEqual(clean('Market'), null);
        assert.deepStrictEqual(plain(clean({ v: 1, room: 'Market', x: 3, y: 4, extra: 1 })), { room: 'Market', x: 3, y: 4 });
    });

    test('saved place: a district of a stitched city resolves in its own cells', () => {
        const config = realConfig();
        const district = Object.values(config.cities)[0].rooms[1].room;
        const room = config.rooms[district];
        const blocked = new Set(cellsOf(room, (L) => L.collision));
        const cell = cellsOf(room, (L) => L.name === 'Floor').find((c) => !blocked.has(c));
        const [x, y] = cell.split(',').map(Number);
        const at = resolve({ room: district, x, y }, config);
        assert.strictEqual(at && at.room, district);
        assert.ok(Math.abs(at.x - x) <= 8 && Math.abs(at.y - y) <= 8, 'district-local, near the saved cell');
    });

    test('saved place: write and read round-trip, a broken blob reads as none, and skipping is one-shot', () => {
        const { local } = storages();
        assert.strictEqual(game('SavedPlace.read()'), null);
        game('SavedPlace.write({ room: "Market", x: 5, y: 7 })');
        assert.deepStrictEqual(JSON.parse(local.get('gamev2_location')), { v: 1, room: 'Market', x: 5, y: 7 });
        assert.deepStrictEqual(plain(game('SavedPlace.read()')), { room: 'Market', x: 5, y: 7 });
        local.set('gamev2_location', '{not json');
        assert.strictEqual(game('SavedPlace.read()'), null);
        assert.strictEqual(game('SavedPlace.skipped()'), false);
        game('SavedPlace.skipNext()');
        assert.strictEqual(game('SavedPlace.skipped()'), true);
        assert.strictEqual(game('SavedPlace.skipped()'), false);
    });

    test('saved place: the game writes it as the player walks and starts from it, and Time Travel skips it', () => {
        const scene = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.match(scene, /const place = SavedPlace\.skipped\(\) \? null : SavedPlace\.read\(\);/);
        // ...and only in a region open today (the rail pass, #542)
        assert.match(scene, /place && this\.journey\.placeOk\(place\.room\)\s*\? SavedPlace\.resolve\(place, this\.config/);
        assert.match(scene, /SavedPlace\.write\(this\.roomManager\.localize\(this\.player\.gridX, this\.player\.gridY\)\)/);
        assert.match(fs.readFileSync(path.join(GV2, 'src', 'utils', 'NpcStates.js'), 'utf8'), /SavedPlace\.skipNext\(\)/);
        const html = fs.readFileSync(path.join(GV2, 'index.html'), 'utf8');
        assert.ok(html.indexOf("'src/utils/SavedPlace.js'") > 0 && html.indexOf("'src/utils/SavedPlace.js'") < html.indexOf("'src/GameScene.js'"));
    });
};
