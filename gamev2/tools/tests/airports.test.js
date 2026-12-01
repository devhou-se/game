// The home city, the two airports and the flights between them (issue #218): config `airports`
// and the rooms tools/generate_airports.py and tools/generate_sanfranbourne.py write, the rules in
// src/AirTravel.js, and the places the rest of the game has to know that a city is overseas.
module.exports = ({ test, assert, fs, path, GV2, game, load, realConfig }) => {
    for (const [name, file] of [['Interactions', 'utils/Interactions.js'], ['Places', 'utils/Places.js'], ['AirTravel', 'AirTravel.js']]) {
        if (game(`typeof ${name}`) === 'undefined') load(file);
    }
    const A = game('AirTravel'), Interactions = game('Interactions'), T = game('Trips');
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const CITY = 'SanFranbourne', HOME = 'SanFranbourneAirport', HANEDA = 'HanedaAirport';
    const K = (x, y) => `${x},${y}`;
    const tiles = (room, name) => ((room.layers.find((l) => l.name === name) || {}).tiles) || {};
    const size = (room) => [room.worldWidth / 64, room.worldHeight / 64];
    const sizeOf = (key) => {
        const b = fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png'));
        return [Math.max(1, Math.round(b.readUInt32BE(16) / 64)), Math.max(1, Math.round(b.readUInt32BE(20) / 64))];
    };
    // every cell that can be walked to from `start`, never stepping on `without` cells
    const reach = (room, start, without = []) => {
        const [W, H] = size(room), solid = tiles(room, 'Colliders'), floor = tiles(room, 'Floor');
        const shut = new Set(without.map((c) => K(...c)));
        const seen = new Set([K(...start)]), todo = [start];
        while (todo.length) {
            const [x, y] = todo.pop();
            for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
                const nx = x + dx, ny = y + dy, k = K(nx, ny);
                if (nx < 0 || ny < 0 || nx >= W || ny >= H || seen.has(k) || k in solid || !(k in floor) || shut.has(k)) continue;
                seen.add(k); todo.push([nx, ny]);
            }
        }
        return seen;
    };
    const where = (room, re) => {
        const out = [];
        for (const l of room.layers) for (const [xy, key] of Object.entries(l.tiles)) if (re.test(key)) out.push([...xy.split(',').map(Number), key]);
        return out;
    };
    const bump = (config, roomKey, x, y) => Interactions.find(config.rooms[roomKey], config.rooms[roomKey], x, y, { sizeOf, venues: game('Shop.VENUES') });

    test('who can fly where: the two airports pair up, each the other\'s only destination (#218)', () => {
        const config = realConfig();
        assert.deepStrictEqual(Object.keys(config.airports).sort(), [HANEDA, HOME].sort());
        assert.deepStrictEqual(plain(A.destinations(config, HANEDA)), [HOME]);
        assert.deepStrictEqual(plain(A.destinations(config, HOME)), [HANEDA]);
        assert.ok(A.canFly(config, HANEDA, HOME) && A.canFly(config, HOME, HANEDA));
        // nowhere from a room that is no airport, never to yourself, never to a room that is no airport
        for (const room of Object.keys(config.rooms)) {
            if (config.airports[room]) continue;
            assert.deepStrictEqual(plain(A.destinations(config, room)), [], room);
            assert.ok(!A.canFly(config, HANEDA, room) && !A.canFly(config, room, HOME), room);
        }
        assert.ok(!A.canFly(config, HANEDA, HANEDA) && !A.canFly(config, HOME, 'Nowhere'));
        // an airport whose room or city is not built is not on the board (and nothing can fly to it)
        const half = Object.assign({}, config, { airports: Object.assign({}, config.airports, { Ghost: { serves: 'Osaka', order: 9, arrive: [1, 1] } }) });
        assert.deepStrictEqual(plain(A.destinations(half, HANEDA)), [HOME]);
        const noCity = Object.assign({}, config, { rooms: Object.assign({}, config.rooms) });
        delete noCity.rooms[CITY];
        assert.deepStrictEqual(plain(A.destinations(noCity, HANEDA)), []);
        // the board: Tokyo first; the home airport is called by its city's name, which is written once
        const reg = A.registry(config);
        assert.strictEqual(reg[HANEDA].label, 'Tokyo');
        assert.strictEqual(reg[HOME].label, config.rooms[CITY].name);
        assert.ok(!('label' in config.airports[HOME]), 'the home city\'s name is not copied into the registry');
        assert.ok(reg[HANEDA].order < reg[HOME].order);
        assert.strictEqual(A.routeText(config, HANEDA, HOME), `Tokyo to ${config.rooms[CITY].name}`);
        assert.strictEqual(A.direction(config, HANEDA, HOME), 1);
        assert.strictEqual(A.direction(config, HOME, HANEDA), -1);
        // the same board as the trains' (StationPicker.board), over the airports
        const board = game('StationPicker.board')(reg, HANEDA, null);
        assert.deepStrictEqual(Array.from(board.rows, (r) => [r.key, r.label, r.here]), [[HOME, config.rooms[CITY].name, false]]);
        assert.strictEqual(board.selected, 0);
        const src = fs.readFileSync(path.join(GV2, 'src', 'StationPicker.js'), 'utf8');
        assert.ok(src.includes('return this.flights ? AirTravel.registry(this.scene.config) : this.scene.config.stations;'));
        assert.ok(src.includes('(this.flights ? this.scene.airTravel : this.scene.trainTravel).go(this.fromKey, row.key);'));
    });

    test('no train reaches the home city: it is on no departures board, and the air is the only way (#218)', () => {
        const config = realConfig();
        const board = game('StationPicker.board');
        for (const [key, st] of Object.entries(config.stations)) {
            assert.ok(st.town !== CITY && st.town !== HOME, `${key} is a station in the home city`);
            const rows = Array.from(board(config.stations, key, null).rows, (r) => r.label);
            assert.ok(!rows.includes(config.rooms[CITY].name), `${key}'s board lists the home city`);
        }
        // Tokyo's airport is a stop on Tokyo Station's board, and its stairs lead into the hall
        const tokyo = Array.from(board(config.stations, 'TokyoStation', null).rows, (r) => r.label);
        assert.ok(tokyo.includes('Haneda Airport'));
        assert.strictEqual(config.stations.HanedaStation.town, HANEDA);
        assert.deepStrictEqual(plain(config.rooms.HanedaStation.transporters.map((t) => [t.targetRoom, t.targetX, t.targetY])),
            [[HANEDA, ...config.airports[HANEDA].entry], [HANEDA, ...config.airports[HANEDA].entry]]);
        assert.ok(config.rooms[HANEDA].transporters.every((t) => t.targetRoom === 'HanedaStation'), 'Haneda leads nowhere but its station');
        // the only doors into the city are its own airport's, its own konbini's, its glass tower's lobby's (#216),
        // the station with the clocks' (#246), its two houses' (#469), and the pyramid's lobby and the spire's foyer (#502)
        const own = [HOME, 'KonbiniSanFranbourne_53_27', 'LobbySanFranbourne_47_27', 'FlindersSanFranbourne1', 'HouseSanFranbourne_4_45', 'HouseSanFranbourne_8_45',
            'LobbySanFranbourne_36_27', 'ShopSanFranbourne_42_27'];
        for (const [key, room] of Object.entries(config.rooms)) {
            for (const t of room.transporters || []) {
                if (t.targetRoom === CITY) assert.ok(own.includes(key), `${key} has a door into the home city`);
                if (t.targetRoom === HOME) assert.strictEqual(key, CITY, `${key} has a door into the home airport`);
            }
        }
        // reachable from where the game starts, by door + train + flight; without the flights, not at all
        const start = config.player.startRoom;
        const hops = T.hopsFrom(config, start);
        assert.ok(hops[CITY] > hops[HANEDA] && hops[HANEDA] > hops.TokyoStation, 'start -> Tokyo Station -> Haneda -> flight -> the city');
        assert.strictEqual(hops[HOME], hops[HANEDA] + 1, 'a flight is one hop');
        const grounded = T.hopsFrom(Object.assign({}, config, { airports: {} }), start);
        assert.ok(!(CITY in grounded) && !(HOME in grounded) && HANEDA in grounded);
        // and back: every Japan town can be reached from the city
        const back = T.hopsFrom(config, CITY);
        for (const town of ['Tokyo', 'Osaka', 'Sapporo', 'Asahikawa', 'Sendai', 'Fukuoka']) assert.ok(town in back, `${town} from the home city`);
    });

    test('one airport template: gate and board, the security line you walk through, the kiosk and the pub (#218)', () => {
        const config = realConfig();
        const venues = game('Shop.VENUES'), items = game('Shop.DEFAULT_ITEMS');
        const signature = (room) => JSON.stringify(room.layers.map((l) => [l.name, Object.keys(l.tiles).sort().map((xy) => xy + l.tiles[xy])]));
        assert.strictEqual(signature(config.rooms[HANEDA]), signature(config.rooms[HOME]), 'both airports are the one template');
        for (const key of [HANEDA, HOME]) {
            const room = config.rooms[key], a = config.airports[key], [W, H] = size(room);
            assert.ok(room.interior && room.shopEnabled === false, `${key}: an interior, not a konbini`);
            const walk = reach(room, a.entry);
            // the way in and out: two mats under the front wall, straight below the entry cell
            assert.deepStrictEqual(plain(room.transporters.map((t) => [t.gridX, t.gridY])), [[a.entry[0], H - 1], [a.entry[0] + 1, H - 1]]);
            for (const t of room.transporters) assert.ok(walk.has(K(t.gridX, t.gridY)), `${key}: the way out cannot be walked to`);
            // THE GATE: you arrive in front of it, and it and the board beside it open the flights
            const [gate] = where(room, /^airport-gate/), [boardAt] = where(room, /^airport-board/);
            assert.ok(gate && boardAt, `${key}: a gate and a departures board`);
            assert.deepStrictEqual(plain(a.arrive), [gate[0], gate[1] + 2], `${key}: you step off in front of the gate`);
            assert.ok(walk.has(K(...a.arrive)), `${key}: the gate cannot be walked to from the door`);
            for (const [x, y] of [[gate[0], gate[1] + 1], [gate[0] + 1, gate[1] + 1], [boardAt[0], boardAt[1] + 1], [boardAt[0] + 1, boardAt[1] + 1]]) {
                assert.strictEqual(bump(config, key, x, y).group, 'flights', `${key}: ${x},${y} opens the flights`);
                assert.ok(K(x, y) in tiles(room, 'Colliders') && walk.has(K(x, y + 1)), `${key}: ${x},${y} is bumped from the lounge`);
            }
            // THE SECURITY LINE: the arches are the only way from the hall to the gate
            const arches = where(room, /^airport-security/).map(([x, y]) => [x, y + 1]);
            assert.strictEqual(arches.length, 2, `${key}: two scanner arches`);
            for (const [x, y] of arches) assert.ok(walk.has(K(x, y)), `${key}: arch ${x},${y} is walked through`);
            assert.ok(!reach(room, a.entry, arches).has(K(...a.arrive)), `${key}: the gate can be reached round the security line`);
            assert.ok(where(room, /^airport-xray/).length === 2 && where(room, /^airport-checkin/).length >= 3, `${key}: belts and check-in desks`);
            // THE 7-ELEVEN: the station's booth and its rule - the konbini list - bumped from the hall
            const [kiosk] = where(room, /^station-kiosk/);
            assert.strictEqual(where(room, /^station-kiosk/).length, 1, `${key}: one kiosk`);
            const till = bump(config, key, kiosk[0] + 1, kiosk[1] + 2);
            assert.deepStrictEqual([till.kind, till.group], ['counter', 'shop']);
            assert.ok(walk.has(K(kiosk[0] + 1, kiosk[1] + 3)) && kiosk[1] > a.arrive[1] + 4, `${key}: the kiosk is in the hall`);
            // THE PUB: the izakaya's drinks and food through the shop, bumped from the lounge side
            const [bar] = where(room, /^airport-bar/);
            const pub = bump(config, key, bar[0] + 2, bar[1] + 2);
            assert.deepStrictEqual([pub.kind, pub.group, pub.w, pub.h], ['pub', 'shop', 5, 3]);
            assert.ok(walk.has(K(bar[0] + 2, bar[1] + 3)), `${key}: the bar has no free side`);
            const sold = items.filter(venues.pub.sells).map((i) => i.id);
            assert.ok(sold.includes('nama-beer') && sold.includes('karaage') && !sold.includes('onigiri'), 'the pub pours beer and fries chicken; it is no konbini');
            assert.ok(!venues.pub.buys && !venues.pub.grills && game('Shop.titleFor')('pub', room) === 'AIRPORT PUB');
            // neither till stamps the card (a station's kiosk does not either), and neither airport is a store
            const Stamps = game('Stamps');
            assert.strictEqual(Stamps.placeFor('counter', key, room), null);
            assert.strictEqual(Stamps.placeFor('pub', key, room), null);
            assert.ok(!Stamps.stores(config).some((s) => s.id === key));
            // no konbini shelf rule fires here, and nothing is a bin
            assert.ok(!where(room, /^office-|bin/).length);
        }
        // the hall's rail stop keeps the kiosk rule too: one rule, three rooms
        const rules = Interactions.RULES.filter((r) => r.pattern.test('station-kiosk_0_0'));
        assert.strictEqual(rules.length, 1);
        assert.strictEqual(Interactions.RULES.filter((r) => r.group === 'flights').length, 1);
        assert.strictEqual(Interactions.RULES.filter((r) => r.kind === 'pub').length, 1);
    });

    test('the flight: nine seconds of cabin, skippable after a beat, magnified like the train ride (#218)', () => {
        assert.strictEqual(A.DURATION, 9000);
        assert.ok(A.SKIP_AFTER >= 500 && A.SKIP_AFTER <= 1000, 'the press that boarded cannot skip, a deliberate one soon can');
        assert.strictEqual(A.canSkip(0), false);
        assert.strictEqual(A.canSkip(A.SKIP_AFTER - 1), false);
        assert.strictEqual(A.canSkip(A.SKIP_AFTER), true);
        assert.strictEqual(A.canSkip(A.DURATION - 1), true);
        assert.strictEqual(A.canSkip(A.DURATION), false, 'it is already landing');
        assert.deepStrictEqual([A.progress(-5), A.progress(0), A.progress(4500), A.progress(9000), A.progress(99999)], [0, 0, 0.5, 1, 1]);
        // the day goes by once: day to dusk flying out, dusk to day flying home, never past either end
        assert.deepStrictEqual([A.skyTime(0, 1), A.skyTime(0.5, 1), A.skyTime(1, 1), A.skyTime(2, 1)], [0, 0.5, 1, 1]);
        assert.deepStrictEqual([A.skyTime(0, -1), A.skyTime(0.25, -1), A.skyTime(1, -1)], [1, 0.75, 0]);
        // the pictures: the cabin is the train interiors' size (so the same magnification applies) and its
        // windows are holes; plane-sky is no longer drawn (see the next test) but stays registered art
        const png = require(path.join(GV2, 'tools', 'png.js'));
        const size = (name) => { const b = fs.readFileSync(path.join(GV2, 'assets', 'sprites', name + '.png')); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
        assert.deepStrictEqual(size('plane-interior'), size('train-interior-metro'));
        const config = realConfig();
        for (const name of ['plane-interior', 'plane-sky']) assert.ok(config.spriteMetadata[name], `${name} is loaded`);
        const cabin = png.decode ? png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'plane-interior.png'))) : null;
        if (cabin) {
            const alpha = (x, y) => cabin.data[(y * cabin.width + x) * 4 + 3];
            const y = Math.round(cabin.height * A.WINDOW_BAND);
            let holes = 0;
            for (let x = 1; x < cabin.width; x++) if (alpha(x, y) === 0 && alpha(x - 1, y) !== 0) holes++;
            assert.ok(holes >= 10, `the cabin wall has ${holes} windows cut through it`);
            assert.ok(alpha(Math.round(cabin.width / 2), Math.round(cabin.height * A.SEAT_LINE)) > 0, 'the seat is solid');
        }
        const src = fs.readFileSync(path.join(GV2, 'src', 'AirTravel.js'), 'utf8');
        // shown as the train ride is (#201, #435): Cutscene's cabin, seat and sway, whose stage is a
        // view-sized backdrop to UIScale so its overflow is never squeezed in (cutscenes.test.js)
        assert.ok(src.includes("Cutscene.cabin(scene, 'plane-interior')"));
        assert.ok(src.includes('Cutscene.seat(scene, cab, AirTravel.SEAT_LINE, AirTravel.SWAY'));   // and the friends on the prologue's flight (#564)
        assert.ok(src.includes("Hints.text(scene, 'SPACE: skip the flight', { tap: true })"), 'the hint is worded for touch');
        assert.strictEqual(game('Hints.word')('SPACE: skip the flight', { tap: true }), 'TAP or A: skip the flight');
        // input: nothing but the skip while flying, and the gate bump is the one way to board
        const input = fs.readFileSync(path.join(GV2, 'src', 'systems', 'InputHandler.js'), 'utf8');
        assert.ok(/if \(this\.scene\.airTravel && this\.scene\.airTravel\.flying\) \{\s+this\.scene\.airTravel\.handleInput\(\);[^}]+return;/.test(input));
        const scene = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(scene.includes("this.roomManager.interactionAt(targetGridX, targetGridY, 'flights')"));
        assert.ok(fs.readFileSync(path.join(GV2, 'index.html'), 'utf8').includes('src/AirTravel.js'));
    });

    test('every cabin window shows the same sky at any moment, and the clouds pass them one after another (#220)', () => {
        const png = require(path.join(GV2, 'tools', 'png.js'));
        const read = (name) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', name + '.png')));
        const src = fs.readFileSync(path.join(GV2, 'src', 'AirTravel.js'), 'utf8');
        // the sky is a function of the time of day alone: no x, so no window can differ from another
        assert.strictEqual(A.skyAt.length, 1);
        assert.ok(!src.includes("'plane-sky'"), 'the long day-to-dusk strip no longer slides behind the windows');
        assert.ok(src.includes('const now = AirTravel.skyAt(AirTravel.skyTime(progress, dir));'));
        assert.ok(src.includes('scene.add.rectangle(carLeft, skyTop + n * bandH, carW, bandH + 1, 0xffffff)'), 'one band right across the cabin, behind every window');
        assert.ok(src.includes('now.bands.forEach((color, n) => bands[n].setFillStyle(color, 1));'));
        const build = src.slice(src.indexOf('    buildCutscene('), src.indexOf('    destroyCutscene('));
        assert.ok(!/add\.graphics\(/.test(build), 'no Graphics in the cabin: UIScale would measure it and squeeze the picture on a phone');
        // day, sunset, night: blue, then a warm horizon under a darker top, then dark; both ways round
        const rgb = (c) => [c >> 16, (c >> 8) & 255, c & 255];
        const day = plain(A.skyAt(0)), sunset = plain(A.skyAt(0.7)), night = plain(A.skyAt(1));
        assert.strictEqual(day.bands.length, A.SKY_BANDS);
        assert.ok(rgb(day.bands[0])[2] > 200 && rgb(day.bands[0])[0] < 120, 'a blue day');
        const low = rgb(sunset.bands[A.SKY_BANDS - 1]);
        assert.ok(low[0] > 200 && low[0] > low[2] + 80, 'an orange horizon at sunset');
        assert.ok(rgb(night.bands[0]).every((v) => v < 60) && rgb(night.sea).every((v) => v < 60), 'a dark night');
        assert.deepStrictEqual([day.stars, sunset.stars, night.stars], [0, 0, 1], 'stars only at night');
        assert.ok(day.cloudAlpha > 0.5 && day.cloud === 0xffffff && sunset.cloud !== 0xffffff && night.cloudAlpha === 0, 'white cloud by day, lit at sunset, none at night');
        assert.deepStrictEqual(plain(A.skyAt(A.skyTime(0.3, 1))), plain(A.skyAt(A.skyTime(0.7, -1))), 'flying home is the same day backwards');
        assert.deepStrictEqual([plain(A.skyAt(-1)), plain(A.skyAt(9))], [day, night]);
        // never a jump: from one frame to the next no channel moves more than a few steps
        let prev = A.skyAt(0);
        for (let i = 1; i <= 540; i++) {
            const now = A.skyAt(i / 540);
            [...now.bands, now.sea].forEach((c, n) => {
                const was = rgb([...prev.bands, prev.sea][n]);
                assert.ok(rgb(c).every((v, j) => Math.abs(v - was[j]) <= 4), `frame ${i}: band ${n} jumps`);
            });
            prev = now;
        }
        // the colours are the ones the registered sky picture was painted from: its top row and its sea row,
        // wherever no cloud, star or glint is drawn on them
        const sky = read('plane-sky'), px = (x, y) => [0, 1, 2].map((j) => sky.data[(y * sky.width + x) * 4 + j]);
        assert.deepStrictEqual([sky.width, sky.height], [1280, A.SKY_H * 2]);
        let matched = 0;
        for (const { f } of A.SKY) {
            const x = Math.round(f * 639), at = plain(A.skyAt(f));
            assert.deepStrictEqual(px(x * 2, 0), rgb(at.bands[0]), `the top of the sky at ${f}`);
            for (let y = A.SKY_HORIZON; y < A.SKY_H; y++) {
                if ((x * 7 + y * 13) % 23 === 0) continue;   // a glint on the water
                assert.deepStrictEqual(px(x * 2, y * 2), rgb(at.sea), `the sea at ${f}, row ${y}`);
                matched++;
            }
        }
        assert.ok(matched > 40);
        // the windows the stars are drawn in are the holes in the cabin wall
        const cabin = read('plane-interior'), alpha = (x, y) => cabin.data[(y * cabin.width + x) * 4 + 3];
        assert.strictEqual(cabin.width, A.CABIN_W * 2);
        const row = Math.round(cabin.height * A.WINDOW_BAND) + 12, holes = [];   // under any pulled-down blind
        for (let x = 1, from = 0; x < cabin.width; x++) {
            if (alpha(x, row) === 0 && alpha(x - 1, row) !== 0) from = x;
            if (alpha(x, row) !== 0 && alpha(x - 1, row) === 0) holes.push((from + x) / 4);
        }
        // (a window is two panes either side of a one-px mullion: two holes each)
        const windows = plain(A.windows());
        assert.strictEqual(windows.length * 2, holes.length);
        windows.forEach((x, i) => {
            const middle = (holes[2 * i] + holes[2 * i + 1]) / 2;
            assert.ok(Math.abs(x + 0.5 - middle) <= 0.5, `window ${i} at ${x}, its panes meet at ${middle}`);
        });
        for (const [sx, sy] of A.STARS) assert.ok(sx !== 0 && Math.abs(sx) <= 5 && sy >= -12 && sy < 8, 'a star is inside a pane of its window, above the sea');
        // clouds: each at its own speed against the flight, coming round again, inside the window band
        const at = (ms, dir) => plain(A.clouds(ms, dir));
        const start = at(0, 1), later = at(1000, 1), back = at(1000, -1);
        assert.strictEqual(start.length, A.CLOUDS);
        const span = A.CABIN_W + 2 * A.CLOUD_MARGIN, speeds = new Set();
        start.forEach((c, i) => {
            const moved = ((c.x - later[i].x) % span + span) % span, home = ((back[i].x - c.x) % span + span) % span;
            assert.ok(moved > 20 && moved < 60 && Math.abs(moved - home) < 1e-6, `cloud ${i} drifts ${moved} px a second, backwards flying out and forwards flying home`);
            speeds.add(Math.round(moved));
            assert.ok(c.y - c.h / 2 >= -13 && c.y + c.h / 2 <= A.SKY_HORIZON - A.SKY_H / 2, `cloud ${i} is in the window band, above the horizon`);
            assert.ok(c.w < 2 * A.WINDOW_STEP, 'a cloud is no wider than two windows: it passes them in turn');
        });
        assert.ok(speeds.size >= 4, 'the clouds do not move as one sheet');
        for (let ms = 0; ms <= A.DURATION; ms += 250) {
            for (const dir of [1, -1]) {
                const now = at(ms, dir);
                for (const c of now) assert.ok(c.x >= -A.CLOUD_MARGIN && c.x < A.CABIN_W + A.CLOUD_MARGIN);
                // what differs between two windows is only which cloud is in it: never the same view in all
                const over = windows.map((w) => now.filter((c) => Math.abs(c.x - w) < c.w / 2 + 6).length);
                if (ms % 3000 === 0) assert.ok(new Set(over).size > 1 || over[0] === 0, `at ${ms}ms the windows do not all show one cloud`);
            }
        }
    });

    test('the home city: one name, every landmark standing and walkable-to, its houses open, a lit night (#218, #469)', () => {
        const config = realConfig(), room = config.rooms[CITY];
        assert.deepStrictEqual(size(room), [60, 60]);
        // the name is written once in config: the room's. The Map, the board and the footer read it from there
        const raw = fs.readFileSync(path.join(GV2, 'config.json'), 'utf8');
        const uses = raw.split(JSON.stringify(room.name)).length - 1;
        assert.strictEqual(uses, 1, 'rooms.SanFranbourne.name is the only place the bare name is written');
        const gen = fs.readFileSync(path.join(GV2, 'tools', 'generate_sanfranbourne.py'), 'utf8');
        assert.ok(gen.includes(`NAME = '${room.name}'`) && gen.split(`'${room.name}'`).length === 2, 'one constant in the generator');
        // out of the terminal's doors, and every landmark can be walked up to
        const door = config.rooms[HOME].transporters[0];
        assert.strictEqual(door.targetRoom, CITY);
        const walk = reach(room, [door.targetX, door.targetY]);
        const into = room.transporters.filter((t) => t.targetRoom === HOME);
        assert.strictEqual(into.length, 2, 'the terminal has double doors');
        for (const t of into) {
            assert.deepStrictEqual([t.targetX, t.targetY], plain(config.airports[HOME].entry));
            assert.ok(walk.has(K(t.gridX, t.gridY)), 'the terminal door cannot be walked to');
        }
        assert.deepStrictEqual([door.targetX, door.targetY], [into[0].gridX, into[0].gridY + 1], 'you come out in front of the doors');
        const beside = (x, y, w, h) => {
            for (let cx = x - 1; cx <= x + w; cx++) for (let cy = y - 1; cy <= y + h; cy++) if (walk.has(K(cx, cy))) return true;
            return false;
        };
        const LANDMARKS = {
            'sfb-clocks-station': 1, 'sfb-bridge-tower': 2, 'sfb-lady-': 6, 'sfb-mural-': 4, 'sfb-coffee': 2, 'sfb-pyramid': 1,
            'sfb-spire': 1, 'sfb-oval_': 1, 'sfb-goalposts': 2, 'sfb-oval-lamp-post': 4,
            'sfb-terminal': 1, 'sfb-pier': 1, 'sfb-sea-lions': 1, 'sfb-rowers': 3, 'sfb-rock': 1, 'seven-eleven': 1,
        };
        for (const [prefix, count] of Object.entries(LANDMARKS)) {
            const found = where(room, new RegExp('^' + prefix));
            assert.strictEqual(found.length, count, `${prefix}: ${found.length} placed`);
            for (const [x, y, key] of found) {
                if (/rowers|rock/.test(key)) continue;          // out on the water: looked at, not walked to
                const [w, h] = sizeOf(key);
                assert.ok(beside(x, y, w, h), `${key} at ${x},${y} cannot be walked up to`);
            }
        }
        assert.ok(where(room, /^sfb-fog-/).length >= 5 && where(room, /^sfb-fog-/).every(([, , , ]) => true));
        // the bridge: the avenue crosses the brown river between the legs of both towers; no water under the deck
        const river = where(room, /^sfb-river_/);
        const rows = [...new Set(river.map(([, y]) => y))].sort((a, b) => a - b);
        const [ax, ay] = where(room, /^sfb-afloat-deck/)[0];
        const onDeck = (x, y) => x >= ax && x < ax + 18 && y > ay && y <= ay + 2;
        assert.ok(rows.length >= 4 && river.every(([x, y]) => (K(x, y) in tiles(room, 'Colliders')) !== onDeck(x, y)), 'the river is solid water, but for the two walked rows of the floating bar\'s deck');
        const deck = [];
        for (let x = 0; x < 60; x++) if (rows.every((y) => walk.has(K(x, y)))) deck.push(x);
        assert.deepStrictEqual(deck, [28, 29, 30, 31], 'the one way over the river is the bridge deck');
        for (const [x, y] of where(room, /^sfb-bridge-tower/)) {
            assert.ok(K(x, y + 6) in tiles(room, 'Colliders') && K(x + 5, y + 6) in tiles(room, 'Colliders'), 'a tower stands on its two legs');
            for (let cx = x + 1; cx <= x + 4; cx++) for (let cy = y; cy <= y + 6; cy++) assert.ok(!(K(cx, cy) in tiles(room, 'Colliders')), `tower blocks the deck at ${cx},${cy}`);
        }
        // the pier is walked on to its end, and the sea lions are bumped from it
        const [pier] = where(room, /^sfb-pier/);
        assert.ok(walk.has(K(pier[0] + 1, pier[1] + 7)) && !walk.has(K(pier[0] + 1, pier[1] + 9)));
        const [lions] = where(room, /^sfb-sea-lions/);
        assert.strictEqual(lions[0] + 3, pier[0], 'the raft is against the pier');
        // (the raft floats on pond water, so the cell is also a fishing spot: ask for the line it says)
        const says = (x, y) => (Interactions.find(room, room, x, y, { sizeOf, group: 'flavour' }) || {}).say || '';
        assert.ok(/sea lions/.test(says(lions[0] + 2, lions[1])) && /sea lions/.test(says(lions[0] + 2, lions[1] + 1)));
        const clocks = where(room, /^sfb-clocks-station/)[0];
        // (bumped beside its doors: the two cells under the clocks themselves are the way in, #246)
        assert.ok(/under the clocks/.test(says(clocks[0] + 4, clocks[1] + 6)));
        // the vehicles share the street's rails, and are not tiles: each is a shuttle that runs its own stretch of
        // them (#245; the lines themselves: glows-trams.test.js). The oval is flat (walked on), the towers are looked up at
        const rails = where(room, /^sfb-rail-h/), railed = new Set(rails.map(([x, y]) => K(x, y)));
        assert.ok(rails.length > 40 && rails.every(([, y]) => y === rails[0][1]));
        assert.deepStrictEqual(where(room, /^sfb-(cable-car|tram)/), [], 'neither vehicle stands in the street as a tile');
        const lines = room.tramways || [];
        assert.deepStrictEqual(Array.from(lines, (t) => t.sprite).sort(), ['sfb-cable-car_0_0', 'sfb-tram_0_0'], 'one line each');
        for (const t of lines) {
            assert.ok(t.shuttle === true && t.row === rails[0][1] && config.spriteMetadata[t.sprite], `${t.sprite} is a shuttle on the rails' row`);
            for (let x = t.from; x <= t.to; x++) assert.ok(railed.has(K(x, t.row)), `${t.sprite} runs off the rails at ${x},${t.row}`);
        }
        const [oval] = where(room, /^sfb-oval_/);
        assert.ok(walk.has(K(oval[0] + 6, oval[1] + 3)) && config.spriteMetadata['sfb-oval_0_0'].depthBias < 0);
        for (const tall of ['sfb-pyramid', 'sfb-spire']) assert.ok(tall in config.game.lookUp.sprites, `${tall} is looked up at`);
        // night: street lamps and the ground's light towers glow (DayNight lights `lamp-post`)
        const lit = where(room, /lamp-post|-lanterns/);
        assert.ok(lit.length >= 30 && lit.some(([, , k]) => /^sfb-oval-lamp-post/.test(k)), `${lit.length} lamps`);
        assert.ok(!room.interior, 'the city has a day and a night');
        // no bins, and the konbini is the usual interior; the two townhouses open into houses (#469), the glass
        // tower's pair of doors into its lobby (#216), the station's into its concourse (#246), and the pyramid's
        // into its lobby and the spire's into the arts centre's foyer (#502), the only other ways off the street
        assert.deepStrictEqual(Object.keys(config.rooms).filter((k) => k.startsWith('House' + CITY)).sort(), ['HouseSanFranbourne_4_45', 'HouseSanFranbourne_8_45']);
        assert.ok(room.transporters.every((t) => [HOME, 'KonbiniSanFranbourne_53_27', 'LobbySanFranbourne_47_27', 'FlindersSanFranbourne1',
            'HouseSanFranbourne_4_45', 'HouseSanFranbourne_8_45', 'LobbySanFranbourne_36_27', 'ShopSanFranbourne_42_27'].includes(t.targetRoom)));
        const [glass] = where(room, /^highrise-glass_/);
        assert.deepStrictEqual(plain(room.transporters.filter((t) => t.targetRoom === 'LobbySanFranbourne_47_27').map((t) => [t.gridX, t.gridY, t.hidden])),
            [[glass[0] + 1, glass[1] + 9, true], [glass[0] + 2, glass[1] + 9, true]]);
        // the mat out, and the lift threshold up to the office floor (#464)
        assert.deepStrictEqual(plain(config.rooms.LobbySanFranbourne_47_27.transporters.map((t) => [t.targetRoom, t.targetX, t.targetY])),
            [[CITY, glass[0] + 1, glass[1] + 10], ['OfficeSanFranbourne_47_27', 7, 4]]);
        assert.ok(!where(room, /bin/).length);
        assert.ok(config.rooms.KonbiniSanFranbourne_53_27.interior && game('Stamps').isStore(config.rooms.KonbiniSanFranbourne_53_27));
    });

    test('the leaners: four people folded at the waist, solid street props that block no door and no route, each with its own line', () => {
        const config = realConfig(), room = config.rooms[CITY];
        const solid = tiles(room, 'Colliders'), floor = tiles(room, 'Floor');
        const found = where(room, /^sfb-lean-/);
        assert.deepStrictEqual(found.map(([, , key]) => key).sort(), ['a', 'b', 'c', 'd'].map((k) => `sfb-lean-${k}_0_0`), 'one of each look');
        const start = config.rooms[HOME].transporters[0];
        const walk = reach(room, [start.targetX, start.targetY]);
        const fronts = new Set();
        for (const t of room.transporters) for (const [dx, dy] of [[0, 0], [0, 1], [1, 0], [-1, 0], [0, -1]]) fronts.add(K(t.gridX + dx, t.gridY + dy));
        const lines = new Set();
        for (const [x, y, key] of found) {
            assert.deepStrictEqual(sizeOf(key), [1, 1], `${key} is one cell`);
            assert.strictEqual(config.tileNames[key], 'sfb-lean');
            assert.ok(K(x, y) in tiles(room, 'Collidables') && K(x, y) in solid, `${key} is a solid prop`);
            assert.ok(!fronts.has(K(x, y)), `${key} stands on a door or in front of one`);
            assert.ok(!(x >= 28 && x <= 31), `${key} stands on the avenue`);
            // bumped from a free cell beside it, and it says its line there and nothing else does
            const beside = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([dx, dy]) => [x + dx, y + dy]).filter((c) => walk.has(K(...c)));
            assert.ok(beside.length >= 2, `${key} at ${x},${y} has ${beside.length} free cells beside it`);
            const hit = Interactions.find(room, room, x, y, { sizeOf, group: 'flavour' });
            assert.ok(hit && hit.kind === 'leaner' && hit.say && hit.say.length <= 60, `${key} says nothing`);
            assert.strictEqual(bump(config, CITY, x, y).kind, 'leaner');
            lines.add(hit.say);
            // not a pinch point: whoever could pass before can still pass (its neighbours are joined without it)
            const round = reach(room, beside[0], [[x, y]]);
            for (const c of beside) assert.ok(round.has(K(...c)), `${key} closes a path at ${c}`);
            // on paving, not on the road or the grass
            assert.ok(/(concrete|brick)-autotile/.test(floor[K(x, y)]), `${key} stands on ${floor[K(x, y)]}`);
        }
        assert.strictEqual(lines.size, 4, 'each has its own line');
        // the way from the airport over the bridge to the end of the pier is as it was: the avenue,
        // the deck and the pier have nothing new on them, and it is still walked end to end
        const [pier] = where(room, /^sfb-pier/);
        for (let y = 18; y <= pier[1] + 7; y++) for (let x = 28; x <= 31; x++) assert.ok(walk.has(K(x, y)), `the avenue is shut at ${x},${y}`);
        const [tower] = where(room, /^sfb-bridge-tower/);
        assert.ok(walk.has(K(tower[0] + 2, tower[1] + 6)) && walk.has(K(pier[0] + 1, pier[1] + 7)));
        for (const t of room.transporters) assert.ok(walk.has(K(t.gridX, t.gridY)) && walk.has(K(t.gridX, t.gridY + 1)), 'a door is shut off');
        // deadpan and nobody's name: lower case like every other line, no cast member in it
        const cast = ['bailey', 'dylan', 'damian', 'julia', 'james', 'khoi', 'sam', 'xander'];
        for (const line of lines) assert.ok(line === line.toLowerCase() && !cast.some((n) => line.includes(n)), line);
    });

    test('the home city is on no trip: nobody of the cast stands there, no player starts there, the blog never offers it (#218)', () => {
        const config = realConfig();
        const away = new Set([CITY, HOME, HANEDA, 'HanedaStation', 'KonbiniSanFranbourne_53_27']);
        // only townsfolk (`local`, #467): no cast NPC, base or dated
        for (const key of away) assert.deepStrictEqual(plain((config.rooms[key].npcs || []).filter((n) => !n.local && !n.staff)), [], `${key} has cast NPCs`);
        const trips = T.of(config);
        assert.ok(trips.length >= 2);
        for (const trip of trips) {
            assert.ok(!away.has((T.cell(config, trip.home) || {}).room), `${trip.name} is based in the home city`);
            for (const stay of trip.stays || []) assert.ok(!away.has(stay.room), `${trip.name} stays in the home city`);
            const lead = Number.isFinite(trip.lead) ? trip.lead : T.LEAD;
            for (let day = T.addDays(trip.start, -lead - 1); day <= T.addDays(trip.end, 1); day = T.addDays(day, 1)) {
                for (const g of T.membersByRoom(config, day)) assert.ok(!away.has(g.room), `${g.room} has trip members on ${day}`);
                for (const played of [undefined, ...trip.members]) {
                    const at = T.startFor(config, day, { played });
                    assert.ok(at && !away.has(at.room), `a player starts in ${at && at.room} on ${day}`);
                }
            }
        }
        assert.ok(!away.has(config.player.startRoom));
        // the blog pipeline's opt-out: `interior` for the airports, `"blog": false` for the city and the rail stop
        assert.ok(config.rooms[HOME].interior && config.rooms[HANEDA].interior && config.rooms.KonbiniSanFranbourne_53_27.interior);
        assert.strictEqual(config.rooms[CITY].blog, false);
        assert.strictEqual(config.rooms.HanedaStation.blog, false);
        for (const [key, room] of Object.entries(config.rooms)) if (!away.has(key)) assert.ok(room.blog !== false, `${key} is closed to the blog`);
        const py = fs.readFileSync(path.join(GV2, 'tools', 'blog_to_npc.py'), 'utf8');
        assert.ok(py.includes("if not r.get('interior') and r.get('blog') is not False}"));
    });

    test('the Map and the world file: an overseas marker for the home city, Haneda in Tokyo\'s dot, far to the south-east (#218)', () => {
        const config = realConfig(), P = game('Places');
        const home = P.list(config).find((p) => p.key === CITY);
        assert.ok(home && home.overseas && home.label === config.rooms[CITY].name);
        assert.ok(P.list(config).filter((p) => p.overseas).length === 1);
        assert.strictEqual(P.of(config, CITY), CITY);
        assert.strictEqual(P.of(config, HOME), CITY);
        assert.strictEqual(P.of(config, 'KonbiniSanFranbourne_53_27'), CITY);
        assert.strictEqual(P.of(config, HANEDA), 'TokyoCity');
        assert.strictEqual(P.of(config, 'HanedaStation'), 'TokyoCity');
        assert.strictEqual(P.whereText(config, CITY), `${config.rooms[CITY].name} (overseas)`);
        assert.strictEqual(P.whereText(config, HOME), `${config.rooms[HOME].name} (in ${config.rooms[CITY].name}, overseas)`);
        assert.strictEqual(P.whereText(config, HANEDA), 'Haneda Airport (in Tokyo)');
        assert.strictEqual(P.whereText(config, 'HanedaStation'), 'Haneda Station (in Tokyo)');
        assert.deepStrictEqual(plain(P.arrival(config, CITY)), { room: CITY, x: 9, y: 13 });
        // nobody is ever there, so its marker is never the red dot; the ring is the player's
        for (const day of ['2025-10-27', '2027-02-20', '2027-02-10']) assert.ok(!P.present(config, day).has(CITY));
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(src.includes('} else if (d.overseas) {') && src.includes('overseas: p.overseas'));
        // devhouse.world: south and east of every other map, touching none (the overlap rule is map-data's)
        const world = JSON.parse(fs.readFileSync(path.join(GV2, '..', 'devhouse.world'), 'utf8'));
        const mine = world.maps.find((m) => path.basename(m.fileName) === 'sanfranbourne.tmj');
        assert.ok(mine, 'the home city is in devhouse.world');
        assert.deepStrictEqual([mine.width, mine.height], [60 * 64, 60 * 64]);
        for (const m of world.maps) {
            if (m === mine) continue;
            assert.ok(mine.x >= m.x + m.width + 1024 && mine.y >= m.y + m.height + 1024, `${path.basename(m.fileName)} is not north-west of the home city`);
        }
    });

    test("San Franbourne's bridge, station, ladies, lane and towers are drawn in the house look: sheet colours, dark glass, unlit gold (#322)", () => {
        const png = require(path.join(GV2, 'tools', 'png.js'));
        const SHEET = new Set(('0a1627 172459 fafcfd dae2e4 a4b0b5 848295 575f79 47485d 2a2636 f3d890 e3c587 c6a663 a7843b 86624f '
            + 'aa4d31 904a37 5b283b b1dfdc 93c297 508582 4a6262 395050 698592 5b6c79 444f5e 78768a 5f6177 db785c c66347 8a3a22 '
            + 'be9e8c bb8971 7f513b 594b45 e4cecc 8e7366 2c2d51 2a3151 4b6396 bbe9ff 8ec2fa 7db9fa 588cc6 425faa 314b8e '
            + 'ffe2e0 ff9b92 e78d7b bb6479 d7b6ab d16b56 8f72b6 3c396d 3f827f 6c8e7f 506b6b').split(' '));
        const SIZES = {
            'sfb-clocks-station': [768, 448], 'sfb-bridge-tower': [384, 448], 'sfb-bridge-cable-w': [64, 64],
            'sfb-bridge-cable-e': [64, 64], 'sfb-rowers': [256, 64], 'sfb-lady-a': [192, 320], 'sfb-lady-b': [192, 320],
            'sfb-lady-c': [192, 320], 'sfb-lady-d': [192, 320], 'sfb-mural-a': [192, 128], 'sfb-mural-b': [192, 128],
            'sfb-mural-c': [192, 128], 'sfb-coffee': [192, 128], 'sfb-crates': [64, 64], 'sfb-pyramid': [256, 768],
            'sfb-spire': [256, 704],
        };
        // [glass, glare] at least: the windows are the pack's dark pane, not lit
        const GLASS = { 'sfb-clocks-station': [20000, 3000], 'sfb-pyramid': [15000, 1000], 'sfb-spire': [6000, 1000] };
        for (const k of ['a', 'b', 'c', 'd']) GLASS[`sfb-lady-${k}`] = [4000, 600];
        for (const [key, [w, h]] of Object.entries(SIZES)) {
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '_0_0.png')));
            assert.deepStrictEqual([im.width, im.height], [w, h], `${key}: size`);
            const count = new Map();
            for (let i = 0; i < im.width * im.height; i++) {
                const a = im.data[i * 4 + 3];
                if (!a) continue;
                const hex = [0, 1, 2].map((j) => im.data[i * 4 + j].toString(16).padStart(2, '0')).join('');
                assert.ok(SHEET.has(hex), `${key}: ${hex} is not a GuttyKreum sheet colour`);
                assert.ok(a === 255 || (hex === '2a3151' && a === 90), `${key}: ${hex} at alpha ${a}`);
                if (a === 255) count.set(hex, (count.get(hex) || 0) + 1);
            }
            assert.ok(count.size <= 24, `${key}: ${count.size} colours`);
            if (GLASS[key]) {
                assert.ok((count.get('2c2d51') || 0) >= GLASS[key][0], `${key}: dark glass`);
                assert.ok((count.get('4b6396') || 0) >= GLASS[key][1], `${key}: the glare on it`);
            }
            if (key === 'sfb-clocks-station' || key === 'sfb-spire') assert.ok(count.get('c6a663') > 0, `${key}: the pack's unlit gold`);
        }
    });

    test('the station with the clocks is drawn as Flinders Street Station: brick and render, the dome over the open arch, nine dials, the striped tower (#483)', () => {
        const png = require(path.join(GV2, 'tools', 'png.js'));
        const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'sfb-clocks-station_0_0.png')));
        // half-size pixel (x, y), drawn at full size (2x, 2y): its colour, or null where it is clear
        const at = (x, y) => {
            const i = (2 * y * im.width + 2 * x) * 4;
            return im.data[i + 3] ? [0, 1, 2].map((j) => im.data[i + j].toString(16).padStart(2, '0')).join('') : null;
        };
        const box = (x0, y0, x1, y1) => {
            const out = [];
            for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) out.push(at(x, y));
            return out;
        };
        const share = (cs, set) => cs.filter((c) => set.has(c)).length / cs.length;
        const BRICK = new Set(['aa4d31', '904a37', '5b283b']), RENDER = new Set(['f3d890', 'e3c587', 'c6a663', 'a7843b']);
        const COPPER = new Set(['b1dfdc', '93c297', '508582', '4a6262', '395050']);
        // the entrance is open on both door cells: dark, and no glass glare
        const door = box(166, 186, 217, 205);
        assert.ok(share(door, new Set(['2a2636', '0a1627', '2c2d51', '2a3151'])) >= 0.8, 'the entrance is open and dark');
        assert.ok(!door.includes('4b6396'), 'no glass in the entrance');
        // nine dials, as the board inside copies them
        let nine = false;
        for (let y = 165; y <= 185 && !nine; y++) {
            let runs = 0;
            for (let x = 158; x <= 225; x++) if (at(x, y) === 'fafcfd' && at(x - 1, y) !== 'fafcfd') runs++;
            nine = runs === 9;
        }
        assert.ok(nine, 'a row of nine dials over the entrance');
        // the street lamp stands behind the station here
        assert.ok(box(230, 0, 250, 33).every((c) => c === null), 'the lamp box is clear');
        // red brick and yellow render, neither swamped
        const all = box(0, 0, im.width / 2 - 1, im.height / 2 - 1).filter((c) => c !== null);
        assert.ok(share(all, BRICK) >= 0.08, `brick ${share(all, BRICK)}`);
        assert.ok(share(all, RENDER) >= 0.25, `render ${share(all, RENDER)}`);
        const count = new Map();
        for (const c of all) count.set(c, (count.get(c) || 0) + 1);
        for (const [c, n] of count) assert.ok(n <= all.length / 2, `${c} is over half`);
        // the big copper dome
        let x0 = 192, x1 = 192;
        while (at(x0 - 1, 56)) x0--;
        while (at(x1 + 1, 56)) x1++;
        const row = box(x0, 56, x1, 56);
        assert.ok(row.length >= 76 && share(row, COPPER) >= 0.8, `the dome on row 56: ${row.length} wide`);
        // the clock tower: red and yellow stripes, and its dial
        let changes = 0, last = null;
        for (let y = 106; y <= 180; y++) {
            const c = at(343, y), fam = BRICK.has(c) ? 'brick' : RENDER.has(c) ? 'render' : null;
            if (fam && last && fam !== last) changes++;
            if (fam) last = fam;
        }
        assert.ok(changes >= 10, `the tower's stripes: ${changes} changes`);
        assert.ok(box(343, 82, 355, 94).filter((c) => c === 'fafcfd').length >= 60, "the tower's dial");
        // the name in gold over the clocks
        assert.ok(box(162, 163, 221, 170).filter((c) => c === 'c6a663').length >= 60, 'FLINDERS ST');
    });

    test('San Franbourne: the transport, sports, terrain and creature sprites are in the house look (#328)', () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const SIZES = {
            'sfb-cable-car': [192, 128], 'sfb-tram': [256, 128], 'sfb-rail-h': [64, 64], 'sfb-oval': [768, 448],
            'sfb-goalposts': [128, 192], 'sfb-oval-lamp-post': [64, 320], 'sfb-fog-a': [320, 128], 'sfb-fog-b': [320, 128],
            'sfb-terminal': [576, 320], 'sfb-pier': [256, 576], 'sfb-sea-lions': [192, 128], 'sfb-palm': [192, 256],
            'sfb-rock': [320, 192], 'sfb-lean-a': [64, 64], 'sfb-lean-b': [64, 64], 'sfb-lean-c': [64, 64], 'sfb-lean-d': [64, 64],
        };
        // every one of these is a colour of the art-source/GuttyKreum sheets
        const SHEET = new Set(('0a1627 172459 fafcfd dae2e4 a4b0b5 848295 575f79 47485d 2a2636 bcc7cc 191c2a e4cecc be9e8c '
            + '8e7366 d16b56 aa4d31 904a37 8a3a22 e78d7b f3d890 c6a663 a7843b 86624f 93c297 83af6f 678e57 508582 395050 '
            + 'b1dfdc 425faa 3c396d bb8971 a68777 594b45 7f513b 2c2d51 2a3151 4b6396 314b8e 413f53 ffe2e0 d7b6ab').split(' '));
        const meta = realConfig().spriteMetadata;
        for (const [name, [w, h]] of Object.entries(SIZES)) {
            const key = `${name}_0_0`;
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [w, h], `${key} changed size`);
            assert.ok(meta[key], `${key} has no spriteMetadata`);
            const fog = name.startsWith('sfb-fog');
            const opaque = new Map();
            for (let i = 0; i < im.data.length; i += 4) {
                const a = im.data[i + 3];
                if (!a) continue;
                const c = [0, 1, 2].map((k) => im.data[i + k].toString(16).padStart(2, '0')).join('');
                assert.ok(SHEET.has(c), `${key}: ${c} is not a sheet colour`);
                if (fog) assert.ok((c === 'dae2e4' && (a === 70 || a === 110)) || (c === 'fafcfd' && a === 150), `${key}: ${c} at ${a}`);
                else if (a !== 255) assert.ok(c === '2a3151' && a === 90, `${key}: ${c} at alpha ${a}`);
                else opaque.set(c, (opaque.get(c) || 0) + 1);
            }
            assert.ok(opaque.size <= 24, `${key} has ${opaque.size} colours`);
            SIZES[name] = opaque;
        }
        for (const key of ['sfb-oval_0_0', 'sfb-pier_0_0']) assert.strictEqual(meta[key].depthBias, -200, `${key} is not flat`);
        // the glass is dark, with a glare; the lamps are the pack's dim gold, unlit
        assert.ok(SIZES['sfb-terminal'].get('2c2d51') >= 20000 && SIZES['sfb-terminal'].get('4b6396') >= 1000, 'the terminal is not dark glass');
        for (const name of ['sfb-tram', 'sfb-cable-car', 'sfb-rock']) {
            assert.ok(SIZES[name].get('2c2d51') && SIZES[name].get('4b6396'), `${name} has no dark glass`);
        }
        assert.ok(SIZES['sfb-oval-lamp-post'].get('c6a663'), 'the light tower has no dim gold lamps');
    });

    test('San Franbourne: the airport kit and the flight pictures are in the house look (#332)', () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const read = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
        const hex = (im, i) => [0, 1, 2].map((k) => im.data[i + k].toString(16).padStart(2, '0')).join('');
        const SIZES = {
            'airport-wall': [64, 128], 'airport-window': [128, 128], 'airport-gate': [128, 128], 'airport-board': [128, 128],
            'airport-seats': [192, 64], 'airport-security': [64, 128], 'airport-xray': [192, 128], 'airport-checkin': [192, 128],
            'airport-bar': [320, 192], 'airport-trolley': [64, 64], 'airport-carpet': [64, 64],
        };
        // every one of these is a colour of the art-source/GuttyKreum sheets; the pictures add the hours of the sky
        const SHEET = new Set(('172459 1b1e2a 2a2636 2a3151 2c2d51 314b8e 395050 3c3a4c 3c3f79 425faa 47485d 4b6396 '
            + '50577a 506b6b 556a96 575f79 588cc6 594b45 5b283b 656e92 6c8e7f 7db9fa 7f513b 8085b1 83374f 83af6f 848295 '
            + '86624f 8a3a22 904a37 93c297 a4b0b5 a68777 a7843b aa4d31 bb8971 bcc7cc be9e8c c6a663 d16b56 d7b6ab dae2e4 '
            + 'e4cecc f3d890 fafcfd').split(' '));
        const SKY = new Set(('121832 171831 232449 2e2f54 3c396d 539ad7 554e62 595a85 5a86de 5c527d 8e7366 8ec2fa '
            + '8f72b6 acd4ff b4e3f3 bb6479 bbe9ff e77f6a e78d7b f6a583 f7ad8d ffe2e0').split(' '));
        const meta = realConfig().spriteMetadata;
        for (const [name, [w, h]] of Object.entries(SIZES)) {
            const key = `${name}_0_0`, im = read(key);
            assert.deepStrictEqual([im.width, im.height], [w, h], `${key} changed size`);
            assert.ok(meta[key], `${key} has no spriteMetadata`);
            const opaque = new Map();
            for (let i = 0; i < im.data.length; i += 4) {
                const a = im.data[i + 3];
                if (!a) continue;
                const c = hex(im, i);
                assert.ok(SHEET.has(c), `${key}: ${c} is not a sheet colour`);
                if (a !== 255) assert.ok(c === '2a3151' && a === 90, `${key}: ${c} at alpha ${a}`);
                else opaque.set(c, (opaque.get(c) || 0) + 1);
            }
            assert.ok(opaque.size <= 24, `${key} has ${opaque.size} colours`);
            SIZES[name] = opaque;
        }
        // the glass is dark, with a glare; the lamps and the lettering are the pack's dim gold, unlit
        assert.ok(SIZES['airport-window'].get('2c2d51') >= 2500 && SIZES['airport-window'].get('4b6396') >= 500, 'the window is not dark glass');
        assert.ok(SIZES['airport-bar'].get('2c2d51') >= 2500 && SIZES['airport-bar'].get('4b6396') >= 200, "the pub's mirror is not dark glass");
        for (const name of ['airport-gate', 'airport-xray', 'airport-checkin']) {
            assert.ok(SIZES[name].get('2c2d51') && SIZES[name].get('4b6396'), `${name} has no dark glass`);
        }
        for (const name of ['airport-gate', 'airport-board', 'airport-bar']) assert.ok(SIZES[name].get('c6a663'), `${name} has no unlit gold`);
        // the standing furniture has the pack's navy silhouette, not the ink of the sfb- sprites
        for (const name of ['airport-seats', 'airport-security', 'airport-xray', 'airport-checkin', 'airport-bar', 'airport-trolley']) {
            assert.ok(SIZES[name].get('172459') && !SIZES[name].has('0a1627'), `${name} is not outlined in 172459`);
        }
        // the cabin: holes and wall, nothing half-clear; the post down every window filled by hand
        const cabin = read('plane-interior');
        assert.deepStrictEqual([cabin.width, cabin.height], [728, 240]);
        for (let i = 0; i < cabin.data.length; i += 4) {
            const a = cabin.data[i + 3];
            assert.ok(a === 0 || a === 255, `plane-interior: alpha ${a}`);
            if (a) assert.ok(SHEET.has(hex(cabin, i)) || SKY.has(hex(cabin, i)), `plane-interior: ${hex(cabin, i)} is not a sheet colour`);
        }
        const at = (im, x, y) => (y * im.width + x) * 4;
        assert.strictEqual(cabin.data[at(cabin, 0, 0) + 3], 0, 'the cabin\'s corner is cut');
        assert.strictEqual(hex(cabin, at(cabin, 10, 0)), '172459', 'the cabin\'s rim');
        for (const x of plain(A.windows())) {
            for (let y = 19; y <= 43; y++) {
                const i = at(cabin, 2 * x, 2 * y);
                assert.ok(cabin.data[i + 3] === 255 && hex(cabin, i) === 'a4b0b5', `the post of the window at ${x}, row ${y}`);
            }
        }
        // the sky: opaque, sheet colours, and every stop of AirTravel.SKY is in it
        const sky = read('plane-sky'), seen = new Set();
        assert.deepStrictEqual([sky.width, sky.height], [1280, 88]);
        for (let i = 0; i < sky.data.length; i += 4) {
            assert.strictEqual(sky.data[i + 3], 255, 'plane-sky is not opaque');
            const c = hex(sky, i);
            assert.ok(SHEET.has(c) || SKY.has(c), `plane-sky: ${c} is not a sheet colour`);
            seen.add(c);
        }
        const toHex = (v) => v.map((n) => n.toString(16).padStart(2, '0')).join('');
        for (const stop of A.SKY) {
            for (const k of ['top', 'horizon', 'sea']) {
                const c = toHex(stop[k]);
                assert.ok(SHEET.has(c) || SKY.has(c), `AirTravel.SKY ${stop.f} ${k} ${c} is not a sheet colour`);
                assert.ok(seen.has(c), `plane-sky has no ${c} (${stop.f} ${k})`);
            }
        }
    });

    test('san franbourne art: a rerun of generate_sanfranbourne_art.py leaves the committed PNGs byte for byte (#390)', () => {
        // Into a copy of the committed sprites and config: every file whose pixels are unchanged is left as it is,
        // even when Pillow would encode it differently; a missing file is written and a file with other pixels
        // rewritten, both with the committed pixels (not bytes: the committed files came from another encoder).
        const snippet = [
            'import contextlib, io, json, os, shutil, sys, tempfile',
            'try:',
            '    from PIL import Image',
            'except ImportError:',
            '    print(json.dumps({"pillow": False})); sys.exit(0)',
            'import generate_sanfranbourne_art as s',
            'keys = sorted(s.SPRITES) + sorted(s.river_tiles()) + sorted(s.PICTURES)',
            'tmp = tempfile.mkdtemp()',
            'try:',
            '    for key in keys:',
            '        shutil.copy("assets/sprites/%s.png" % key, tmp)',
            '    shutil.copy("config.json", tmp)',
            '    p = lambda key: os.path.join(tmp, key + ".png")',
            '    gone, other, reenc = keys[0], "plane-sky", "airport-wall_0_0"',
            '    os.remove(p(gone))',
            '    Image.new("RGBA", (64, 64), (255, 0, 0, 255)).save(p(other))',
            '    Image.open(p(reenc)).convert("RGBA").save(p(reenc), compress_level=0)',
            '    stamp = open(p(reenc), "rb").read()',
            '    s.SPR, s.CONFIG, sys.argv = tmp, os.path.join(tmp, "config.json"), ["generate_sanfranbourne_art.py"]',
            '    with contextlib.redirect_stdout(io.StringIO()):',
            '        s.main()',
            '    rewritten = [key for key in keys if key not in (gone, other, reenc) and open(p(key), "rb").read() != open("assets/sprites/%s.png" % key, "rb").read()]',
            '    px = lambda f: Image.open(f).convert("RGBA").tobytes()',
            '    redrawn = [key for key in (gone, other) if px(p(key)) != px("assets/sprites/%s.png" % key)]',
            '    print(json.dumps({"pillow": True, "rewritten": rewritten, "redrawn": redrawn, "reenc_kept": open(p(reenc), "rb").read() == stamp}))',
            'finally:',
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
};
