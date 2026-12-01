// Tokyo Tower in Shiba Park's plaza (#504, docs/tokyo-redesign.md): one sprite from the `tokyo-tower` prefab,
// stamped once at Park (8,17), with a garden bed behind it so nobody stands hidden in the plaza; Marunouchi's
// road and the station forecourt clear of it; Tokyo Station where it was.
module.exports = ({ test, assert, fs, path, GV2, worldWith }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const CELL = 64, AT = [8, 17];
    const layer = (room, name) => cfg.rooms[room].layers.find((l) => l.name === name).tiles;
    const solid = (room) => new Set(Object.keys(layer(room, 'Colliders')));

    test('Tokyo Tower: one tower, standing in Shiba Park\'s plaza, and none left on Marunouchi\'s road (#504)', () => {
        const slot = cfg.tilePalette.indexOf('tokyo-tower_0_0');
        const placed = [];
        for (const [name, room] of Object.entries(cfg.rooms)) {
            for (const l of room.layers || []) {
                for (const [xy, t] of Object.entries(l.tiles || {})) if (t === slot) placed.push(`${name} ${l.name} ${xy}`);
            }
        }
        assert.deepStrictEqual(placed, [`Park Collidables ${AT.join(',')}`]);
        // the old site's leg colliders are lifted: Palace's road and Park's copy of the feet
        const palace = solid('Palace'), park = solid('Park');
        const LEGS = [[9, 18], [10, 18], [11, 18], [12, 18], [13, 18], [14, 18], [8, 19], [9, 19], [14, 19], [15, 19], [8, 20], [15, 20]];
        for (const [x, y] of LEGS) {
            assert.ok(!palace.has(`${x},${y}`), `Palace ${x},${y} is still solid`);
            assert.ok(!park.has(`${x},${y - 18}`), `Park ${x},${y - 18} is still solid`);
        }
        // the prefab's colliders: the waist over the legs and the feet, the cells between the legs open
        const prefab = JSON.parse(fs.readFileSync(path.join(GV2, 'tiled', 'prefabs', 'tokyo-tower.tmj'), 'utf8'));
        assert.deepStrictEqual([prefab.width, prefab.height], [8, 15]);
        const want = [...[9, 10, 13, 14].map((x) => `${x},29`), '8,30', '9,30', '14,30', '15,30', '8,31', '15,31'];
        for (const xy of want) assert.ok(park.has(xy), `Park ${xy} is not solid`);
        // but for the waist's two middle cells: the tower's door into Foot Town (#500)
        for (const x of [11, 12]) {
            assert.ok(!park.has(`${x},29`), `Park ${x},29, the door, is solid`);
            assert.ok(cfg.rooms.Park.transporters.some((t) => t.gridX === x && t.gridY === 29 && t.targetRoom === 'ShopPark_11_29'), `Park ${x},29 is no door`);
        }
        for (const xy of ['10,30', '11,30', '12,30', '13,30', '9,31', '10,31', '11,31', '12,31', '13,31', '14,31']) {
            assert.ok(!park.has(xy), `Park ${xy}, between the legs, is solid`);
        }
    });

    test('Tokyo Tower: nobody stands hidden behind it but on the path from the Devhouse lot (#504)', () => {
        // Occlusion's own rule: a character is hidden when more than HIDDEN of its sample points are under
        // the art (at the art's alpha); the tower is drawn over everyone north of its feet
        const Occlusion = worldWith(true).run('Occlusion');
        const xs = Occlusion.SAMPLE_X, ys = Occlusion.SAMPLE_Y, HIDDEN = Occlusion.HIDDEN;
        const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'tokyo-tower_0_0.png')));
        const opaque = (px, py) => px >= 0 && py >= 0 && px < im.width && py < im.height && im.data[(py * im.width + px) * 4 + 3] > 127;
        const park = solid('Park'), hidden = [];
        for (let cy = 0; cy < 15; cy++) {
            for (let cx = 0; cx < 8; cx++) {
                let n = 0;
                for (const dy of ys) for (const dx of xs) if (opaque(cx * CELL + CELL / 2 + dx, cy * CELL + CELL / 2 + dy)) n++;
                const x = AT[0] + cx, y = AT[1] + cy;
                if (n / (xs.length * ys.length) > HIDDEN && !park.has(`${x},${y}`)) hidden.push(`${x},${y}`);
            }
        }
        // the one-cell path and its mouth, and the two cells beside it: the tower fades there (docs/occlusion.md);
        // and the two leaves of its door (#500), stood on only for the instant they take you in
        assert.deepStrictEqual(hidden.sort(), ['11,19', '11,20', '11,22', '11,29', '12,19', '12,20', '12,21', '12,22', '12,29']);
    });

    test.slow('Tokyo Tower: the plaza walk goes round the bed and the feet, and under the legs, stitched and not (#504)', () => {
        const cells = ['12,22', '9,24', '14,24', '7,30', '7,32', '16,30', '16,32', '12,32',
            '10,30', '11,30', '12,30', '13,30', '9,31', '10,31', '11,31', '12,31', '13,31', '14,31'];
        for (const stitch of [true, false]) {
            const world = worldWith(stitch).world;
            const reach = new Set(world.reachByRoom(world.survey(null, { npcs: false }).reach).Park);
            assert.deepStrictEqual(cells.filter((xy) => !reach.has(xy)), [], stitch ? 'stitched' : 'not stitched');
        }
    });

    test('Tokyo Tower: Park is Shiba Park, the tower is its spot, and Tokyo Station stays in Marunouchi (#504)', () => {
        assert.strictEqual(cfg.rooms.Park.name, 'Shiba Park');
        assert.strictEqual(cfg.districts.Park[0].name, 'Shiba Park');
        assert.ok(cfg.districts.Park[0].spots.includes('Tokyo Tower'));
        assert.ok(!cfg.districts.Palace[0].spots.includes('Tokyo Tower'));
        assert.strictEqual(cfg.stations.TokyoStation.town, 'Palace');
        const door = cfg.rooms.Palace.transporters.find((t) => t.gridX === 27 && t.gridY === 9);
        assert.ok(door && door.targetRoom === 'TokyoStation', 'Palace (27,9) is Tokyo Station\'s door');
        assert.strictEqual(layer('Palace', 'Collidables')['7,2'], cfg.tilePalette.indexOf('tokyo-station_0_0'));
    });
};
