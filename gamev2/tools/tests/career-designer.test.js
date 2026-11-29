// The Designer's shift (issue #460): the pure rules in src/DesignerLayout.js. The overlay's cases (a whole
// shift, a wrong snap, ESC) are in career.test.js beside the engineer's.
module.exports = ({ test, assert, fs, path, vm, GV2, ctx, game }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));   // out of the vm's realm
    // src/DesignerLayout.js is not in the runner's list: load it once, here
    const designer = () => {
        if (!game('typeof DesignerLayout !== "undefined"')) {
            vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'DesignerLayout.js'), 'utf8'), ctx, { filename: 'DesignerLayout.js' });
        }
        return game('DesignerLayout');
    };
    // a rand that walks a list of numbers in 0..1, round and round
    const seeded = (list) => { let i = 0; return () => list[i++ % list.length]; };
    const lcg = (seed) => { let n = seed; return () => { n = (n * 1103515245 + 12345) % 2147483648; return n / 2147483648; }; };
    const rands = () => [() => 0, () => 0.999999, () => 1, seeded([0.1, 0.7, 0.4, 0.9]), seeded([0.55, 0.05, 0.3])];
    const LENS = [3, 4, 5, 6, 7, 8];
    // a layout by hand: the block at `at`, the guides `targets`, `done` snapped
    const made = (at, targets, done = 0, start = at) => ({ name: 'x: y', cols: 5, rows: 3, start, targets, x: at.x, y: at.y, done });
    const cells = (list) => list.map(([x, y]) => ({ x, y }));

    test('designer: generation is deterministic, and the worked examples hold', () => {
        const D = designer();
        const list = [0.2, 0.8, 0.45, 0.6, 0.05];
        assert.deepStrictEqual(plain(D.shift(6, seeded(list))), plain(D.shift(6, seeded(list))));
        const a = plain(D.shift(3, () => 0)[0]);
        assert.deepStrictEqual(a, { name: 'design: make the logo bigger', cols: 5, rows: 3, start: { x: 0, y: 0 }, targets: [{ x: 2, y: 0 }], x: 0, y: 0, done: 0 });
        assert.deepStrictEqual(plain(D.solve(a)), ['right', 'right', 'snap']);
        const b = plain(D.shift(8, () => 0)[0]);
        assert.deepStrictEqual([b.start, b.targets], [{ x: 0, y: 0 }, cells([[3, 0], [2, 0], [1, 0]])]);
        assert.deepStrictEqual(plain(D.solve(b)), ['right', 'right', 'right', 'snap', 'left', 'snap', 'left', 'snap']);
        const c = plain(D.shift(3, () => 1)[0]);
        assert.deepStrictEqual([c.start, c.targets], [{ x: 4, y: 2 }, [{ x: 2, y: 2 }]]);
    });

    test('designer: a shift is five layouts of different names; every level has its own shape, as long as its row', () => {
        const D = designer(), Career = game('Career'), all = plain(D.TICKET_NAMES);
        assert.ok(all.length >= 16);
        assert.strictEqual(new Set(all).size, all.length);
        for (const name of all) assert.ok(name.length <= 40 && /^[a-z]+: [ -~]+$/.test(name) && name === name.toLowerCase(), name);
        for (const rand of rands().concat([Math.random])) {
            const names = plain(D.shift(5, rand)).map((l) => l.name);
            assert.strictEqual(names.length, Career.TICKETS);
            assert.strictEqual(new Set(names).size, names.length, names.join(' | '));
            assert.ok(names.every((n) => all.includes(n)));
        }
        const lens = plain(Career.job('designer').levels).map((l) => l.len);
        assert.deepStrictEqual(lens, LENS);
        for (const len of lens) {
            const shape = plain(D.shape(len));
            assert.strictEqual(shape.len, len);
            assert.strictEqual(shape.targets + shape.steps, len, `a layout for ${len} is not ${len} presses`);
            assert.ok(shape.targets >= 1 && shape.targets <= 3 && shape.steps >= shape.targets, String(len));
        }
        assert.deepStrictEqual(plain(D.shape(2)), plain(D.SHAPES[0]));
        assert.deepStrictEqual(plain(D.shape(30)), plain(D.SHAPES[D.SHAPES.length - 1]));
        assert.ok(D.RULES.length <= 82, D.RULES);
        assert.ok(!/SPACE|ENTER|ESC|arrow/i.test(D.RULES), D.RULES);
        assert.ok(!game('Hints').isHint(D.RULES));
    });

    test('designer: every generated layout is well made, under any rand', () => {
        const D = designer();
        const inside = (c) => c.x >= 0 && c.y >= 0 && c.x < D.COLS && c.y < D.ROWS;
        const lists = rands().concat(Array(200).fill(lcg(11)));
        for (const len of LENS) {
            const shape = plain(D.shape(len));
            for (const rand of lists) {
                for (const l of plain(D.shift(len, rand))) {
                    const why = JSON.stringify(l);
                    assert.deepStrictEqual([l.cols, l.rows, l.done, l.x, l.y], [D.COLS, D.ROWS, 0, l.start.x, l.start.y], why);
                    assert.ok(inside(l.start) && l.targets.every(inside), why);
                    assert.strictEqual(l.targets.length, shape.targets, why);
                    assert.strictEqual(new Set(l.targets.map((t) => `${t.x},${t.y}`)).size, l.targets.length, why);
                    assert.ok(l.targets[0].x !== l.start.x || l.targets[0].y !== l.start.y, why);
                    const legs = l.targets.map((t, i) => D.dist(t, i ? l.targets[i - 1] : l.start));
                    assert.ok(legs.every((d) => d >= 1), why);
                    assert.strictEqual(legs.reduce((a, b) => a + b, 0), shape.steps, why);
                }
            }
        }
    });

    test('designer: the grid has room, so generation never runs dry: two cells or more at every leg\'s length from every cell', () => {
        const D = designer(), all = plain(D.cells(D.COLS, D.ROWS));
        assert.strictEqual(all.length, 15);
        assert.deepStrictEqual(all.slice(0, 6), cells([[0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [0, 1]]));
        const longest = Math.max(...plain(D.SHAPES).map((s) => 1 + s.steps - s.targets));
        assert.strictEqual(longest, 3);
        for (const c of all) {
            for (let d = 1; d <= longest; d++) assert.ok(all.filter((o) => D.dist(o, c) === d).length >= 2, `${c.x},${c.y} at ${d}`);
        }
    });

    test('designer: a frame\'s directions move the block one cell at most, by the six rules', () => {
        const D = designer(), l = made({ x: 1, y: 1 }, [{ x: 3, y: 1 }]);
        const step = (dirs, held, layout = l) => D.step(layout, dirs, held);
        // 1. nothing
        assert.strictEqual(step([]), null);
        assert.strictEqual(step(undefined), null);
        // 3. the one that helps; 6. one that does not wanders
        assert.strictEqual(step(['right']), 'right');
        assert.strictEqual(step(['left']), 'left');
        assert.strictEqual(step(['up']), 'up');
        // 3. a diagonal moves the useful way; 4. a diagonal that helps neither way is nothing
        assert.strictEqual(step(['up', 'right']), 'right');
        assert.strictEqual(step(['right', 'up']), 'right');
        assert.strictEqual(step(['up', 'left']), null);
        const above = made({ x: 1, y: 1 }, [{ x: 3, y: 0 }]);
        assert.strictEqual(step(['up', 'right'], [], above), 'up');
        assert.strictEqual(step(['right', 'up'], [], above), 'right');
        // 2. opposite pairs and three or four are nothing, even with a useful one among them
        assert.strictEqual(step(['left', 'right']), null);
        assert.strictEqual(step(['up', 'down']), null);
        assert.strictEqual(step(['up', 'right', 'left']), null);
        assert.strictEqual(step(['up', 'down', 'left', 'right']), null);
        // 5. a thumb rolling off an arrow into the one across it is not a press...
        assert.strictEqual(step(['up'], ['right']), null);
        assert.strictEqual(step(['left'], ['up']), null);
        // ...but along its own axis, or with nothing held, it is
        assert.strictEqual(step(['up'], ['down']), 'up');
        assert.strictEqual(step(['up'], []), 'up');
        assert.strictEqual(step(['up']), 'up');
        // a useful one is taken whatever is held
        assert.strictEqual(step(['right'], ['up']), 'right');
        // the edge: a step off the grid never helps
        const edge = made({ x: 4, y: 0 }, [{ x: 4, y: 2 }]);
        assert.strictEqual(D.helps(edge, 'right'), false);
        assert.strictEqual(D.helps(edge, 'down'), true);
        assert.strictEqual(D.helps(made({ x: 0, y: 0 }, [{ x: 1, y: 0 }], 1), 'right'), false, 'nothing helps with every guide snapped');
    });

    test('designer: move, snap and frame give new layouts, never change the one given, and hand it back when nothing changes', () => {
        const D = designer();
        const l = made({ x: 1, y: 1 }, [{ x: 2, y: 1 }, { x: 2, y: 0 }], 0, { x: 0, y: 1 }), frozen = JSON.stringify(l);
        assert.deepStrictEqual([['up', 1, 0], ['down', 1, 2], ['left', 0, 1], ['right', 2, 1]].map(([d]) => { const m = D.move(l, d); return [d, m.x, m.y]; }),
            [['up', 1, 0], ['down', 1, 2], ['left', 0, 1], ['right', 2, 1]]);
        for (const [at, dir] of [[{ x: 0, y: 1 }, 'left'], [{ x: 4, y: 1 }, 'right'], [{ x: 2, y: 0 }, 'up'], [{ x: 2, y: 2 }, 'down']]) {
            const e = made(at, [{ x: 3, y: 1 }]);
            assert.strictEqual(D.move(e, dir), e, dir);
        }
        assert.strictEqual(D.move(l, 'sideways'), l);
        assert.strictEqual(D.move(l, null), l);
        // a snap on the lit guide, then on the last; a snap off it, on one already snapped and on a later one
        const on = made({ x: 2, y: 1 }, l.targets, 0, l.start);
        assert.deepStrictEqual(plain(D.snap(on)).out, 'snap');
        assert.strictEqual(D.snap(on).layout.done, 1);
        assert.deepStrictEqual(plain(D.snap(made({ x: 2, y: 0 }, l.targets, 1, l.start))).out, 'done');
        for (const [at, done] of [[{ x: 1, y: 1 }, 0], [{ x: 2, y: 1 }, 1], [{ x: 2, y: 0 }, 0]]) {
            const was = made(at, l.targets, done, l.start), out = plain(D.snap(was));
            assert.deepStrictEqual([out.out, out.layout.x, out.layout.y, out.layout.done, out.layout.targets], ['miss', 0, 1, 0, plain(l.targets)], JSON.stringify(at));
        }
        // frame: a move, nothing, and the very object back for nothing
        assert.deepStrictEqual(plain(D.frame(l, { dirs: ['right'], held: [] })).out, 'move');
        assert.strictEqual(D.frame(l, { dirs: [], held: [] }).layout, l);
        assert.strictEqual(D.frame(l, { dirs: [], held: [] }).out, null);
        assert.strictEqual(D.frame(made({ x: 0, y: 0 }, [{ x: 1, y: 0 }]), { dirs: ['up'], held: [] }).out, null, 'the edge is nothing');
        // a snap and a step on one frame, off the guide: the step first, so it lands and scores
        const off = plain(D.frame(l, { dirs: ['right'], held: [], confirm: true }));
        assert.deepStrictEqual([off.out, off.layout.x, off.layout.y, off.layout.done], ['snap', 2, 1, 1]);
        // ...and on it: the snap first, then the step toward the next guide
        const both = plain(D.frame(on, { dirs: ['up'], held: [], confirm: true }));
        assert.deepStrictEqual([both.out, both.layout.x, both.layout.y, both.layout.done], ['snap', 2, 0, 1]);
        // a snap with a step that misses it is a miss
        const miss = plain(D.frame(l, { dirs: ['left'], held: [], confirm: true }));
        assert.deepStrictEqual([miss.out, miss.layout.x, miss.layout.y, miss.layout.done], ['miss', 0, 1, 0]);
        // the last snap with a step: done, where it snapped
        const last = plain(D.frame(made({ x: 2, y: 0 }, l.targets, 1, l.start), { dirs: ['down'], held: [], confirm: true }));
        assert.deepStrictEqual([last.out, last.layout.x, last.layout.y], ['done', 2, 0]);
        assert.strictEqual(JSON.stringify(l), frozen, 'a layout was changed in place');
    });

    test('designer: the marks are every guide in order as done, next or later, then the block', () => {
        const D = designer(), t = cells([[1, 0], [2, 0], [3, 0]]);
        assert.deepStrictEqual(plain(D.marks(made({ x: 0, y: 0 }, t))),
            [{ x: 1, y: 0, mark: 'next' }, { x: 2, y: 0, mark: 'later' }, { x: 3, y: 0, mark: 'later' }, { x: 0, y: 0, mark: 'block' }]);
        assert.deepStrictEqual(plain(D.marks(made({ x: 1, y: 0 }, t, 1))).map((m) => m.mark), ['done', 'next', 'later', 'block']);
        // the block on the lit guide: both drawn, the block last
        assert.deepStrictEqual(plain(D.marks(made({ x: 2, y: 0 }, t, 1))).slice(1), [{ x: 2, y: 0, mark: 'next' }, { x: 3, y: 0, mark: 'later' }, { x: 2, y: 0, mark: 'block' }]);
    });

    test('designer: solve finishes every generated layout in exactly its row\'s presses, done on the last and not before', () => {
        const D = designer(), KEY = { snap: { confirm: true } };
        const lists = rands().concat(Array(200).fill(lcg(5)));
        for (const len of LENS) {
            for (const rand of lists) {
                for (let l of D.shift(len, rand)) {
                    const inputs = plain(D.solve(l));
                    assert.strictEqual(inputs.length, len, JSON.stringify(plain(l)));
                    inputs.forEach((input, i) => {
                        const out = D.frame(l, input === 'snap' ? KEY.snap : { dirs: [input], held: [] });
                        assert.strictEqual(out.out === 'done', i === inputs.length - 1, `${input} at ${i}: ${out.out}`);
                        assert.ok(out.out && out.out !== 'miss', `${input} at ${i}: ${out.out}`);
                        l = out.layout;
                    });
                }
            }
        }
        // from part way, it finishes the rest
        const l = made({ x: 2, y: 0 }, cells([[2, 0], [2, 2]]), 1);
        assert.deepStrictEqual(plain(D.solve(l)), ['down', 'down', 'snap']);
    });

    test('designer: a walk of any presses keeps the block on the grid and the ticket as it was', () => {
        const D = designer(), rand = lcg(3);
        const DIRS = ['up', 'down', 'left', 'right'];
        for (const len of LENS) {
            for (let l of D.shift(len, lcg(len))) {
                const ticket = JSON.stringify([l.name, l.start, l.targets, l.cols, l.rows]);
                for (let i = 0; i < 500; i++) {
                    const r = rand(), dirs = [];
                    if (r < 0.6) dirs.push(DIRS[Math.floor(rand() * 4)]);
                    else if (r < 0.8) dirs.push(DIRS[Math.floor(rand() * 4)], DIRS[Math.floor(rand() * 4)]);
                    const held = rand() < 0.3 ? [DIRS[Math.floor(rand() * 4)]] : [];
                    const out = D.frame(l, { dirs, held, confirm: rand() < 0.15 });
                    l = out.layout;
                    assert.ok(l.x >= 0 && l.y >= 0 && l.x < l.cols && l.y < l.rows, JSON.stringify(plain(l)));
                    assert.ok(l.done >= 0 && l.done <= l.targets.length);
                    assert.strictEqual(JSON.stringify([l.name, l.start, l.targets, l.cols, l.rows]), ticket);
                    if (out.out === 'done') break;
                }
            }
        }
    });
};
