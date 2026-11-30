// Painted terrain (tools/terrain.py): a generator says which cells are a terrain and the piece on every
// cell is worked out from its neighbours - edges, corners, the strip of a one-cell path, its rounded end.
// The seven pieces no family draws are composed a quarter at a time by tools/make_terrain_tiles.py.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const png = require(path.join(GV2, 'tools', 'png'));
    const py = (code) => {
        const run = spawnSync('python3', ['-c', code], { cwd: path.join(GV2, 'tools'), encoding: 'utf8' });
        assert.strictEqual(run.status, 0, run.stderr);
        return JSON.parse(run.stdout);
    };
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (room, n) => ((cfg.rooms[room].layers || []).find((l) => l.name === n) || {}).tiles || {};
    const SIDES = [['n', 0, -1], ['e', 1, 0], ['s', 0, 1], ['w', -1, 0]];
    const ROLE = { '': 'center', n: 'edge-n', e: 'edge-e', s: 'edge-s', w: 'edge-w', nw: 'corner-nw', ne: 'corner-ne', sw: 'corner-sw', es: 'corner-se',
        ns: 'strip-h', ew: 'strip-v', nes: 'end-e', nsw: 'end-w', new: 'end-n', esw: 'end-s', nesw: 'single' };

    test('terrain: a cell\'s piece names its open sides - sixteen roles, nine drawn and seven composed', () => {
        const t = py('import terrain, json; print(json.dumps({"role": terrain.ROLE, "drawn": terrain.DRAWN, "composed": terrain.COMPOSED, "thin": terrain.THIN, "water": terrain.WATER}))');
        assert.deepStrictEqual(t.role, ROLE);
        assert.deepStrictEqual([...t.drawn, ...t.composed].sort(), Object.values(ROLE).sort());
        assert.strictEqual(t.drawn.length, 9);
        // a plus, a one-cell path with a bend, a lone cell; and a path that runs on off the edge
        const shapes = py(`import terrain, json
plus = [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)]
ell = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
out = {'plus': terrain.pieces(plus), 'ell': terrain.pieces(ell), 'one': terrain.pieces([(5, 5)]),
       'seam': terrain.pieces([(0, 0), (0, 1), (1, 0), (1, 1)], joined=[(-1, 0), (-1, 1)])}
print(json.dumps({k: {f'{x},{y}': r for (x, y), r in v.items()} for k, v in out.items()}))`);
        assert.deepStrictEqual(shapes.plus, { '1,0': 'end-n', '0,1': 'end-w', '1,1': 'center', '2,1': 'end-e', '1,2': 'end-s' });
        assert.deepStrictEqual(shapes.ell, { '0,0': 'end-w', '1,0': 'strip-h', '2,0': 'corner-ne', '2,1': 'strip-v', '2,2': 'end-s' });
        assert.deepStrictEqual(shapes.one, { '5,5': 'single' });
        assert.deepStrictEqual(shapes.seam, { '0,0': 'edge-n', '0,1': 'edge-s', '1,0': 'corner-ne', '1,1': 'corner-se' }, 'no rim on the side it runs on over');
    });

    test('terrain: each composed piece is four quarters of its family\'s drawn pieces, nothing drawn or mixed', () => {
        const t = py('import terrain, json; print(json.dumps({"thin": terrain.THIN, "q": {r: terrain.quadrants(r) for r in terrain.COMPOSED}}))');
        assert.ok(t.thin.includes('dirt-snow'));
        const pixels = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
        const Q = { nw: [0, 0], ne: [32, 0], sw: [0, 32], se: [32, 32] };
        for (const fam of t.thin) for (const [role, quarters] of Object.entries(t.q)) {
            const key = `${fam}-autotile_${role}`, made = pixels(key);
            assert.deepStrictEqual([made.width, made.height], [64, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], cfg.spriteMetadata[`${fam}-autotile_center`], `${key}: spriteMetadata`);
            for (const [q, drawn] of Object.entries(quarters)) {
                const src = pixels(`${fam}-autotile_${drawn}`), [qx, qy] = Q[q];
                for (let y = qy; y < qy + 32; y++) {
                    const a = (y * 64 + qx) * 4;
                    assert.ok(made.data.subarray(a, a + 128).equals(src.data.subarray(a, a + 128)), `${key}: its ${q} quarter is not ${drawn}'s`);
                }
            }
        }
        // a strip has a rim on both of its open sides: its top half is edge-n's and its bottom half edge-s's
        assert.deepStrictEqual(t.q['strip-h'], { nw: 'edge-n', ne: 'edge-n', sw: 'edge-s', se: 'edge-s' });
        assert.deepStrictEqual(t.q['end-s'], { nw: 'edge-w', ne: 'edge-e', sw: 'corner-sw', se: 'corner-se' });
        // the pond families' rock rim does not compose: water has no thin pieces, and painting it thin is an error
        for (const fam of ['ice-pond', 'pond']) assert.ok(!t.thin.includes(fam) && !fs.existsSync(path.join(GV2, 'assets', 'sprites', `${fam}-autotile_strip-h.png`)));
        const thin = spawnSync('python3', ['-c', 'import roomgen as rg\nrg.load_config()\nb = rg.Builder(20, 15)\nb.paint("ice-pond", [(3, 3), (4, 3)])\nb.finish()'], { cwd: GV2, encoding: 'utf8', env: { ...process.env, PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(thin.status !== 0 && /ice-pond at \(3, 3\) needs the piece end-w/.test(thin.stderr), thin.stderr);
    });

    test('terrain: Hokkaido\'s paths, gravel and ice are painted - every piece is what its neighbours say, and no generator names one', () => {
        // across a seam the terrain runs on (the same family on the neighbour's edge cell), and Route 12's path runs
        // on from under the road's end
        const at = { Sapporo: 0, Route12: 56, Asahikawa: 84 }, width = { Sapporo: 56, Route12: 28, Asahikawa: 42 };
        const cells = (fam) => {
            const out = new Map();
            for (const [room, ox] of Object.entries(at)) for (const n of ['Floor', 'Water']) {
                for (const [xy, t] of Object.entries(layer(room, n))) {
                    const [x, y] = xy.split(',').map(Number);
                    if (name(t).startsWith(`${fam}-autotile_`)) out.set(`${x + ox},${y}`, name(t).split('_')[1]);
                    if (fam === 'dirt-snow' && /^road-path-snow_3_/.test(name(t))) out.set(`${x + ox},${y}`, null);     // joined, no piece
                }
            }
            return out;
        };
        const east = at.Asahikawa + width.Asahikawa;
        let checked = 0;
        for (const fam of ['dirt-snow', 'gravel-snow', 'ice-pond']) {
            const got = cells(fam);
            for (const [xy, role] of got) {
                if (role === null) continue;
                const [x, y] = xy.split(',').map(Number);
                // Asahikawa's river runs on off the city's east edge; the gravel's two ends are rounded
                const off = (nx) => nx >= east && fam === 'ice-pond';
                const open = SIDES.filter(([, dx, dy]) => !got.has(`${x + dx},${y + dy}`) && !off(x + dx)).map(([s]) => s).join('');
                assert.strictEqual(role, ROLE[open], `${fam} at city ${xy}`);
                checked++;
            }
        }
        assert.ok(checked > 500, `${checked} cells`);
        // the one-cell track to Route 12's pond: two strips and a rounded end
        assert.deepStrictEqual(['14,22', '14,23', '14,24'].map((xy) => name(layer('Route12', 'Floor')[xy])), ['dirt-snow-autotile_strip-v', 'dirt-snow-autotile_strip-v', 'dirt-snow-autotile_end-s']);
        assert.strictEqual(name(layer('Route12', 'Floor')['14,21']), 'dirt-snow-autotile_center', 'the top stretch opens onto the track');
        for (const g of ['generate_sapporo', 'generate_route12', 'generate_asahikawa']) {
            const src = fs.readFileSync(path.join(GV2, 'tools', `${g}.py`), 'utf8');
            assert.ok(!/(dirt-snow|gravel-snow|ice-pond)-autotile/.test(src), `${g}.py names a piece of a painted terrain`);
            assert.ok(/b\.paint\('gravel-snow'/.test(src), `${g}.py does not paint its gravel`);
        }
        // the river's cells under Asahibashi are a ford: water, not solid
        const solid = layer('Asahikawa', 'Colliders');
        for (const xy of ['20,18', '21,18']) assert.ok(name(layer('Asahikawa', 'Water')[xy]) === 'ice-pond-autotile_center' && !(xy in solid), xy);
        assert.ok('19,18' in solid && '22,18' in solid);
    });
};
