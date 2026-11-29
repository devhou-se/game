// Saved "Paint the board" progress across room-key renames (issue #486): config.json's `roomRenames`
// (old key -> new key) and AchievementManager.load moving a returning player's painted cells to the new key.
module.exports = ({ test, assert, ctx, game, realConfig }) => {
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
};
