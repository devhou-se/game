module.exports = ({ test, assert, fs, path, GV2, game, load, worldWith }) => {
    test('studio stacks overlapping districts the way the stitched city does: the later one on top', () => {
        const stackOrder = game('WorldModel.stackOrder');
        const cities = { C: { rooms: [{ room: 'Tokyo' }, { room: 'Market' }, { room: 'Gone' }, { room: 'Palace' }, { room: 'Park' }] } };
        const keys = ['Fukuoka', 'Market', 'Osaka', 'Palace', 'Park', 'Tokyo', 'Toyama'];
        assert.strictEqual(stackOrder({ cities }, keys).join(), 'Fukuoka,Tokyo,Osaka,Market,Palace,Park,Toyama', 'districts take the city order, other rooms stay put');
        assert.strictEqual(keys[1], 'Market', 'the list passed in is left alone');
        assert.strictEqual(stackOrder({}, keys).join(), keys.join());
        // the real world: wherever two rooms of the map overlap, the one stacked on top is the city's owner
        const config = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const map = JSON.parse(fs.readFileSync(path.join(GV2, 'assets', 'map', 'world-map.json'), 'utf8')).rooms;
        const order = stackOrder(config, Object.keys(config.rooms));
        const rect = (k) => { const r = map[k], s = r.w / r.cells[0]; return { x: Math.round(r.x / s), y: Math.round(r.y / s), w: r.cells[0], h: r.cells[1] }; };
        const rank = Object.fromEntries(Object.values(config.cities).flatMap((c) => c.rooms.map((r, i) => [r.room, i])));
        let overlaps = 0;
        for (const a of Object.keys(map)) for (const b of Object.keys(map)) {
            const p = rect(a), q = rect(b);
            if (a >= b || p.x >= q.x + q.w || q.x >= p.x + p.w || p.y >= q.y + q.h || q.y >= p.y + p.h) continue;
            overlaps++;
            assert.ok(a in rank && b in rank, `${a} and ${b} overlap on the map but are not districts of one city`);
            assert.strictEqual(order.indexOf(a) < order.indexOf(b), rank[a] < rank[b], `${a} / ${b}`);
        }
        assert.ok(overlaps >= 3, 'Tokyo/Market, Market/Palace and Park over Tokyo, Market and Palace overlap');
    });

    test('studio keeps an interior with the room outside its doors', () => {
        const insides = game('WorldModel.insides');
        const door = (to) => ({ targetRoom: to });
        const rooms = {
            Town: { transporters: [door('Lobby'), door('Other')] },
            Other: { transporters: [door('Town')] },
            Lobby: { interior: true, transporters: [door('Office'), door('Town')] },
            Office: { interior: true, transporters: [door('Lobby')] },
            Roof: { interior: true, transporters: [door('Office')] },
            Between: { interior: true, transporters: [door('Other'), door('Town')] },
            Sealed: { interior: true, transporters: [] },
            Lost: { interior: true, transporters: [door('Gone'), door('Lost')] },
        };
        assert.deepStrictEqual({ ...insides({ rooms }) }, { Lobby: 'Town', Office: 'Town', Roof: 'Town', Between: 'Other' },
            'through as many inside doors as it takes; the first door out where two lead out; none for a room with no way out');
        assert.deepStrictEqual({ ...insides({}) }, {});
        // the real world: every interior has a room outside, and that room is not an interior
        const config = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const out = insides(config);
        const inside = Object.keys(config.rooms).filter((k) => config.rooms[k].interior);
        assert.deepStrictEqual(inside.filter((k) => !out[k]), [], 'an interior nothing leads out of would be laid out in the world');
        assert.deepStrictEqual(Object.values(out).filter((k) => config.rooms[k].interior), []);
        assert.strictEqual(out.KonbiniFukuoka_50_18, 'Fukuoka');
        assert.strictEqual(out.OfficeFukuoka_22_18, 'Fukuoka', 'an office is reached through its lobby');
        assert.strictEqual(out.DevhouseTokyo6F, out.DevhouseTokyo1F, 'the top floor is where the street door is');
        assert.ok(game('WorldModel.ZOOM_DETAIL') > game('WorldModel.ZOOM_MIN') && game('WorldModel.ZOOM_DETAIL') < game('WorldModel.ZOOM_MAX'));
    });

    test('studio lays rooms out by where their towns are in Japan', () => {
        if (game('typeof Places') === 'undefined') load('utils/Places.js');
        const geoOf = game('WorldModel.geoOf');
        const config = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const keys = ['Asahikawa', 'Sapporo', 'Sendai', 'TokyoCity', 'HokurikuCity', 'Osaka', 'Fukuoka', 'SanFranbourne',
            'KonbiniFukuoka_50_18', 'FukuokaStation', 'HanedaAirport', 'Kanazawa', 'Toyama', 'Shirakawago', 'Nowhere'];
        const at = geoOf(config, keys);
        const east = (...list) => list.forEach((k, i) => i && assert.ok(at[list[i - 1]][0] < at[k][0], `${list[i - 1]} is west of ${k}`));
        const south = (...list) => list.forEach((k, i) => i && assert.ok(at[list[i - 1]][1] < at[k][1], `${list[i - 1]} is north of ${k}`));
        east('Fukuoka', 'Osaka', 'HokurikuCity', 'TokyoCity', 'Sendai', 'Sapporo', 'Asahikawa');
        south('Asahikawa', 'Sapporo', 'Sendai', 'HokurikuCity', 'TokyoCity', 'Osaka', 'Fukuoka');
        east('TokyoCity', 'SanFranbourne');
        south('TokyoCity', 'SanFranbourne');
        assert.deepStrictEqual([at.KonbiniFukuoka_50_18, at.FukuokaStation], [at.Fukuoka, at.Fukuoka], 'an interior and a station are where their town is');
        assert.deepStrictEqual(at.HanedaAirport, at.TokyoCity, 'an airport is where the town it serves is');
        east('Kanazawa', 'HokurikuCity', 'Toyama');
        south('Toyama', 'HokurikuCity', 'Shirakawago');
        assert.ok(!('Nowhere' in at), 'a room with no town is not pulled anywhere');
    });

    test('studio on a phone: a pinch zooms about the fingers, sliding them pans, and the zoom keeps its limits (#431)', () => {
        const zoomAt = game('WorldModel.zoomAt'), pinch = game('WorldModel.pinch'), tagsShown = game('WorldModel.tagsShown');
        const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} is not ${b}`);
        const view = { x: 10, y: 20, z: 8 };
        const under = (v, px, py) => [v.x + px / v.z, v.y + py / v.z];
        // the wheel: the world point under the pointer stays under it
        const zoomed = zoomAt(view, 100, 60, 16);
        assert.strictEqual(zoomed.z, 16);
        near(under(zoomed, 100, 60)[0], under(view, 100, 60)[0]);
        near(under(zoomed, 100, 60)[1], under(view, 100, 60)[1]);
        assert.strictEqual(zoomAt(view, 0, 0, 1000).z, 64, 'no closer than ZOOM_MAX');
        assert.strictEqual(zoomAt(view, 0, 0, 0.01).z, 1.5, 'no further than ZOOM_MIN');
        // the whole world fitted on a phone is further out than ZOOM_MIN: zooming out leaves it there, zooming in works
        const far = { x: 0, y: 0, z: 0.5 };
        assert.strictEqual(zoomAt(far, 50, 50, 0.2).z, 0.5);
        assert.strictEqual(zoomAt(far, 50, 50, 0.9).z, 0.9);
        // two fingers spread to twice as far apart about the same middle: twice the zoom, the middle's world point kept
        const from = [[100, 200], [200, 200]];
        const out = pinch(view, from, [[50, 200], [250, 200]]);
        assert.strictEqual(out.z, 16);
        near(under(out, 150, 200)[0], under(view, 150, 200)[0]);
        near(under(out, 150, 200)[1], under(view, 150, 200)[1]);
        // slid together without spreading: a pan by exactly that much, no zoom
        const slid = pinch(view, from, [[130, 160], [230, 160]]);
        assert.strictEqual(slid.z, 8);
        near(slid.x, view.x - 30 / 8);
        near(slid.y, view.y + 40 / 8);
        // spread and moved at once: the point that was between the fingers is between them still
        const both = pinch(view, from, [[60, 300], [360, 300]]);
        assert.strictEqual(both.z, 24);
        near(under(both, 210, 300)[0], under(view, 150, 200)[0]);
        near(under(both, 210, 300)[1], under(view, 150, 200)[1]);
        // fingers on the same spot do not divide by nothing
        assert.ok(Number.isFinite(pinch(view, [[5, 5], [5, 5]], [[0, 5], [10, 5]]).z));
        // name tags: the first of two that overlap is kept, one that only touches is not an overlap
        const tags = [{ x: 0, y: 0, w: 50, h: 20 }, { x: 40, y: 10, w: 50, h: 20 }, { x: 50, y: 0, w: 30, h: 10 }, { x: 0, y: 20, w: 50, h: 20 }];
        assert.deepStrictEqual(tagsShown(tags), [true, false, true, true]);
        assert.deepStrictEqual(tagsShown([]), []);
        // the page and the script agree on what a phone is, and the page does not scroll or zoom under the map
        const html = fs.readFileSync(path.join(GV2, 'studio', 'index.html'), 'utf8'), js = fs.readFileSync(path.join(GV2, 'studio', 'studio.js'), 'utf8');
        const query = /const PHONE = matchMedia\('([^']+)'\)/.exec(js)[1];
        assert.ok(html.includes(`@media ${query} {`), 'index.html has no media query for studio.js PHONE');
        assert.ok(/#stage \{[^}]*touch-action: none/.test(html) && /viewport-fit=cover/.test(html) && /user-scalable=no/.test(html));
        assert.ok(!/1\.5, Math\.min\(64/.test(js), 'the wheel has its own zoom limits again');
    });

    test('studio: the page is inert under a veil from its first paint until the first layout has come to rest', () => {
        const html = fs.readFileSync(path.join(GV2, 'studio', 'index.html'), 'utf8'), js = fs.readFileSync(path.join(GV2, 'studio', 'studio.js'), 'utf8');
        assert.ok(html.includes('<body inert>') && /body\[inert\]::after \{[^}]*position: fixed; inset: 0;[^}]*background:/.test(html), 'the page starts inert, veiled');
        assert.strictEqual(js.split('document.body.inert = false').length, 2, 'one place lifts the veil: settle()');
        // settle() is called where a layout ends (the glide's last frame, or at once with reduced motion) and on a failed load
        assert.strictEqual(js.split('settle()').length - 1, 4);
        assert.ok(/if \(t < 1\) requestAnimationFrame\(step\); else settle\(\);/.test(js) && /draw\(\);\n        return settle\(\);/.test(js) && /boot\(\)\.catch\(\(e\) => \{ settle\(\);/.test(js));
        assert.ok(/addEventListener\('keydown', \(e\) => \{\n        if \(document\.body\.inert\) return;/.test(js), 'keys do nothing under the veil');
    });

    test('studio plays as the cast only, and asks for each NPC sprite\'s image under the name the game loads it by', () => {
        const playable = game('WorldModel.playable'), npcImages = game('WorldModel.npcImages');
        const made = {
            player: { sprite: 'james_front' },
            spriteMetadata: { bailey_front: { frameCount: 4 }, 'konbini-clerk_0_0': { frameCount: 1 } },
            rooms: {
                A: { npcs: [{ sprite: 'bailey_front' }, { sprite: 'konbini-clerk_0_0', staff: true }, { sprite: 'sam_front', local: true }] },
                B: { npcs: [{ sprite: 'bailey_front' }, { sprite: 'damian_front', drinkingGameOpponent: true }] },
                C: {},
            },
        };
        assert.deepStrictEqual([...playable(made)], ['james', 'bailey'], 'the player first, then the cast once each; no staff, townsfolk or opponent');
        assert.deepStrictEqual([...npcImages(made)].sort(), ['bailey_front_frame_0', 'damian_front', 'konbini-clerk_0_0', 'sam_front'],
            'a sprite of frames by its first, any other by its own key');
        // the real world: no staff in the list, and every image asked for is on disk
        const config = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const staff = new Set(Object.values(config.rooms).flatMap((r) => (r.npcs || []).filter((n) => n.staff).map((n) => n.sprite)));
        assert.ok(staff.has('konbini-clerk_0_0') && staff.has('mos-in-crew_0_0'));
        for (const name of playable(config)) assert.ok(!/_\d+_\d+$/.test(name) && !staff.has(name), `${name} is not one of the cast`);
        for (const key of npcImages(config)) assert.ok(fs.existsSync(path.join(GV2, 'assets', 'sprites', key + '.png')), `assets/sprites/${key}.png`);
    });

    test('studio: a second click on the selected cell picks the district underneath', () => {
        const stackPick = game('WorldModel.stackPick');
        const palace = { room: 'Palace', x: 38, y: 21 }, park = { room: 'Park', x: 38, y: 3 };
        // bottom first: Park is drawn over Palace (made-up cells: the covered seams are Palace's (0, 18..20) under Park, #506)
        const cells = [palace, park];
        assert.strictEqual(stackPick(cells, null), park, 'the top district takes the first click');
        assert.strictEqual(stackPick(cells, { room: 'Park', x: 37, y: 3 }), park, 'a different cell selected: still the top');
        assert.strictEqual(stackPick(cells, { ...park }), palace, 'clicking the selected cell again reaches the covered seam transporter');
        assert.strictEqual(stackPick(cells, { ...palace }), park, 'and once more wraps back to the top');
        assert.strictEqual(stackPick([park], { ...park }), park, 'one room: the cell stays selected');
        assert.strictEqual(stackPick([], park), null, 'empty space selects nothing');
    });

    test.slow('studio and play.js see the streetcars the game runs: each line in its room\'s cells, the car at its first stop', () => {
        const src = fs.readFileSync(path.join(GV2, 'src', 'AmbientTrams.js'), 'utf8');
        const plain = (v) => JSON.parse(JSON.stringify(v));
        const bare = worldWith(true);
        assert.deepStrictEqual(plain(bare.world.tramways('Sapporo')), [], 'without AmbientTrams loaded there are no lines');
        assert.ok(!bare.world.drawOrder('SanFranbourne').some((t) => /^sfb-(cable-car|tram)_/.test(t.key)));

        for (const stitch of [true, false]) {
            const { world, run, config } = worldWith(stitch);
            run(src);
            const at = (room, x, y) => world.roomManager.resolve(room, x, y);
            const declared = Object.entries(config.rooms).flatMap(([k, r]) => (r.tramways || []).map((t) => [k, t]));
            assert.ok(declared.length >= 4, 'Sapporo, Toyama and San Franbourne\'s two');
            const seen = world.runtimeRooms().flatMap((k) => world.tramways(k).map((t) => [k, t]));
            assert.strictEqual(seen.length, declared.length, 'every declared line is one the game can run');

            for (const [key, def] of declared) {
                const home = at(key, 0, def.row);
                const line = world.tramways(home.room).find((t) => t.room === key && t.row === home.y && t.sprites[0] === [].concat(def.sprite)[0]);
                assert.ok(line, `${key}: ${def.sprite}`);
                assert.deepStrictEqual([line.x, line.y], [home.x, home.y - def.row], 'the district\'s place in the room');
                if (Number.isInteger(def.from)) assert.deepStrictEqual([line.from - line.x, line.to - line.x], [def.from, def.to]);
                const [w, h] = world.cells(line.sprites[0]);
                assert.ok(line.car, `${key}: the car stands at its first stop`);
                assert.deepStrictEqual(plain(line.car), { key: line.sprites[0], x: line.car.x, y: line.row - h + 1, w, h });
                const stop = line.stops[0].x + 0.5;
                assert.ok(Math.abs(line.car.x + w / 2 - stop) <= 0.5, `${key}: its middle is over the stop`);
                const drawn = world.drawOrder(home.room).filter((t) => t.key === line.car.key);
                assert.deepStrictEqual(plain(drawn).map((t) => [t.x, t.y]), [[line.car.x, line.car.y]], `${key}: drawn once, where it stands`);

                world.enter(home.room, line.from, line.row);
                assert.strictEqual(world.tramwayAt(line.from, line.row).sprites[0], line.sprites[0], 'the first rail cell');
                assert.strictEqual(world.tramwayAt(line.car.x, line.car.y).sprites[0], line.sprites[0], 'the roof of the standing car');
                assert.strictEqual(world.tramwayAt(line.from, line.row + 3), null, 'the street beside the rails');
            }
        }
        const { world, run } = worldWith(true);
        run(src);
        const toyama = world.tramways('HokurikuCity')[0], member = world.roomManager.cities.HokurikuCity.members.find((m) => m.key === 'Toyama');
        assert.deepStrictEqual([toyama.room, toyama.row, toyama.from, toyama.car.x], ['Toyama', 21 + member.y, 11 + member.x, 19 + member.x],
            'Toyama\'s tram is in the stitched city\'s cells, standing on cells 19-23 as the map once drew it');
        const [cable, tram] = world.tramways('SanFranbourne');
        assert.deepStrictEqual([cable.name, cable.shuttle, tram.name, tram.faces], ['cable car', true, 'tram', -1]);
        const sapporo = world.tramways('HokkaidoCity')[0];
        assert.deepStrictEqual([sapporo.shuttle, sapporo.name, sapporo.rows], [true, 'streetcar', 2], 'Sapporo\'s streetcar is ridden too (#550)');
        assert.deepStrictEqual(plain(world.tramways('Osaka')), [], 'a room with no tramways');
    });

    test("the editor's Spawn tool moves the trip home that decides where the game opens", () => {
        const Trips = game('Trips'), WorldModel = game('WorldModel');
        const room = (name) => ({ name, objects: [], npcs: [], layers: [], transporters: [
            { gridX: 0, gridY: 0, targetRoom: name === 'North' ? 'South' : 'North', targetX: 1, targetY: 1 }] });
        const config = () => ({
            game: { gridSize: 64, worldWidth: 256, worldHeight: 192 },
            player: { startRoom: 'North', startX: 1, startY: 1, sprite: 'bailey_front' },
            rooms: { North: room('North'), South: room('South') },
            trips: [
                { id: 'a', name: 'trip a', start: '2031-01-01', end: '2031-01-09', members: [], home: { room: 'North', x: 1, y: 1 },
                    stays: [{ from: '2031-01-01', room: 'North', x: 1, y: 1 }] },
                { id: 'b', start: '2032-01-01', end: '2032-01-09', members: [], home: { room: 'South', x: 2, y: 1 } },
            ],
        });
        const cfg = config();
        assert.deepStrictEqual(Array.from(Trips.moveStart(cfg, 'North', 2, 2)), ['trip a'], 'the trip that started on the old cell moves');
        assert.deepStrictEqual([cfg.player.startRoom, cfg.player.startX, cfg.player.startY], ['North', 2, 2]);
        assert.deepStrictEqual({ ...Trips.homeFor(cfg, '2031-01-02') }, { room: 'North', x: 2, y: 2 }, 'the game opens on the new cell (home and stay)');
        assert.deepStrictEqual({ ...Trips.homeFor(cfg, '2032-01-02') }, { room: 'South', x: 2, y: 1 }, 'a trip that starts elsewhere stays put');
        assert.deepStrictEqual(Array.from(Trips.moveStart(cfg, 'South', 2, 1)), ['trip a'], 'moving onto another trip\'s home does not claim it');
        assert.deepStrictEqual(Array.from(Trips.moveStart({ player: {}, rooms: {} }, 'North', 1, 1)), [], 'no trips: just the player start');

        // and the world check fails when the two drift apart (a hand edit of one of them)
        const drift = (c) => new WorldModel(c, { exists: () => true, sizeOf: () => [1, 1] }, { date: '2031-01-02' })
            .survey(['2031-01-02']).problems.filter(p => /is not player\.start/.test(p.text));
        assert.strictEqual(drift(config()).length, 0, 'in step');
        const apart = config();
        apart.player.startX = 2;
        assert.strictEqual(drift(apart).length, 1, 'player.start moved without the first trip');
        assert.strictEqual(drift(cfg).length, 0, 'the Spawn tool keeps them together');
    });
    test.slow('the Studio loads every game script its world model and pages use (#553)', () => {
        const page = fs.readFileSync(path.join(GV2, 'studio', 'index.html'), 'utf8');
        const loaded = [...page.match(/for \(const f of \[([^\]]*)\]/)[1].matchAll(/'([^']+)'/g)].map((m) => path.normalize(path.join(GV2, 'studio', m[1])));
        // every class the game's src/ defines, by the file it is in
        const defines = {};
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const f = path.join(dir, e.name);
            if (e.isDirectory()) walk(f);
            else if (f.endsWith('.js')) for (const m of fs.readFileSync(f, 'utf8').matchAll(/^class (\w+)/gm)) defines[m[1]] = f;
        });
        walk(path.join(GV2, 'src'));
        // the Studio's own files (the game's scripts it loads call others only on paths the Studio does not run)
        const missing = [];
        for (const f of loaded.filter((f) => !f.startsWith(path.join(GV2, 'src') + path.sep))) {
            const source = fs.readFileSync(f, 'utf8').replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, '');
            for (const [name, file] of Object.entries(defines)) {
                if (!new RegExp(`\\b${name}\\.\\w|new ${name}\\b`).test(source) || loaded.includes(file)) continue;
                missing.push(`${path.relative(GV2, f)} uses ${name} from ${path.relative(GV2, file)}`);
            }
        }
        assert.deepStrictEqual(missing, [], 'studio/index.html does not load a script the Studio needs');
        assert.ok(loaded.includes(path.join(GV2, 'src', 'systems', 'NPCManager.js')), 'world-model.js asks NPCManager who tends a fixture');
    });
};
