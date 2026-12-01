// Shrine worship halls (issue #212): tools/generate_shrines.py, tools/generate_shrine_art.py, src/ShrineVisit.js.
module.exports = ({ test, assert, fs, path, vm, GV2, ctx, game, shopWith, worldWith, rerun }) => {
    const cfg = () => JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const tiles = (room, layer) => (room.layers.find((l) => l.name === layer) || { tiles: {} }).tiles;
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));   // out of the vm's realm
    const src = (f) => fs.readFileSync(path.join(GV2, 'src', f), 'utf8');
    // src/ShrineVisit.js and src/DayNight.js are not in the runner's list: load them once, here
    const visit = () => {
        if (!game('typeof ShrineVisit !== "undefined"')) vm.runInContext(src('ShrineVisit.js'), ctx, { filename: 'ShrineVisit.js' });
        return game('ShrineVisit');
    };
    // the two kinds of hall: its tile -> the door cell from the tile (roomgen.SHRINE_DOORS), the prefab that
    // stamps it and where the tile sits in that prefab. Dazaifu's own hall has no separate roof: it is red
    const KINDS = {
        'shrine-building_0_0': { door: [1, 4], prefab: 'shrine', tile: [1, 2] },
        'dazaifu-hall_0_0': { door: [3, 4], prefab: 'dazaifu-hall', tile: [0, 0], look: 'red' },
    };
    // every shrine hall in the world: its host, the cell of its building tile, its roof, its door
    const halls = (c) => Object.entries(c.rooms).flatMap(([host, room]) =>
        Object.entries(tiles(room, 'Collidables')).filter(([, id]) => c.tilePalette[id] in KINDS).map(([cell, id]) => {
            const [x, y] = cell.split(',').map(Number), kind = KINDS[c.tilePalette[id]];
            const roof = c.tilePalette[tiles(room, 'Tops')[`${x - 1},${y - 2}`]];
            const doorCell = [x + kind.door[0], y + kind.door[1]];
            const door = (room.transporters || []).find((t) => t.gridX === doorCell[0] && t.gridY === doorCell[1]);
            return { host, room, x, y, kind, look: kind.look || (roof === 'shrine-top_0_0' ? 'blue' : 'red'), door, doorCell,
                key: door && door.targetRoom };
        }));
    // every hall has its worship hall since the roll-out: room key -> host, look, size, a name of its own
    const WIRED = {
        ShrineTokyo_30_20: { host: 'Tokyo', look: 'blue', size: 'standard', name: 'Palace Shrine' },
        ShrineMarket_44_15: { host: 'Market', look: 'red', size: 'standard' },
        ShrinePark_41_13: { host: 'Park', look: 'red', size: 'standard' },
        ShrineKanazawa_45_42: { host: 'Kanazawa', look: 'blue', size: 'standard' },
        ShrineFukuoka_38_30: { host: 'Fukuoka', look: 'red', size: 'large', name: 'Kushida Shrine' },
        ShrineFukuoka_47_48: { host: 'Fukuoka', look: 'red', size: 'large', name: 'Dazaifu Tenmangu' },
        ShrineNara_44_30: { host: 'Nara', look: 'red', size: 'standard', name: 'Kasuga Taisha' },   // #268
    };
    const at = (room, c, piece) => Object.entries(room.layers.flatMap((l) => Object.entries(l.tiles)))
        .map(([, [cell, id]]) => [cell, c.tilePalette[id]]).filter(([, key]) => key === piece).map(([cell]) => cell.split(',').map(Number));

    test('a shrine hall is sealed everywhere except its one door cell, which leads into its worship hall (#212)', () => {
        const c = cfg();
        const found = halls(c);
        // (Asahikawa's went when the zoo gate was built where it stood: issue #219, stage B)
        assert.strictEqual(found.length, 7, 'Tokyo, Kanazawa, Market, Park, Kushida and Dazaifu Tenmangu in Fukuoka, Kasuga Taisha in Nara');
        for (const h of found) {
            const prefab = JSON.parse(fs.readFileSync(path.join(GV2, 'tiled', 'prefabs', `${h.kind.prefab}.tmj`), 'utf8'));
            const seal = prefab.layers.find((l) => l.name === 'Colliders').data;
            const solid = tiles(h.room, 'Colliders'), [dx, dy] = h.doorCell, ox = h.x - h.kind.tile[0], oy = h.y - h.kind.tile[1];
            // the prefab's own seal, cell for cell: only the door is out of it
            const open = [];
            seal.forEach((gid, i) => {
                const cell = `${ox + i % prefab.width},${oy + Math.floor(i / prefab.width)}`;
                if (gid && !(cell in solid)) open.push(cell);
            });
            const cut = seal[(dy - oy) * prefab.width + (dx - ox)] !== 0;
            if (h.kind.prefab === 'shrine') {
                assert.ok(!cut, 'the door cell is the one the prefab leaves out');
                // the bottom step under the door is open from end to end: nothing of the town stands on it
                // (Kanazawa's wood had a cedar there, hokuriku.Kit.woods `clear`)
                for (const x of [h.x, h.x + 1, h.x + 2]) assert.ok(!(`${x},${dy + 1}` in solid), `${h.host}: the step at ${x},${dy + 1} is solid`);
            } else {
                // Dazaifu's hall is stamped sealed right across: its door is cut into the right half of its steps
                assert.ok(cut && h.host === 'Fukuoka', `${h.host}: ${h.kind.prefab}`);
            }
            assert.deepStrictEqual(open, cut ? [`${dx},${dy}`] : [], `${h.host}: the hall is open somewhere other than its door`);
            // no way in through any other cell under the roof or the hall
            const others = (h.room.transporters || []).filter((t) => t !== h.door &&
                t.gridX >= ox && t.gridX < ox + prefab.width && t.gridY >= oy && t.gridY < oy + prefab.height);
            assert.deepStrictEqual(others, [], `${h.host}: a second transporter in the hall`);
            assert.ok(h.door, `${h.host}: the hall has no door`);
            assert.deepStrictEqual([h.key in WIRED && WIRED[h.key].host, h.door.hidden], [h.host, true], `${h.host}: ${h.key}`);
            assert.ok(!(`${dx},${dy}` in solid), `${h.host}: the door cell is solid`);
            assert.ok(!(`${dx},${dy + 1}` in solid), `${h.host}: the cell in front of the door is solid`);
        }
        assert.deepStrictEqual(found.map((h) => h.key).sort(), Object.keys(WIRED).sort());
        // and no room is a hall's without a hall that leads to it
        assert.deepStrictEqual(Object.keys(c.rooms).filter((k) => c.rooms[k].shrine).sort(), Object.keys(WIRED).sort());
    });

    test('nobody stands on a shrine door or the cell in front of it, on any date (#212)', () => {
        const c = cfg();
        for (const h of halls(c).filter((x) => x.door)) {
            const [dx, dy] = h.doorCell;
            const inWay = h.room.npcs.flatMap((n) => [['base', n], ...Object.entries(n.states || {})]
                .filter(([, s]) => s.gridX === dx && (s.gridY === dy || s.gridY === dy + 1))
                .map(([date]) => `${n.name} ${date}`));
            assert.deepStrictEqual(inWay, [], `${h.host}: in the doorway`);
        }
    });

    test('each worship hall is the hall of its roof: blue is cypress and indigo, red is vermilion, mirror images of each other (#212)', () => {
        const c = cfg();
        const sides = {}, sizes = {};
        for (const h of halls(c)) {
            const want = WIRED[h.key];
            assert.strictEqual(h.look, want.look, `${h.host}: roof`);
            const room = c.rooms[h.key], look = h.look, other = look === 'red' ? 'blue' : 'red', large = want.size === 'large';
            assert.deepStrictEqual([room.interior, room.lanternLight, room.shopEnabled, room.name],
                [true, true, false, want.name || `Shrine · ${h.room.name || h.host}`]);
            // a hall is named for its town by the town's DISPLAY name ("Shrine · Asakusa", room key Market);
            // the palace's hall has a name of its own, because "Imperial Palace shrine" is too long for a
            // phone's one-row HUD bar - and stays a standard hall: only Kushida and Dazaifu, which go by
            // their own names too, are large (#219)
            assert.deepStrictEqual([room.worldWidth / 64, room.worldHeight / 64], large ? [26, 18] : [20, 16], `${h.key}: a ${want.size} hall`);
            sizes[h.key] = want.size;
            const keys = new Set(room.layers.flatMap((l) => Object.values(l.tiles)).map((id) => c.tilePalette[id]));
            for (const piece of ['honden', 'lattice', 'pillar', 'lanterns', 'wall', 'wall-curtain', 'wall-shoji', 'floor-a', 'floor-b', 'runner-l']) {
                assert.ok(keys.has(`shrine-in-${piece}-${look}_0_0`), `${h.host}: no ${piece} in ${look}`);
                assert.ok(!keys.has(`shrine-in-${piece}-${other}_0_0`), `${h.host}: a ${other} ${piece} in a ${look} hall`);
            }
            for (const piece of ['saisen', 'bell', 'shimenawa', 'rope', 'ema', 'omikuji', 'omikuji-rail', 'counter', 'sakaki',
                'lanterns-floor', 'drum', 'zabuton', 'tatami-l', 'doorlight']) {
                assert.ok(keys.has(`shrine-in-${piece}_0_0`), `${h.host}: no ${piece}`);
            }
            const mid = room.worldWidth / 64 / 2;
            const side = at(room, c, 'shrine-in-counter_0_0')[0][0] < mid ? 'west' : 'east';
            assert.strictEqual(sides[look] || side, side, `${h.key}: the counter is on the other side from the other ${look} halls`);
            sides[look] = side;
            // the red hall has a second pair of pillars by the offering box; the blue one stands lamps there
            assert.strictEqual(at(room, c, `shrine-in-pillar-${look}_0_0`).length, large ? 6 : look === 'red' ? 4 : 2);
            assert.strictEqual(at(room, c, 'shrine-in-lanterns-floor_0_0').length, look === 'red' ? 2 : 4);
            // a large hall has a third pair of pillars, plaques and tied fortunes on both sides, twice the lanterns
            assert.deepStrictEqual(['ema', 'omikuji-rail'].map((piece) => at(room, c, `shrine-in-${piece}_0_0`).length), large ? [2, 2] : [1, 1]);
            assert.strictEqual(at(room, c, `shrine-in-lanterns-${look}_0_0`).length, large ? 8 : 4);
            assert.deepStrictEqual([at(room, c, 'shrine-in-saisen_0_0').length, at(room, c, 'shrine-in-omikuji_0_0').length], [1, 1]);
            // depth: a pillar is solid at its foot only, so its shaft is walked behind
            const solid = tiles(room, 'Colliders');
            for (const [x, y] of at(room, c, `shrine-in-pillar-${look}_0_0`)) {
                assert.deepStrictEqual([`${x},${y}` in solid, `${x},${y + 1}` in solid, `${x},${y + 2}` in solid], [false, false, true]);
            }
            // the railing stands a row in front of the sanctuary and is drawn over it (feet one row lower)
            const [hx, hy] = at(room, c, `shrine-in-honden-${look}_0_0`)[0];
            const rail = at(room, c, `shrine-in-lattice-${look}_0_0`);
            assert.ok(rail.length >= 8 && rail.every(([, y]) => y + 2 === hy + 3 + 1), 'the railing is one row in front of the sanctuary');
            assert.ok(rail.every(([x, y]) => `${x},${y + 1}` in solid), 'the railing is solid');
            // the hanging pieces sort in front of what stands behind them
            assert.ok(c.spriteMetadata['shrine-in-shimenawa_0_0'].depthBias > 0 && c.spriteMetadata['shrine-in-bell_0_0'].depthBias > 0);
            assert.ok(c.spriteMetadata['shrine-in-doorlight_0_0'].depthBias < 0, 'the daylight lies flat');
            // every lantern is one the night halo finds (DayNight.buildGlows)
            assert.ok([...keys].filter((k) => /lanterns/.test(k)).every((k) => /lamp-post|-lanterns/.test(k)));
        }
        assert.deepStrictEqual(sides, { blue: 'west', red: 'east' });
        assert.deepStrictEqual(Object.keys(sizes).filter((k) => sizes[k] === 'large').sort(), ['ShrineFukuoka_38_30', 'ShrineFukuoka_47_48']);
    });

    test.slow('you walk in by the door, up to the offering box, the fortune stand and the counter, and out to the cell in front (#212)', () => {
        const { world, config } = worldWith(false);
        for (const [key, { host }] of Object.entries(WIRED)) {
            const door = config.rooms[host].transporters.find((t) => t.targetRoom === key);
            world.enter(host, door.gridX, door.gridY + 1);
            const inn = world.step('n');
            assert.strictEqual(inn.transported && inn.transported.to, key, `${host}: the door`);
            const here = world.here();
            assert.deepStrictEqual([here.x, here.y], [door.targetX, door.targetY]);
            assert.ok(!config.rooms[key].transporters.some((t) => t.gridX === here.x && t.gridY === here.y), 'arrives off the exit mats');
            // bump each thing from a cell that can be walked to
            const things = world.interactions().filter((i) => i.group === 'shrine');
            assert.deepStrictEqual(plain(things.map((i) => i.kind).sort()), ['offering', 'omikuji']);
            for (const i of things) {
                const route = world.path(i.x, i.y + i.h);
                assert.ok(route, `${key}: no way to the front of the ${i.kind}`);
                for (const dir of route) world.step(dir);
                const bump = world.interactionAt(i.x, i.y + i.h - 1);
                assert.strictEqual(bump && bump.kind, i.kind);
                assert.ok(/offering|fortune/.test(world.describe(bump)));
            }
            // nothing in a shrine is a shop fixture (the counter is the miko's, not a konbini's)
            assert.deepStrictEqual(plain(world.interactions().filter((i) => i.group === 'shop')), []);
            const lint = world.lint(key);
            assert.deepStrictEqual(plain([lint.errors, lint.warns]), [{}, {}], `${key}: lint`);
            // and out again: both mats lead to the cell in front of the door
            for (const t of config.rooms[key].transporters) {
                assert.deepStrictEqual([t.targetRoom, t.targetX, t.targetY, t.hidden], [host, door.gridX, door.gridY + 1, true]);
            }
            const mat = config.rooms[key].transporters[0];
            const back = world.path(mat.gridX, mat.gridY - 1);
            for (const dir of back) world.step(dir);
            const out = world.step('s');
            assert.strictEqual(out.transported && out.transported.to, host);
            assert.deepStrictEqual([world.here().x, world.here().y], [door.gridX, door.gridY + 1]);
        }
    });

    test('the shrine doors are doorways of the stitched city, so wanderers keep off the cells in front (#212)', () => {
        const { world } = worldWith(true);
        const rm = world.roomManager, cities = world.config.cities;
        const stitched = {};
        for (const [key, { host }] of Object.entries(WIRED)) {
            // the room the host is played as: its city where it is a district (Tokyo's three, Kanazawa in Hokuriku, Nara in Kansai)
            const city = Object.keys(cities).find((k) => cities[k].rooms.some((r) => r.room === host)) || host;
            const t = rm.rooms[city].transporters.filter((x) => x.targetRoom === key);
            assert.strictEqual(t.length, 1, `${host}: one door in ${city}`);
            const local = world.config.rooms[host].transporters.find((x) => x.targetRoom === key);
            const cell = rm.resolve(host, local.gridX, local.gridY);
            assert.deepStrictEqual([cell.room, t[0].gridX, t[0].gridY], [city, cell.x, cell.y]);
            stitched[host] = city;
        }
        assert.deepStrictEqual(stitched, { Tokyo: 'TokyoCity', Market: 'TokyoCity', Park: 'TokyoCity', Kanazawa: 'HokurikuCity',
            Fukuoka: 'Fukuoka', Nara: 'KansaiCity' });
    });

    test('an offering costs five yen, rings the bell and says a blessing; an empty wallet only bows (#212)', () => {
        const V = visit();
        const ok = V.offer(5000, 0);
        assert.deepStrictEqual([ok.ok, ok.money], [true, 4995]);
        assert.ok(ok.line.startsWith('¥5 in the box. The bell rings') && ok.line.endsWith(V.BLESSINGS[0]), ok.line);
        assert.ok(V.offer(5, 0.999).line.endsWith(V.BLESSINGS[V.BLESSINGS.length - 1]));
        assert.strictEqual(V.offer(5, 0.5).money, 0);
        const broke = V.offer(4, 0.5);
        assert.deepStrictEqual([broke.ok, broke.money], [false, 4]);
        assert.ok(/bow/.test(broke.line));
        // every line fits one toast: the longest the shop already shows is about 90 characters
        for (let i = 0; i < V.BLESSINGS.length; i++) assert.ok(V.offer(100, i / V.BLESSINGS.length).line.length <= 90);
    });

    test('an omikuji is drawn once a game day, costs a hundred yen, and is read back until the date changes (#212)', () => {
        const V = visit();
        assert.strictEqual(V.FORTUNES.reduce((n, f) => n + f.weight, 0), 100);
        assert.deepStrictEqual([V.FORTUNES[0].means, V.FORTUNES[V.FORTUNES.length - 1].means], ['great blessing', 'great curse']);
        assert.deepStrictEqual([0, 0.159, 0.16, 0.5, 0.97, 0.999, 1].map(V.rankFor), [0, 0, 1, 2, 6, 6, 6]);
        const first = V.fortune(null, '2025-11-11', 5000, 0);
        assert.deepStrictEqual(plain([first.fresh, first.i, first.money, first.omikuji]), [true, 0, 4900, { date: '2025-11-11', i: 0 }]);
        assert.ok(/Dai-kichi \(great blessing\)/.test(first.line));
        // the same day: the same slip, whatever the roll, and no charge
        const again = V.fortune(first.omikuji, '2025-11-11', 4900, 0.99);
        assert.deepStrictEqual([again.fresh, again.i, again.money, again.omikuji], [false, 0, 4900, undefined]);
        assert.ok(/^Drawn already today: Dai-kichi/.test(again.line));
        // another day (time travel either way): a new draw
        const next = V.fortune(first.omikuji, '2025-11-10', 4900, 0.99);
        assert.deepStrictEqual([next.fresh, next.i, next.money], [true, 6, 4800]);
        // not enough yen: nothing drawn, nothing saved
        const broke = V.fortune(null, '2025-11-11', 99, 0);
        assert.deepStrictEqual([broke.fresh, broke.money, broke.omikuji], [false, 99, undefined]);
        // junk in the save blob is no fortune
        for (const junk of [undefined, 'x', {}, { date: '2025-11-11' }, { date: 'today', i: 1 }, { date: '2025-11-11', i: 7 }, { date: '2025-11-11', i: -1 }]) {
            assert.strictEqual(V.saved(junk), null);
        }
        for (const f of V.FORTUNES) assert.ok(`Drawn already today: ${f.rank} (${f.means}). ${f.text}`.length <= 96, f.rank);
    });

    test("the day's omikuji lives in the shop's save blob, and an old blob without one still loads (#212)", () => {
        visit();
        const old = shopWith({ v: 3, money: 1234, items: { coffee: 1 } });
        assert.deepStrictEqual([old.shop.money, old.shop.omikuji], [1234, null]);
        old.shop.save();
        assert.ok(!('omikuji' in old.saved()), 'nothing is added until a fortune is drawn');
        old.shop.omikuji = { date: '2025-11-11', i: 3 };
        old.shop.save();
        assert.deepStrictEqual(old.saved().omikuji, { date: '2025-11-11', i: 3 });
        const again = shopWith(old.saved());
        assert.deepStrictEqual(plain([again.shop.money, again.shop.omikuji, again.shop.items.coffee]), [1234, { date: '2025-11-11', i: 3 }, 1]);
        assert.strictEqual(shopWith({ money: 10, omikuji: { date: 'x', i: 99 } }).shop.omikuji, null);
        // the v4 blob (energy meter and stamp card, #209): a v3 save with a fortune gains a full meter and an
        // empty card and keeps the fortune; a v4 save keeps its energy, stamps and hints when a fortune is added
        const v3 = shopWith({ v: 3, money: 800, items: { onigiri: 2 }, omikuji: { date: '2025-11-11', i: 2 } });
        v3.shop.save();
        assert.deepStrictEqual(v3.saved(), { v: 4, money: 800, items: { onigiri: 2 }, effects: {}, used: {}, caught: {},
            energy: 100, stamps: {}, hints: {}, omikuji: { date: '2025-11-11', i: 2 } });
        const v4 = shopWith({ v: 4, money: 800, items: {}, energy: 37.5, stamps: { KonbiniPark_25_7: 1 }, hints: { low: 1 } });
        assert.strictEqual(v4.shop.omikuji, null);
        const drawn = game('ShrineVisit').fortune(v4.shop.omikuji, '2027-02-20', v4.shop.money, 0.5);
        Object.assign(v4.shop, { money: game('ShrineVisit').offer(drawn.money, 0).money, omikuji: drawn.omikuji });
        v4.shop.save();
        assert.deepStrictEqual(v4.saved(), { v: 4, money: 695, items: {}, effects: {}, used: {}, caught: {},
            energy: 37.5, stamps: { KonbiniPark_25_7: 1 }, hints: { low: 1 }, omikuji: { date: '2027-02-20', i: drawn.i } });
        const back = shopWith(v4.saved()).shop;
        assert.deepStrictEqual(plain([back.energy, back.stamps, back.hints, back.omikuji]),
            [37.5, { KonbiniPark_25_7: 1 }, { low: 1 }, { date: '2027-02-20', i: drawn.i }]);
        // an offering or a fortune is not a purchase: ShrineVisit touches the wallet and the fortune, nothing else
        const code = src('ShrineVisit.js');
        assert.ok(!/stamp|energy|\.buy\(|\.use\(|Energy\.|Stamps\./i.test(code.replace(/\/\*[\s\S]*?\*\/|\/\/.*/g, '')), 'ShrineVisit reaches past the wallet');
        // a fortune this build does not have (an index past the list) is kept in the blob but never read back
        assert.strictEqual(game('ShrineVisit').saved(shopWith({ money: 10, omikuji: { date: '2025-11-11', i: 99 } }).shop.omikuji), null);
    });

    test('the offering box and the fortune stand are rules of the Interactions table, in any room; the rail is not, and the counter says the miko\'s line (#212, #540)', () => {
        const I = worldWith(false).run('Interactions');
        const hall = { interior: true, shopEnabled: false, lanternLight: true };
        assert.deepStrictEqual(plain(I.match('shrine-in-saisen_0_0', hall)), { kind: 'offering', group: 'shrine', footprint: true });
        assert.deepStrictEqual(plain(I.match('shrine-in-omikuji_0_0', hall)), { kind: 'omikuji', group: 'shrine', footprint: true });
        for (const key of ['shrine-in-omikuji-rail_0_0', 'shrine-in-bell_0_0']) {
            assert.strictEqual(I.match(key, hall), null, key);
        }
        // the ema rack is social (#561): online it opens the wall of plaques, offline it says its line
        assert.deepStrictEqual(plain(I.match('shrine-in-ema_0_0', hall)), { kind: 'ema', group: 'social', footprint: true,
            say: 'wooden plaques, each one a wish. the ink on the newest is still wet' });
        // the counter is the miko's, painted into it: a bump is her line, in her words, and nothing sold (#540)
        assert.deepStrictEqual(plain(I.match('shrine-in-counter_0_0', hall)), { kind: 'miko', group: 'flavour', footprint: true,
            say: '"Charms for the road, for exams, for luck in love. A fortune is a hundred yen."' });
        // one call site, after the shop's, and no key of its own
        const scene = src('GameScene.js'), code = src('ShrineVisit.js');
        assert.ok(/this\.shrineVisit\.check\(targetGridX, targetGridY\)/.test(scene));
        assert.ok(!/addKey|KeyCodes|pointerdown/.test(code), 'ShrineVisit binds no input');
        assert.ok(/interactionAt\(gridX, gridY, 'shrine'\)/.test(code));
        assert.ok(src('../index.html').includes("'src/ShrineVisit.js'"));
    });

    test('one offering per bump: a key held against the box pays once, until it is let go (#220)', () => {
        const S = visit(), fresh = S.fresh, held = S.held;
        const UP = { x: 0, y: -1 }, NONE = { x: 0, y: 0 };
        // the first bump and a bump of another cell are new ones; a bump of the cell still held is not
        assert.strictEqual(fresh(null, '10,7'), true);
        assert.strictEqual(fresh({ cell: '10,7' }, '11,7'), true, 'the next cell of the box is another bump');
        assert.strictEqual(fresh({ cell: '10,7' }, '10,7'), false);
        // the visit itself, as check() and hold() run it: a bump on every frame the key is down (`down(i)`),
        // then the bump kept or dropped by what is held. Ten seconds of a held key is one offering, not seven
        const spend = (frames, down) => {
            let bump = null, money = 100;
            for (let i = 0; i < frames; i++) {
                if (down(i)) {
                    const isNew = fresh(bump, '10,7');
                    bump = { cell: '10,7', dx: 0, dy: -1 };
                    if (isNew) money = S.offer(money, 0).money;
                }
                bump = held(bump, down(i) ? UP : NONE);
            }
            return 100 - money;
        };
        assert.strictEqual(spend(600, () => true), S.OFFERING, 'held for ten seconds');
        assert.strictEqual(spend(600, (i) => i !== 200 && i !== 400), 3 * S.OFFERING, 'let go for a frame and bumped again, twice');
        // check() keeps the last bump whether or not it paid, and has no timer left to pay by
        const code = src('ShrineVisit.js');
        assert.ok(code.includes("const cell = `${gridX},${gridY}`, fresh = ShrineVisit.fresh(this.bump, cell);"));
        assert.ok(code.includes('this.bump = { cell, dx: Math.sign(gridX - from.gridX), dy: Math.sign(gridY - from.gridY) };\n        if (!fresh) return true;'));
        assert.ok(!/COOLDOWN/.test(code), 'the 1.5 s cooldown that paid a held key again is gone');
    });

    test('a menu opened and closed with the key still held is the same bump: no second offering (#220)', () => {
        const S = visit(), fresh = S.fresh, held = S.held;
        const UP = { x: 0, y: -1 }, NONE = { x: 0, y: 0 }, LEFT = { x: -1, y: 0 }, DOWN = { x: 0, y: 1 };
        const bump = { cell: '10,7', dx: 0, dy: -1 };
        // while the direction that bumped is down it is that bump; let go, or turned about, it is over
        assert.strictEqual(held(bump, UP), bump);
        assert.strictEqual(held(bump, { x: -1, y: -1 }), bump, 'Left pressed as well: Up was never let go');
        assert.strictEqual(held(bump, NONE), null);
        assert.strictEqual(held(bump, LEFT), null);
        assert.strictEqual(held(bump, DOWN), null);
        assert.strictEqual(held(null, UP), null);
        assert.strictEqual(held(bump, null), null);
        assert.strictEqual(held({ cell: '10,7', dx: 0, dy: 0 }, NONE), null, 'a bump with no direction is held by nothing');
        assert.strictEqual(held({ cell: '10,7', dx: NaN, dy: NaN }, UP), null);
        const diagonal = { cell: '9,7', dx: -1, dy: -1 };
        assert.deepStrictEqual([held(diagonal, { x: -1, y: -1 }), held(diagonal, UP), held(diagonal, LEFT)], [diagonal, null, null]);
        // the game's frames: bumps while the player has the input, none while the menu has it (frames
        // `menu[0]`..`menu[1]`), and the key down for the frames of `down`
        const spend = (frames, menu, down) => {
            let last = null, money = 100;
            for (let i = 0; i < frames; i++) {
                const inMenu = i >= menu[0] && i < menu[1];
                if (down(i) && !inMenu) {
                    const isNew = fresh(last, '10,7');
                    last = { cell: '10,7', dx: 0, dy: -1 };
                    if (isNew) money = S.offer(money, 0).money;
                }
                last = held(last, down(i) ? UP : NONE);
            }
            return 100 - money;
        };
        const always = () => true;
        assert.strictEqual(spend(600, [120, 300], always), S.OFFERING, 'the menu open for three seconds, Up held throughout: one offering');
        assert.strictEqual(spend(600, [120, 300], (i) => i < 200 || i >= 280), 2 * S.OFFERING, 'let go inside the menu and pressed again: a new bump');
        assert.strictEqual(spend(600, [0, 0], (i) => i < 200 || i >= 230), 2 * S.OFFERING, 'let go and bumped again with no menu: as before');
        assert.strictEqual(spend(600, [0, 0], always), S.OFFERING);
        // the heading is read off the keys and the touch pad every frame, whoever owns the input
        if (!game('typeof InputHandler !== "undefined"')) vm.runInContext(src('systems/InputHandler.js'), ctx, { filename: 'InputHandler.js' });
        const H = game('InputHandler.headingOf');
        assert.deepStrictEqual(plain([H({ up: true }), H({ down: true, right: true }), H({ left: true, right: true }), H({})]),
            [{ x: 0, y: -1 }, { x: 1, y: 1 }, { x: 0, y: 0 }, { x: 0, y: 0 }]);
        const scene = src('GameScene.js'), input = src('systems/InputHandler.js');
        assert.ok(scene.includes('this.inputHandler.handleInput();\n        // a key still held against the offering box is the same bump, menu or no menu\n        if (this.shrineVisit) this.shrineVisit.hold(this.inputHandler.heading());'));
        assert.ok(/heading\(latched = false\) \{[\s\S]{0,400}touchControls\.state/.test(input), 'the touch pad counts as a held key');
        assert.ok(src('ShrineVisit.js').includes('this.bump = ShrineVisit.held(this.bump, heading);'));
    });

    test('a frame of any length with the key still held is the same bump: the clock is not asked (#251)', () => {
        const S = visit();
        const UP = { x: 0, y: -1 }, NONE = { x: 0, y: 0 };
        // ShrineVisit as the game runs it: a scene whose clock jumps by whatever each frame took, the box at
        // 10,7 above the player. One frame is GameScene.update: the bump (check) and then hold()
        const run = (frames) => {
            const toasts = [];
            const shop = { money: 100, omikuji: null, save() {}, toast: (line) => toasts.push(line) };
            const scene = { shop, time: { now: 1000 }, player: { gridX: 10, gridY: 8 }, updateHUD() {},
                roomManager: { interactionAt: (x, y, group) => (group === 'shrine' && x === 10 && y === 7 ? { kind: 'offering', group } : null) } };
            ctx.__scene = scene;
            const v = game('new ShrineVisit(__scene)');
            for (const [ms, down, bumps = down] of frames) {
                scene.time.now += ms;
                if (bumps) assert.strictEqual(v.check(10, 7), true);
                v.hold(down ? UP : NONE);
            }
            return { spent: 100 - shop.money, toasts: toasts.length };
        };
        const frame = (ms, n, down = true) => Array.from({ length: n }, () => [ms, down]);
        assert.deepStrictEqual(run(frame(16, 600)), { spent: S.OFFERING, toasts: 1 });
        // the bug: one stalled frame (400 ms, then 5 s) in a run of ordinary ones paid the box again
        assert.deepStrictEqual(run([...frame(16, 60), [400, true], ...frame(16, 60), [5000, true], ...frame(16, 60)]), { spent: S.OFFERING, toasts: 1 });
        assert.deepStrictEqual(run(frame(1000, 30)), { spent: S.OFFERING, toasts: 1 }, 'one frame a second');
        // an overlay that has the input for a while (no bumps), entered and left on long frames, the key down throughout
        assert.deepStrictEqual(run([...frame(16, 10), [900, true, false], [16, true, false], [900, true, false], ...frame(16, 10)]), { spent: S.OFFERING, toasts: 1 });
        // letting go is still letting go, however short: one frame with the key up and the next bump pays
        assert.deepStrictEqual(run([...frame(16, 10), [16, false], ...frame(16, 10)]), { spent: 2 * S.OFFERING, toasts: 2 });
        assert.deepStrictEqual(run([...frame(16, 10), [400, false], ...frame(16, 10), [16, false], [400, true]]), { spent: 3 * S.OFFERING, toasts: 3 });
        // none of the four rules that share it reads the clock for a bump, and the 250 ms is gone
        assert.strictEqual(S.HELD_MS, undefined);
        assert.strictEqual(S.carried, undefined);
        for (const f of ['ShrineVisit.js', 'PalaceVisit.js', 'TempleVisit.js']) assert.ok(!/time\.now|HELD_MS|\bat:/.test(src(f)), f);
        const job = src('Career.js');
        assert.ok(!/HELD_MS|bump\.at|\bat: scene\.time/.test(job) && job.includes('if (!this.isActive()) this.bump = ShrineVisit.held(this.bump, heading);'));
    });

    test('a lantern-lit interior dims at night and lights its lanterns; every other interior ignores the hour (#212)', () => {
        if (!game('typeof DayNight !== "undefined"')) vm.runInContext(src('DayNight.js'), ctx, { filename: 'DayNight.js' });
        const D = game('DayNight');
        const hall = { interior: true, lanternLight: true }, konbini = { interior: true }, street = {};
        assert.deepStrictEqual(['dawn', 'day', 'dusk', 'night'].map((p) => D.gradeFor(hall, p)), [null, null, null, D.LANTERN_NIGHT]);
        assert.strictEqual(D.LANTERN_NIGHT.lights, true);
        assert.deepStrictEqual(['dawn', 'day', 'dusk', 'night'].map((p) => D.gradeFor(konbini, p)), [null, null, null, null]);
        assert.deepStrictEqual(['dawn', 'day', 'dusk', 'night'].map((p) => D.gradeFor(street, p)), [D.GRADES.dawn, null, D.GRADES.dusk, D.GRADES.night]);
        assert.strictEqual(D.gradeFor(undefined, 'night'), D.GRADES.night);
    });

    test.slow('a worship hall says whose it is, and a town rebuild keeps its door beside the house doors (#212, #208)', () => {
        const c = cfg();
        for (const [key, want] of Object.entries(WIRED)) {
            const mark = c.rooms[key].shrine, door = c.rooms[want.host].transporters.find((t) => t.targetRoom === key);
            assert.deepStrictEqual(mark, { host: want.host, door: [door.gridX, door.gridY], look: want.look, size: want.size }, key);
        }
        // the generated towns with a hall (Fukuoka has four houses and two halls, Kanazawa four houses and a
        // wood round its hall) in a scratch copy: each town's generator stamps its hall and its houses
        // sealed again, and the doors are put back
        const { spawnSync } = require('child_process');
        const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'gamev2-shrines-'));
        try {
            for (const d of ['tools', 'assets', 'tiled']) fs.symlinkSync(path.join(GV2, d), path.join(tmp, d));
            fs.copyFileSync(path.join(GV2, 'config.json'), path.join(tmp, 'config.json'));
            const read = () => fs.readFileSync(path.join(tmp, 'config.json'), 'utf8');
            const python = (...args) => {
                const run = spawnSync('python3', args, { cwd: tmp, encoding: 'utf8', maxBuffer: 1 << 26,
                    env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
                assert.strictEqual(run.status, 0, `${args.join(' ')}: ${run.stderr}`);
            };
            const doors = (text) => JSON.parse(text).rooms.Kanazawa.transporters.map((t) => t.targetRoom);
            const wired = read(), hall = JSON.parse(wired).rooms.ShrineKanazawa_45_42.shrine;
            assert.ok(doors(wired).includes('ShrineKanazawa_45_42') && doors(wired).includes('HouseKanazawa_23_18'));
            for (const args of [['tools/generate_fukuoka.py'], ['tools/generate_kanazawa.py'],
                ['tools/generate_shrines.py'], ['tools/generate_houses.py']]) {
                // each on the committed world, shared with the other tests that run it
                const run = rerun(...args);
                assert.strictEqual(run.status, 0, `${args.join(' ')}: ${run.stderr}`);
                assert.ok(run.config === wired, `${args[0]} changed config.json: a shrine door or a house door was not kept`);
            }
            // the hall's room no longer a hall's: the town rebuild leaves the hall sealed, the houses open
            const gone = JSON.parse(wired);
            delete gone.rooms.ShrineKanazawa_45_42.shrine;
            fs.writeFileSync(path.join(tmp, 'config.json'), JSON.stringify(gone, null, 2));
            python('tools/generate_kanazawa.py');
            const sealed = JSON.parse(read());
            assert.deepStrictEqual(doors(read()), doors(wired).filter((room) => room !== 'ShrineKanazawa_45_42'));
            assert.ok(hall.door.join(',') in tiles(sealed.rooms.Kanazawa, 'Colliders'), 'an unowned door stayed open');
            // and a sealed hall is given its interior by naming its host: the roll-out, back to what is committed
            delete sealed.rooms.ShrineKanazawa_45_42;
            fs.writeFileSync(path.join(tmp, 'config.json'), JSON.stringify(sealed, null, 2));
            python('tools/generate_shrines.py', 'Kanazawa');
            // (the door is wired last: the same doors, in another order than the committed list's)
            const sorted = (text) => {
                const config = JSON.parse(text);
                config.rooms.Kanazawa.transporters.sort((a, b) => a.targetRoom.localeCompare(b.targetRoom));
                return JSON.stringify(config);
            };
            assert.ok(sorted(read()) === sorted(wired), 'the roll-out of a sealed hall is not what is committed');
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
    });

    test.slow("Kanazawa's wood stands back from the hall's steps: the three cells of the bottom step are open ground (#212)", () => {
        const c = cfg(), town = c.rooms.Kanazawa, solid = tiles(town, 'Colliders');
        const h = halls(c).find((x) => x.host === 'Kanazawa'), [dx, dy] = h.doorCell;
        const steps = [dx - 1, dx, dx + 1].map((x) => `${x},${dy + 1}`);
        // nothing of the wood on them: no collider, no shrub, and no tree whose trunk (the bottom row of a
        // 2-wide sprite) stands on one - a cedar did, across the door
        const png = require(path.join(GV2, 'tools', 'png'));
        const size = (key) => {
            const { width, height } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            return [width / 64, height / 64];
        };
        for (const [cell, id] of Object.entries(tiles(town, 'Collidables'))) {
            const key = c.tilePalette[id];
            if (!/^(sendai-(cedar|maple|pine)|shrub-)/.test(key)) continue;
            const [x, y] = cell.split(',').map(Number), [w, hgt] = size(key);
            for (let i = 0; i < w; i++) assert.ok(!steps.includes(`${x + i},${y + hgt - 1}`), `${key} at ${cell} stands on the hall's steps`);
        }
        for (const cell of steps) assert.ok(!(cell in solid), `${cell} is solid`);
        // the wood is still a wood nobody enters: the cells either side of the steps and below them, but for
        // the path that comes up to the middle one, are solid
        assert.ok(`${dx - 2},${dy + 1}` in solid && `${dx + 2},${dy + 1}` in solid, 'the wood is open beside the steps');
        // the generator asks for it, and only for cells that are free (the shared helper skips a taken one)
        const tool = (f) => fs.readFileSync(path.join(GV2, 'tools', f), 'utf8');
        assert.ok(tool('generate_kanazawa.py').includes('clear=[(SHRINE[0] + dx, SHRINE[1] + 7) for dx in (1, 2, 3)]'));
        assert.ok(tool('hokuriku.py').includes('clear = {c for c in clear if not self.taken(*c)}'));
    });

    test('the shrine generator and both art tools are checked, and a town rebuild keeps a shrine door (#212)', () => {
        const tool = (f) => fs.readFileSync(path.join(GV2, 'tools', f), 'utf8');
        const check = tool('check_generators.py');
        for (const name of ['generate_shrines', 'generate_shrine_art', 'extract_shrine']) assert.ok(check.includes(`'${name}'`), name);
        // one door-keeping mechanism in roomgen for houses and shrines: a row of OWNED_DOORS each
        const rg = tool('roomgen.py');
        assert.ok(/SHRINE_PREFIX: \('shrine', SHRINE_DOORS\)/.test(rg) && /HOUSE_PREFIX: \('house', /.test(rg), 'OWNED_DOORS');
        assert.ok(!/keep_interior_doors|KEPT_DOORS/.test(rg) && (rg.match(/^def keep_\w+/gm) || []).length === 1, 'a second door keeper');
        assert.ok(/rg\.SHRINE_DOORS/.test(tool('generate_shrines.py')), 'the generator has door cells of its own');
        // no town generator knows about a shrine room
        for (const f of fs.readdirSync(path.join(GV2, 'tools')).filter((n) => /^generate_.*\.py$/.test(n) && !/^generate_shrine/.test(n))) {
            assert.ok(!/Shrine[A-Z]|SHRINE_/.test(tool(f)), f);
        }
        // every sprite the art tools register is on disk, at a whole number of cells
        const c = cfg(), png = require(path.join(GV2, 'tools', 'png'));
        const keys = Object.keys(c.spriteMetadata).filter((k) => k.startsWith('shrine-in-'));
        assert.ok(keys.length >= 45, `${keys.length} shrine interior sprites`);
        for (const k of keys) {
            const { width, height } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            assert.ok(width % 64 === 0 && height % 64 === 0, `${k}: ${width}x${height}`);
        }
    });

    test('the worship halls are drawn in the GuttyKreum pack\'s colours, with dim lamps (#314)', () => {
        const c = cfg(), png = require(path.join(GV2, 'tools', 'png'));
        // every colour of a fully opaque pixel on any of the pack's sheets, but pure black and white
        const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory()
            ? walk(path.join(d, e.name)) : /\.png$/i.test(e.name) ? [path.join(d, e.name)] : []);
        const hex = (d, i) => ((d[i] << 16) | (d[i + 1] << 8) | d[i + 2]).toString(16).padStart(6, '0');
        const pack = new Set();
        for (const f of walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'))) {
            const { data } = png.decode(fs.readFileSync(f));
            for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) pack.add(hex(data, i));
        }
        pack.delete('000000');
        pack.delete('ffffff');
        // the sanctuary and the runner are #299's, still in the old colours: drop them from this exclusion when it lands
        const keys = Object.keys(c.spriteMetadata).filter((k) => k.startsWith('shrine-in-')
            && !/^shrine-in-(honden|runner-[lr])-(red|blue)_0_0$/.test(k));
        assert.strictEqual(keys.length, 41);   // the tool's 40 and the pack's rope
        let outlined = 0;
        for (const k of keys) {
            const { data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', k + '.png')));
            const n = {};
            let shown = 0;
            for (let i = 0; i < data.length; i += 4) {
                if (!data[i + 3]) continue;
                const h = hex(data, i);
                assert.ok(pack.has(h), `${k}: #${h} is not a colour of the pack's sheets`);
                // no lit yellow: nothing brighter than the lamp's small core
                if (data[i] >= 0xf3 && data[i + 1] >= 0xd0 && data[i + 2] < 0xc8) assert.strictEqual(h, 'f3d890', `${k}: lit yellow #${h}`);
                n[h] = (n[h] || 0) + 1;
                shown++;
            }
            assert.ok((n.f3d890 || 0) <= 0.04 * shown, `${k}: the lamp core is ${n.f3d890} of ${shown} pixels`);
            if (k === 'shrine-in-lanterns-floor_0_0') {
                assert.ok((n.c6a663 || 0) > (n.f3d890 || 0), `${k}: more core than the pack's dim gold`);
            }
            if (n['1f1f3b']) outlined++;
        }
        assert.ok(outlined >= 30, `the navy outline is in ${outlined} sprites`);
    });
};
