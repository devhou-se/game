// The Software Architect's diagram game, the rules (issue #490): src/ArchitectDiagram.js, and the rules
// the Career overlay plays it through (#491: plan, steps, frame, tap, progress, RULES). The overlay itself
// is in career.test.js.
module.exports = ({ test, assert, game }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));   // out of the vm's realm
    // a rand that walks a list of numbers in 0..1, round and round
    const seeded = (list) => { let i = 0; return () => list[i++ % list.length]; };
    // a small LCG, for many different shifts that are the same on every run
    const lcg = (seed) => { let s = seed >>> 0; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; };
    const A = () => game('ArchitectDiagram');
    const Career = () => game('Career');
    const LENS = [3, 4, 5, 6, 7, 8];
    const RANDS = () => [() => 0, () => 0.999999, () => 1, seeded([0.3, 0.7, 0.1]), seeded([0.95, 0.05, 0.5, 0.25])];
    // every generated ticket of the test rands and 200 LCG shifts a len, with its len
    let made = null;
    const generated = () => {
        if (made) return made;
        made = [];
        for (const len of LENS) {
            for (const rand of RANDS()) for (const t of A().shift(len, rand)) made.push({ len, t: plain(t) });
            const rand = lcg(len * 7919);
            for (let s = 0; s < 200; s++) for (const t of A().shift(len, rand)) made.push({ len, t: plain(t), lcg: s });
        }
        return made;
    };
    const touch = (a, b) => Math.abs(a.x - b.x) <= 1 && Math.abs(a.y - b.y) <= 1;
    const at = (board, kind) => board.boxes.find((b) => b.kind === kind);
    // play inputs through move and act
    const play = (board, inputs) => inputs.reduce((b, i) => (i === 'act' ? A().act(b) : A().move(b, i)), board);
    // a board from a short hand-written form: boxes 'kind@x,y'
    const boardOf = (boxes, links, extra = {}) => Object.assign({
        cols: 4, rows: 3, cursor: { x: 1, y: 1 },
        boxes: boxes.map((s) => { const [kind, xy] = s.split('@'); const [x, y] = xy.split(',').map(Number); return { kind, x, y }; }),
        links, tray: [], held: null }, extra);

    test('architect: a shift is the same under the same rand, and the worked example holds', () => {
        for (const len of LENS) {
            assert.deepStrictEqual(plain(A().shift(len, seeded([0.3, 0.7, 0.1]))), plain(A().shift(len, seeded([0.3, 0.7, 0.1]))));
            assert.deepStrictEqual(plain(A().shift(len, lcg(42))), plain(A().shift(len, lcg(42))));
        }
        const shift = plain(A().shift(3, () => 0)), t = shift[0];
        assert.deepStrictEqual(t.spec, { name: 'design: the checkout flow', boxes: ['api', 'db', 'web'], links: ['api|web', 'db|web'] });
        assert.deepStrictEqual(t.board, { cols: 4, rows: 3, cursor: { x: 1, y: 1 },
            boxes: [{ kind: 'api', x: 0, y: 1 }, { kind: 'db', x: 1, y: 0 }, { kind: 'web', x: 0, y: 0 }],
            links: ['db|web'], tray: [], held: null });
        const j = plain(A().judge(t.spec, t.board));
        assert.deepStrictEqual([j.match, j.have, j.of], [false, 4, 5]);
        assert.deepStrictEqual(plain(A().solve(t.spec, t.board)), ['left', 'act', 'up', 'act']);
        assert.deepStrictEqual(shift.map((x) => x.spec.boxes.join(' ')),
            ['api db web', 'api cache db', 'cache db queue', 'auth cache queue', 'auth cdn queue']);
    });

    test('architect: a shift is Career.TICKETS tickets, all named differently and none alike', () => {
        const D = A(), C = Career(), names = plain(D.TICKET_NAMES);
        assert.ok(names.length >= 16);
        assert.strictEqual(new Set(names).size, names.length);
        for (const n of names) {
            assert.ok(/^[a-z]+: [ -~]+$/.test(n) && n.length <= 40 && n === n.toLowerCase(), n);
        }
        for (const len of LENS) {
            const rands = RANDS().concat([lcg(1), lcg(2), lcg(3)]);
            for (const rand of rands) {
                const shift = plain(D.shift(len, rand));
                assert.strictEqual(shift.length, C.TICKETS);
                assert.strictEqual(new Set(shift.map((t) => t.spec.name)).size, C.TICKETS);
                assert.ok(shift.every((t) => names.includes(t.spec.name)));
                assert.strictEqual(new Set(shift.map((t) => JSON.stringify([t.spec.boxes, t.spec.links]))).size, C.TICKETS);
                assert.strictEqual(new Set(shift.map((t) => t.spec.boxes.join())).size, C.TICKETS);
            }
        }
        const shapes = plain(D.SHAPES);
        for (const level of plain(C.job('architect').levels)) {
            assert.strictEqual(plain(D.shape(level.len)).len, level.len, level.title);
        }
        assert.deepStrictEqual(plain(D.shape(2)), shapes[0]);
        assert.deepStrictEqual(plain(D.shape(30)), shapes[shapes.length - 1]);
        assert.ok(shapes.every((s) => s.boxes < D.KINDS.length));
    });

    test('architect: every generated ticket is well made, with its shape\'s defects', () => {
        const D = A(), kinds = plain(D.KINDS), home = plain(D.HOME);
        const seen = {};
        for (const { len, t, lcg: s } of generated()) {
            const { spec, board } = t, shape = plain(D.shape(len)), msg = `${len} ${JSON.stringify(t)}`;
            // the spec: shape.boxes different kinds, a tree of links between them
            assert.strictEqual(spec.boxes.length, shape.boxes, msg);
            assert.strictEqual(new Set(spec.boxes).size, shape.boxes, msg);
            assert.ok(spec.boxes.every((k) => kinds.includes(k)), msg);
            assert.deepStrictEqual(spec.boxes, spec.boxes.slice().sort(), msg);
            assert.deepStrictEqual(spec.links, spec.links.slice().sort(), msg);
            assert.strictEqual(spec.links.length, shape.boxes - 1, msg);
            const joined = new Set([spec.boxes[0]]);
            for (let grew = true; grew;) {
                grew = false;
                for (const l of spec.links) {
                    const [a, b] = D.ends(l);
                    assert.ok(spec.boxes.includes(a) && spec.boxes.includes(b) && a < b, msg);
                    if (joined.has(a) !== joined.has(b)) { joined.add(a); joined.add(b); grew = true; }
                }
            }
            assert.strictEqual(joined.size, shape.boxes, msg);
            // the start board
            assert.deepStrictEqual([board.cols, board.rows], [4, 3]);
            assert.deepStrictEqual(board.cursor, home);
            assert.strictEqual(board.held, null);
            const cells = new Set(board.boxes.map((b) => `${b.x},${b.y}`));
            assert.strictEqual(cells.size, board.boxes.length, msg);
            assert.ok(board.boxes.every((b) => b.x >= 0 && b.y >= 0 && b.x < 4 && b.y < 3), msg);
            const on = board.boxes.map((b) => b.kind);
            assert.ok(board.tray.every((k) => spec.boxes.includes(k) && !on.includes(k)), msg);
            assert.deepStrictEqual(on.concat(board.tray).sort(), spec.boxes, msg);
            assert.deepStrictEqual(board.links, board.links.slice().sort(), msg);
            for (const l of board.links) {
                const [a, b] = D.ends(l).map((k) => at(board, k));
                assert.ok(a && b && touch(a, b), msg);
            }
            for (const l of spec.links) {
                const [a, b] = D.ends(l).map((k) => at(board, k));
                if (a && b) assert.ok(touch(a, b), msg);
            }
            const j = plain(D.judge(spec, board));
            assert.strictEqual(j.match, false, msg);
            assert.strictEqual(j.missing.boxes.length + j.missing.links.length + j.extra.links.length, shape.defects + board.tray.length, msg);
            assert.strictEqual(j.extra.boxes.length, 0, msg);
            // the kinds of defect seen, from the LCG's shifts
            if (s === undefined) continue;
            const got = seen[len] || (seen[len] = new Set());
            if (board.tray.length) got.add('box');
            if (j.extra.links.length) got.add('cut');
            if (j.missing.links.length > board.tray.length) got.add('link');
        }
        for (const len of LENS) {
            assert.deepStrictEqual([...seen[len]].sort(), plain(D.shape(len).kinds).sort(), `len ${len}`);
        }
    });

    test('architect: judging ignores positions and counts the parts drawn', () => {
        const D = A();
        const spec = { name: 'x', boxes: ['api', 'db', 'web'], links: ['api|db', 'api|web'] };
        const right = boardOf(['web@0,0', 'api@1,0', 'db@2,0'], ['api|db', 'api|web']);
        const j = (b) => plain(D.judge(spec, b));
        assert.deepStrictEqual(j(right), { match: true, have: 5, of: 5, missing: { boxes: [], links: [] }, extra: { boxes: [], links: [] } });
        // anywhere, in any order, wherever the cursor is, held or not
        const moved = boardOf(['db@3,2', 'web@0,2', 'api@2,1'], ['api|web', 'api|db'], { cursor: { x: 3, y: 0 }, held: 'db' });
        assert.strictEqual(j(moved).match, true);
        // a missing box
        const noDb = j(boardOf(['web@0,0', 'api@1,0'], ['api|web'], { tray: ['db'] }));
        assert.deepStrictEqual([noDb.match, noDb.missing.boxes, noDb.missing.links, noDb.have], [false, ['db'], ['api|db'], 3]);
        // a wrong link: one missing, one extra
        const wrong = j(boardOf(['web@0,0', 'api@1,0', 'db@2,0'], ['api|web', 'db|web']));
        assert.deepStrictEqual([wrong.match, wrong.missing.links, wrong.extra.links], [false, ['api|db'], ['db|web']]);
        // an extra link: everything there, and one more
        const extra = j(boardOf(['web@0,0', 'api@1,0', 'db@2,0'], ['api|db', 'api|web', 'db|web']));
        assert.deepStrictEqual([extra.match, extra.have, extra.of, extra.extra.links], [false, 5, 5, ['db|web']]);
        // an extra box
        const box = j(boardOf(['web@0,0', 'api@1,0', 'db@2,0', 'cache@3,0'], ['api|db', 'api|web']));
        assert.deepStrictEqual([box.match, box.extra.boxes], [false, ['cache']]);
        // progress counts up as parts are added
        const steps = [[[], []], [['web@0,0'], []], [['web@0,0', 'api@1,0'], []], [['web@0,0', 'api@1,0'], ['api|web']],
            [['web@0,0', 'api@1,0', 'db@2,0'], ['api|web']], [['web@0,0', 'api@1,0', 'db@2,0'], ['api|db', 'api|web']]];
        assert.deepStrictEqual(steps.map(([b, l]) => j(boardOf(b, l)).have), [0, 1, 2, 3, 4, 5]);
        assert.deepStrictEqual(steps.map(([b, l]) => j(boardOf(b, l)).match), [false, false, false, false, false, true]);
    });

    test('architect: each move and act, and a move that changes nothing is the same board', () => {
        const D = A();
        const base = boardOf(['web@1,1', 'api@2,1'], ['api|web'], { tray: ['db', 'cache'] });
        const keep = JSON.stringify(base);
        const cur = (b) => plain(b.cursor);
        assert.deepStrictEqual(cur(D.move(base, 'up')), { x: 1, y: 0 });
        assert.deepStrictEqual(cur(D.move(base, 'down')), { x: 1, y: 2 });
        assert.deepStrictEqual(cur(D.move(base, 'left')), { x: 0, y: 1 });
        assert.deepStrictEqual(cur(D.move(base, 'right')), { x: 2, y: 1 });
        // stopped at the four edges, and an unknown input
        const corner = (x, y) => Object.assign({}, base, { cursor: { x, y } });
        const nw = corner(0, 0), se = corner(3, 2);
        assert.strictEqual(D.move(nw, 'up'), nw);
        assert.strictEqual(D.move(nw, 'left'), nw);
        assert.strictEqual(D.move(se, 'down'), se);
        assert.strictEqual(D.move(se, 'right'), se);
        assert.strictEqual(D.move(base, 'act'), base);
        assert.strictEqual(D.move(base, 'sideways'), base);
        // nothing held, on a box: held
        assert.strictEqual(D.act(base).held, 'web');
        // nothing held, an empty cell: the tray's first is placed there and held
        const placed = plain(D.act(corner(0, 0)));
        assert.deepStrictEqual([placed.boxes[2], placed.tray, placed.held], [{ kind: 'db', x: 0, y: 0 }, ['cache'], 'db']);
        // nothing held, an empty cell, the tray empty: no change
        const empty = Object.assign({}, corner(0, 0), { tray: [] });
        assert.strictEqual(D.act(empty), empty);
        // held, on itself: let go
        const held = Object.assign({}, base, { held: 'web' });
        const go = plain(D.act(held));
        assert.deepStrictEqual([go.held, go.links, go.boxes], [null, ['api|web'], plain(base.boxes)]);
        // held, on another box: the link toggled, let go
        const onApi = Object.assign({}, held, { cursor: { x: 2, y: 1 } });
        assert.deepStrictEqual(plain(D.act(onApi)).links, []);
        assert.strictEqual(D.act(onApi).held, null);
        const drawn = plain(D.act(Object.assign({}, onApi, { links: [] })));
        assert.deepStrictEqual([drawn.links, drawn.held], [['api|web'], null]);
        const third = plain(D.act(Object.assign({}, boardOf(['web@1,1', 'api@2,1', 'db@0,0'], ['api|web']), { held: 'db', cursor: { x: 2, y: 1 } })));
        assert.deepStrictEqual(third.links, ['api|db', 'api|web']);
        // held, an empty cell: moved there with its links, keeps its place in the list
        const mv = plain(D.act(Object.assign({}, held, { cursor: { x: 3, y: 2 } })));
        assert.deepStrictEqual([mv.boxes, mv.links, mv.held], [[{ kind: 'web', x: 3, y: 2 }, { kind: 'api', x: 2, y: 1 }], ['api|web'], null]);
        // nothing changed the boards it was given
        assert.strictEqual(JSON.stringify(base), keep);
        assert.strictEqual(JSON.stringify(held), JSON.stringify(Object.assign(JSON.parse(keep), { held: 'web' })));
    });

    test('architect: 500 random inputs keep the board inside the grid and whole', () => {
        const D = A(), inputs = ['up', 'down', 'left', 'right', 'act'];
        const starts = [];
        for (const len of LENS) starts.push(...plain(D.shift(len, lcg(len))).map((t) => t.board));
        let i = 0;
        for (const start of starts) {
            const rand = lcg(1000 + i++), kinds = start.boxes.map((b) => b.kind).concat(start.tray).sort();
            let b = start;
            for (let n = 0; n < 500; n++) {
                const before = JSON.stringify(b);
                const next = D.pick(inputs, rand);
                const after = next === 'act' ? D.act(b) : D.move(b, next);
                assert.strictEqual(JSON.stringify(b), before, 'a move changed the board it was given');
                b = after;
                const msg = JSON.stringify(b);
                assert.ok(b.cursor.x >= 0 && b.cursor.y >= 0 && b.cursor.x < b.cols && b.cursor.y < b.rows, msg);
                assert.ok(b.boxes.every((o) => o.x >= 0 && o.y >= 0 && o.x < b.cols && o.y < b.rows), msg);
                assert.strictEqual(new Set(b.boxes.map((o) => `${o.x},${o.y}`)).size, b.boxes.length, msg);
                assert.deepStrictEqual(plain(b.links), plain(b.links).slice().sort(), msg);
                assert.strictEqual(new Set(b.links).size, b.links.length, msg);
                const on = b.boxes.map((o) => o.kind);
                assert.ok(b.links.every((l) => D.ends(l).every((k) => on.includes(k))), msg);
                assert.ok(b.held === null || on.includes(b.held), msg);
                assert.deepStrictEqual(on.concat(b.tray).sort(), kinds, msg);
            }
        }
    });

    test('architect: every ticket can be finished with the moves, at the clock\'s pace', () => {
        const D = A(), C = Career(), inputs = {}, tickets = {};
        for (const { len, t, lcg: s } of generated()) {
            const solved = plain(D.solve(t.spec, t.board)), msg = `${len} ${JSON.stringify(t)} ${JSON.stringify(solved)}`;
            assert.ok(Array.isArray(solved), msg);
            assert.ok(D.judge(t.spec, play(t.board, solved)).match, msg);
            assert.ok(solved.length <= (D.shape(len).defects === 1 ? 6 : 18), msg);
            if (s === undefined) continue;
            inputs[len] = (inputs[len] || 0) + solved.length;
            tickets[len] = (tickets[len] || 0) + 1;
        }
        for (const level of plain(C.job('architect').levels)) {
            const shifts = tickets[level.len] / C.TICKETS, perShift = inputs[level.len] / shifts;
            const perSecond = perShift / (C.clockMs(level.len, 0) / 1000);
            assert.ok(perSecond <= 2, `${level.title}: ${perSecond.toFixed(2)} inputs a second`);
        }
        // a box the spec lacks cannot be solved; a board that matches needs nothing
        const spec = { name: 'x', boxes: ['api', 'web'], links: ['api|web'] };
        assert.strictEqual(D.solve(spec, boardOf(['web@0,0', 'api@1,0', 'db@2,0'], ['api|web'])), null);
        assert.strictEqual(D.solve(spec, boardOf(['web@0,0'], [], { tray: ['db'] })), null);
        assert.strictEqual(D.solve(spec, boardOf(['web@0,0'], [])), null);
        assert.deepStrictEqual(plain(D.solve(spec, boardOf(['web@0,0', 'api@3,2'], ['api|web']))), []);
        // held, and far apart: still solved
        const far = boardOf(['web@0,0', 'api@3,2'], ['api|web'], { held: 'api' });
        assert.deepStrictEqual(plain(D.solve(spec, far)), ['right', 'right', 'down', 'act']);
    });

    test('architect: a ticket\'s plan is every spec box in the cell it was grown in (#491)', () => {
        const D = A();
        for (const { t } of generated()) {
            assert.deepStrictEqual(t.plan.map((p) => p.kind), t.spec.boxes);
            for (const p of t.plan) assert.ok(p.x >= 0 && p.y >= 0 && p.x < D.COLS && p.y < D.ROWS, JSON.stringify(p));
            assert.strictEqual(new Set(t.plan.map((p) => `${p.x},${p.y}`)).size, t.plan.length);
            for (const b of t.board.boxes) assert.deepStrictEqual(t.plan.find((p) => p.kind === b.kind), b);
            const cell = (k) => t.plan.find((p) => p.kind === k);
            for (const key of t.spec.links) {
                const [p, q] = D.ends(key).map(cell);
                assert.strictEqual(Math.abs(p.x - q.x) + Math.abs(p.y - q.y), 1, key);
            }
        }
        assert.deepStrictEqual(plain(D.shift(3, () => 0)[0].plan),
            [{ kind: 'api', x: 0, y: 1 }, { kind: 'db', x: 1, y: 0 }, { kind: 'web', x: 0, y: 0 }]);
    });

    test('architect: steps turns a frame\'s directions into cursor steps, the touch pad\'s rolling thumb dropped (#491)', () => {
        const D = A(), steps = (dirs, held, pad) => plain(D.steps(dirs, held, pad));
        assert.deepStrictEqual(steps([], [], true), []);
        assert.deepStrictEqual(steps(undefined, [], false), []);
        assert.deepStrictEqual(steps(['up'], [], false), ['up']);
        assert.deepStrictEqual(steps(['up', 'right'], [], false), ['up', 'right']);
        assert.deepStrictEqual(steps(['up', 'right'], [], true), ['up', 'right']);
        assert.deepStrictEqual(steps(['up', 'down'], [], false), []);
        assert.deepStrictEqual(steps(['left', 'right'], [], true), []);
        assert.deepStrictEqual(steps(['up', 'left', 'right'], [], false), []);
        assert.deepStrictEqual(steps(['right'], ['up'], true), []);
        assert.deepStrictEqual(steps(['right'], ['up'], false), ['right']);
        assert.deepStrictEqual(steps(['up'], ['down'], true), ['up']);
        assert.deepStrictEqual(steps(['up'], [], true), ['up']);
    });

    test('architect: frame moves first and acts after; nothing changed is the very board; nothing mutated (#491)', () => {
        const D = A();
        const board = boardOf(['web@0,0', 'api@2,1'], [], { cursor: { x: 1, y: 1 } });
        const kept = JSON.stringify(board);
        const out = D.frame(board, { dirs: ['right'], held: [], confirm: true }, false);
        assert.deepStrictEqual(plain(out.cursor), { x: 2, y: 1 });
        assert.strictEqual(out.held, 'api');
        const diag = D.frame(board, { dirs: ['up', 'left'], held: [], confirm: true }, false);
        assert.deepStrictEqual([plain(diag.cursor), diag.held], [{ x: 0, y: 0 }, 'web']);
        assert.strictEqual(D.frame(board, { dirs: [], held: [], confirm: false }, false), board);
        // an empty cell with nothing to place, and a step off the grid: nothing changes
        const corner = boardOf(['web@3,2'], [], { cursor: { x: 0, y: 0 } });
        assert.strictEqual(D.frame(corner, { dirs: ['up'], held: [], confirm: true }, false), corner);
        assert.strictEqual(JSON.stringify(board), kept);
    });

    test('architect: tap is the cursor there and act; outside the grid nothing; solve\'s acts as taps fix every ticket (#491)', () => {
        const D = A();
        const board = boardOf(['web@0,0', 'api@2,1'], []);
        assert.deepStrictEqual(plain(D.tap(board, 2, 1)), plain(D.act(Object.assign({}, board, { cursor: { x: 2, y: 1 } }))));
        for (const [x, y] of [[-1, 0], [0, -1], [4, 0], [0, 3]]) assert.strictEqual(D.tap(board, x, y), board);
        const there = boardOf(['web@1,1'], []);
        assert.strictEqual(D.tap(there, 1, 1).held, 'web');
        for (const { t } of generated()) {
            // the cells solve acts on, in order, as taps
            let b = t.board, played = t.board;
            const cells = [];
            for (const input of D.solve(t.spec, t.board)) {
                played = input === 'act' ? D.act(played) : D.move(played, input);
                if (input === 'act') cells.push(plain(played.cursor));
            }
            for (const c of cells) b = D.tap(b, c.x, c.y);
            assert.ok(D.judge(t.spec, b).match, JSON.stringify(t.spec));
            const defects = D.judge(t.spec, t.board);
            if (defects.missing.links.length + defects.extra.links.length === 1 && !t.board.tray.length) assert.strictEqual(cells.length, 2);
        }
    });

    test('architect: the progress line, and the ready screen\'s rules line names no key (#491)', () => {
        const D = A(), t = plain(D.shift(3, () => 0)[0]);
        assert.strictEqual(D.progress(t.spec, t.board), '4 of 5 drawn');
        const extra = Object.assign({}, t.board, { links: t.board.links.concat(['api|db']).sort() });
        assert.strictEqual(D.progress(t.spec, extra), '4 of 5 drawn · 1 too many');
        const done = Object.assign({}, t.board, { links: t.spec.links });
        assert.strictEqual(D.progress(t.spec, done), '5 of 5 drawn');
        assert.ok(D.RULES.length <= 82, String(D.RULES.length));
        assert.ok(!/SPACE|ENTER|ESC|arrow|click|tap/i.test(D.RULES), D.RULES);
        assert.ok(!game('Hints').isHint(D.RULES));
    });
};
