// The stamp rally (#561): src/Rally.js on the shipped config, the shop's save blob, the merge of two devices'
// rallies (online/web/Merge.js), and the stands in the stations.
module.exports = ({ test, assert, fs, path, vm, GV2, game, realConfig, shopWith, worldWith }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const R = () => game('Rally');

    test('rally: a stamp for each station and each landmark, every landmark a fixture its room has', () => {
        const config = realConfig(), stamps = plain(R().stamps(config));
        const stations = stamps.filter((s) => s.kind === 'station'), landmarks = stamps.filter((s) => s.kind === 'landmark');
        assert.deepStrictEqual(stations.map((s) => s.id).sort(), Object.keys(config.stations).map((k) => 'st:' + k).sort());
        assert.ok(landmarks.length >= 8 && landmarks.length <= 12, `${landmarks.length} landmarks`);
        assert.strictEqual(new Set(stamps.map((s) => s.id)).size, stamps.length);
        for (const s of stamps) assert.ok(s.label && s.ja && /[぀-ヿ一-鿿]/.test(s.ja), s.id);
        // the fixture is in its room, and something you bump (it has an Interactions rule)
        const { world, run } = worldWith(false);
        const I = run('Interactions');
        for (const s of landmarks) {
            const room = config.rooms[s.room];
            assert.ok(room, `${s.id}: no room ${s.room}`);
            const keys = new Set(room.layers.flatMap((l) => Object.values(l.tiles)).filter((k) => typeof k === 'string'));
            assert.ok([...keys].some((k) => k.startsWith(s.sprite)), `${s.id}: ${s.room} has no ${s.sprite}`);
            assert.ok(I.match(s.sprite + '_0_0', room), `${s.id}: ${s.sprite} has no rule, so it is never bumped`);
        }
        void world;
    });

    test('rally: a bump takes one a real day; another day is a duplicate; swaps give only a duplicate away', () => {
        const Ra = R();
        let r = Ra.clean(null);
        let got = Ra.collect(r, 'st:OsakaStation', '2026-12-01');
        assert.strictEqual(got.took, true);
        r = got.rally;
        got = Ra.collect(r, 'st:OsakaStation', '2026-12-01');
        assert.strictEqual(got.took, false, 'again today: nothing');
        got = Ra.collect(r, 'st:OsakaStation', '2026-12-02');
        assert.strictEqual(got.took, true);
        r = got.rally;
        assert.deepStrictEqual(plain(r), { got: { 'st:OsakaStation': 2 }, last: { 'st:OsakaStation': '2026-12-02' } });
        assert.deepStrictEqual(plain(Ra.duplicates(r)), [{ id: 'st:OsakaStation', n: 2 }]);
        assert.strictEqual(Ra.swap(r, 'lm:himeji', 'st:OsakaStation'), null, 'not held twice: not given');
        const s = plain(Ra.swap(r, 'st:OsakaStation', 'lm:himeji'));
        assert.deepStrictEqual(s.got, { 'st:OsakaStation': 1, 'lm:himeji': 1 });
        assert.strictEqual(Ra.swap(s, 'st:OsakaStation', 'lm:todaiji'), null, 'the only copy is never swapped away');
        assert.deepStrictEqual(plain(Ra.clean({ got: { a: 2, b: 0, c: 1.5, d: '3' }, last: { a: '2026-12-01', b: 'soon' } })),
            { got: { a: 2 }, last: { a: '2026-12-01' } });
        assert.match(Ra.line({ kind: 'station', ja: '大阪', label: 'Osaka Station' }, true, 1), /^stamp: 大阪 Osaka Station!/);
        assert.match(Ra.line({ kind: 'station', ja: '大阪', label: 'Osaka Station' }, true, 2), /×2\. a duplicate to swap$/);
        assert.match(Ra.line({ kind: 'station', ja: '大阪', label: 'Osaka Station' }, false, 2), /come back tomorrow/);
        assert.strictEqual(Ra.line({ kind: 'landmark', ja: '通天閣', label: 'Tsutenkaku' }, false, 1), null, 'a landmark says its own line instead');
    });

    test('rally: the stamps are in the shop\'s blob, left out until there is one, and pay nothing', () => {
        const { shop, saved } = shopWith({ v: 4, money: 100, items: {} });
        assert.strictEqual(saved().rally, undefined);
        shop.rally = R().collect(shop.rally, 'lm:tsutenkaku', '2026-12-01').rally;
        shop.save();
        assert.deepStrictEqual(saved().rally, { got: { 'lm:tsutenkaku': 1 }, last: { 'lm:tsutenkaku': '2026-12-01' } });
        assert.strictEqual(saved().money, 100);
        assert.deepStrictEqual(saved().stamps, {}, 'not a store card stamp');
        const back = shopWith(saved()).shop;
        assert.deepStrictEqual(plain(back.rally), { got: { 'lm:tsutenkaku': 1 }, last: { 'lm:tsutenkaku': '2026-12-01' } });
        assert.deepStrictEqual(plain(shopWith({ v: 4, money: 1, rally: 'junk' }).shop.rally), { got: {}, last: {} });
    });

    test('rally: two devices\' stamps add up, and the later day of each is kept (the online merge)', () => {
        const c = vm.createContext({});
        vm.runInContext(fs.readFileSync(path.join(path.dirname(GV2), 'online', 'web', 'Merge.js'), 'utf8'), c);
        const M = vm.runInContext('OnlineMerge', c);
        const base = { money: 0, items: {}, rally: { got: { a: 1 }, last: { a: '2026-12-01' } } };
        const local = { money: 0, items: {}, rally: { got: { a: 2, b: 1 }, last: { a: '2026-12-02', b: '2026-12-02' } } };
        const remote = { money: 0, items: {}, rally: { got: { a: 1, c: 1 }, last: { a: '2026-12-01', c: '2026-12-03' } } };
        const out = plain(M.merge('shop', base, local, remote, 1, 2));
        assert.deepStrictEqual(out.rally, { got: { a: 2, b: 1, c: 1 }, last: { a: '2026-12-02', b: '2026-12-02', c: '2026-12-03' } });
        // a swap on one device (a given away, d got) and a new stamp on the other compose
        const swapped = { money: 0, items: {}, rally: { got: { a: 1, b: 1, d: 1 }, last: local.rally.last } };
        const both = plain(M.merge('shop', local, swapped, { ...local, rally: { got: { ...local.rally.got, e: 1 }, last: local.rally.last } }, 1, 2));
        assert.deepStrictEqual(both.rally.got, { a: 1, b: 1, d: 1, e: 1 });
    });

    test('rally: every station has its stamp stand on the concourse, bumped from a free cell', () => {
        const config = realConfig(), I = game('Interactions');
        assert.deepStrictEqual(plain(I.match('station-stamp-stand_0_0', {})), { kind: 'stamp-stand', group: 'rally', footprint: true });
        for (const key of Object.keys(config.stations)) {
            const room = config.rooms[key];
            const stands = room.layers.flatMap((l) => Object.entries(l.tiles).filter(([, k]) => k === 'station-stamp-stand_0_0').map(([xy]) => xy));
            assert.strictEqual(stands.length, 1, key);
            assert.strictEqual(plain(R().at(config, key, 'station-stamp-stand_0_0')).id, 'st:' + key);
        }
        assert.strictEqual(R().at(config, 'Park', 'station-stamp-stand_0_0'), null);
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.match(src, /!Rally\.bump\(this, targetGridX, targetGridY\)\) \{\n\s+const flavour/);
    });
};
