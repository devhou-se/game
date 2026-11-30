module.exports = ({ test, assert, fs, path, GV2, game, realConfig }) => {
    test('the HUD date is bare on a trip day in every room, and a countdown never runs under the menu button (#118, #163)', () => {
        const config = realConfig(), T = game('Trips'), trips = T.of(config), fmt = game('formatGameDate');
        // the HUD's metrics: PixelOperatorMono at 16px is 16px a character; 1280 wide, 10px padding, "menu" right-aligned
        const CH = 16, PAD = 10, MENU_LEFT = 1280 - PAD - 4 * CH;
        const right = (room, label, money) => PAD + CH * `${config.game.title} | ${room} | ${label} | ${money}`.length;
        const days = [...game('contentChangeDates')(config)].sort().concat('2027-02-20', '2027-02-26', '2026-11-25', '2027-01-18', '2027-01-19', '2027-02-04', '2027-02-17');
        let tripDays = 0, counted = 0, uncounted = 0;
        for (const def of Object.values(config.rooms)) {
            for (const iso of days) {
                for (const money of ['¥0', '¥5,000', '¥999,999']) {
                    const fits = (label) => right(def.name, label, money) <= MENU_LEFT - 2 * PAD;
                    const label = T.dateLabel(trips, iso, fmt, fits);
                    assert.ok(fits(label), `${def.name} on ${iso} with ${money}: "${label}" ends at ${right(def.name, label, money)}`);
                    assert.ok(label.endsWith(fmt(iso)));
                    if (T.leadIn(trips, iso)) {
                        assert.ok(label === fmt(iso) || /^devhouse 3 (in 30 days|in 30d|in 14 days|in 14d|tomorrow|in 1d|soon) \| /.test(label), label);
                        (label === fmt(iso) ? uncounted++ : counted++);
                    } else {
                        // a trip's own day reads like any other: the same in a short-named room and a long-named one
                        assert.strictEqual(label, fmt(iso), `${def.name} on ${iso}`);
                        assert.strictEqual(T.dateLabel(trips, iso, fmt), fmt(iso));
                        if (T.during(T.forDate(trips, iso), iso)) tripDays++;
                    }
                }
            }
        }
        assert.ok(tripDays > 0 && counted > 0 && uncounted > 0, `trip days were checked (${tripDays}); the countdown is kept where there is room (${counted}), dropped where not (${uncounted})`);
        for (const fits of [undefined, () => true, () => false]) {
            assert.strictEqual(T.dateLabel(trips, '2027-02-20', fmt, fits), 'February 20 2027');
            assert.strictEqual(T.dateLabel(trips, '2027-02-18', fmt, fits), 'February 18 2027');
            assert.strictEqual(T.dateLabel(trips, '2027-02-28', fmt, fits), 'February 28 2027');
            assert.strictEqual(T.dateLabel(trips, '2025-11-02', fmt, fits), 'November 2 2025');
        }
        // layoutHUD only asks for a fitted label on a countdown day
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(src.includes('const counting = Trips.dateLabel(Trips.of(this.config), gameDate(), formatGameDate) !== bare;'));
        assert.ok(!/devhouse \d+ · /.test(src));
    });

    test('a room narrower than a phone view is measured by its boundary (#110)', () => {
        const RM = game('RoomManager');
        const rm = { scene: { GRID_SIZE: 64 }, rooms: {
            Konbini: { boundary: [[6, 4], [14, 4], [14, 10], [11, 10], [11, 11], [9, 11], [9, 10], [6, 10]] },
            City: { boundary: null } } };
        assert.strictEqual(JSON.stringify(RM.prototype.contentColumns.call(rm, 'Konbini')), '{"x0":384,"x1":896}');
        assert.strictEqual(RM.prototype.contentColumns.call(rm, 'City'), null);
        assert.strictEqual(RM.prototype.contentColumns.call(rm, 'Nowhere'), null);
        // the camera bounds only change when the view is narrower than the canvas
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(/if \(viewW < this\.scale\.width\) \{\s*const cols = this\.roomManager\.contentColumns\(roomKey\)/.test(src));
    });

    test('a room shorter than a zoomed view is held under the HUD bar (#205)', () => {
        const RM = game('RoomManager');
        const rm = { scene: { GRID_SIZE: 64 }, rooms: {
            Konbini: { boundary: [[6, 4], [14, 4], [14, 10], [11, 10], [11, 11], [9, 11], [9, 10], [6, 10]] },
            City: { boundary: null } } };
        const rows = RM.prototype.contentRows.call(rm, 'Konbini');
        assert.strictEqual(JSON.stringify(rows), '{"y0":256,"y1":704}');
        assert.strictEqual(RM.prototype.contentRows.call(rm, 'City'), null);
        // fits under the bar: one camera position, the room centred in the 550px below a 50px bar
        let held = RM.heldRows(rows, 600, 50);
        assert.deepStrictEqual([held.y, held.height], [155, 600]);
        assert.strictEqual(held.y + 50 + (600 - 50) / 2, (256 + 704) / 2);
        // fits the view but not under the bar (a 2x landscape phone): scrolls only from
        // its back wall just under the bar to its door at the foot of the view
        held = RM.heldRows(rows, 480, 50);
        assert.deepStrictEqual([held.y, held.height], [206, 498]);
        assert.strictEqual(held.y + 50, 256);
        assert.strictEqual(held.y + held.height, 704);
        // taller than the view: the camera follows as ever, down to the door (#481); no outline: as ever
        held = RM.heldRows(rows, 400, 50);
        assert.deepStrictEqual([held.y, held.height], [0, 704]);
        assert.strictEqual(RM.heldRows(null, 480, 50), null);
        // only a zoomed view is held, and a HUD bar that changes height re-applies the bounds
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(/if \(viewH < this\.scale\.height\) \{\s*const held = RoomManager\.heldRows\(this\.roomManager\.contentRows\(roomKey\), viewH, this\.hudCover\(\)\)/.test(src));
        assert.ok(/this\.hudBarCover = this\.hudBarHeight \* zoom;\s*this\.applyRoomBounds\(/.test(src));
    });

    test('a room taller than a zoomed view is followed down to its door and no further (#481)', () => {
        const RM = game('RoomManager'), config = realConfig(), BAR = 34.4;
        const rm = { scene: { GRID_SIZE: 64 }, rooms: config.rooms };
        const rowsOf = (key) => RM.prototype.contentRows.call(rm, key);
        // the karaoke bar, its two rows of back wall inside the outline: 8 rows against a landscape phone's 7.5
        const rows = rowsOf('ShopSapporo_40_46');
        assert.strictEqual(JSON.stringify(rows), '{"y0":192,"y1":704}');
        let held = RM.heldRows(rows, 480, BAR);
        assert.deepStrictEqual([held.y, held.height], [0, 704]);
        assert.ok(704 - 480 <= rows.y0 + 64, 'at the door the view starts above the wall\'s lower row');
        // a house: the top is the map's, not the outline's, so its back wall drawn above the outline is in reach
        held = RM.heldRows({ y0: 256, y1: 768 }, 480, BAR);
        assert.deepStrictEqual([held.y, held.height], [0, 768]);
        // a room whose outline reaches the foot of its map (a town, a station) is bounded as before
        const GS = 64, cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
        let whole = 0, below = 0;
        for (const [key, room] of Object.entries(config.rooms)) {
            const r = rowsOf(key);
            if (!r) continue;
            const wh = room.worldHeight || 960;
            if (r.y1 === wh) {
                if (r.y1 - r.y0 <= 480) continue;
                held = RM.heldRows(r, 480, BAR);
                assert.deepStrictEqual([held.y, held.height], [0, wh], key);
                whole++;
                continue;
            }
            // what the bound rests on: nothing is drawn, and no door stands, at or below an outline's foot
            const foot = r.y1 / GS;
            let rowsBelow = false;
            for (const layer of room.layers || []) {
                if (layer.collision) continue;
                for (const [xy, t] of Object.entries(layer.tiles)) {
                    if (+xy.split(',')[1] < foot) continue;
                    rowsBelow = true;
                    assert.ok(/^office-void-autotile/.test(name(t)), `${key}: ${name(t)} at ${xy} on ${layer.name}, below the outline's foot`);
                }
            }
            for (const t of room.transporters || []) assert.ok(t.gridY < foot, `${key}: a door at ${t.gridX},${t.gridY}, below the outline's foot`);
            if (rowsBelow) below++;
        }
        assert.ok(whole > 0, 'some rooms reach the foot of their map');
        assert.ok(below >= 100, `rooms with rows below their outline's foot were checked (${below})`);
    });

    test('a shop whose one-row back wall is above its outline is held with its hung signage under the HUD bar (#511)', () => {
        const RM = game('RoomManager'), config = realConfig();
        const outline = [[6, 5], [13, 5], [13, 10], [10, 10], [10, 11], [9, 11], [9, 10], [6, 10]];
        const other = (tiles) => [{ name: 'Collidables', tiles: { '7,4': 1, '6,3': 1 } }, { name: 'Other', tiles }];
        const rm = { scene: { GRID_SIZE: 64 }, rooms: {
            Hung: { boundary: outline, layers: other({ '9,4': 1 }) },
            Bare: { boundary: outline, layers: other({}) },
            Beside: { boundary: outline, layers: other({ '13,4': 1, '5,4': 1, '9,3': 1 }) },
            Old: { boundary: outline } } };
        const rows = (key) => JSON.stringify(RM.prototype.contentRows.call(rm, key));
        // a noren on the row above the outline: the room's top is that row
        assert.strictEqual(rows('Hung'), '{"y0":256,"y1":704}');
        // nothing hung there, hung outside the room's columns or higher up, or no layers: the outline as before
        for (const key of ['Bare', 'Beside', 'Old']) assert.strictEqual(rows(key), '{"y0":320,"y1":704}', key);
        // the 2x landscape phone (480 world px under a 34.4px bar): the wall row is just under the bar, the door at the foot
        const held = RM.heldRows(RM.prototype.contentRows.call(rm, 'Hung'), 480, 34.4);
        assert.ok(Math.abs(held.y + 34.4 - 256) < 1e-9 && Math.abs(held.y + held.height - 704) < 1e-9, JSON.stringify(held));
        // the rooms the ticket names hang their signage there
        for (const key of ['ShopOsaka_19_16', 'ShopOsaka_6_37']) {
            const def = config.rooms[key];
            assert.strictEqual(RM.prototype.contentRows.call({ scene: rm.scene, rooms: { [key]: def } }, key).y0,
                (Math.min(...def.boundary.map(([, y]) => y)) - 1) * 64, key);
        }
    });

    test('the Map overlay draws the towns larger on a portrait phone, and as before elsewhere (#197)', () => {
        const fit = game('UIScale.mapFit');
        const map = JSON.parse(fs.readFileSync(path.join(GV2, 'assets', 'map', 'world-map.json'), 'utf8'));
        const before = (W, H) => Math.min((W - 120) / map.width, (H - 170) / map.height, 1);
        // the full canvas (desktop, landscape phone) is limited by its height: unchanged
        assert.strictEqual(fit(1280, 960, map.width, map.height, false), before(1280, 960));
        // a cropped portrait view is limited by its width: only the frame's margin is kept
        for (const W of [game('Viewport.MIN_VISIBLE'), 612]) {
            const s = fit(W, 960, map.width, map.height, true);
            assert.strictEqual(s, (W - 24) / map.width);
            assert.ok(s >= before(W, 960) * 1.19, `rooms at least 19% larger at ${W}`);
            assert.ok(map.width * s <= W - 24 && map.height * s <= 960 - 170);
        }
        // never past 1:1, whatever the image
        assert.strictEqual(fit(1280, 960, 400, 300, false), 1);
        // the Map is Japan since #211 (pixel art, drawn larger than 1:1): the same fit, with a ceiling
        assert.ok(/const s = UIScale\.mapFit\(W, H, meta\.width, meta\.height, W < this\.scale\.width, UIScale\.MAP_MAX_SCALE\);/.test(
            fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8')));
    });

    test('a landscape phone keeps a long room name on one HUD row by abbreviating (#202)', () => {
        const short = game('shortGameDate');
        assert.strictEqual(short('2025-11-11'), 'Nov 11 2025');
        assert.strictEqual(short('2027-02-02', false), 'Feb 2');
        assert.strictEqual(short('2026-05-31'), 'May 31 2026');
        // tried in order before the bar wraps, and only where the whole canvas is across the view
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(src.includes('const brief = hudBrief(room), whole = this.cameras.main.width >= this.scale.width;'));
        assert.ok(src.includes('whole && [[room, true], [brief, true], [room, false], [brief, false]]'));
        assert.ok(src.includes('if (!row(long) && !full && !count() && !row(short) && !compact()) {'));
    });

    test('on a landscape phone a lead-in day\'s countdown stands in place of the date', () => {
        const config = realConfig(), T = game('Trips'), trips = T.of(config), fmt = game('formatGameDate'), hudName = game('hudName');
        // the countdown on its own, longest form that fits; null off a lead-in day or when nothing fits
        assert.strictEqual(T.countdown(trips, '2027-02-10'), 'devhouse 3 in 8 days');
        assert.strictEqual(T.countdown(trips, '2027-02-10', (l) => l.length <= 16), 'devhouse 3 in 8d');
        assert.strictEqual(T.countdown(trips, '2027-02-10', (l) => l.length <= 15), 'devhouse 3 soon');
        assert.strictEqual(T.countdown(trips, '2027-02-10', () => false), null);
        assert.strictEqual(T.countdown(trips, '2027-02-17'), 'devhouse 3 tomorrow');
        assert.strictEqual(T.countdown(trips, '2027-01-19', (l) => !/days/.test(l)), 'devhouse 3 in 30d');
        for (const iso of ['2027-02-18', '2027-02-20', '2025-11-02', '2026-11-25']) assert.strictEqual(T.countdown(trips, iso), null, iso);
        // it is the date label's own countdown, with no date and so no separator of its own
        for (const iso of ['2027-01-19', '2027-02-04', '2027-02-10', '2027-02-17']) {
            for (const fits of [undefined, (l) => !/days|tomorrow/.test(l), (l) => /soon/.test(l)]) {
                const count = T.countdown(trips, iso, fits);
                assert.ok(!count.includes('|') && !count.includes('·'), count);
                assert.strictEqual(T.dateLabel(trips, iso, fmt, fits && ((l) => fits(l.split(' | ')[0]))), `${count} | ${fmt(iso)}`);
            }
        }
        // the phone bars: PixelOperatorMono 16px is 16px a character, 10px padding, "menu" right-aligned;
        // 844x390 lays the bar out 744 wide and 667x375 715 wide. `name | count | wallet` ends a padding short of menu
        const CH = 16, PAD = 10;
        const bar = (width, name, money, iso) => {
            const fits = (lead) => (l) => PAD + CH * `${lead} | ${l} | ${money}`.length + PAD + 4 * CH + PAD <= width;
            // layoutHUD's order: the whole name, then its cut ("7-Eleven"); but a short form that leads with
            // the town ("Osaka shrine") before the whole name, so every shrine reads the same way (#220)
            const brief = game('hudBrief')(name);
            for (const lead of name.startsWith(brief) ? [name, brief] : [brief, name]) {
                const count = T.countdown(trips, iso, fits(lead));
                if (count) return `${lead} | ${count} | ${money}`;
            }
            return null;
        };
        assert.strictEqual(bar(744, 'Sapporo', '¥5,000', '2027-02-10'), 'Sapporo | devhouse 3 in 8 days | ¥5,000');
        assert.strictEqual(bar(715, 'Sapporo', '¥5,000', '2027-02-10'), 'Sapporo | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(715, 'Sapporo', '¥5,000', '2027-01-19'), 'Sapporo | devhouse 3 in 30d | ¥5,000');
        assert.strictEqual(bar(715, 'Sapporo', '¥999,999', '2027-02-04'), 'Sapporo | devhouse 3 in 14d | ¥999,999');
        assert.strictEqual(bar(715, hudName('7-Eleven · Sapporo'), '¥5,000', '2027-02-10'), '7-Eleven | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(744, 'Sapporo Station', '¥5,000', '2027-02-10'), null, 'too long a name for any form: the date, as on any day');
        // every room at both phone widths with the starting wallet. The rule, not a ratio and not a kind of
        // room: a bar shows the date alone only when the room's name (its first part) leaves no room for the
        // shortest countdown, "devhouse 3 soon" - more than 13 characters at 844x390, more than 11 at 667x375
        let shown = 0;
        const bare = { 744: new Set(), 715: new Set() }, LIMIT = { 744: 13, 715: 11 };
        for (const def of Object.values(config.rooms)) {
            for (const width of [744, 715]) {
                const counted = bar(width, hudName(def.name), '¥5,000', '2027-02-10');
                // the bar tries the whole name, then its short form (hudBrief: "7-Eleven", "Sapporo house")
                const shortest = Math.min(hudName(def.name).length, game('hudBrief')(hudName(def.name)).length);
                assert.strictEqual(!!counted, shortest <= LIMIT[width], `${def.name} at ${width}: ${counted}`);
                if (counted) shown++; else bare[width].add(def.name);
            }
        }
        // which rooms that is today: on the larger phone the stations with a name longer than "Tokyo Station"
        // (13), on the smaller one every station and Shirakawa-go (12); and a house, whose short form keeps
        // its town ("Sapporo house", #208) and so can be as long as a station's - as do a lobby and a
        // shrine since #220 (a short town's, "Osaka shrine", counts down on both phones). Since #219 the Tokyo districts have
        // their real names: "Imperial Palace" (15) is too long for a countdown on either phone, "Asakusa
        // shrine" (14) one character too long at 844x390, and the palace's hall is "Palace Shrine" (13), a
        // name of its own, because "Imperial Palace shrine" would not fit one row at 667x375 at all; Nara's
        // is "Kasuga Taisha" (13, #268), its real name, which does the same
        // Since #218 also, at both widths, the two airports and the home city, whose names are as long as a station's
        const stations = Object.keys(config.stations).map(k => config.rooms[k].name).sort();
        const abroad = Object.keys(config.airports).map(k => config.rooms[k].name).concat(config.rooms.SanFranbourne.name);
        assert.ok(abroad.length === 3 && abroad.every(n => n.length > 13 && game('hudBrief')(hudName(n)) === hudName(n)), abroad.join());
        const notHouses = (set) => Array.from(set).filter(n => !/^(House|Lobby|Shrine|Pagoda) · /.test(n)).sort();
        const kinds = (set, kind) => Array.from(set).filter(n => n.startsWith(kind + ' · ')).sort();
        // Since #212 every town's shrine has its hall: "Kanazawa shrine" (15) is longer than "Asakusa shrine",
        // and Fukuoka's two halls go by their own names (14 and 16). "Asahikawa shrine" (16) is past hudBrief's
        // limit (#216): it would read "Shrine" and count down on both phones (the town had a hall until the
        // zoo gate was built where it stood, #219 stage B; the name is still the one that shows the rule)
        const SHRINES = ['Shrine · Asakusa', 'Shrine · Kanazawa'], NAMED = ['Kushida Shrine', 'Dazaifu Tenmangu'];
        assert.deepStrictEqual(kinds(bare[744], 'Shrine'), SHRINES, 'one character or more too long: the date');
        assert.strictEqual(bar(744, hudName('Shrine · Asahikawa'), '¥5,000', '2027-02-10'), 'Shrine | devhouse 3 in 8 days | ¥5,000');
        assert.strictEqual(bar(715, hudName('Shrine · Asahikawa'), '¥5,000', '2027-02-10'), 'Shrine | devhouse 3 in 8 days | ¥5,000');
        // every lobby counts down at 844x390 but Kanazawa's two (#216) and Shinjuku's nine (#94): "Kanazawa lobby"
        // and "Shinjuku lobby" are 14, as "Asakusa shrine"
        const SHINJUKU = [1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `Lobby · Shinjuku ${n}`);
        assert.deepStrictEqual(kinds(bare[744], 'Lobby'), ['Lobby · Kanazawa 1', 'Lobby · Kanazawa 2', ...SHINJUKU], 'one character too long: the date');
        // Marunouchi's two are among those that do: "Marunouchi lobby" (16) is past hudBrief's limit, so they
        // read "Lobby 1" and "Lobby 2" and count down on both phones, in the longest form each has room for
        assert.deepStrictEqual(['LobbyPalace_49_13', 'LobbyPalace_42_15'].map((k) => config.rooms[k].name), ['Lobby · Marunouchi 1', 'Lobby · Marunouchi 2']);
        assert.strictEqual(bar(744, hudName('Lobby · Marunouchi 1'), '¥5,000', '2027-02-10'), 'Lobby 1 | devhouse 3 in 8 days | ¥5,000');
        assert.strictEqual(bar(715, hudName('Lobby · Marunouchi 2'), '¥5,000', '2027-02-10'), 'Lobby 2 | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(715, hudName('Lobby · Marunouchi 2'), '¥999,999', '2027-01-19'), 'Lobby 2 | devhouse 3 in 30d | ¥999,999');
        // San Franbourne's two lobbies, the pyramid's and the glass tower's (#502), read as Marunouchi's do
        // ("San Franbourne lobby" is 20)
        assert.deepStrictEqual(['LobbySanFranbourne_36_27', 'LobbySanFranbourne_47_27'].map((k) => config.rooms[k].name), ['Lobby · San Franbourne 1', 'Lobby · San Franbourne 2']);
        assert.strictEqual(bar(744, hudName('Lobby · San Franbourne 1'), '¥5,000', '2027-02-10'), 'Lobby 1 | devhouse 3 in 8 days | ¥5,000');
        assert.strictEqual(bar(715, hudName('Lobby · San Franbourne 2'), '¥5,000', '2027-02-10'), 'Lobby 2 | devhouse 3 in 8d | ¥5,000');
        // and so would a house or a shrine of a long-named town (none stands yet): never the date for want of room
        assert.strictEqual(bar(715, hudName('House · Marunouchi 3'), '¥5,000', '2027-02-10'), 'House 3 | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(715, hudName('Shrine · Imperial Palace'), '¥5,000', '2027-02-10'), 'Shrine | devhouse 3 in 8 days | ¥5,000');
        assert.deepStrictEqual(kinds(bare[715], 'Shrine'), SHRINES);
        // a pagoda (#214) reads as a shrine does: "Pagoda · Shiba Park" reads "Pagoda" (its town is too long to lead,
        // as Asahikawa's shrine) and counts down on both phones, "Asakusa pagoda"
        // and "Fukuoka pagoda" (14) are one character too long for either
        for (const width of [744, 715]) assert.deepStrictEqual(kinds(bare[width], 'Pagoda'), ['Pagoda · Asakusa', 'Pagoda · Fukuoka']);
        // Sapporo's lobbies (#219) read "Sapporo lobby", 13 characters like "Sapporo house": the date at 667x375,
        // and so do those of every town whose name is longer than Osaka's and short enough to lead (#216)
        assert.deepStrictEqual(kinds(bare[715], 'Lobby'), ['Lobby · Asakusa', 'Lobby · Fukuoka 1', 'Lobby · Fukuoka 2', 'Lobby · Fukuoka 3',
            'Lobby · Fukuoka 4', 'Lobby · Kanazawa 1', 'Lobby · Kanazawa 2', 'Lobby · Sapporo 1', 'Lobby · Sapporo 2', 'Lobby · Sapporo 3', 'Lobby · Sendai', ...SHINJUKU]);
        // and Shinsekai's shooting gallery (#474): "Shooting gallery" (16) is a shop floor named by what it is, as long as a station's,
        // and so is Toyama's "Glass Art Museum" (16, #516); its "Port tower" and "Lookout" count down
        const LONG_SHOPS = ['Shooting gallery · Osaka', 'Glass Art Museum · Toyama'];
        assert.deepStrictEqual(notHouses(bare[744]), stations.filter(n => n.length > 13).concat('Imperial Palace', NAMED, abroad, LONG_SHOPS).sort());
        // and its shogi parlour (#473): "Shogi parlour" (13) is as long as "Sapporo house", so the date at 667x375 only
        assert.ok(bare[744].has('Kanazawa Station') && !bare[744].has('Tokyo Station'));
        assert.deepStrictEqual(notHouses(bare[715]), stations.concat('Shirakawa-go', 'Imperial Palace', 'Palace Shrine', 'Kasuga Taisha', NAMED, abroad, LONG_SHOPS, 'Shogi parlour · Osaka', 'Gyoza izakaya · Osaka').sort());
        // the four renamed districts, on a lead-in day: Asakusa, Marunouchi and Shiba Park count down on both phones
        assert.strictEqual(bar(744, 'Asakusa', '¥5,000', '2027-02-10'), 'Asakusa | devhouse 3 in 8 days | ¥5,000');
        assert.strictEqual(bar(715, 'Asakusa', '¥5,000', '2027-02-10'), 'Asakusa | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(744, 'Marunouchi', '¥5,000', '2027-02-10'), 'Marunouchi | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(715, 'Marunouchi', '¥5,000', '2027-02-10'), 'Marunouchi | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(744, 'Imperial Palace', '¥5,000', '2027-02-10'), null, 'the date, as in a station');
        assert.strictEqual(bar(744, 'Shiba Park', '¥5,000', '2027-02-10'), 'Shiba Park | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(715, 'Shiba Park', '¥5,000', '2027-02-10'), 'Shiba Park | devhouse 3 in 8d | ¥5,000');
        assert.deepStrictEqual(['Tokyo', 'Market', 'Palace', 'Park'].map((k) => config.rooms[k].name), ['Imperial Palace', 'Asakusa', 'Marunouchi', 'Shiba Park']);
        // the fifth district (#94) has a short name: it counts down on both phones, as Asakusa does
        assert.strictEqual(config.rooms.Shinjuku.name, 'Shinjuku');
        assert.strictEqual(bar(744, 'Shinjuku', '¥5,000', '2027-02-10'), 'Shinjuku | devhouse 3 in 8 days | ¥5,000');
        assert.strictEqual(bar(715, 'Shinjuku', '¥5,000', '2027-02-10'), 'Shinjuku | devhouse 3 in 8d | ¥5,000');
        assert.ok(shown > bare[744].size + bare[715].size, `the countdown shows in ${shown} room bars`);
        assert.strictEqual(bar(744, 'Shirakawa-go', '¥5,000', '2027-02-10'), 'Shirakawa-go | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(715, 'Shirakawa-go', '¥5,000', '2027-02-10'), null, '3px too wide for "soon": the date, as in a station');
        assert.strictEqual(bar(744, hudName('House · Sapporo 3'), '¥5,000', '2027-02-10'), 'Sapporo house | devhouse 3 soon | ¥5,000');
        assert.strictEqual(bar(715, hudName('House · Sapporo 3'), '¥5,000', '2027-02-10'), null, 'the date, as in a station');
        // a shrine and a lobby read as a house does, in every town (#220): it was "Shrine | devhouse 3 in 8 days"
        // in Tokyo beside "Shrine | Park | devhouse 3 soon" in the Park, and a bare "Lobby"
        assert.strictEqual(bar(744, hudName('Shrine · Osaka'), '¥5,000', '2027-02-10'), 'Osaka shrine | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(744, hudName('Shrine · Park'), '¥5,000', '2027-02-10'), 'Park shrine | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(744, hudName('Shrine · Sendai'), '¥5,000', '2027-02-10'), 'Sendai shrine | devhouse 3 soon | ¥5,000');
        assert.strictEqual(bar(744, hudName('Shrine · Asakusa'), '¥5,000', '2027-02-10'), null, 'one character too long for "soon": the date');
        assert.strictEqual(bar(744, hudName(config.rooms.ShrineTokyo_30_20.name), '¥5,000', '2027-02-10'), 'Palace Shrine | devhouse 3 soon | ¥5,000');
        assert.strictEqual(config.rooms.ShrineMarket_44_15.name, 'Shrine · Asakusa');
        assert.strictEqual(bar(744, hudName('Lobby · Osaka 1'), '¥5,000', '2027-02-10'), 'Osaka lobby | devhouse 3 in 8d | ¥5,000');
        assert.strictEqual(bar(715, hudName('Shrine · Park'), '¥5,000', '2027-02-10'), 'Park shrine | devhouse 3 soon | ¥5,000');
        assert.strictEqual(bar(715, hudName('Lobby · Osaka 2'), '¥5,000', '2027-02-10'), 'Osaka lobby | devhouse 3 soon | ¥5,000');
        assert.strictEqual(bar(715, hudName('Shrine · Asakusa'), '¥5,000', '2027-02-10'), null, 'the date, as in a house');
        assert.strictEqual(bar(744, hudName('Kushida Shrine'), '¥5,000', '2027-02-10'), null, 'a hall with its own name is not reworded');
        assert.deepStrictEqual(['ShrineFukuoka_38_30', 'ShrineFukuoka_47_48', 'ShrineKanazawa_45_42'].map((k) => config.rooms[k].name),
            ['Kushida Shrine', 'Dazaifu Tenmangu', 'Shrine · Kanazawa']);
        assert.strictEqual(bar(744, hudName('Shrine · Kanazawa'), '¥5,000', '2027-02-10'), null, 'the date, as in Kanazawa Station');
        // layoutHUD: only where the whole canvas is across a magnified view, on a countdown day, before the bare date
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(src.includes('const names = room.startsWith(brief) ? [room, brief] : [brief, room];'));
        assert.ok(src.includes('const count = () => whole && counting && (row(short, true) || names.some((name) =>'));
        assert.ok(src.includes('!!Trips.countdown(Trips.of(this.config), gameDate(), (l) => fits(`${name} | `, l, pad))));'));
        assert.ok(src.includes('return label !== bare ? fits(lead, label, 2 * pad) : !counted && fits(lead, bare, pad);'));
    });

    test('every separator on the HUD bar is a pipe (#207)', () => {
        const config = realConfig(), T = game('Trips'), trips = T.of(config), fmt = game('formatGameDate'), hudName = game('hudName');
        assert.strictEqual(hudName('7-Eleven · Park 1'), '7-Eleven | Park 1');
        assert.strictEqual(hudName('Don Quijote · Osaka'), 'Don Quijote | Osaka');
        assert.strictEqual(hudName('Sapporo Station'), 'Sapporo Station');
        assert.strictEqual(hudName('a · b · c'), 'a | b | c');
        // every room's name as the bar writes it, and every form of the countdown
        const dotted = Object.values(config.rooms).filter((r) => r.name && r.name.includes('·'));
        assert.ok(dotted.length >= 10, 'the konbinis and Don Quijotes keep their dotted names in config');
        for (const [key, def] of Object.entries(config.rooms)) assert.ok(!hudName(def.name || key).includes('·'), key);
        for (const fits of [undefined, (l) => !/days|tomorrow/.test(l), (l) => !/in \d/.test(l) && !/tomorrow/.test(l)]) {
            for (const iso of ['2027-01-19', '2027-02-04', '2027-02-10', '2027-02-17']) {
                const label = T.dateLabel(trips, iso, fmt, fits);
                assert.ok(/^devhouse 3 .+ \| /.test(label) && !label.includes('·'), label);
            }
        }
        // the bar is composed with pipes only: the name through hudName, the abbreviation cut at the first pipe
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(src.includes('return hudName((room && room.name) || key);'));
        assert.ok(src.includes('const long = `${this.config.game.title} | ${room} | `, short = `${room} | `;'));
        assert.ok(src.includes('this.hudMoneyText.setText(` | ${this.shop.fmt(this.shop.money)}`);'));
        // the short form (hudBrief): the first part, but a house keeps its town - "House" alone says nothing (#208)
        const hudBrief = game('hudBrief');
        assert.strictEqual(hudBrief('7-Eleven | Park 1'), '7-Eleven');
        assert.strictEqual(hudBrief('Don Quijote | Osaka'), 'Don Quijote');
        assert.strictEqual(hudBrief('Sapporo Station'), 'Sapporo Station');
        assert.strictEqual(hudBrief('House | Sapporo 3'), 'Sapporo house');
        assert.strictEqual(hudBrief('House | Asahikawa 2'), 'Asahikawa house');
        assert.strictEqual(hudBrief('House | Asakusa 1'), 'Asakusa house');
        assert.strictEqual(hudBrief('House'), 'House');
        // and so do a tower's lobby and a shrine's hall: "Lobby" or "Shrine" alone says nothing either (#220)
        assert.strictEqual(hudBrief('Lobby | Osaka 1'), 'Osaka lobby');
        assert.strictEqual(hudBrief('Lobby | Osaka 3'), 'Osaka lobby');
        assert.strictEqual(hudBrief('Shrine | Osaka'), 'Osaka shrine');
        assert.strictEqual(hudBrief('Shrine | Park'), 'Park shrine');
        assert.strictEqual(hudBrief('Shrine | Shiba Park'), 'Shrine');
        assert.strictEqual(hudBrief('Shrine | Asakusa'), 'Asakusa shrine');
        assert.strictEqual(hudBrief('Shrine'), 'Shrine');
        assert.strictEqual(hudBrief('Lobby'), 'Lobby');
        assert.strictEqual(hudBrief('Kushida Shrine'), 'Kushida Shrine', 'a hall with a name of its own keeps it');
        assert.strictEqual(hudBrief('Izakaya | Asakusa'), 'Izakaya', 'only the kinds: any other name is cut at its first part');
        // a town too long to lead (#216): the kind keeps its number instead, or stands alone where it has none.
        // The limit is what one row has room for with the short date, its year and the starting wallet on the
        // narrowest landscape phone bar (667x375 lays it out 715 wide; 844x390's 744 has two characters more)
        const MAX = game('HUD_BRIEF_MAX'), oneRow = (lead, width) => 10 + 16 * `${lead} | Feb 10 2027 | ¥5,000`.length + 10 + 64 + 10 <= width;
        assert.strictEqual(MAX, 15);
        assert.ok(oneRow('x'.repeat(MAX), 715) && !oneRow('x'.repeat(MAX + 1), 715), 'the limit is the 667x375 row, to the character');
        assert.strictEqual(hudBrief('Lobby | Marunouchi 1'), 'Lobby 1');
        assert.strictEqual(hudBrief('Lobby | Marunouchi 2'), 'Lobby 2');
        assert.strictEqual(hudBrief('Lobby | Marunouchi 12'), 'Lobby 12');
        assert.strictEqual(hudBrief('House | Marunouchi 3'), 'House 3', '"Marunouchi house" is 16 too');
        assert.strictEqual(hudBrief('Shrine | Marunouchi'), 'Shrine', 'no number to keep: the kind alone');
        assert.strictEqual(hudBrief('Shrine | Imperial Palace'), 'Shrine');
        assert.strictEqual(hudBrief('House | Imperial Palace 2'), 'House 2');
        assert.strictEqual(hudBrief('House | Asahikawa 12'), 'Asahikawa house', 'exactly 15: the town still leads, whatever its number');
        assert.strictEqual(hudBrief('Lobby | Asahikawa 1'), 'Asahikawa lobby');
        assert.strictEqual(hudBrief('Shrine | Asahikawa'), 'Shrine', '"Asahikawa shrine" is 16: it was 3px over at 667x375 and dropped the date\'s year there (#212)');
        assert.strictEqual(hudBrief('Lobby | Kanazawa 1'), 'Kanazawa lobby');
        for (const kind of ['House', 'Lobby', 'Shrine']) {
            // every place there is, but one whose own name ends in a number (Route 12): hudBrief reads that as the
            // building's number, and no house, lobby or shrine stands in such a place (asserted below)
            const numbered = Object.values(config.rooms).map((r) => r.name).filter((n) => n && !n.includes('·') && /\d$/.test(n));
            assert.deepStrictEqual(numbered, ['Route 12']);
            for (const n of numbered) assert.ok(!Object.values(config.rooms).some((r) => new RegExp(`^${kind} · ${n}`).test(r.name || '')), `${kind} of ${n}`);
            for (const town of Object.values(config.rooms).map((r) => r.name).filter((n) => n && !n.includes('·') && !numbered.includes(n))) {
                for (const n of ['', ' 1', ' 10']) {
                    const brief = hudBrief(`${kind} | ${town}${n}`), led = `${town} ${kind.toLowerCase()}`;
                    assert.strictEqual(brief, led.length <= MAX ? led : kind + n, `${kind} of ${town}`);
                    for (const width of [744, 715]) assert.ok(oneRow(brief, width), `${brief} at ${width}`);
                }
            }
        }
        // every lobby and shrine in the world: the town leads where it fits, and the short date fits both phones
        const kindRooms = Object.values(config.rooms).filter((r) => /^(Lobby|Shrine) · /.test(r.name || ''));
        assert.ok(kindRooms.length >= 20, "the twenty-four lobbies of the nine towns with towers, and Asakusa's, Shiba Park's, Asahikawa's and Kanazawa's shrines (the palace's hall and Fukuoka's two have their own names)");
        // no room's bar wraps on a phone: the whole name or its short form fits one row with the short
        // date (its year dropped if need be, layoutHUD's last form) and the starting wallet (#219: the
        // Tokyo districts' real names are longer than the keys they replaced)
        for (const def of Object.values(config.rooms)) {
            const whole = hudName(def.name), shortest = [whole, hudBrief(whole)].sort((a, b) => a.length - b.length)[0];
            for (const width of [744, 715]) assert.ok(10 + 16 * `${shortest} | Feb 10 | ¥5,000`.length + 10 + 64 + 10 <= width, `${def.name} at ${width}`);
        }
        const tooLong = [];
        for (const def of kindRooms) {
            const brief = hudBrief(hudName(def.name)), [kind, town] = def.name.split(' · ');
            const led = `${town.replace(/ \d+$/, '')} ${kind.toLowerCase()}`, n = (town.match(/ \d+$/) || [''])[0];
            // the town leads, except where it is too long to (#216): the kind and its number, if it has one
            assert.strictEqual(brief, led.length <= MAX ? led : kind + n, def.name);
            assert.ok(brief.length <= MAX, def.name);
            if (brief !== led) tooLong.push(`${def.name} -> ${brief}`);
            for (const width of [744, 715]) assert.ok(10 + 16 * `${brief} | Feb 10 2027 | ¥5,000`.length + 10 + 64 + 10 <= width, `${brief} at ${width}`);
        }
        // the rooms it is too long for today: Marunouchi's lobbies, San Franbourne's two (#502) and Shiba Park's shrine (#504)
        assert.deepStrictEqual(tooLong.sort(), ['Lobby · Marunouchi 1 -> Lobby 1', 'Lobby · Marunouchi 2 -> Lobby 2', 'Lobby · San Franbourne 1 -> Lobby 1',
            'Lobby · San Franbourne 2 -> Lobby 2', 'Shrine · Shiba Park -> Shrine']);
        // and every house: its town leads too, but San Franbourne's keep their number instead (#469)
        const tooLongHouses = [];
        for (const def of Object.values(config.rooms).filter((r) => r.house)) {
            const brief = hudBrief(hudName(def.name)), town = config.rooms[def.house.host].name || def.house.host;
            const led = `${town} house`, n = (def.name.match(/ \d+$/) || [''])[0];
            assert.strictEqual(brief, led.length <= MAX ? led : 'House' + n, def.name);
            if (brief !== led) tooLongHouses.push(`${def.name} -> ${brief}`);
            // and it fits the one-row bar of both phones with the short date and a full wallet's worth of room
            for (const width of [744, 715]) assert.ok(10 + 16 * `${brief} | Feb 10 2027 | ¥5,000`.length + 10 + 64 + 10 <= width, `${brief} at ${width}`);
        }
        assert.deepStrictEqual(tooLongHouses.sort(), ['House · San Franbourne 1 -> House 1', 'House · San Franbourne 2 -> House 2']);
    });

    test('the rotate prompt is for a portrait phone, once per turn into portrait, twice a session (#111, #199)', () => {
        // not in the runner's load list: the class is loaded here, as index.html does
        if (game('typeof RotatePrompt') === 'undefined') game(fs.readFileSync(path.join(GV2, 'src', 'RotatePrompt.js'), 'utf8'));
        const R = game('RotatePrompt');
        // who: a touch-first phone held upright, and nothing else
        assert.strictEqual(R.wanted(390, 844, true), true, 'portrait phone');
        assert.strictEqual(R.wanted(430, 932, true), true, 'big portrait phone');
        assert.strictEqual(R.wanted(844, 390, true), false, 'landscape phone');
        assert.strictEqual(R.wanted(1024, 768, true), false, 'landscape tablet');
        assert.strictEqual(R.wanted(768, 1024, true), false, 'portrait tablet');
        assert.strictEqual(R.wanted(1280, 960, false), false, 'desktop');
        assert.strictEqual(R.wanted(390, 844, false), false, 'a narrow mouse / keyboard window, or a touchscreen laptop');
        assert.strictEqual(R.wanted(390, 844, undefined), false);

        // when: a fresh session shows it at once, if the title or the plain world is all there is
        const plain = (o) => JSON.parse(JSON.stringify(o));
        const fresh = R.parse(null);
        assert.deepStrictEqual(plain(fresh), { shown: 0, armed: true });
        let step = R.next(fresh, true, false);
        assert.strictEqual(step.show, false, 'an overlay is up: it waits');
        assert.strictEqual(step.state, fresh, 'and the turn is not spent');
        step = R.next(fresh, true, true);
        assert.deepStrictEqual(plain(step), { state: { shown: 1, armed: false }, show: true });
        // dismissed or timed out: not again while the phone stays upright, however long
        let s = step.state;
        for (let i = 0; i < 5; i++) {
            step = R.next(s, true, true);
            assert.strictEqual(step.show, false);
            assert.strictEqual(step.state, s);
        }
        // it survives a Time Travel reload (sessionStorage), still spent
        s = R.parse(JSON.stringify(s));
        assert.strictEqual(R.next(s, true, true).show, false);
        // landscape re-arms it; back in portrait it shows once more, and that is the last
        s = R.next(s, false, true).state;
        assert.deepStrictEqual(plain(s), { shown: 1, armed: true });
        assert.strictEqual(R.next(s, false, true).state, s, 'nothing to store while it stays in landscape');
        step = R.next(s, true, true);
        assert.deepStrictEqual(plain(step), { state: { shown: 2, armed: false }, show: true });
        assert.strictEqual(R.MAX, 2);
        s = R.next(step.state, false, true).state;
        assert.strictEqual(R.next(s, true, true).show, false, 'never a third time in a session');
        // a desktop never shows it and stays as it was
        assert.strictEqual(R.next(fresh, false, true).show, false);
        assert.strictEqual(R.next(fresh, false, true).state, fresh);
        // junk in storage is a fresh session
        for (const junk of ['', 'x', '1', '{"shown":-3}', '{"shown":"2"}', 'null']) assert.deepStrictEqual(plain(R.parse(junk)), { shown: 0, armed: true }, junk);
        assert.deepStrictEqual(plain(R.parse('{"shown":2,"armed":false}')), { shown: 2, armed: false });

        // "free": anything visible at overlay depth that is not a float or opted out is an overlay
        const o = (depth, extra) => Object.assign({ depth, visible: true }, extra);
        assert.strictEqual(R.overlayUp([o(0), o(1000), o(1999)]), false, 'world and HUD');
        assert.strictEqual(R.overlayUp([o(0), o(2000)]), true, 'a panel');
        assert.strictEqual(R.overlayUp([o(2000, { visible: false }), o(3500, { uiFloat: true }), o(5000, { uiScaleSkip: true })]), false,
            'a hidden menu, a toast (or the prompt itself), the debug grid');
        assert.strictEqual(R.OVERLAY_DEPTH, game('UIScale.MIN_DEPTH'));
        assert.strictEqual(R.KEY, 'gamev2_rotate_prompt');
        assert.ok(/Rotate your phone\s+for a better experience/.test(R.TEXT));

        // wired in: in the page's script list, built after UIScale, and not an input-owning overlay
        assert.ok(fs.readFileSync(path.join(GV2, 'index.html'), 'utf8').includes("'src/RotatePrompt.js',"));
        const scene = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.ok(scene.indexOf('new RotatePrompt(this)') > scene.indexOf('new UIScale(this)'));
        assert.ok(!/rotatePrompt/.test(fs.readFileSync(path.join(GV2, 'src', 'systems', 'InputHandler.js'), 'utf8')));
    });

    test('a single line of overlay text is never shown under 10 CSS px on a small landscape phone, a hint line as before (#200)', () => {
        const U = game('UIScale'), g = U.textGrowth;
        const css = (font, zoom, down, room, hint) => font * zoom * g(font, zoom, down, room, hint) / down;
        // what the phones measured: the konbini's list (zoom 1.35, 1.21 once a toast has shown), the map
        // (1.02), the creator (1.41), the dialogue's caption (1.58), at 667x375 (2.56 canvas px per CSS px) and 844x390
        for (const down of [1280 / 500, 1280 / 520]) {
            for (const [font, zoom] of [[18, 1.35], [18, 1.21], [20, 1.21], [22, 1.02], [16, 1.41], [16, 1.58]]) {
                assert.ok(css(font, zoom, down, 3, false) >= U.MIN_TEXT - 1e-9, `${font}px at ${zoom} / ${down}`);
                assert.ok(g(font, zoom, down, 3, false) <= U.MAX_TEXT_FLOOR_GROWTH);
            }
        }
        // exactly to the floor, no further; nothing at all for text that is big enough, and on a desktop
        assert.ok(Math.abs(css(18, 1.21, 2.56, 3, false) - 10) < 1e-9);
        assert.strictEqual(g(24, 1.58, 2.56, 3, false), 1);
        assert.strictEqual(g(16, 1, 1, 3, false), 1);
        assert.strictEqual(g(12, 1, 1, 3, true), 1);
        // body text has neighbours: a quarter at most (a 568x320 phone gets most of the way), and never wider than its panel
        assert.strictEqual(g(16, 1.41, 3, 3, false), U.MAX_TEXT_FLOOR_GROWTH);
        assert.strictEqual(g(18, 1.21, 2.56, 1.1, false), 1.1);
        assert.strictEqual(g(18, 1.21, 2.56, 0.8, false), 1);
        // a hint line is what it was (#110): to 10 CSS px, up to 1.6x
        assert.strictEqual(U.MIN_HINT, 10);
        assert.ok(Math.abs(g(14, 1.41, 2.56, 3, true) - 10 / (14 * 1.41 / 2.56)) < 1e-9);
        assert.strictEqual(g(14, 1, 3, 3, true), U.MAX_HINT_GROWTH);
        assert.strictEqual(g(14, 1, 3, 1.2, true), 1.2);
        // ... and it stops short of the text beside it, which grows too: the shop's "[ buy ]" (right edge at 418) and
        // "[ buy & use now ]" (170 wide, right edge at 610) are 22px apart, so 1.25 would run them together
        const row = (grow) => [
            { box: { x0: 358, y0: 0, x1: 418, y1: 20 }, x: 418, y: 10, grow },
            { box: { x0: 440, y0: 0, x1: 610, y1: 20 }, x: 610, y: 10, grow },
        ];
        const edge = (t, g) => t.x + (t.box.x0 - t.x) * g;
        for (const [want, most] of [[1.06, 1.06], [1.1, 1.1], [1.18, 1.08], [1.25, 1.1]]) {      // down from what it wants in steps of 0.05
            const r = row(want), got = U.clearGrowth(r[1], r);
            assert.ok(got <= want && got >= 1 && edge(r[1], got) >= 418, `${want} -> ${got}`);
            assert.strictEqual(got, most);
            assert.strictEqual(U.clearGrowth(r[0], r), most);      // the one beside it comes its way just as far
        }
        // nothing beside it: all it wants; a plate it already sits on is not in its way; a neighbour that stays put still counts
        const lone = { box: { x0: 100, y0: 0, x1: 200, y1: 18 }, x: 150, y: 9, grow: 1.25 };
        assert.strictEqual(U.clearGrowth(lone, [lone]), 1.25);
        assert.strictEqual(U.clearGrowth(lone, [lone, { box: { x0: 90, y0: -4, x1: 210, y1: 22 }, x: 150, y: 9, grow: 1 }]), 1.25);
        assert.strictEqual(U.clearGrowth(lone, [lone, { box: { x0: 204, y0: 0, x1: 260, y1: 18 }, x: 204, y: 9, grow: 1 }]), 1.05);
        assert.strictEqual(U.clearGrowth(lone, [lone, { box: { x0: 201, y0: 0, x1: 260, y1: 18 }, x: 201, y: 9, grow: 1 }]), 1);
        // wrapped paragraphs and the cropped portrait view are left alone, and the loop is the one place it is applied
        const src = fs.readFileSync(path.join(GV2, 'src', 'systems', 'UIScale.js'), 'utf8');
        assert.ok(/if \(!hint && \(cropped \|\| o\.style\.wordWrapWidth \|\| o\.text\.indexOf\('\\n'\) >= 0\)\) continue;/.test(src));
    });

    // The shop's toast in a window `w` x `h` (touch controls or not), over an overlay magnified `zoom` times: the
    // lines Shop.toast breaks it into, and how UIScale then shows it. Its face is monospaced: half its size a character.
    const toastIn = (msg, w, h, touch, zoom) => {
        const U = game('UIScale'), S = game('Shop'), V = game('Viewport'), T = S.TOAST;
        const l = V.layout(w, h, touch), down = 1 / l.scale, cropped = l.crop.left + l.crop.right > 0;
        const W = V.WIDTH - l.crop.left - l.crop.right, H = V.HEIGHT, y = H - T.above;
        const wide = (line) => 2 * T.padX + line.length * T.font / 2;
        const room = U.floatRoom(y, W, H, l.insets), widest = U.floatWidth(T.font, down, room, cropped);
        const lines = S.toastLines(msg, wide(msg), widest, 2 * T.padX).split('\n');
        const o = { width: Math.max(...lines.map(wide)), height: 2 * T.padY + lines.length * T.font, y, originY: 0.5 };
        const one = { width: wide(msg), height: 2 * T.padY + T.font, y, originY: 0.5 };
        const scale = (box) => U.floatScale(T.font, zoom, down, U.floatMost(box, room, H), cropped);
        const k = scale(o);
        return {
            lines, widest, room, down, insets: l.insets, scale: k, css: T.font * k / down, unbroken: T.font * scale(one) / down,
            width: o.width * k, top: y - o.height * k / 2, bottom: y + o.height * k / 2, H,
        };
    };

    test('the energy hint and the peckish line are toasted at 10 CSS px or more on a landscape phone, in the room they have (#220)', () => {
        const U = game('UIScale'), E = game('Energy'), S = game('Shop');
        // alone on the screen (the overlay's zoom is 1 until UIScale fits it), over a list, and as big as overlays get
        for (const zoom of [1, 1.21, 2.36, 3]) {
            for (const [w, h] of [[844, 390], [667, 375]]) {
                for (const msg of [E.HINT, E.PECKISH]) {
                    const t = toastIn(msg, w, h, true, zoom), at = `${JSON.stringify(t.lines)} at ${w}x${h}, zoom ${zoom}`;
                    // the #200 floor, the same constant: no second rule
                    assert.ok(t.css >= U.MIN_TEXT - 1e-9, `${t.css} CSS px: ${at}`);
                    // on the screen: between the margins, and between the touch controls where they reach over the canvas
                    assert.ok(t.width <= t.room + 1e-9 && t.room <= 1280 - 2 * U.MARGIN - t.insets.left - t.insets.right, at);
                    assert.ok(t.bottom <= t.H - U.MARGIN + 1e-9, `bottom ${t.bottom}: ${at}`);
                    // in the lower half: nowhere near the HUD bar or the meter under it
                    assert.ok(t.top > t.H / 2, `top ${t.top}: ${at}`);
                    assert.strictEqual(t.lines.join(' '), msg);
                }
            }
        }
        // 844x390 has the whole width (the controls are beside the canvas): one line each, as it was. The numbers are
        // what a phone-sized browser measured, at the zoom UIScale gave each toast alone on the screen
        assert.strictEqual(toastIn(E.HINT, 844, 390, true, 1).lines.length, 1);
        assert.ok(Math.abs(toastIn(E.HINT, 844, 390, true, 1.47).css - 11.94) < 0.01);
        assert.ok(Math.abs(toastIn(E.PECKISH, 844, 390, true, 2.36).css - 19.17) < 0.01);
        // 667x375: the controls are over the canvas's bottom corners, and on one line the hint was 9.77 CSS px between
        // them whatever the zoom. It is broken in two, evenly; the peckish line fits and is not
        const small = toastIn(E.HINT, 667, 375, true, 2.36);
        assert.ok(small.insets.left > 0 && small.insets.right > 0);
        assert.ok(small.unbroken < U.MIN_TEXT && Math.abs(small.unbroken - 9.77) < 0.01, `${small.unbroken}`);
        assert.ok(toastIn(E.HINT, 667, 375, true, 1).unbroken < U.MIN_TEXT);
        assert.deepStrictEqual(small.lines, ['getting peckish: food and drink from a', 'konbini or a vending machine fills the meter']);
        assert.ok(Math.abs(small.css - 18.05) < 0.01, `${small.css}`);
        const peckish = toastIn(E.PECKISH, 667, 375, true, 2.36);
        assert.strictEqual(peckish.lines.length, 1);
        assert.ok(Math.abs(peckish.css - 15.67) < 0.01 && peckish.unbroken === peckish.css);
        // the floor is UIScale.MIN_TEXT, and the widest line is what the room holds at it
        assert.strictEqual(U.floatFloor(20, 2.56, false), U.MIN_TEXT * 2.56 / 20);
        assert.strictEqual(U.floatWidth(20, 2.56, 1063, false), 1063 / (U.MIN_TEXT * 2.56 / 20));
        assert.strictEqual(U.floatFloor(0, 2.56, false), 1);        // not text: no floor
        // room: the view less its margins, less the controls only down where they are
        const ins = { left: 100, right: 93, bottom: 200 };
        assert.strictEqual(U.floatRoom(880, 1280, 960, ins), 1280 - 2 * U.MARGIN - 193);
        assert.strictEqual(U.floatRoom(400, 1280, 960, ins), 1280 - 2 * U.MARGIN);
        assert.strictEqual(U.floatRoom(880, 1280, 960), 1280 - 2 * U.MARGIN);
        // the room wins over the floor and over the overlay's zoom; a float of several lines stops at the bottom margin,
        // which never shrinks one, and a float standing on its origin has no such limit
        assert.strictEqual(U.floatScale(20, 3, 2.56, 1.25, false), 1.25);
        assert.strictEqual(U.floatScale(20, 1, 2.56, 5, false), 1.28);
        assert.strictEqual(U.floatScale(20, 2, 2.56, 5, false), 2);
        assert.strictEqual(U.floatMost({ width: 400, height: 52, y: 880, originY: 0.5 }, 2000, 960), (960 - U.MARGIN - 880) / 26);
        assert.strictEqual(U.floatMost({ width: 400, height: 52, y: 880, originY: 0.5 }, 1000, 960), 2.5);
        assert.strictEqual(U.floatMost({ width: 400, height: 52, y: 940, originY: 0.5 }, 1000, 960), 1);
        assert.strictEqual(U.floatMost({ width: 400, height: 32, y: 480, originY: 1 }, 1000, 960), 2.5);
        // Shop.toast asks UIScale how wide a line can be, and breaks it before anything is drawn
        const src = fs.readFileSync(path.join(GV2, 'src', 'Shop.js'), 'utf8');
        assert.ok(/widest = ui \? ui\.floatWidth\(T\.font, y\) : Infinity;\s*if \(o\.width > widest\) o\.setText\(Shop\.toastLines\(msg, o\.width, widest, 2 \* T\.padX\)\);/.test(src));
        assert.deepStrictEqual([S.TOAST.font, S.TOAST.padX, S.TOAST.padY, S.TOAST.above], [20, 10, 6, 80]);
    });

    test('a toast is not broken, and is as big as it was, on a desktop and a tablet (#220)', () => {
        const U = game('UIScale'), E = game('Energy');
        // desktop 1280x960: one line at its own 20px, whatever it says
        for (const msg of [E.HINT, E.PECKISH, 'x'.repeat(120)]) {
            const t = toastIn(msg, 1280, 960, false, 1);
            assert.deepStrictEqual([t.lines.length, t.widest, t.down], [1, Infinity, 1]);
            if (msg.length < 120) assert.deepStrictEqual([t.scale, t.css], [1, 20]);
        }
        // a small desktop window and a tablet with touch controls show 20px text at 10 CSS px or more as it is
        for (const [w, h, touch] of [[1024, 768, true], [1180, 820, true], [800, 600, false], [640, 480, false]]) {
            const t = toastIn(E.HINT, w, h, touch, 1);
            assert.deepStrictEqual([t.lines.length, t.widest], [1, Infinity], `${w}x${h}`);
            assert.ok(t.css >= U.MIN_TEXT, `${w}x${h}`);
        }
        // the cropped portrait view keeps no floor (#200 left it alone, and so does this); its lines are broken to its room (#388)
        assert.strictEqual(U.floatFloor(20, 3, true), 1);
        assert.strictEqual(U.floatWidth(20, 3, 500, true), 500);
        // what floats were given before: the overlay's zoom, never under 1, text to the floor, the room over both
        const before = (font, zoom, down, room, width, cropped) =>
            Math.min(Math.max(1, zoom, font && !cropped ? U.MIN_TEXT * down / font : 1), room / width);
        for (const down of [1, 1.25, 2.4615, 2.56, 3]) {
            for (const zoom of [0.8, 1, 1.21, 2.36]) {
                for (const [font, width, room] of [[20, 850, 1063], [20, 850, 1256], [20, 530, 1063], [22, 500, 536], [0, 300, 1256]]) {
                    for (const cropped of [false, true]) {
                        const most = U.floatMost({ width, height: 32, y: 880, originY: 0.5 }, room, 960);
                        assert.strictEqual(U.floatScale(font, zoom, down, most, cropped), before(font, zoom, down, room, width, cropped));
                    }
                }
            }
        }
    });

    test('a long toast is broken to the slice on a portrait phone, not shrunk to it, and landscape is as it was (#388)', () => {
        const U = game('UIScale'), E = game('Energy');
        const hall = 'the great buddha hall. fifteen metres of bronze sit inside, and a pillar with a hole the size of his nostril';
        for (const [w, h] of [[390, 844], [360, 800], [430, 932], [375, 667], [320, 568]]) {
            for (const msg of [hall, E.HINT, E.PECKISH, 'bought Onigiri']) {
                for (const zoom of [1, 1.5]) {
                    const t = toastIn(msg, w, h, true, zoom), at = `${JSON.stringify(t.lines)} at ${w}x${h}, zoom ${zoom}`;
                    assert.strictEqual(t.widest, t.room, at);
                    assert.strictEqual(t.lines.join(' '), msg, at);
                    // never shrunk under its own 20px: as big on the screen as a short line, and inside the slice
                    assert.ok(t.scale >= 1, `scale ${t.scale}: ${at}`);
                    assert.ok(t.width <= t.room + 1e-9, at);
                    assert.ok(t.bottom <= t.H - U.MARGIN + 1e-9 && t.top > t.H / 2, at);
                }
            }
        }
        // 390x844: the Great Buddha Hall's line was one strip at 0.54x (6.9 CSS px, about 3.5 a character); now two lines at 12.75
        const before = toastIn(hall, 390, 844, true, 1);
        assert.strictEqual(before.lines.length, 2);
        assert.ok(before.unbroken < 7 && Math.abs(before.css - 12.75) < 0.01, `${before.unbroken} -> ${before.css}`);
        assert.strictEqual(toastIn('bought Onigiri', 390, 844, true, 1).lines.length, 1);
        // landscape phones are not cropped, and are broken (or not) to the #220 floor as before
        for (const [w, h] of [[844, 390], [667, 375]]) {
            const t = toastIn(hall, w, h, true, 1);
            assert.strictEqual(t.widest, t.room / U.floatFloor(20, t.down, false), `${w}x${h}`);
        }
        assert.strictEqual(toastIn(E.HINT, 844, 390, true, 1).lines.length, 1);
        assert.ok(toastIn(E.HINT, 667, 375, true, 1).widest < Infinity);
    });

    test('a toast too long for its line is broken at spaces into the fewest lines, as even as they come (#220)', () => {
        const lines = game('Shop.toastLines'), wide = (s) => 20 + 10 * s.length;
        const broken = (msg, widest) => lines(msg, wide(msg), widest, 20).split('\n');
        // it fits, or nothing says how wide: as it was said
        assert.strictEqual(lines('bought Onigiri', 160, 830, 20), 'bought Onigiri');
        assert.strictEqual(lines('bought Onigiri', 160, 160, 20), 'bought Onigiri');
        assert.strictEqual(lines('a b c', 70, Infinity, 20), 'a b c');
        assert.strictEqual(lines('', 20, 10, 20), '');
        for (const msg of [game('Energy.HINT'), 'a cup of water. you are not that thirsty: something from the shelves would do more',
            'Fishing Rod: sell it at a konbini counter or the izakaya (¥1,200) — the izakaya grills it too']) {
            for (const widest of [830, 640, 420, 300]) {
                const got = broken(msg, widest), n = got.length, at = `${JSON.stringify(got)} in ${widest}`;
                assert.strictEqual(got.join(' '), msg, at);                              // every word, in order, none cut
                assert.ok(got.every((l) => wide(l) <= widest), at);                      // each line fits
                assert.ok(n >= Math.ceil((wide(msg) - 20) / (widest - 20)), at);
                assert.ok(n > 1 && n <= Math.ceil((wide(msg) - 20) / (widest - 20)) + 1, at);     // no more lines than it takes
                // even: no line is a stray word, the longest is no longer than it has to be to keep that few lines
                const longest = Math.max(...got.map((l) => l.length));
                assert.ok(Math.min(...got.map((l) => l.length)) >= longest / 2, at);
                if (longest > Math.ceil(msg.length / n)) assert.ok(broken(msg, wide('x'.repeat(longest - 1))).length > n, at);
            }
        }
        // one word longer than a line keeps a line to itself, and is not cut
        assert.deepStrictEqual(broken('supercalifragilistic toast', 120), ['supercalifragilistic', 'toast']);
        assert.deepStrictEqual(broken('abcdefghijklmnopqrstuvwxyz', 120), ['abcdefghijklmnopqrstuvwxyz']);
    });
};
