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

    test('terrain: a cell\'s piece names its open sides and its inner corners - forty-seven roles, nine drawn and thirty-eight composed', () => {
        const t = py('import terrain, json; print(json.dumps({"role": terrain.ROLE, "roles": terrain.ROLES, "drawn": terrain.DRAWN, "composed": terrain.COMPOSED, "chunky": terrain.CHUNKY_ROLES, "thin": terrain.THIN, "water": terrain.WATER}))');
        assert.deepStrictEqual(t.role, ROLE);
        assert.deepStrictEqual([t.roles.length, new Set(t.roles).size, t.drawn.length, t.composed.length, t.chunky.length], [47, 47, 9, 38, 31]);
        assert.deepStrictEqual([...t.drawn, ...t.composed].sort(), [...t.roles].sort());
        // an inner corner is named after its base: a centre's alone, an edge's or a corner's after it; a strip, an end, a single has none
        for (const r of ['inner-nw', 'inner-nw-ne-sw-se', 'edge-n-inner-sw-se', 'corner-nw-inner-se']) assert.ok(t.roles.includes(r), r);
        assert.ok(!t.roles.some((r) => /^(strip|end|single).*inner/.test(r)) && !t.roles.includes('edge-n-inner-nw'));
        // a plus, a one-cell path with a bend, a lone cell; and a path that runs on off the edge
        const shapes = py(`import terrain, json
plus = [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)]
ell = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
out = {'plus': terrain.pieces(plus), 'ell': terrain.pieces(ell), 'one': terrain.pieces([(5, 5)]),
       'seam': terrain.pieces([(0, 0), (0, 1), (1, 0), (1, 1)], joined=[(-1, 0), (-1, 1)])}
print(json.dumps({k: {f'{x},{y}': r for (x, y), r in v.items()} for k, v in out.items()}))`);
        assert.deepStrictEqual(shapes.plus, { '1,0': 'end-n', '0,1': 'end-w', '1,1': 'inner-nw-ne-sw-se', '2,1': 'end-e', '1,2': 'end-s' });
        assert.deepStrictEqual(shapes.ell, { '0,0': 'end-w', '1,0': 'strip-h', '2,0': 'corner-ne-inner-sw', '2,1': 'strip-v', '2,2': 'end-s' });
        assert.deepStrictEqual(shapes.one, { '5,5': 'single' });
        assert.deepStrictEqual(shapes.seam, { '0,0': 'edge-n', '0,1': 'edge-s', '1,0': 'corner-ne', '1,1': 'corner-se' }, 'no rim on the side it runs on over');
    });

    test.slow('terrain: each composed piece is four quarters of its family\'s drawn pieces - an inner corner the two edges mitred - nothing drawn or mixed', () => {
        const t = py('import terrain, json; print(json.dumps({"thin": terrain.THIN, "chunky": terrain.CHUNKY, "roles": terrain.COMPOSED, "chunkyRoles": terrain.CHUNKY_ROLES, "q": {r: terrain.quadrants(r) for r in terrain.COMPOSED}}))');
        assert.ok(t.thin.includes('dirt-snow') && t.thin.length >= 30);
        const cache = {};
        const pixels = (key) => cache[key] || (cache[key] = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`))));
        const Q = { nw: [0, 0], ne: [32, 0], sw: [0, 32], se: [32, 32] };
        let made = 0;
        for (const fam of [...t.thin, ...t.chunky]) for (const role of (t.thin.includes(fam) ? t.roles : t.chunkyRoles)) {
            const key = `${fam}-autotile_${role}`, quarters = t.q[role];
            // a family drawn ahead of its town is not registered yet: its composed pieces come when it is
            if (!cfg.spriteMetadata[`${fam}-autotile_center`]) { assert.ok(!fs.existsSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)), `${key} is drawn for an unregistered family`); continue; }
            const got = pixels(key); made++;
            assert.deepStrictEqual([got.width, got.height], [64, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], cfg.spriteMetadata[`${fam}-autotile_center`], `${key}: spriteMetadata`);
            for (const [q, drawn] of Object.entries(quarters)) {
                const [qx, qy] = Q[q];
                // an inner corner: nearer the corner's row than its column is the side edge's pixel, else the top or bottom edge's
                const v = pixels(`${fam}-autotile_edge-${q[0]}`), h = pixels(`${fam}-autotile_edge-${q[1]}`), whole = drawn === 'inner' ? null : pixels(`${fam}-autotile_${drawn}`);
                const centre = pixels(`${fam}-autotile_center`), rocky = t.chunky.includes(fam) && drawn === 'inner';
                let fromSide = 0;
                for (let j = 0; j < 32; j++) for (let i = 0; i < 32; i++) {
                    const a = ((qy + j) * 64 + qx + i) * 4, px = got.data.readUInt32BE(a);
                    if (rocky) {
                        // a rock rim's inner corner is no mitre: each pixel is the side bank's or open water
                        if (px !== h.data.readUInt32BE(a) && px !== centre.data.readUInt32BE(a)) assert.fail(`${key}: its ${q} quarter has a pixel of neither the side bank nor the water at (${qx + i}, ${qy + j})`);
                        if (px !== centre.data.readUInt32BE(a)) fromSide++;
                        continue;
                    }
                    const src = whole || ((q[0] === 'n' ? j : 31 - j) < (q[1] === 'w' ? i : 31 - i) ? h : v);
                    if (px !== src.data.readUInt32BE(a)) assert.fail(`${key}: its ${q} quarter is not ${drawn === 'inner' ? 'the two edges mitred' : drawn + "'s"} at (${qx + i}, ${qy + j})`);
                }
                if (rocky) assert.ok(fromSide > 100, `${key}: no bank in its ${q} quarter`);
            }
        }
        assert.ok(made >= 18 * 38 + 2 * 31, `${made} composed pieces`);
        // a strip has a rim on both of its open sides: its top half is edge-n's and its bottom half edge-s's
        assert.deepStrictEqual(t.q['strip-h'], { nw: 'edge-n', ne: 'edge-n', sw: 'edge-s', se: 'edge-s' });
        assert.deepStrictEqual(t.q['end-s'], { nw: 'edge-w', ne: 'edge-e', sw: 'corner-sw', se: 'corner-se' });
        assert.deepStrictEqual(t.q['edge-n-inner-sw'], { nw: 'edge-n', ne: 'edge-n', sw: 'inner', se: 'center' });
        // a notch shows the open ground: the inner corner's own corner pixel is not the centre's
        const notch = pixels('dirt-snow-autotile_inner-nw'), centre = pixels('dirt-snow-autotile_center');
        assert.notStrictEqual(notch.data.readUInt32BE(0), centre.data.readUInt32BE(0));
        assert.ok(notch.data.subarray(32 * 64 * 4).equals(centre.data.subarray(32 * 64 * 4)), 'its south half is the centre');
        // the pond families' rock rim does not quarter: water has no strip or end, and painting it thin is an error
        for (const fam of ['ice-pond', 'pond']) assert.ok(!t.thin.includes(fam) && !fs.existsSync(path.join(GV2, 'assets', 'sprites', `${fam}-autotile_strip-h.png`)) && fs.existsSync(path.join(GV2, 'assets', 'sprites', `${fam}-autotile_inner-nw.png`)));
        const thin = spawnSync('python3', ['-c', 'import roomgen as rg\nrg.load_config()\nb = rg.Builder(20, 15)\nb.paint("ice-pond", [(3, 3), (4, 3)])\nb.finish()'], { cwd: GV2, encoding: 'utf8', env: { ...process.env, PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(thin.status !== 0 && /ice-pond at \(3, 3\) needs the piece end-w: its rim does not compose/.test(thin.stderr), thin.stderr);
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
                    if (name(t).startsWith(`${fam}-autotile_`)) out.set(`${x + ox},${y}`, name(t).split('-autotile_')[1]);
                    if (fam === 'dirt-snow' && /^road-path-snow_3_/.test(name(t))) out.set(`${x + ox},${y}`, null);     // joined, no piece
                }
            }
            return out;
        };
        const east = at.Asahikawa + width.Asahikawa, T = require(path.join(GV2, 'studio', 'terrain.js'));
        let checked = 0;
        for (const fam of ['dirt-snow', 'gravel-snow', 'ice-pond']) {
            const got = cells(fam);
            for (const [xy, role] of got) {
                if (role === null) continue;
                const [x, y] = xy.split(',').map(Number);
                // Asahikawa's river runs on off the city's east edge; the gravel's two ends are rounded
                const off = (nx) => nx >= east && fam === 'ice-pond';
                assert.strictEqual(role, T.piece(x, y, (nx, ny) => got.has(`${nx},${ny}`) || off(nx)), `${fam} at city ${xy}`);
                checked++;
            }
        }
        assert.ok(checked > 500, `${checked} cells`);
        // the one-cell track to Route 12's pond: two strips and a rounded end
        assert.deepStrictEqual(['14,22', '14,23', '14,24'].map((xy) => name(layer('Route12', 'Floor')[xy])), ['dirt-snow-autotile_strip-v', 'dirt-snow-autotile_strip-v', 'dirt-snow-autotile_end-s']);
        assert.strictEqual(name(layer('Route12', 'Floor')['14,21']), 'dirt-snow-autotile_inner-sw-se', 'the top stretch opens onto the track, a notch either side of its mouth');
        // every bend of the path turns its rim round a notch
        assert.deepStrictEqual(['8,21', '20,21', '21,28', '7,31'].map((xy) => name(layer('Route12', 'Floor')[xy]).split('-autotile_')[1]), ['inner-se', 'inner-sw', 'inner-ne', 'inner-nw']);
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

    test('terrain: every family of pieces on disk is classed - composes, does not, or is a fill - and has what its class needs', () => {
        const t = py('import terrain, json; print(json.dumps({"thin": terrain.THIN, "chunky": terrain.CHUNKY, "fill": terrain.FILL, "drawn": terrain.DRAWN, "composed": terrain.COMPOSED, "chunkyRoles": terrain.CHUNKY_ROLES}))');
        const files = fs.readdirSync(path.join(GV2, 'assets', 'sprites'));
        const fams = [...new Set(files.map((f) => (/^(.+?)-autotile_.+\.png$/.exec(f) || [])[1]).filter(Boolean))].sort();
        assert.deepStrictEqual([...t.thin, ...t.chunky, ...t.fill].sort(), fams, 'a family is unclassed, or classed twice: tools/terrain.py');
        const has = (fam, role) => files.includes(`${fam}-autotile_${role}.png`);
        for (const fam of [...t.thin, ...t.chunky]) for (const role of t.drawn) assert.ok(has(fam, role), `${fam} has no ${role}`);
        for (const fam of t.thin) {
            const registered = !!cfg.spriteMetadata[`${fam}-autotile_center`];
            for (const role of t.composed) assert.strictEqual(has(fam, role), registered, `${fam} ${role}`);
        }
        for (const fam of t.chunky) for (const role of t.composed) assert.strictEqual(has(fam, role), t.chunkyRoles.includes(role), `${fam} ${role}`);
        for (const fam of t.fill) for (const role of t.composed) assert.ok(!has(fam, role), `${fam} ${role}`);
        // nothing on disk that is not a role
        for (const f of files) { const m = /^(.+?)-autotile_(.+)\.png$/.exec(f); if (m && !t.fill.includes(m[1])) assert.ok(t.drawn.includes(m[2]) || t.composed.includes(m[2]), `${f} is no role`); }
    });

    test('terrain: a painted road works out its kerbs, lane lines, corners and the bare box where roads cross', () => {
        const out = py(`import terrain, json
from roomgen import rect
cross = rect(0, 3, 8, 5) + rect(3, 0, 5, 8)              # two three-cell roads crossing
tee = rect(0, 0, 8, 2) + rect(3, 3, 5, 6)                # one coming up into another
capped = rect(0, 0, 4, 2)                                # a road that ends at both ends
runs_on = terrain.road_pieces(rect(0, 0, 4, 2), joined=[(x, y) for x in (-1, 5) for y in range(3)])
half = terrain.road_pieces(rect(0, 0, 1, 5), joined=[(-1, y) for y in range(6)])   # the other column is the next district's
f = lambda d: {f'{x},{y}': v for (x, y), v in d.items()}
print(json.dumps({'cross': f(terrain.road_pieces(cross)), 'tee': f(terrain.road_pieces(tee)), 'capped': f(terrain.road_pieces(capped)), 'runs_on': f(runs_on), 'half': f(half)}))`);
        // the crossing: its nine cells are bare, the lane lines stop at it
        for (let y = 3; y <= 5; y++) for (let x = 3; x <= 5; x++) assert.strictEqual(out.cross[`${x},${y}`], 'plain', `${x},${y}`);
        assert.deepStrictEqual([out.cross['1,4'], out.cross['7,4'], out.cross['4,1'], out.cross['4,7']], ['div-horizontal', 'div-horizontal', 'div-vertical', 'div-vertical']);
        assert.deepStrictEqual([out.cross['1,3'], out.cross['1,5'], out.cross['3,1'], out.cross['5,1']], ['edge-top', 'edge-bottom', 'edge-left', 'edge-right']);
        // the T: the far side keeps its kerb, the rest of the box is bare
        assert.deepStrictEqual(['3,0', '4,0', '5,0'].map((xy) => out.tee[xy]), ['edge-top', 'edge-top', 'edge-top']);
        assert.deepStrictEqual(['3,1', '4,1', '5,1', '3,2', '4,2', '5,2'].map((xy) => out.tee[xy]), Array(6).fill('plain'));
        assert.deepStrictEqual([out.tee['1,1'], out.tee['4,4']], ['div-horizontal', 'div-vertical']);
        // a road that ends is capped with two corners and a kerb; one that runs on is not
        assert.deepStrictEqual(['0,0', '0,1', '0,2', '4,0', '4,1', '4,2'].map((xy) => out.capped[xy]), ['corner-nw', 'edge-left', 'corner-sw', 'corner-ne', 'edge-right', 'corner-se']);
        assert.deepStrictEqual(['0,0', '0,1', '0,2', '4,1'].map((xy) => out.runs_on[xy]), ['edge-top', 'div-horizontal', 'edge-bottom', 'div-horizontal']);
        // a road half in the next district: this side's inner column is its lane line
        assert.deepStrictEqual([out.half['0,2'], out.half['1,2']], ['div-vertical', 'edge-right']);
        const thin = spawnSync('python3', ['-c', 'import terrain\nterrain.road_pieces([(0, 0), (1, 0), (2, 0)])'], { cwd: path.join(GV2, 'tools'), encoding: 'utf8' });
        assert.ok(thin.status !== 0 && /one cell wide/.test(thin.stderr));
        // Sapporo's streets and Route 12's stub are painted: every road tile there is the rule's, but the tram street's
        for (const g of ['generate_sapporo', 'generate_route12']) assert.ok(/b\.paint\('road'/.test(fs.readFileSync(path.join(GV2, 'tools', `${g}.py`), 'utf8')), g);
        const floor = layer('Sapporo', 'Floor');
        assert.deepStrictEqual(['14,20', '15,20', '16,20', '44,20', '45,20', '46,20'].map((xy) => name(floor[xy])), Array(6).fill('road-edge-top_0_0'), 'the far side of a T keeps its kerb');
        assert.deepStrictEqual(['14,21', '30,20', '31,21', '31,32', '15,33'].map((xy) => name(floor[xy])), Array(5).fill('road-plain_0_0'));
        assert.deepStrictEqual(['20,21', '31,26', '55,32'].map((xy) => name(floor[xy])), ['road-div-horizontal_0_0', 'road-div-vertical_0_0', 'road-div-horizontal_0_0']);
    });

    test('terrain: the Studio\'s rule (studio/terrain.js) gives the same piece as the generators\' (tools/terrain.py) on every shape tried', () => {
        const T = require(path.join(GV2, 'studio', 'terrain.js'));
        const t = py('import terrain, json; print(json.dumps({"role": terrain.ROLE, "road": terrain.ROAD, "thin": terrain.THIN_ROLES, "water": terrain.WATER, "roles": terrain.ROLES}))');
        assert.deepStrictEqual([T.ROLE, T.ROAD, T.THIN_ROLES, T.WATER], [t.role, t.road, t.thin, t.water]);
        for (const r of t.roles) { const [base, inner] = T.split(r); assert.strictEqual(inner.length ? (base === 'center' ? '' : base + '-') + 'inner-' + inner.join('-') : base, r); }
        // forty seeded blobs on a 9x9 board, as a ground and (where no cell is one wide) as a road, with a joined column
        let seed = 7;
        const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x80000000;
        const shapes = [];
        for (let n = 0; n < 40; n++) {
            const cells = new Set();
            for (let k = 0; k < 4; k++) { const x0 = Math.floor(rnd() * 6), y0 = Math.floor(rnd() * 6), w = 2 + Math.floor(rnd() * 3), h = 2 + Math.floor(rnd() * 3); for (let y = y0; y < Math.min(9, y0 + h); y++) for (let x = x0; x < Math.min(9, x0 + w); x++) cells.add(`${x},${y}`); }
            if (n % 2) for (let k = 0; k < 5; k++) cells.add(`${Math.floor(rnd() * 9)},${Math.floor(rnd() * 9)}`);      // odd ones get strays: thin shapes
            shapes.push([...cells].map((c) => c.split(',').map(Number)));
        }
        const joined = [0, 1, 2, 3, 4, 5, 6, 7, 8].map((y) => [-1, y]);
        const want = py(`import terrain, json
shapes = json.loads(${JSON.stringify(JSON.stringify(shapes))})
joined = [tuple(c) for c in json.loads(${JSON.stringify(JSON.stringify(joined))})]
out = []
for cells in shapes:
    cells = [tuple(c) for c in cells]
    try: road = {f'{x},{y}': v for (x, y), v in terrain.road_pieces(cells, joined).items()}
    except ValueError: road = None
    out.append({'ground': {f'{x},{y}': v for (x, y), v in terrain.pieces(cells, joined).items()}, 'road': road})
print(json.dumps(out))`);
        let notched = 0;
        shapes.forEach((cells, i) => {
            const set = new Set(cells.map((c) => c.join())), isJoined = (x, y) => x === -1 && y >= 0 && y < 9;
            const has = (x, y) => set.has(`${x},${y}`);
            const ground = Object.fromEntries(cells.map(([x, y]) => [`${x},${y}`, T.piece(x, y, (nx, ny) => has(nx, ny) || isJoined(nx, ny))]));
            if (Object.values(ground).some((r) => r.includes('inner'))) notched++;
            assert.deepStrictEqual(ground, want[i].ground, `shape ${i}: the ground`);
            const road = cells.map(([x, y]) => [`${x},${y}`, T.roadPiece(x, y, has, isJoined)]);
            if (want[i].road === null) assert.ok(road.some(([, r]) => r === null), `shape ${i}: python refused a one-cell road and the Studio did not`);
            else assert.deepStrictEqual(Object.fromEntries(road), want[i].road, `shape ${i}: the road`);
        });
        assert.ok(want.some((w) => w.road === null) && want.some((w) => w.road), 'both kinds of shape were tried');
        assert.ok(notched >= 20, `${notched} shapes had an inner corner`);
        // what can be painted is read off the sprites there are
        const palette = T.palette(Object.keys(cfg.spriteMetadata));
        assert.deepStrictEqual([palette.road, palette['dirt-snow'], palette['ice-pond'], palette.pond, palette['flowering-grass'], palette['office-void']], ['road', 'thin', 'chunky', 'chunky', undefined, undefined]);
        assert.deepStrictEqual([T.of('dirt-snow-autotile_end-s'), T.of('road-edge-top_0_0'), T.of('road-path-snow_2_1'), T.of('train-track_0_0')], ['dirt-snow', 'road', null, null]);
        assert.deepStrictEqual([T.openOf('dirt-snow-autotile_end-s'), T.openOf('road-corner-ne_0_0'), T.openOf('road-plain_0_0'), T.openOf('dirt-snow-autotile_edge-n-inner-sw'), T.openOf('snow-path-autotile_inner-nw-se')], ['esw', 'ne', '', 'n', '']);
    });

    test('terrain: the Studio\'s brush paints a map - pieces worked out round it, the room\'s ground left rimless, seams and joins kept, thin water refused', () => {
        const Edit = require(path.join(GV2, 'studio', 'edit.js'));
        const text = fs.readFileSync(path.join(GV2, 'tiled', 'route12.tmj'), 'utf8');
        const fresh = () => Edit.parse(text);
        const k = (doc, x, y) => Edit.terrainAt(doc, x, y).key;
        const solid = (doc) => Edit.solidCells(doc);
        // a track round the pond's west side, off the end of the one that is there
        let doc = fresh();
        Edit.paint(doc, 'dirt-snow', [[13, 24], [12, 24], [11, 24], [11, 25], [11, 26]], 'thin');
        assert.deepStrictEqual([[14, 24], [13, 24], [11, 24], [11, 25], [11, 26], [14, 23]].map(([x, y]) => k(doc, x, y)),
            ['dirt-snow-autotile_corner-se-inner-nw', 'dirt-snow-autotile_strip-h', 'dirt-snow-autotile_corner-nw-inner-se', 'dirt-snow-autotile_strip-v', 'dirt-snow-autotile_end-s', 'dirt-snow-autotile_strip-v']);
        // the snow beside it has no rim, and nothing else on the map moved
        assert.deepStrictEqual([[12, 23], [10, 25], [12, 25]].map(([x, y]) => k(doc, x, y)), Array(3).fill('snow-autotile_center'));
        const before = fresh();
        let changed = 0;
        for (let y = 0; y < doc.height; y++) for (let x = 0; x < doc.width; x++) if (k(doc, x, y) !== k(before, x, y)) changed++;
        assert.strictEqual(changed, 6, 'the five painted cells and the old end they join');
        // painting the room's ground rubs a path out, and what is left closes its ends
        doc = fresh();
        Edit.paint(doc, 'snow', [[14, 23]], 'thin');
        assert.deepStrictEqual([[14, 22], [14, 23], [14, 24]].map(([x, y]) => k(doc, x, y)), ['dirt-snow-autotile_end-s', 'snow-autotile_center', 'dirt-snow-autotile_single']);
        // a cell that was not painted keeps the side it had closed over the seam and against the road's last cells
        doc = fresh();
        Edit.paint(doc, 'dirt-snow', [[26, 27], [6, 30]], 'thin');
        assert.deepStrictEqual([k(doc, 27, 28), k(doc, 27, 29)], ['dirt-snow-autotile_edge-n', 'dirt-snow-autotile_edge-s'], 'the path still runs on over the east seam');
        assert.deepStrictEqual([k(doc, 6, 31), k(doc, 6, 32), k(doc, 6, 33)], ['dirt-snow-autotile_inner-nw', 'dirt-snow-autotile_center', 'dirt-snow-autotile_edge-s'], 'and from under the road\'s end');
        assert.deepStrictEqual([k(doc, 26, 28), k(doc, 26, 27), k(doc, 6, 30)], ['dirt-snow-autotile_inner-nw-ne', 'dirt-snow-autotile_end-n', 'dirt-snow-autotile_corner-nw'], 'a stub off the path gets a notch either side of its mouth');
        // water is solid; land over water opens it; water one cell wide is refused and nothing is half done by the caller's undo
        doc = fresh();
        assert.ok(!solid(doc).has('14,29'));
        Edit.paint(doc, 'ice-pond', [[13, 29], [14, 29], [15, 29]], 'chunky');
        assert.deepStrictEqual([k(doc, 13, 28), k(doc, 14, 29), k(doc, 15, 29)], ['ice-pond-autotile_edge-w', 'ice-pond-autotile_edge-s', 'ice-pond-autotile_corner-se']);
        assert.ok(solid(doc).has('14,29'));
        Edit.paint(doc, 'snow', [[13, 29], [14, 29], [15, 29]], 'thin');
        assert.ok(!solid(doc).has('14,29') && k(doc, 14, 29) === 'snow-autotile_center' && k(doc, 14, 28) === 'ice-pond-autotile_edge-s');
        assert.throws(() => Edit.paint(fresh(), 'ice-pond', [[3, 12]], 'chunky'), /ice-pond at \(3, 12\) would need the piece single/);
        // a road: kerbs and corners on a 2x3 block, a lane line once it is three across, and one cell wide is refused
        doc = fresh();
        Edit.paint(doc, 'road', [[10, 9], [11, 9], [12, 9], [13, 9], [10, 10], [11, 10], [12, 10], [13, 10], [10, 11], [11, 11], [12, 11], [13, 11]], 'road');
        assert.deepStrictEqual([[10, 9], [11, 9], [13, 9], [10, 10], [11, 10], [12, 10], [13, 10], [11, 11], [13, 11]].map(([x, y]) => k(doc, x, y).replace(/^road-|_0_0$/g, '')),
            ['corner-nw', 'edge-top', 'corner-ne', 'edge-left', 'div-horizontal', 'div-horizontal', 'edge-right', 'edge-bottom', 'corner-se']);
        assert.throws(() => Edit.paint(fresh(), 'road', [[10, 9], [11, 9]], 'road'), /one cell wide/);
        // an untouched map still saves byte for byte, and a painted one only gains the tiles it now uses
        assert.strictEqual(Edit.stringify(fresh(), 1), text);
        assert.ok(doc.tilesets[0].tiles.some((tile) => /road-corner-nw_0_0\.png$/.test(tile.image)));
        // the Studio page loads the rule before the edit module, and offers the tool
        const html = fs.readFileSync(path.join(GV2, 'studio', 'index.html'), 'utf8'), studio = fs.readFileSync(path.join(GV2, 'studio', 'studio.js'), 'utf8');
        assert.ok(html.indexOf("'terrain.js'") > 0 && html.indexOf("'terrain.js'") < html.indexOf("'edit.js'"));
        assert.ok(studio.includes("['terrain', 'Terrain']") && studio.includes('Edit.paint(docOf(paint.room), paint.brush.name, cells, paint.brush.kind)'));
    });
};
