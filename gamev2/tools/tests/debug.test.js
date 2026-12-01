// Debug mode (issue #555): the ?debug switch, where a teleport lands, the room list and the state setters
// (src/DebugManager.js statics), the saved toggles acting only in the mode, and the wiring of the panel.
module.exports = ({ test, assert, fs, path, GV2, game, realConfig, shopWith }) => {
    const D = () => game('DebugManager');
    const plain = (o) => JSON.parse(JSON.stringify(o));

    test('debug: ?debug turns the mode on, ?debug=0 and anything else do not, and a date hop keeps it', () => {
        const requested = D().requested;
        for (const on of ['?debug', '?debug=1', '?notitle=1&debug', '?debug=yes']) assert.strictEqual(requested(on), true, on);
        for (const off of ['', '?debug=0', '?debugger=1', '?notitle=1&nointro=1']) assert.strictEqual(requested(off), false, off);
        // what setGameDate leaves when it rewrites the query
        const hop = new URLSearchParams('?debug&notitle=1');
        hop.set('date', '2025-11-18');
        assert.strictEqual(requested('?' + hop.toString()), true, hop.toString());
    });

    test('debug: the online site never turns the mode on, by ?debug or by backtick', () => {
        const { allowed } = D();
        assert.strictEqual(allowed({}), true);
        assert.strictEqual(allowed(undefined), true);
        assert.strictEqual(allowed({ GAME_ONLINE: { api: 'https://mmo.devh.se' } }), false);
        const d = game('Object.create(DebugManager.prototype)');
        Object.assign(d, { scene: {}, panel: null, overlay: { clear() {} }, flagLabels: [], _backtickTimes: [],
                           _seenBackticks: new WeakSet(), allowed: false });
        d.setEnabled(true);
        assert.strictEqual(d.enabled, false);
        for (let i = 0; i < 3; i++) d.onBacktick({});
        assert.strictEqual(d.enabled, false);
        assert.strictEqual(d.panel, null);
        // offline the same three presses turn it on
        d.allowed = true;
        let made = 0;
        d.setEnabled = function (on) { made++; this.enabled = !!on && this.allowed; };
        for (let i = 0; i < 3; i++) d.onBacktick({});
        assert.strictEqual(made, 1);
        assert.strictEqual(d.enabled, true);
        assert.ok(/this\.allowed = DebugManager\.allowed\(window\)/.test(fs.readFileSync(path.join(GV2, 'src/DebugManager.js'), 'utf8')),
            'the constructor reads window.GAME_ONLINE');
    });

    test('debug: a teleport aims at the arrival cell, inside the room; a given cell is clamped; an unknown room is null', () => {
        const config = realConfig(), { target, roomCells } = D();
        for (const key of Object.keys(config.rooms)) {
            const t = target(config, key);
            const [w, h] = roomCells(config, config.rooms[key]);
            assert.ok(t && !t.given && t.x >= 0 && t.x < w && t.y >= 0 && t.y < h, `${key}: ${JSON.stringify(t)} in ${w}x${h}`);
        }
        const pl = config.player;
        assert.deepStrictEqual(plain(target(config, pl.startRoom)), { x: pl.startX, y: pl.startY, given: false });
        // a room nobody starts in, entered by a door: that door's landing
        let door = null;
        for (const key of Object.keys(config.rooms)) {
            door = (config.rooms[key].transporters || []).find(t => t.targetRoom !== pl.startRoom && config.rooms[t.targetRoom]);
            if (door) break;
        }
        assert.ok(door, 'some door leads into another room');
        assert.deepStrictEqual(plain(target(config, door.targetRoom)), { x: door.targetX, y: door.targetY, given: false });
        const [w, h] = roomCells(config, config.rooms[pl.startRoom]);
        assert.deepStrictEqual(plain(target(config, pl.startRoom, -5, 9999)), { x: 0, y: h - 1, given: true });
        assert.deepStrictEqual(plain(target(config, pl.startRoom, 3.7, 4.2)), { x: 3, y: 4, given: true });
        assert.deepStrictEqual(plain(target(config, pl.startRoom, 9999, 2)), { x: w - 1, y: 2, given: true });
        // one coordinate alone is not a cell: the arrival cell
        assert.strictEqual(target(config, pl.startRoom, 3, undefined).given, false);
        assert.strictEqual(target(config, 'NoSuchRoom'), null);
    });

    test('debug: the room list has every room once, sorted, and filters by key or name', () => {
        const config = realConfig(), roomList = D().roomList;
        const all = roomList(config).map(r => r.key);
        assert.deepStrictEqual(plain(all), Object.keys(config.rooms).sort());
        const devhouses = roomList(config, 'DEVHOUSE');
        assert.ok(devhouses.length > 0 && devhouses.every(r => /devhouse/i.test(r.key + r.name)), JSON.stringify(devhouses));
        const named = Object.keys(config.rooms).find(k => config.rooms[k].name && !config.rooms[k].name.toLowerCase().includes(k.toLowerCase()));
        assert.ok(named, 'a room whose name is not its key');
        assert.ok(roomList(config, config.rooms[named].name).some(r => r.key === named), named);
        assert.strictEqual(roomList(config, 'zzz-no-such-room-zzz').length, 0);
    });

    test('debug: the wallet and energy setters take what is typed, refuse junk and leave the save alone', () => {
        const { setMoney, setEnergy } = D();
        const { shop, saved } = shopWith({ money: 300, energy: 50 });
        assert.strictEqual(setMoney(shop, '12,500'), true);
        assert.strictEqual(shop.money, 12500);
        assert.strictEqual(setMoney(shop, 'x'), false);
        assert.strictEqual(shop.money, 12500);
        assert.strictEqual(saved().money, 300, 'a setter does not save');
        assert.strictEqual(setEnergy(shop, '150'), true);
        assert.strictEqual(shop.energy, game('Energy.MAX'));
        assert.strictEqual(setEnergy(shop, -5), true);
        assert.strictEqual(shop.energy, 0);
        assert.strictEqual(setEnergy(shop, 'x'), false);
        assert.strictEqual(setEnergy(shop, ''), false);
        assert.strictEqual(shop.energy, 0);
        assert.strictEqual(setEnergy(shop, '42'), true);
        shop.save();
        const again = shopWith(saved()).shop;
        assert.strictEqual(again.money, 12500);
        assert.strictEqual(again.energy, 42);
    });

    test('debug: the item setter counts up to 99, takes an item away at 0 and gets off a bicycle that goes', () => {
        const setItem = D().setItem;
        const { shop, saved } = shopWith({ money: 0, items: { bicycle: 1 }, riding: 'bicycle' });
        assert.strictEqual(shop.riding, 'bicycle');
        const drink = shop.catalogue.find(i => game('Shop.categoryOf')(i) === 'drink' && !game('Shop.eatsIn')(i));
        assert.strictEqual(setItem(shop, drink.id, '3'), true);
        assert.strictEqual(shop.items[drink.id], 3);
        assert.strictEqual(setItem(shop, drink.id, 500), true);
        assert.strictEqual(shop.items[drink.id], 99);
        assert.strictEqual(setItem(shop, 'bicycle', 0), true);
        assert.ok(!('bicycle' in shop.items));
        assert.strictEqual(shop.riding, null, 'off the bicycle that is gone');
        assert.strictEqual(setItem(shop, 'no-such-item', 2), false);
        assert.strictEqual(setItem(shop, 'miso-ramen', 2), false, 'a bowl is eaten at the counter, never carried');
        assert.strictEqual(setItem(shop, drink.id, 'x'), false);
        assert.strictEqual(shop.items[drink.id], 99);
        shop.save();
        const again = shopWith(saved()).shop;
        assert.deepStrictEqual(plain(again.items), { [drink.id]: 99 });
        assert.strictEqual(again.riding, null);
    });

    test('debug: the job setter holds a job at a ticket count, keeps the other records, and blank quits', () => {
        const setCareer = D().setCareer, Career = game('Career');
        const { shop, saved } = shopWith({ money: 0, career: { job: 'engineer', jobs: { engineer: { merged: 30, shifts: 6, earned: 900 } } } });
        const designer = Career.JOBS.find(j => j.id === 'designer');
        assert.strictEqual(setCareer(shop, 'designer', '25'), true);
        assert.strictEqual(shop.career.job, 'designer');
        assert.deepStrictEqual(plain(shop.career.jobs.designer), { merged: 25, shifts: 0, earned: 0 });
        assert.strictEqual(Career.levelOf(Career.recordOf(shop.career).merged, designer.levels).title, 'Designer');
        assert.deepStrictEqual(plain(shop.career.jobs.engineer), { merged: 30, shifts: 6, earned: 900 }, 'another job kept');
        // back to the engineer: a count typed keeps its shifts and pay; none keeps the count
        assert.strictEqual(setCareer(shop, 'engineer', '100'), true);
        assert.deepStrictEqual(plain(shop.career.jobs.engineer), { merged: 100, shifts: 6, earned: 900 });
        assert.strictEqual(setCareer(shop, 'designer', ''), true);
        assert.strictEqual(shop.career.job, 'designer');
        assert.strictEqual(shop.career.jobs.designer.merged, 25);
        assert.strictEqual(setCareer(shop, 'astronaut', '1'), false);
        assert.strictEqual(shop.career.job, 'designer');
        shop.save();
        const again = shopWith(saved()).shop;
        assert.strictEqual(again.career.job, 'designer');
        assert.strictEqual(again.career.jobs.engineer.merged, 100);
        assert.strictEqual(setCareer(again, '', ''), true);
        assert.strictEqual(again.career, null);
    });

    test('debug: a saved toggle acts only while the mode is on', () => {
        const d = game('Object.create(DebugManager.prototype)');
        d.settings = { noclip: true, mapTravel: false };
        d.enabled = false;
        assert.strictEqual(d.on('noclip'), false);
        d.enabled = true;
        assert.strictEqual(d.on('noclip'), true);
        assert.strictEqual(d.on('mapTravel'), false);
    });

    test('debug: the panel loads after DebugManager, and the game reads the toggles through on()', () => {
        const src = (f) => fs.readFileSync(path.join(GV2, f), 'utf8');
        const html = src('index.html');
        assert.ok(/'src\/DebugManager\.js',\s*'src\/DebugPanel\.js',/.test(html), 'DebugPanel.js straight after DebugManager.js');
        assert.ok(!/debugManager/.test(src('src/systems/InputHandler.js')), 'no debug menu in the input routing');
        for (const f of ['src/systems/CollisionSystem.js', 'src/GameScene.js']) {
            assert.ok(!/debugManager\.settings/.test(src(f)), `${f} reads a toggle without on()`);
        }
        // the panel's file defines the class and touches no document at load
        assert.ok(!/^[^\s/*].*document\./m.test(src('src/DebugPanel.js')), 'DebugPanel.js runs nothing at load');
    });
};
