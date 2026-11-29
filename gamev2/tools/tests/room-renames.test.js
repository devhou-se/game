// Saved "Paint the board" progress and the stamp card across room-key renames (issues #486, #531):
// config.json's `roomRenames` (old key -> new key), AchievementManager.load moving a returning player's
// painted cells to the new key, and Shop.load (Stamps.renamed) doing the same for their stamps.
module.exports = ({ test, assert, ctx, game, realConfig, shopWith }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v));   // out of the vm's realm
    // AchievementManager.load on `saved` (the gamev2_painted_tiles blob) with `renames`: what it returns, and
    // what is in localStorage after it (null if it wrote nothing)
    const loadWith = (saved, renames) => {
        const store = { gamev2_painted_tiles: JSON.stringify(saved) }, before = ctx.localStorage;
        let writes = 0;
        ctx.localStorage = { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { writes++; store[k] = v; } };
        try {
            const am = game('Object.create(AchievementManager.prototype)');
            am.scene = { config: { roomRenames: renames } };
            am.STORE_KEY = 'gamev2_painted_tiles';
            const out = {};
            for (const [room, cells] of Object.entries(am.load())) out[room] = [...cells].sort();
            return { painted: plain(out), stored: writes ? JSON.parse(store.gamev2_painted_tiles) : null };
        } finally { ctx.localStorage = before; }
    };

    test('a saved room under an old key is moved to its new key, merged with any cells the new key has, and saved (#486)', () => {
        const { painted, stored } = loadWith({
            ShopOsaka2: ['1,1', '2,1'],          // renamed to a key with no cells yet
            ShopOsaka3: ['3,3', '4,4'],          // renamed to a key that has cells of its own
            ShopOsaka_9_4: ['4,4', '5,5'],
            Osaka: ['10,10'],                    // not renamed
        }, { ShopOsaka2: 'ShopOsaka_3_7', ShopOsaka3: 'ShopOsaka_9_4', Gone: 'Nowhere' });
        const want = { Osaka: ['10,10'], ShopOsaka_3_7: ['1,1', '2,1'], ShopOsaka_9_4: ['3,3', '4,4', '5,5'] };
        assert.deepStrictEqual(painted, want);
        const sorted = {};
        for (const room of Object.keys(stored)) sorted[room] = stored[room].sort();
        assert.deepStrictEqual(sorted, want, 'the moved progress is saved, the old keys dropped');
    });

    test('a chain of room renames ends at the last key, and a save with nothing to rename is not written (#486)', () => {
        assert.deepStrictEqual(loadWith({ A: ['1,1'] }, { A: 'B', B: 'C' }).painted, { C: ['1,1'] });
        const same = loadWith({ Osaka: ['1,1'], ShopOsaka2: ['2,2'] }, { ShopOsaka9: 'ShopOsaka_1_1' });
        assert.deepStrictEqual(same.painted, { Osaka: ['1,1'], ShopOsaka2: ['2,2'] });
        assert.strictEqual(same.stored, null);
        assert.deepStrictEqual(loadWith({ Osaka: ['1,1'] }, undefined).painted, { Osaka: ['1,1'] }, 'a config without the table');
    });

    test('config.json roomRenames maps keys that are no longer rooms to rooms that are (#486)', () => {
        const config = realConfig(), renames = config.roomRenames;
        assert.ok(renames && typeof renames === 'object' && !Array.isArray(renames), 'config.json has a roomRenames table');
        for (const [old, to] of Object.entries(renames)) {
            assert.ok(!config.rooms[old], `${old} is renamed but is still a room`);
            assert.ok(config.rooms[to] || renames[to], `${old} is renamed to ${to}, which is not a room`);
        }
    });

    test('saved stamps move to their store\'s new key (#531)', () => {
        const renamed = game('Stamps.renamed');
        const renames = { KonbiniMarket2: 'KonbiniMarket_12_24', DonTakoteOsaka: 'A', A: 'DonTakoteOsaka_15_16', Old: 'New' };
        assert.deepStrictEqual(plain(renamed({ KonbiniMarket2: 1, DonTakoteOsaka: 1, 'vending:Old': 1, KonbiniMachi1: 1, 'vending:Market': 1 }, renames)),
            { KonbiniMarket_12_24: 1, DonTakoteOsaka_15_16: 1, 'vending:New': 1, KonbiniMachi1: 1, 'vending:Market': 1 });
        assert.deepStrictEqual(plain(renamed({ KonbiniMarket2: 1, KonbiniMarket_12_24: 1 }, renames)), { KonbiniMarket_12_24: 1 },
            'an old and a new key both stamped are one stamp');
        assert.deepStrictEqual(plain(renamed({ KonbiniMarket2: 1, 'vending:Old': 1 }, undefined)), { KonbiniMarket2: 1, 'vending:Old': 1 },
            'a config without the table');
    });

    test('Shop.load reads a stamp card saved under old room keys onto the new ones, and the next save writes them (#531)', () => {
        const s = shopWith({ v: 4, money: 100, stamps: { KonbiniMarket2: 1 } });
        s.shop.scene.config = { roomRenames: { KonbiniMarket2: 'KonbiniMarket_12_24' } };
        s.shop.load();
        assert.deepStrictEqual(plain(s.shop.stamps), { KonbiniMarket_12_24: 1 });
        s.shop.save();
        assert.deepStrictEqual(s.saved().stamps, { KonbiniMarket_12_24: 1 });
    });
};
