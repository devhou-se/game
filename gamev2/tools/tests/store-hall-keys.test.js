// Konbinis, discount stores and worship halls keyed by their kind, their town and their own door cell (issue #531):
// <Prefix><Host>_<x>_<y>, so adding or removing a building renames no other room. The stamp card still lists a
// town's stores in door order (by the numbers in their names), and roomRenames carries the old numbered keys over.
module.exports = ({ test, assert, game, realConfig }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v));   // out of the vm's realm

    test('a konbini, a discount store and a worship hall are keyed by their kind, their town and their own door cell (#531)', () => {
        const config = realConfig(), count = { Konbini: 0, DonTakote: 0, Shrine: 0 };
        for (const [key, room] of Object.entries(config.rooms)) {
            const prefix = Object.keys(count).find((p) => key.startsWith(p));
            if (!prefix) continue;
            count[prefix]++;
            const doors = Object.entries(config.rooms).filter(([h]) => h !== key)
                .flatMap(([h, r]) => (r.transporters || []).filter((t) => t.targetRoom === key).map((t) => [h, t.gridX, t.gridY]));
            assert.strictEqual(doors.length, 1, `${key} has one door into it: ${JSON.stringify(doors)}`);
            const [[host, x, y]] = doors;
            assert.strictEqual(key, `${prefix}${host}_${x}_${y}`, `${key} is keyed by its door on ${host} ${x},${y}`);
            if (room.shrine) assert.deepStrictEqual(plain([room.shrine.host, room.shrine.door]), [host, [x, y]], `${key}'s shrine marker`);
        }
        assert.ok(count.Konbini >= 15 && count.DonTakote >= 3 && count.Shrine >= 7, JSON.stringify(count));
    });

    test('the stamp card lists a town\'s stores in the order of the numbers in their names (#531)', () => {
        const stores = Array.from(game('Stamps.stores')(realConfig()));
        assert.deepStrictEqual(stores.map((s) => s.name).filter((n) => n.startsWith('7-Eleven · Asakusa')),
            [1, 2, 3, 4, 5, 6].map((n) => `7-Eleven · Asakusa ${n}`));
        const kinds = stores.map((s) => s.id.replace(/_\d+_\d+$/, ''));
        for (let i = 1; i < kinds.length; i++) assert.ok(kinds[i - 1] <= kinds[i], `${kinds[i - 1]} before ${kinds[i]}`);
    });

    test('config.json roomRenames carries the numbered store and hall keys to the door-cell keys (#531)', () => {
        const config = realConfig(), renames = config.roomRenames;
        assert.strictEqual(renames.KonbiniMarket1, 'KonbiniMarket_38_23');
        assert.strictEqual(renames.DonTakoteOsaka, 'DonTakoteOsaka_15_16');
        assert.strictEqual(renames.ShrineFukuoka2, 'ShrineFukuoka_47_48');
        const stamps = plain(game('Stamps.renamed')({ KonbiniMarket1: 1, DonTakoteOsaka: 1 }, renames));
        assert.deepStrictEqual(stamps, { KonbiniMarket_38_23: 1, DonTakoteOsaka_15_16: 1 });
        assert.deepStrictEqual(Array.from(game('Stamps.closed')(config, stamps)), [], 'no renamed stamp shows as closed');
    });
};
