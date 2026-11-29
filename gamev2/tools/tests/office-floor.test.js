// An office floor up a tower (issue #463): tools/generate_houses.py's OFFICE layout and build_office, built in
// memory by `--office` (no tower has one yet: nothing is in config.json).
module.exports = ({ test, assert, game, rerun }) => {
    let built = null;
    const office = () => {
        if (!built) {
            const run = rerun('tools/generate_houses.py', '--office');
            assert.strictEqual(run.status, 0, run.stderr);
            built = JSON.parse(run.stdout);
        }
        return built;
    };
    const tiles = (room, layer) => (room.layers.find((l) => l.name === layer) || { tiles: {} }).tiles;

    test('office: the layout fits the lobby\'s LW x LH floor, and every desk has one chair in front of it (#463)', () => {
        const { layout, size: [LW, LH] } = office();
        assert.strictEqual(layout.wall.length, LW);
        assert.strictEqual(layout.floor.length, LH);
        for (const row of layout.floor) assert.strictEqual(row.length, LW, row);
        const at = (c, r) => (layout.floor[r] || '')[c];
        let desks = 0;
        layout.floor.forEach((row, r) => [...row].forEach((ch, c) => {
            if (ch === 'D') {
                desks++;
                // the chair faces up at its desk: the cell below, and no other chair touching the desk
                assert.strictEqual(at(c, r + 1), 'c', `the desk at ${c},${r} has no chair in front of it`);
                const others = [[c - 1, r], [c + 1, r], [c, r - 1]].filter(([x, y]) => at(x, y) === 'c');
                assert.deepStrictEqual(others, [], `the desk at ${c},${r} has another chair beside it`);
            } else if (ch === 'c') {
                assert.strictEqual(at(c, r - 1), 'D', `the chair at ${c},${r} has no desk in front of it`);
                // got on by a straight step from a free cell beside or below it
                assert.ok([[c - 1, r], [c + 1, r], [c, r + 1]].some(([x, y]) => at(x, y) === '.'), `the chair at ${c},${r} cannot be got on`);
            } else {
                assert.ok('.P'.includes(ch), `${ch} at ${c},${r}`);
            }
        }));
        assert.ok(desks >= 6, 'an office of a few desks');
    });

    test('office: build_office lays a desk and its chair on every D and c, and the lift is the only way out (#463)', () => {
        const { tilePalette: pal, room, arrive, lobby, layout, origin: [LX, LY] } = office();
        const things = tiles(room, 'Collidables');
        layout.floor.forEach((row, r) => [...row].forEach((ch, c) => {
            const want = { D: 'office-desk-computer_0_0', c: 'office-chair_0_0', P: 'lobby-plant_0_0' }[ch];
            assert.strictEqual(pal[things[`${LX + c},${LY + r}`]], want, `${ch} at ${c},${r}`);
        }));
        // the computer is the desk sprite itself: nothing else stands on a desk
        assert.ok(!Object.values(tiles(room, 'Tops')).length);
        // the lift on the back wall: both its doors lead down to the lobby, and you arrive on the floor in front
        const lift = layout.lift;
        assert.strictEqual(pal[things[`${LX + lift},${LY - 2}`]], 'lobby-lift_0_0');
        assert.deepStrictEqual(room.transporters.map((t) => [t.gridX, t.gridY, t.targetRoom]),
            [[LX + lift, LY - 1, lobby], [LX + lift + 1, LY - 1, lobby]]);
        assert.ok(room.transporters.every((t) => t.hidden));
        assert.deepStrictEqual(arrive, [LX + lift, LY]);
        assert.ok(!(`${LX + lift},${LY - 1}` in tiles(room, 'Colliders')), 'the lift\'s doors are walked onto');
        // no doorway mat: nothing below the floor
        assert.ok(!Object.values(tiles(room, 'Over Floor')).some((i) => pal[i] === 'lobby-mat_0_0'));
        const laid = Object.entries(tiles(room, 'Floor')).filter(([, i]) => pal[i].startsWith('lobby-floor')).map(([xy]) => xy.split(',').map(Number));
        assert.strictEqual(laid.length, layout.wall.length * layout.floor.length);
        assert.ok(laid.every(([x, y]) => y >= LY && y < LY + layout.floor.length && x >= LX && x < LX + layout.wall.length), 'floor laid outside the office');
        assert.strictEqual(room.interior, true);
        assert.strictEqual(room.shopEnabled, false);
        // every chair is a seat facing its desk
        const rule = game('Seats').RULES.find((s) => s.pattern.test('office-chair_0_0'));
        assert.strictEqual(rule.kind, 'chair');
        assert.strictEqual(rule.pose.face, 'up');
    });
};
