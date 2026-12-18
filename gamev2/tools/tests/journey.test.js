// Progression (#542, #564): the regions, what is open on a date, slots and picks, the ending, settle and the
// site rules (src/utils/Journey.js), on the shipped world and on copies of its config with the gate live.
module.exports = ({ test, assert, game, ctx, load, realConfig, fs, path, vm, GV2 }) => {
    const Journey = game('Journey');
    // the shipped config with the gate switched on (and anything else `edit` changes); a fresh object, so
    // Journey's per-config cache never sees an edit
    const liveConfig = (edit) => {
        const base = realConfig();
        const config = Object.assign({}, base, { journey: JSON.parse(JSON.stringify(base.journey)) });
        config.journey.live = true;
        delete config.journey.prologue;
        if (edit) edit(config);
        return config;
    };
    // ...and with it off (the shipped gate is on from the switch, #564 step 9)
    const offConfig = () => {
        const base = realConfig();
        return Object.assign({}, base, { journey: Object.assign({}, base.journey, { live: false }) });
    };
    const D2 = '2025-10-20', D3 = '2027-02-20', LEAD3 = '2027-01-25';
    const sorted = (set) => [...set].sort();
    // a value from the game's context as a plain one of this realm (deepStrictEqual compares prototypes)
    const plain = (v) => JSON.parse(JSON.stringify(v));

    test('journey: every shipped room is in exactly one region and nothing joins two', () => {
        const config = realConfig(), r = Journey.regions(config);
        assert.deepStrictEqual(plain(r.joined), [], 'a transporter, link or city joins two regions');
        const missing = Object.keys(config.rooms).filter(k => !r.of[k]);
        assert.deepStrictEqual(missing, [], 'rooms in no region');
        assert.deepStrictEqual(Object.keys(r.rooms).sort(), ['fukuoka', 'hokkaido', 'hokuriku', 'home', 'kansai', 'sendai', 'tokyo']);
        // the gates of each region are its own
        for (const [id, def] of Object.entries(config.journey.regions)) {
            for (const g of def.gates) assert.strictEqual(r.of[g], id, g);
        }
        assert.strictEqual(Journey.regionOf(config, 'HanedaAirport'), 'tokyo');
        assert.strictEqual(Journey.regionOf(config, 'SanFranbourneAirport'), 'home');
        assert.strictEqual(Journey.regionOf(config, 'HouseSanFranbourne_4_45'), 'home');
        // a stitched city's runtime key, and an old room key through roomRenames
        assert.strictEqual(Journey.regionOf(config, 'HokkaidoCity'), 'hokkaido');
        assert.strictEqual(Journey.regionOf(config, 'KonbiniSanFranbourne1'), 'home');
        assert.strictEqual(Journey.regionOf(config, 'NoSuchRoom'), null);
        // home's name is the city's, written once in config (airports.test.js)
        assert.strictEqual(Journey.name(config, 'home'), config.rooms.SanFranbourne.name);
        assert.strictEqual(Journey.name(config, 'kansai'), 'Kansai');
    });

    test('journey: one threshold per pickable region with growing gaps, the first by the checklist, the last in the hub and home alone', () => {
        const config = realConfig(), j = config.journey;
        assert.deepStrictEqual(plain(Journey.pickable(config)).sort(), ['fukuoka', 'hokkaido', 'hokuriku', 'kansai', 'sendai']);
        assert.strictEqual(j.stars.length, Journey.pickable(config).length);
        assert.ok(j.stars.every((t, i) => i === 0 || t > j.stars[i - 1]), 'thresholds go up');
        assert.ok(j.stars.every((t, i) => i < 2 || t - j.stars[i - 1] >= j.stars[i - 1] - j.stars[i - 2]), `gaps grow: ${j.stars}`);
        // the checklist alone: its members but the one played met, its two stamps, a ticket, and First Paycheck
        const p = Journey.prologue(liveConfig(c => { c.journey.prologue = realConfig().journey.prologue; }));
        const met = {};
        p.steps.slice(1).forEach(st => { met[st.member] = 1; });
        const stamps = {};
        p.steps.forEach(st => { if (st.needs.stamp) stamps[st.needs.stamp] = 1; });
        const landed = Journey.stars(Journey.rows(liveConfig(), { met }, {}, { stamps, paychecks: 1 })) + 1;
        assert.ok(j.stars[0] <= landed, `first threshold ${j.stars[0]}, the checklist gives ${landed}`);
        // everything the hub and home hold, cautiously: no post, every outdoor room painted, every townsperson,
        // a stamp from each of their stores, and the shop's First Paycheck and Regular Customer
        const ids = [j.hub, j.home], per = {}, locals = {}, all = {};
        const rooms = new Set(ids.flatMap(id => Journey.regions(config).rooms[id]));
        for (const id of ids) for (const room of Journey.outdoor(config, id)) per[room] = { painted: 100, total: 100 };
        for (const room of rooms) for (const n of (config.rooms[room].npcs || [])) if (n.local && n.name) locals[n.name] = 1;
        for (const st of game('Stamps').stores(config)) if (rooms.has(st.id)) all[st.id] = 1;
        const reach = Journey.stars(Journey.rows(liveConfig(), { met, locals }, per, { stamps: all, eaten: 1000, caught: 1000, paychecks: 1000 })) + 2;
        assert.ok(j.stars[j.stars.length - 1] <= reach, `last threshold ${j.stars[j.stars.length - 1]}, the hub and home hold ${reach}`);
    });

    test('journey: with the gate off everything is open and nothing is locked', () => {
        const config = offConfig();
        assert.deepStrictEqual(sorted(Journey.open(config, {}, D2)), sorted(Object.keys(config.journey.regions)));
        assert.ok(Journey.roomOpen(config, {}, D2, 'Osaka'));
        const none = Object.assign({}, config, { journey: undefined });
        assert.ok(Journey.roomOpen(none, {}, D2, 'Osaka'));
        assert.strictEqual(Journey.settle(config, {}, { Osaka: ['1,1'] }, {}).settled, undefined, 'settle waits for the gate');
    });

    test('journey: after landing the hub, home and the base of the date are open, Hokkaido on every devhouse 3 date', () => {
        const config = liveConfig();
        const done = { prologue: 'done', settled: 1 };
        assert.deepStrictEqual(sorted(Journey.open(config, done, D2)), ['home', 'tokyo']);
        assert.deepStrictEqual(sorted(Journey.open(config, done, D3)), ['hokkaido', 'home', 'tokyo']);
        assert.deepStrictEqual(sorted(Journey.open(config, done, LEAD3)), ['hokkaido', 'home', 'tokyo'], 'a lead-in day of devhouse 3 too');
        assert.ok(Journey.roomOpen(config, done, D3, 'SapporoStation') && !Journey.roomOpen(config, done, D3, 'KanazawaStation'));
        assert.ok(!Journey.roomOpen(config, done, D2, 'SapporoStation'));
        // the pass and the grants add to it
        const pass = Object.assign({}, done, { picked: ['kansai'], granted: ['sendai'] });
        assert.deepStrictEqual(sorted(Journey.open(config, pass, D2)), ['home', 'kansai', 'sendai', 'tokyo']);
        // debug's openWorld opens everything
        assert.strictEqual(Journey.open(config, done, D2, true).size, 7);
    });

    test('journey: slots, free slots and the next threshold', () => {
        const config = liveConfig();
        assert.deepStrictEqual([0, 3, 4, 6, 7, 11, 17, 24, 25, 58].map(n => Journey.slots(config, n)), [0, 0, 1, 1, 2, 3, 4, 4, 5, 5]);
        assert.strictEqual(Journey.free(config, { picked: ['kansai'] }, 7), 1);
        assert.strictEqual(Journey.free(config, { picked: ['kansai', 'sendai', 'fukuoka'] }, 7), 0, 'never below 0');
        assert.strictEqual(Journey.nextAt(config, 4), 7);
        assert.strictEqual(Journey.nextAt(config, 25), null);
    });

    test('journey: a pick needs a free slot and a region locked today, and home is never picked', () => {
        const config = liveConfig(), done = { prologue: 'done', settled: 1 };
        assert.strictEqual(Journey.pick(config, done, D2, 'kansai', 3), null, 'no slot');
        const one = Journey.pick(config, done, D2, 'kansai', 4);
        assert.deepStrictEqual(plain(one.picked), ['kansai']);
        assert.strictEqual(Journey.pick(config, one, D2, 'sendai', 4), null, 'the one slot is spent');
        assert.strictEqual(Journey.pick(config, done, D3, 'hokkaido', 4), null, 'Hokkaido is open on a devhouse 3 day');
        assert.strictEqual(Journey.pick(config, done, D2, 'tokyo', 4), null, 'the hub');
        assert.strictEqual(Journey.pick(config, done, D2, 'home', 27), null, 'home');
        assert.strictEqual(Journey.pick(config, Object.assign({}, done, { prologue: undefined }), D2, 'kansai', 4) !== null, true);
        const prologue = liveConfig(c => { c.journey.prologue = { room: 'HouseSanFranbourne_4_45', x: 9, y: 8, steps: [{ id: 'a' }] }; });
        assert.strictEqual(Journey.pick(prologue, {}, D2, 'kansai', 27), null, 'not in the prologue');
    });

    test('journey: four picks on a devhouse 3 day grant home for good', () => {
        const config = liveConfig();
        let s = { prologue: 'done', settled: 1 };
        for (const id of ['sendai', 'hokuriku', 'kansai']) s = Journey.pick(config, s, D3, id, 27);
        assert.ok(!Journey.finish(config, s, D3).granted.includes('home'), 'fukuoka still locked');
        s = Journey.finish(config, Journey.pick(config, s, D3, 'fukuoka', 27), D3);
        assert.deepStrictEqual(plain(s.granted), ['home']);
        assert.ok(Journey.ended(config, s));
        assert.ok(/every region is on your pass/.test(Journey.header(config, s, D3, 27).map(l => l.text).join('\n')));
        // ...and it stays on a devhouse 2 day, where Hokkaido is not open
        assert.ok(Journey.open(config, s, D2).has('home') && !Journey.open(config, s, D2).has('hokkaido'));
        assert.ok(Journey.roomOpen(config, s, D2, 'SanFranbourneAirport'));
    });

    test('journey: two devices spending one slot each leave both regions open and no slot free', () => {
        const config = liveConfig(), done = { prologue: 'done', settled: 1 };
        const a = Journey.pick(config, done, D2, 'kansai', 4), b = Journey.pick(config, done, D2, 'sendai', 4);
        const both = Journey.clean({ prologue: 'done', settled: 1, picked: a.picked.concat(b.picked) });
        assert.strictEqual(Journey.free(config, both, 4), 0);
        assert.ok(Journey.open(config, both, D2).has('kansai') && Journey.open(config, both, D2).has('sendai'));
    });

    test('journey: clean keeps the save shape and drops anything else', () => {
        assert.deepStrictEqual(plain(Journey.clean(null)), { v: 1, picked: [], granted: [], asked: {}, tasks: {}, met: {}, read: {}, locals: {} });
        const s = Journey.clean({ v: 9, picked: ['b', 'a', 'a', 3], prologue: 'yes', settled: true, met: { julia: 1, sam: 0 }, junk: 1 });
        assert.deepStrictEqual(plain(s), { v: 1, picked: ['a', 'b'], granted: [], asked: {}, tasks: {}, met: { julia: 1 }, read: {}, locals: {}, settled: 1 });
    });

    test('journey: settle grants where a returning player has been, offline only', () => {
        const config = liveConfig();
        // painted cells in Kansai, a stamp in a renamed San Franbourne konbini, a vending stamp in Sendai
        const painted = { Osaka: new Set(['1,1']), Fukuoka: [] };
        const stamps = { KonbiniSanFranbourne1: 1, 'vending:Sendai': 1 };
        const s = Journey.settle(config, { met: { julia: 1 } }, painted, stamps, false);
        assert.deepStrictEqual(plain(s.granted), ['home', 'kansai', 'sendai']);
        assert.strictEqual(s.settled, 1);
        assert.strictEqual(s.prologue, 'done', 'a player who has been somewhere is past the prologue');
        assert.deepStrictEqual(plain(s.met), { julia: 1 }, 'what was already recorded stays');
        // marked: nothing more is granted
        assert.deepStrictEqual(plain(Journey.settle(config, s, { Kanazawa: ['1,1'] }, {}, false).granted), plain(s.granted));
        // a new player: marked, nothing granted, the prologue still ahead
        const fresh = Journey.settle(config, {}, {}, {}, false);
        assert.deepStrictEqual(plain([fresh.settled, fresh.granted, fresh.prologue || null]), [1, [], null]);
        // online: only the mark, whatever was walked
        const online = Journey.settle(config, {}, painted, stamps, true);
        assert.deepStrictEqual(plain([online.settled, online.granted, online.prologue || null]), [1, [], null]);
    });

    test('journey: the online site is told by window.GAME_ONLINE or window.Online', () => {
        assert.strictEqual(Journey.online(null), false);
        assert.strictEqual(Journey.online({}), false);
        assert.strictEqual(Journey.online({ GAME_ONLINE: { api: 'x' } }), true);
        assert.strictEqual(Journey.online({ Online: {} }), true);
    });

    test('journey: startFor counts only groups in open rooms', () => {
        const config = realConfig(), startFor = game('Trips.startFor');
        // a devhouse 2 day with the cast outside Tokyo: shut them out and the player starts at the trip home
        const homeFor = game('Trips.homeFor');
        const day = [...game('contentChangeDates')(config)].sort().find(d => d < '2026-01-01' && startFor(config, d, {}).room !== homeFor(config, d).room);
        const all = startFor(config, day, {});
        const home = homeFor(config, day);
        const shut = startFor(config, day, { open: (room) => room === home.room });
        assert.notStrictEqual(all.room, home.room, 'the cast is away from the home on ' + day);
        assert.deepStrictEqual(plain(shut), plain(home));
    });

    test('journey: Journey.js is in every script list that loads world-model.js, and Trips.js never names it', () => {
        const read = (f) => fs.readFileSync(path.join(GV2, f), 'utf8');
        assert.ok(/'src\/utils\/Journey\.js'/.test(read('index.html')), 'index.html');
        assert.ok(/'\.\.\/src\/utils\/Journey\.js'/.test(read('studio/index.html')), 'studio');
        assert.ok(/'utils\/Journey\.js'/.test(read('tools/play.js')), 'play.js');
        assert.strictEqual((read('tools/test_game.js').match(/'utils\/Journey\.js'/g) || []).length, 2, 'both test contexts');
        assert.ok(!/Journey/.test(read('src/utils/Trips.js')), 'the editor loads Trips.js alone');
        // the studio's list runs: Journey is defined beside world-model
        const w = vm.createContext({ console, URLSearchParams, location: { search: '' } });
        const list = read('studio/index.html').match(/for \(const f of \[([^\]]+)\]/)[1].match(/'([^']+)'/g).map(s => s.slice(1, -1))
            .filter(f => f.startsWith('../src/') || f.startsWith('../tools/'));
        for (const f of list) vm.runInContext(fs.readFileSync(path.join(GV2, 'studio', f), 'utf8'), w, { filename: f });
        assert.strictEqual(vm.runInContext('typeof Journey', w), 'function');
    });

    // ------------------------------------------------------------------ the prologue (#564)

    test('journey: the prologue data names rooms, cells, members and needs that exist', () => {
        const config = realConfig(), p = Journey.prologue(config);
        assert.ok(p, 'config.journey.prologue');
        assert.strictEqual(Journey.regionOf(config, p.room), 'home');
        assert.ok(config.airports[p.flight.from] && config.airports[p.flight.to], 'the flight is between two airports');
        assert.strictEqual(Journey.regionOf(config, p.flight.from), 'home');
        const stores = new Set(Object.keys(config.rooms));
        for (const st of p.steps) {
            assert.strictEqual(Journey.regionOf(config, st.room), 'home', st.id);
            assert.ok(config.members.includes(st.member), `${st.id}: ${st.member} is a member`);
            assert.ok(st.label && st.where && st.ask.length && st.done.length, st.id);
            const n = st.needs;
            if (n.stamp) assert.ok(stores.has(n.stamp.replace(/^vending:/, '')), `${st.id}: the stamp ${n.stamp} is a place`);
            assert.ok(Object.keys(n).every(k => ['stamp', 'paychecks', 'steps'].includes(k)), st.id);
            // no prologue definition shares a name with somebody of its room
            assert.ok(!(config.rooms[st.room].npcs || []).some(npc => npc.name.toLowerCase() === st.member), st.id);
        }
        assert.ok(p.steps.some(st => st.needs.steps && st.room === p.flight.from), 'the last step is at the airport the flight leaves from');
    });

    test('journey: in the prologue the four stand at their cells on any date, and no dated cast anywhere', () => {
        const config = realConfig(), p = Journey.prologue(config);
        const resolveNpc = game('resolveNpc'), roomNpcs = game('roomNpcs'), trips = game('Trips.of')(config);
        const isCast = game('Trips.isCast'), baseOf = game('Trips.baseOf');
        for (const date of ['2025-10-20', '2025-11-11', '2027-02-20', '2027-02-26', '2026-06-01']) {
            const standing = [];
            for (const room of Object.keys(config.rooms)) {
                for (const raw of roomNpcs(config, room)) {
                    const npc = resolveNpc(raw, date, trips, p);
                    if (!npc) continue;
                    if (npc.prologue) { standing.push(`${room} ${npc.gridX},${npc.gridY} ${npc.name}`); continue; }
                    assert.ok(!isCast(npc), `${date}: ${room}/${npc.name} of the cast stands in the prologue`);
                }
            }
            const want = p.steps.flatMap(st => [`${st.room} ${st.x},${st.y} ${game('Trips.displayName')(st.member)}`,
                `${st.room} ${st.x},${st.y} James`]).sort();
            assert.deepStrictEqual(plain(standing.sort()), plain(want), date);
        }
        // staff and townsfolk stay
        const sf = roomNpcs(config, 'SanFranbourne').map(n => resolveNpc(n, '2025-10-20', trips, p)).filter(Boolean);
        assert.strictEqual(sf.length, config.rooms.SanFranbourne.npcs.length);
        // a dated state applies to nobody: the receptionist is as written
        assert.ok(roomNpcs(config, 'LobbySanFranbourne_36_27').every(n => !resolveNpc(n, '2025-10-20', trips, p) || !resolveNpc(n, '2025-10-20', trips, p).states));
        assert.ok(baseOf);
    });

    test('journey: with the prologue off none of its cast resolves and every devhouse 2 day is as before', () => {
        const config = realConfig();
        const resolveNpc = game('resolveNpc'), roomNpcs = game('roomNpcs'), trips = game('Trips.of')(config);
        const cast = game('Trips.prologueCast')(config);
        for (const room of Object.keys(cast)) for (const raw of cast[room]) assert.strictEqual(resolveNpc(raw, '2025-10-20', trips, null), null, raw.name);
        for (const date of [...game('contentChangeDates')(config)].filter(d => d < '2026-01-01')) {
            for (const room of Object.keys(config.rooms)) {
                const own = (config.rooms[room].npcs || []).map(n => resolveNpc(n, date, trips, null)).filter(Boolean).map(n => n.name);
                const all = roomNpcs(config, room).map(n => resolveNpc(n, date, trips, null)).filter(Boolean).map(n => n.name);
                assert.deepStrictEqual(plain(all), plain(own), `${date} ${room}`);
            }
        }
        // the cast has no trip or stay (Trips.baseOn would drop it), and is stationary
        for (const list of Object.values(cast)) for (const n of list) assert.ok(!n.trip && !n.stay && n.stationary && n.prologue, n.name);
    });

    test('journey: the James swap: a played member is stood in for by James with their step', () => {
        const config = realConfig(), p = Journey.prologue(config);
        const spawns = game('Trips.spawns'), resolveNpc = game('resolveNpc'), roomNpcs = game('roomNpcs'), trips = game('Trips.of')(config);
        const standing = (played) => p.steps.flatMap(st => roomNpcs(config, st.room)
            .map(raw => resolveNpc(raw, '2025-10-20', trips, p))
            .filter(n => n && n.prologue === st.id && spawns(n, played, 'damian'))
            .map(n => `${st.id}:${n.name}`)).sort();
        const all = p.steps.map(st => `${st.id}:${game('Trips.displayName')(st.member)}`).sort();
        for (const played of ['james', 'custom', 'khoi']) assert.deepStrictEqual(plain(standing(played)), plain(all), played);
        for (const st of p.steps) {
            const want = all.map(e => (e.startsWith(st.id + ':') ? `${st.id}:James` : e)).sort();
            assert.deepStrictEqual(plain(standing(st.member)), plain(want), st.member);
        }
    });

    test('journey: a step is done when asked and its needs hold, in either order, and marks stick', () => {
        const config = liveConfig(c => { c.journey.prologue = realConfig().journey.prologue; });
        const state = (o) => Object.assign({ stamps: {}, paychecks: 0 }, o);
        let s = {};
        // the stamp first, then asked
        s = Journey.progress(config, s, state({ stamps: { 'vending:SanFranbourne': 1 } })).save;
        assert.ok(!s.tasks.drink, 'not asked yet');
        s.asked.drink = 1;
        let r = Journey.progress(config, s, state({ stamps: { 'vending:SanFranbourne': 1 } }));
        assert.deepStrictEqual(plain(r.done.map(d => d.id)), ['drink']);
        s = r.save;
        // asked first, then the paycheck
        s.asked.money = 1;
        assert.ok(!Journey.progress(config, s, state()).save.tasks.money);
        s = Journey.progress(config, s, state({ paychecks: 1 })).save;
        assert.ok(s.tasks.money && s.tasks.drink, 'and the drink stays done with no stamp in this state');
        // the gate waits on the rest; asked early, it finishes on its own once they are done
        s.asked.flight = 1;
        assert.strictEqual(Journey.lines(config, Journey.prologue(config).steps[3], s), Journey.prologue(config).steps[3].wait);
        s = Journey.progress(config, s, state()).save;
        assert.ok(!s.tasks.flight && !Journey.ready(config, s));
        assert.strictEqual(Journey.missing(config, s).id, 'snacks');
        s.asked.snacks = 1;
        r = Journey.progress(config, s, state({ stamps: { KonbiniSanFranbourne_53_27: 1 } }));
        assert.deepStrictEqual(plain(r.done.map(d => d.id)), ['snacks', 'flight']);
        assert.ok(Journey.ready(config, r.save));
        assert.strictEqual(Journey.lines(config, Journey.prologue(config).steps[0], r.save), Journey.prologue(config).steps[0].done);
    });

    test('journey: skip marks every step and ends the prologue, offline only', () => {
        const config = liveConfig(c => { c.journey.prologue = realConfig().journey.prologue; });
        assert.ok(Journey.inPrologue(config, {}));
        assert.ok(Journey.canSkip(config, {}, {}));
        assert.ok(!Journey.canSkip(config, {}, { GAME_ONLINE: {} }), 'no skip online');
        assert.ok(!Journey.canSkip(config, {}, { Online: { user: {} } }), 'no skip online');
        const s = Journey.skip(config, {});
        assert.ok(Journey.ready(config, s) && s.prologue === 'done' && !Journey.inPrologue(config, s));
        assert.ok(!Journey.canSkip(config, s, {}));
        assert.ok(!Journey.canSkip(offConfig(), {}, {}), 'not with the gate off');
    });

    test('journey: the prologue start whatever the date, and after it a saved place only in an open region', () => {
        const config = liveConfig(c => { c.journey.prologue = realConfig().journey.prologue; });
        const p = Journey.prologue(config);
        for (const date of [D2, D3, '2026-05-01']) assert.deepStrictEqual(plain(Journey.startFor(config, {}, date, {})), { room: p.room, x: p.x, y: p.y });
        assert.ok(Journey.placeOk(config, {}, D2, p.room) && !Journey.placeOk(config, {}, D2, 'Tokyo'), 'in the prologue only at home');
        const done = { prologue: 'done', settled: 1 };
        assert.ok(Journey.placeOk(config, done, D2, 'Tokyo') && !Journey.placeOk(config, done, D2, 'Osaka'));
        assert.ok(Journey.placeOk(config, done, D3, 'Sapporo'));
        // after it, beside the cast only where it is open: never in a locked region
        for (const date of [...game('contentChangeDates')(config)]) {
            const at = Journey.startFor(config, done, date, { played: 'james' });
            assert.ok(Journey.roomOpen(config, done, date, at.room), `${date}: started in ${at.room}`);
        }
    });

    // ------------------------------------------------------------------ stars and the save (step 3)

    test('journey: the progression is a ladder a counter while live, and no row while off', () => {
        const config = liveConfig();
        const rows = Journey.rows(config, {}, {});
        const tiers = Journey.LADDERS.reduce((n, l) => n + l.goals.length, 0);
        assert.strictEqual(rows.length, Journey.ids(config).length * Journey.EXPLORE.length + tiers + config.members.length);
        assert.strictEqual(rows.length, 51);
        assert.strictEqual(Journey.stars(rows), 0, 'nothing done, no star');
        assert.strictEqual(Journey.rows(offConfig(), {}, {}).length, 0, 'the gate off: the panel as it was');
        const names = rows.map(r => r.name);
        for (const n of ['Explorer: Kansai I', 'Explorer: San Franbourne III', 'Hello, Julia', 'Reader I', 'Reader IV', 'Small Talk IV',
            'Sightseer III', 'Stamp Collector I', 'Snack Break III', 'Gone Fishing I', 'On the Clock III']) assert.ok(names.includes(n), n);
        assert.strictEqual(new Set(names).size, names.length, 'names are unique (a toast is by name)');
        // Explorer: 3%, 10% and 25% of a region's outdoor cells, each a tier of its ladder
        const outdoor = Journey.outdoor(config, 'sendai');
        assert.ok(outdoor.includes('Sendai') && !outdoor.includes('SendaiStation'), 'a town is outdoors, its station is not');
        const per = { Sendai: { painted: 0, total: 100 } };
        const sendai = (p) => Journey.rows(config, {}, p).filter(r => r.ladder === 'explorer:sendai');
        assert.deepStrictEqual(plain(sendai(per).map(r => [r.total, r.region, r.desc])),
            [[3, 'sendai', 'Step on 3 street tiles in Sendai'], [10, 'sendai', 'Step on 10 street tiles in Sendai'], [25, 'sendai', 'Step on 25 street tiles in Sendai']]);
        for (const [n, done] of [[2, 0], [3, 1], [9, 1], [10, 2], [24, 2], [25, 3]]) {
            per.Sendai.painted = n;
            assert.strictEqual(sendai(per).filter(r => r.complete).length, done, `${n} cells`);
        }
        // Sightseer: a town set foot in, not its station
        const seen = (p) => Journey.rows(config, {}, p).find(r => r.name === 'Sightseer I').value;
        assert.strictEqual(seen({ Sendai: { painted: 1, total: 100 }, SendaiStation: { painted: 5, total: 5 } }), 1);
        assert.strictEqual(seen({ Sendai: { painted: 0, total: 100 } }), 0);
        // Reader I at one post, Small Talk I at three townsfolk
        const one = (s, name) => Journey.rows(config, s, {}).find(r => r.name === name);
        assert.ok(one({ read: { a: 1 } }, 'Reader I').complete && !one({ read: { a: 1 } }, 'Reader II').complete);
        assert.strictEqual(one({}, 'Reader I').desc, 'Hear a blog post to the end');
        assert.ok(!one({ locals: { A: 1, B: 1 } }, 'Small Talk I').complete && one({ locals: { A: 1, B: 1, C: 1 } }, 'Small Talk I').complete);
        // the shop's counters (JourneyManager.state): each complete at its goal, nothing with no state
        const st = (state, name) => Journey.rows(config, {}, {}, state).find(r => r.name === name);
        for (const [key, ladder] of [['stamps', 'stamps'], ['eaten', 'snacks'], ['caught', 'fishing'], ['paychecks', 'work']]) {
            const l = Journey.LADDERS.find(x => x.id === ladder);
            l.goals.forEach((goal, i) => {
                const name = `${l.title} ${Journey.numeral(i)}`, n = (k) => (key === 'stamps' ? Object.fromEntries(Array.from({ length: k }, (_, j) => [`s${j}`, 1])) : k);
                assert.ok(!st({ [key]: n(goal - 1) }, name).complete && st({ [key]: n(goal) }, name).complete, name);
                assert.strictEqual(st(undefined, name).value, 0, `${name} with no state`);
            });
        }
        assert.strictEqual(st({ stamps: { a: 1, b: 0, c: 1, d: 1 } }, 'Stamp Collector I').complete, true, 'three truthy stamps');
        assert.strictEqual(st({ stamps: { a: 1, b: 0, c: 1 } }, 'Stamp Collector I').complete, false);
        // a Hello names the trip of a member who is not on every one
        assert.strictEqual(one({}, 'Hello, Khoi').desc, 'Talk to Khoi on devhouse 3');
        assert.strictEqual(one({}, 'Hello, Julia').desc, 'Talk to Julia');
        const s = { met: { julia: 1, bailey: 1 }, read: { a: 1, b: 1, c: 1, d: 1, e: 1 }, locals: { Rower: 1 } };
        per.Sendai.painted = 25;
        assert.strictEqual(Journey.stars(Journey.rows(config, s, per)), 7, 'Explorer: Sendai I to III, two Hellos, Reader I and II');
    });

    test('journey: an old goal still gives the stars it gave', () => {
        const config = liveConfig(), count = (s, per, prefix) => Journey.rows(config, s, per).filter(r => r.complete && r.name.startsWith(prefix)).length;
        const n = (k) => Object.fromEntries(Array.from({ length: k }, (_, i) => [`x${i}`, 1]));
        [5, 15, 30].forEach((k, i) => {
            assert.ok(count({ read: n(k) }, {}, 'Reader') >= i + 1, `${k} posts`);
            assert.ok(count({ locals: n(k) }, {}, 'Small Talk') >= i + 1, `${k} townsfolk`);
        });
        assert.strictEqual(count({}, { Sendai: { painted: 25, total: 100 } }, 'Explorer: Sendai'), 3, 'a quarter of a region: every tier');
    });

    test('journey: the Achievements list is one entry a ladder, what can be done first, then the locked, then the complete', () => {
        const listed = game('AchievementManager.listed');
        const row = (name, complete, extra) => Object.assign({ name, desc: name, value: 0, total: 1, complete }, extra || {});
        const rows = [
            row('Explorer: A I', true, { ladder: 'explorer:a', region: 'a' }), row('Explorer: A II', false, { ladder: 'explorer:a', region: 'a' }),
            row('Explorer: B I', false, { ladder: 'explorer:b', region: 'b' }), row('Explorer: B II', false, { ladder: 'explorer:b', region: 'b' }),
            row('Reader I', true, { ladder: 'reader' }), row('Reader II', true, { ladder: 'reader' }),
            row('Small Talk I', false, { ladder: 'smalltalk' }), row('Small Talk II', false, { ladder: 'smalltalk' }),
            row('Hello, X', true), row('Hello, Y', false), row('Big Catch', false),
        ];
        const out = plain(listed(rows, new Set(['a'])));
        assert.deepStrictEqual(out.map(e => [e.name, e.stars, e.complete, e.locked]), [
            ['Explorer: A II', 1, false, false], ['Small Talk I', 0, false, false], ['Hello, Y', 0, false, false], ['Big Catch', 0, false, false],
            ['Explorer: B I', 0, false, true],
            ['Reader II', 2, true, false], ['Hello, X', 1, true, false],
        ]);
        assert.ok(plain(listed(rows, null)).every(e => !e.locked), 'open null locks nothing');
        // the shipped rows: one entry a ladder, the Hellos alone
        const live = Journey.rows(liveConfig(), {}, {});
        assert.strictEqual(listed(live, null).length, new Set(live.map(r => r.ladder || r.name)).size);
        assert.strictEqual(listed(live, null).length, 7 + Journey.LADDERS.length + liveConfig().members.length);
    });

    test('journey: JourneyManager reads the shop for the ladders and toasts a progression star once', () => {
        const store = {}, saved = ctx.localStorage;
        ctx.localStorage = { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = v; } };
        try {
            const JM = game('JourneyManager');
            const shop = { used: { onigiri: 2, tea: 1, rod: 4 }, consumables: () => [{ id: 'onigiri' }, { id: 'tea' }], caught: { carp: 2, eel: 1 },
                stamps: { a: 1 }, career: { jobs: { eng: { merged: 3 }, barista: { merged: 2 } } }, notices: [] };
            const jm = new JM({ config: liveConfig(), shop });
            assert.deepStrictEqual(plain(jm.state()), { stamps: { a: 1 }, paychecks: 5, eaten: 3, caught: 3 });
            assert.deepStrictEqual(plain(new JM({ config: liveConfig() }).state()), { stamps: {}, paychecks: 0, eaten: 0, caught: 0 }, 'no shop');
            let rows = [{ name: 'Paint the Board', complete: false }, { name: 'Reader I', complete: false }, { name: 'Big Catch', complete: false }];
            jm.scene.achievementManager = { rows: () => rows, itemProgress: () => rows.slice(2) };
            jm.update(Object.assign({}, jm.save, { prologue: 'done', settled: 1 }));
            jm.tick();
            assert.deepStrictEqual(shop.notices, [], 'nothing on the first tick');
            rows = [{ name: 'Paint the Board', complete: false }, { name: 'Reader I', complete: true }, { name: 'Big Catch', complete: true }];
            jm.tick(); jm.tick();
            assert.deepStrictEqual(shop.notices.filter(t => t.startsWith('★')), ['★ achievement: Reader I'], 'a progression row once, a shop row not');
        } finally { ctx.localStorage = saved; game('setPrologue(null)'); }
    });

    test('journey: a Hello is for a member of the travelling cast, never staff, a local, James or the opponent', () => {
        const config = realConfig(), memberOf = (npc) => Journey.memberOf(config, npc);
        assert.strictEqual(memberOf({ baseSpriteKey: 'julia_front' }), 'julia');
        assert.strictEqual(memberOf({ sprite: 'bailey_front', step: 'flight' }), 'bailey', 'a prologue giver counts');
        assert.strictEqual(memberOf({ baseSpriteKey: 'sam_front', staff: true }), null);
        assert.strictEqual(memberOf({ baseSpriteKey: 'damian_front', local: true }), null);
        assert.strictEqual(memberOf({ baseSpriteKey: 'damian_front', opponent: true }), null);
        assert.strictEqual(memberOf({ baseSpriteKey: 'james_front', standIn: 'julia' }), null);
        assert.strictEqual(memberOf({ baseSpriteKey: 'james_front' }), null);
    });

    test('journey: JourneyManager records members met, posts heard and townsfolk, in gamev2_journey', () => {
        const store = {}, saved = ctx.localStorage;
        ctx.localStorage = { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = v; } };
        try {
            const jm = new (game('JourneyManager'))({ config: offConfig() });
            jm.talking({ baseSpriteKey: 'julia_front' });
            jm.talking({ baseSpriteKey: 'sam_front', staff: true });
            jm.heard({ posts: [{ id: 'p1' }, { id: 'p2' }] });
            jm.chatted({ name: 'Rower', local: true });
            jm.chatted({ name: 'Clerk', staff: true });
            const blob = JSON.parse(store.gamev2_journey);
            assert.deepStrictEqual([blob.met, blob.read, blob.locals], [{ julia: 1 }, { p1: 1, p2: 1 }, { Rower: 1 }]);
            assert.strictEqual(new (game('JourneyManager'))({ config: offConfig() }).save.met.julia, 1, 'read back');
        } finally { ctx.localStorage = saved; game('setPrologue(null)'); }
    });

    // ------------------------------------------------------------------ the boards (step 4)

    test('journey: the boards lock what is not open, ask when a slot is free, and say why when not', () => {
        const config = liveConfig(), done = { prologue: 'done', settled: 1 };
        const stations = Object.keys(config.stations);
        const none = Journey.lockedOn(config, done, D2, stations, 0);
        assert.deepStrictEqual(Object.keys(none).sort(), ['FukuokaStation', 'KanazawaStation', 'OsakaStation', 'SapporoStation', 'SendaiStation']);
        assert.ok(/^next region at 4 stars, you have 0$/.test(none.OsakaStation.hint) && !none.OsakaStation.ask);
        const one = Journey.lockedOn(config, done, D2, stations, 4);
        assert.ok(/^add Hokuriku to your pass\? .*Kanazawa/.test(one.KanazawaStation.ask), one.KanazawaStation.ask);
        assert.strictEqual(one.KanazawaStation.region, 'hokuriku');
        // a devhouse 3 day: Sapporo is not locked with an empty pass
        assert.ok(!Journey.lockedOn(config, done, D3, stations, 0).SapporoStation);
        // the flight home is never locked after the prologue, online or off (#565)
        const flights = Journey.lockedOn(config, done, D2, Object.keys(config.airports), 0);
        assert.deepStrictEqual(Object.keys(flights), []);
        assert.ok(Journey.open(config, done, D2).has('home') && Journey.roomOpen(config, done, D2, 'SanFranbourneAirport'));
        const online = Journey.settle(config, {}, { SanFranbourne: [[1, 1]] }, {}, true);
        assert.ok(Journey.open(config, Object.assign(online, { prologue: 'done' }), D2).has('home'), 'online');
        // off, or debug's openWorld: nothing
        assert.deepStrictEqual(Object.keys(Journey.lockedOn(offConfig(), {}, D2, stations, 0)), []);
        assert.deepStrictEqual(Object.keys(Journey.lockedOn(config, done, D2, stations, 0, { all: true })), []);
    });

    test('journey: in the prologue the flight opens once every step is done, and its row names the step missing', () => {
        const config = liveConfig(c => { c.journey.prologue = realConfig().journey.prologue; });
        let s = { asked: { drink: 1, money: 1, snacks: 1 }, tasks: { drink: 1, money: 1, snacks: 1 } };
        const lock = Journey.lockedOn(config, s, D2, ['HanedaAirport'], 0);
        assert.strictEqual(lock.HanedaAirport.hint, 'not yet: board the flight, the airport gate');
        assert.strictEqual(lock.HanedaAirport.tag, 'not yet');
        s = Journey.progress(config, Object.assign({}, s, { asked: Object.assign({ flight: 1 }, s.asked) }), {}).save;
        assert.deepStrictEqual(Object.keys(Journey.lockedOn(config, s, D2, ['HanedaAirport'], 0)), []);
        assert.ok(Journey.lockedOn(config, {}, D2, ['TokyoStation'], 27).TokyoStation, 'every other row');
    });

    test('journey: a board starts on an open row and marks the locked ones', () => {
        const config = liveConfig(), done = { prologue: 'done', settled: 1 };
        const board = game('StationPicker.board');
        const locked = Journey.lockedOn(config, done, D2, Object.keys(config.stations), 0);
        const b = board(config.stations, 'TokyoStation', null, locked);
        const first = b.rows[b.selected];
        assert.ok(!first.locked, `starts on ${first.key}`);
        assert.ok(b.rows.filter(r => r.locked).length === 5 && b.rows.find(r => r.key === 'HanedaStation' && !r.locked));
        // where you came from, locked or not, is still where it starts
        assert.strictEqual(b.rows[board(config.stations, 'TokyoStation', 'HanedaStation', locked).selected].key, 'HanedaStation');
        // every row locked: the first
        const all = {};
        for (const k of Object.keys(config.stations)) all[k] = { tag: 'x' };
        assert.ok(board(config.stations, 'TokyoStation', null, all).selected >= 0);
    });

    test('journey: the Achievements header is the pass, or the checklist in the prologue', () => {
        const config = liveConfig(), done = { prologue: 'done', settled: 1 };
        const h = Journey.header(config, done, D2, 5);
        assert.strictEqual(h[0].text, 'RAIL PASS 1 of 6 regions · 5 stars · next region at 7');
        assert.strictEqual(h[1].text, '1 region to pick at any departures board');
        assert.strictEqual(Journey.header(config, done, D3, 3).length, 1, 'no slot free');
        assert.strictEqual(Journey.header(offConfig(), done, D2, 5).length, 0, 'off');
        const pro = liveConfig(c => { c.journey.prologue = realConfig().journey.prologue; });
        assert.ok(/^GETTING READY 0 of 4/.test(Journey.header(pro, {}, D2, 0)[0].text));
    });

    // ------------------------------------------------------------------ the prologue in the game (step 5)

    test('journey: the menu has twelve rows outside the prologue, the Checklist for Time Travel in it, and Skip only offline', () => {
        const rows = game('MenuManager.rows'), forOnline = game('MenuManager.forOnline');
        const all = ['Items', 'Character', 'Create Character', 'Achievements', 'Stamp Card', 'Career', 'Time Travel', 'Map', 'How to Play', 'Music', 'Voice/SFX', 'Credits']
            .map(text => ({ text, action() {} }));
        const names = (r) => r.map(o => o.text);
        assert.strictEqual(rows(all, {}).length, 12);
        assert.strictEqual(rows(all, { online: true }).length, 13);
        assert.deepStrictEqual(plain(names(rows(all, { online: true }))), plain(names(forOnline(all))));
        const offline = rows(all, { prologue: true, canSkip: true });
        assert.strictEqual(offline.length, 13);
        assert.ok(!names(offline).includes('Time Travel') && names(offline).includes('Checklist'));
        assert.deepStrictEqual(plain(names(offline).slice(-2)), ['Skip Prologue', 'Credits']);
        for (const r of [offline, rows(all, { online: true })]) assert.ok(names(r).includes('Music') && names(r).includes('Voice/SFX'));
        const online = rows(all, { online: true, prologue: true, canSkip: false });
        assert.strictEqual(online.length, 13);
        assert.ok(!names(online).includes('Skip Prologue') && names(online).includes('Checklist') && names(online).includes('Sign Out'));
    });

    test('journey: the friends sit either side of the player on the prologue flight, and page 1 tells the prologue', () => {
        if (game('typeof Cutscene') === 'undefined') load('Cutscene.js');
        assert.deepStrictEqual(plain(game('Cutscene.riderOffsets')(3)), [1, -1, 2]);
        assert.deepStrictEqual(plain(game('Cutscene.riderOffsets')(0)), []);
        const config = realConfig(), p = Journey.prologue(config);
        const copy = game('Intro.prologueCopy')(config, p);
        assert.strictEqual(copy[0], 'devhouse is a group of friends: Bailey, Damian, Dylan and Julia.');
        assert.ok(copy.includes(p.intro.about[0]));
    });

    // ------------------------------------------------------------------ the souvenir shelf (step 8)

    test('journey: the shelf holds the hub and the pass, everything once home is granted, and nothing while off', () => {
        const Souvenirs = game('Souvenirs'), config = liveConfig(), done = { prologue: 'done', settled: 1 };
        for (const id of Journey.ids(config)) {
            const s = Souvenirs.of(config, id);
            assert.ok(s && s.shape.every(row => [...row].every(ch => ch === '.' || ch in Souvenirs.PALETTE)), `${id}'s souvenir`);
        }
        assert.ok(Journey.ids(config).length <= Souvenirs.SLOTS.length, 'a slot on the shelf for each region');
        assert.deepStrictEqual(plain(Souvenirs.shown(config, done)), ['tokyo']);
        assert.deepStrictEqual(plain(Souvenirs.shown(config, Object.assign({ picked: ['kansai'] }, done))), ['tokyo', 'kansai']);
        const all = Object.assign({ picked: Journey.pickable(config), granted: ['home'] }, done);
        assert.strictEqual(Souvenirs.shown(config, all).length, 7);
        assert.strictEqual(Souvenirs.shown(config, all).slice(-1)[0], 'home', 'home last');
        assert.deepStrictEqual(plain(Souvenirs.shown(offConfig(), all)), [], 'off');
        assert.ok(/empty shelf/.test(Souvenirs.text(offConfig(), all)));
        assert.ok(/every region/.test(Souvenirs.text(config, all)));
        assert.strictEqual(Souvenirs.text(config, done), 'on the shelf: a snow globe');
        // the shelf in the player's home, bumped from the floor below it (generate_houses.py EXTRAS)
        const home = config.rooms[realConfig().journey.prologue.room];
        assert.ok(home.layers.some(l => Object.values(l.tiles || {}).some(t => /^home-souvenir-shelf/.test(t))), 'the shelf is in the home');
        // the bare name of the home city is written once in config (airports.test.js): not in a souvenir
        assert.ok(Journey.ids(config).every(id => !Souvenirs.of(config, id).name.includes(config.rooms.SanFranbourne.name)));
    });

    test('journey: the regression\'s returning player (browser.js JOURNEY_DONE) has every region open on a day of each trip', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'browser.js'), 'utf8');
        assert.ok(/picked: ids\.filter\(id => id !== j\.hub && id !== j\.home\)/.test(src) && /granted: ids\.filter\(id => id === j\.home\)/.test(src));
        assert.ok(/\.\.\.SEEN, \.\.\.JOURNEY_DONE/.test(src), 'in the default storage');
        const config = liveConfig(), j = config.journey, ids = Object.keys(j.regions);
        const save = { v: 1, prologue: 'done', settled: 1, picked: ids.filter(id => id !== j.hub && id !== j.home), granted: ids.filter(id => id === j.home) };
        for (const date of [D2, D3]) assert.strictEqual(Journey.open(config, save, date).size, ids.length, date);
    });
};

