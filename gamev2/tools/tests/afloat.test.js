// Arbory Afloat, the floating bar on San Franbourne's river: tools/generate_sanfranbourne.py places it,
// tools/generate_sanfranbourne_art.py draws it, Shop.VENUES.afloat is its list.
module.exports = ({ test, assert, fs, path, GV2, game, load, realConfig }) => {
    for (const [name, file] of [['Interactions', 'utils/Interactions.js'], ['Seats', 'utils/Seats.js']]) {
        if (game(`typeof ${name}`) === 'undefined') load(file);
    }
    const Interactions = game('Interactions'), Seats = game('Seats');
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const K = (x, y) => `${x},${y}`;
    const tiles = (room, name) => ((room.layers.find((l) => l.name === name) || {}).tiles) || {};
    const sizeOf = (key) => {
        const b = fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png'));
        return [Math.max(1, Math.round(b.readUInt32BE(16) / 64)), Math.max(1, Math.round(b.readUInt32BE(20) / 64))];
    };
    const reach = (room, start, without = []) => {
        const solid = tiles(room, 'Colliders'), floor = tiles(room, 'Floor'), shut = new Set(without.map((c) => K(...c)));
        const seen = new Set([K(...start)]), todo = [start];
        while (todo.length) {
            const [x, y] = todo.pop();
            for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
                const k = K(x + dx, y + dy);
                if (seen.has(k) || k in solid || !(k in floor) || shut.has(k)) continue;
                seen.add(k); todo.push([x + dx, y + dy]);
            }
        }
        return seen;
    };
    const find = (room, layer, re) => Object.entries(tiles(room, layer)).filter(([, key]) => re.test(key)).map(([xy, key]) => [...xy.split(',').map(Number), key]);

    test('arbory afloat: the deck is walked on from the bank by its two gangways and no other way', () => {
        const room = realConfig().rooms.SanFranbourne, solid = tiles(room, 'Colliders');
        const [[ax, ay, deck]] = find(room, 'Non-Collidables', /^sfb-afloat-deck/);
        assert.deepStrictEqual(sizeOf(deck), [18, 3]);
        const gangways = find(room, 'Non-Collidables', /^sfb-afloat-gangway/).map(([x, y]) => [x, y]);
        assert.deepStrictEqual(gangways.sort((a, b) => a[0] - b[0]), [[ax + 3, ay + 3], [ax + 17, ay + 3]]);
        const walked = [];
        for (let x = ax; x < ax + 18; x++) {
            assert.ok(K(x, ay) in solid, `the back row is furniture at ${x}`);
            walked.push(K(x, ay + 1), K(x, ay + 2));
            assert.ok(gangways.some(([gx]) => gx === x) !== (K(x, ay + 3) in solid), `the bank at ${x} is railing or a gangway`);
        }
        const bank = [gangways[0][0], ay + 4];
        const on = reach(room, bank);
        assert.ok(walked.every((k) => on.has(k)), 'every cell of the two front rows is walked to');
        const shut = reach(room, bank, gangways);
        assert.ok(walked.every((k) => !shut.has(k)), 'with the gangways shut nobody is on the deck');
        assert.ok(find(room, 'Collidables', /^sfb-rowers/).every(([x, y]) => y < ay - 1 || x + 4 <= ax || x >= ax + 18), 'no crew rows through it');
    });

    test('arbory afloat: the bar sells a Spritz, a Pizza and a beer, and the daybeds and stools are sat on', () => {
        const config = realConfig(), room = config.rooms.SanFranbourne, solid = tiles(room, 'Colliders');
        const [[bx, by, bar]] = find(room, 'Collidables', /^sfb-afloat-bar/);
        assert.deepStrictEqual(sizeOf(bar), [5, 2]);
        const venues = game('Shop.VENUES'), items = plain(game('Shop.DEFAULT_ITEMS'));
        for (let x = bx; x < bx + 5; x++) {
            const hit = Interactions.find(room, room, x, by + 1, { sizeOf, venues });
            assert.deepStrictEqual([hit.kind, hit.group], ['afloat', 'shop'], `the bar at ${x}`);
        }
        assert.strictEqual(Interactions.RULES.filter((r) => r.kind === 'afloat').length, 1);
        assert.deepStrictEqual(items.filter(venues.afloat.sells).map((i) => i.id).sort(), ['nama-beer', 'pizza', 'spritz']);
        assert.strictEqual(game('Shop.titleFor')('afloat', room), 'ARBORY AFLOAT');
        for (const id of ['spritz', 'pizza']) {
            const sold = Object.keys(venues).filter((v) => items.filter(venues[v].sells).some((i) => i.id === id));
            assert.deepStrictEqual(sold, ['afloat'], `${id} is sold on the river only`);
        }
        const seats = Seats.index(room, { sizeOf, isBlocked: (x, y) => K(x, y) in solid });
        const kinds = {};
        for (const [x, y, key] of find(room, 'Collidables', /^sfb-afloat-(cabana|table)-/)) {
            for (const cx of [x, x + 1]) {
                assert.strictEqual(Seats.lookup(seats, cx, y), null, `${key}: nobody sits on the canopy`);
                const seat = Seats.lookup(seats, cx, y + 1);
                assert.ok(seat && seat.solid, `${key}: a seat at ${cx},${y + 1}`);
                kinds[seat.kind] = (kinds[seat.kind] || 0) + 1;
            }
        }
        assert.deepStrictEqual(kinds, { daybed: 6, stool: 4 });
    });

    test('arbory afloat: the string of bulbs and the bar are lit at night, and the deck and gangway lie flat', () => {
        const meta = realConfig().spriteMetadata;
        assert.ok(meta['sfb-afloat-festoon_0_0'].glow.length >= 10 && meta['sfb-afloat-festoon_0_0'].glow.every((g) => g.x > 0 && g.x < 18 && g.r <= 2.5));
        assert.strictEqual(meta['sfb-afloat-bar_0_0'].glow.length, 3);
        for (const key of ['sfb-afloat-deck_0_0', 'sfb-afloat-gangway_0_0']) assert.strictEqual(meta[key].depthBias, -200, key);
    });
};
