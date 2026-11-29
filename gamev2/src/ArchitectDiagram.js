/**
 * The Software Architect's shift game (issue #490, the rules of #461) — pure
 * functions, no Phaser. The Career overlay plays it in the architect's shift
 * (#491): the spec drawn small beside the board, in the cells of `plan`.
 *
 * A ticket is a SPEC (boxes, each a kind, and the links between them) and a
 * BOARD that draws it nearly right: the spec's diagram with `shape.defects`
 * defects, because the level's clock (Career.clockMs) gives 4 to 8 s a ticket,
 * too short to draw a whole diagram with a cursor. Three kinds of defect:
 *   link   a link of the spec is not drawn
 *   cut    a link that is not in the spec is drawn
 *   box    a box of the spec is still in the tray, so its one link is not drawn
 *
 * The board is a COLS x ROWS grid with a cursor. Arrows move the cursor; the
 * one action key (`act`) holds the box under it, places the tray's next box
 * in an empty cell (and holds it), moves a held box to an empty cell, or
 * toggles the link between the held box and the one under the cursor.
 *
 * `judge` compares a board with its spec, ignoring where the boxes sit, and
 * counts how far it has got. `solve` is a reference player for the tests and
 * the browser run: the inputs that bring a board to a match.
 *
 * The overlay's input goes through `frame` (one frame of keys: `steps`, the
 * cursor moves, then the action key) and `tap` (a click or tap on a cell: the
 * cursor goes there and acts). `progress` is the line that says what is off.
 *
 * Generation never retries, so it ends and has no duplicates under any
 * `rand`, a constant one included: names and kinds are dealt by splice, the
 * shift's tickets take different windows of one shuffle of KINDS, and every
 * "none to pick" falls through to another kind of defect. Diagrams are grown
 * on the grid, each new box beside the box it links to, so a start board
 * never has a line across a third box.
 *
 * Shapes, all plain JSON and never mutated:
 *   link key  'api|db'  the two kinds, smaller first
 *   spec      { name, boxes: [kind], links: [key] }   both sorted
 *   board     { cols, rows, cursor: {x, y}, boxes: [{kind, x, y}], links: [key], tray: [kind], held }
 *   ticket    { spec, board, plan }   plan: [{kind, x, y}], every spec box in the cell it was grown in
 */
const ArchitectDiagram = {
    COLS: 4,
    ROWS: 3,
    /** Where the cursor starts: no cell is more than 3 steps away. */
    HOME: { x: 1, y: 1 },
    /** The box labels: lower case, 6 characters at most. */
    KINDS: ['web', 'api', 'db', 'cache', 'queue', 'auth', 'cdn', 'worker'],
    /** A cursor step for each of Career.DIRS. */
    STEP: { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] },
    /**
     * A ticket's diagram for each row length of the ladders. Tune here: the
     * tests hold the pace against the clock. `boxes` stays under KINDS.length,
     * so a shift's windows of the deck are all different.
     */
    SHAPES: [
        { len: 3, boxes: 3, defects: 1, kinds: ['link'] },
        { len: 4, boxes: 4, defects: 1, kinds: ['link', 'cut'] },
        { len: 5, boxes: 5, defects: 1, kinds: ['link', 'cut', 'box'] },
        { len: 6, boxes: 6, defects: 1, kinds: ['link', 'cut', 'box'] },
        { len: 7, boxes: 6, defects: 2, kinds: ['link', 'cut', 'box'] },
        { len: 8, boxes: 7, defects: 2, kinds: ['link', 'cut', 'box'] },
    ],
    /** The ready screen's line: what to do, no key named (it is not a hint). */
    RULES: 'make the diagram match the spec: link two boxes, cut a link, place a missing box',
    /** What the tickets are called, in the style of Career.TICKET_NAMES. */
    TICKET_NAMES: [
        'design: the checkout flow',
        'rfc: split the monolith',
        'adr: one more queue',
        'design: login, but with a cache',
        'rfc: put the monolith back',
        'review: who calls the database',
        'design: the upload pipeline',
        'adr: no more direct db access',
        'rfc: microservices, but fewer',
        'review: the diagram from 2019',
        'design: search, third attempt',
        'adr: a cdn in front of everything',
        'rfc: the worker that never sleeps',
        'design: auth for the new app',
        'review: why are there two queues',
        'adr: boxes and arrows, version 2',
    ],

    /** One of `list` by `rand` (0..1, 1 included). */
    pick(list, rand) {
        return list[Math.min(list.length - 1, Math.floor(rand() * list.length))];
    },

    /** `n` of `list`, no two the same, by splicing a copy (Career.names' way). */
    deal(list, n, rand) {
        const left = list.slice(), out = [];
        while (out.length < n && left.length) {
            out.push(left.splice(Math.min(left.length - 1, Math.floor(rand() * left.length)), 1)[0]);
        }
        return out;
    },

    /** The link key of two kinds: smaller first, joined by '|'. */
    link(a, b) {
        return a < b ? `${a}|${b}` : `${b}|${a}`;
    },

    /** A link key's two kinds. */
    ends(key) {
        return key.split('|');
    },

    /** The SHAPES row for `len`: the last one not over it, the first for less. */
    shape(len) {
        const S = ArchitectDiagram.SHAPES;
        return S.reduce((best, row) => (row.len <= len ? row : best), S[0]);
    },

    /** The box in the cell, or null. */
    boxAt(board, x, y) {
        return board.boxes.find(b => b.x === x && b.y === y) || null;
    },

    /** Every cell, row by row ("row order"). */
    cells(cols, rows) {
        const out = [];
        for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) out.push({ x, y });
        return out;
    },

    /** A shift's Career.TICKETS tickets for rows of `len`, from `rand`: no two with the same boxes. */
    shift(len, rand) {
        const A = ArchitectDiagram, n = Career.TICKETS;
        const names = A.deal(A.TICKET_NAMES, n, rand);
        const deck = A.deal(A.KINDS, A.KINDS.length, rand);
        const shape = A.shape(len), out = [];
        for (let i = 0; i < n; i++) {
            const kinds = [];
            for (let j = 0; j < shape.boxes; j++) kinds.push(deck[(i + j) % deck.length]);
            out.push(A.ticket(names[i], kinds, shape, rand));
        }
        return out;
    },

    /** One ticket, { spec, board, plan }: `kinds` grown on the grid, then `shape.defects` defects. */
    ticket(name, kinds, shape, rand) {
        const A = ArchitectDiagram, steps = ['up', 'down', 'left', 'right'];
        const inside = (x, y) => x >= 0 && y >= 0 && x < A.COLS && y < A.ROWS;
        // 1. grow: each box beside the one it links to
        const first = A.pick(A.cells(A.COLS, A.ROWS), rand);
        const placed = [{ kind: kinds[0], x: first.x, y: first.y }], links = [];
        for (let k = 1; k < kinds.length; k++) {
            const pairs = [];
            for (const box of placed) {
                for (const dir of steps) {
                    const x = box.x + A.STEP[dir][0], y = box.y + A.STEP[dir][1];
                    if (inside(x, y) && !placed.some(b => b.x === x && b.y === y)) pairs.push({ box, x, y });
                }
            }
            const p = A.pick(pairs, rand);
            placed.push({ kind: kinds[k], x: p.x, y: p.y });
            links.push(A.link(kinds[k], p.box.kind));
        }
        // 2. the spec
        const spec = { name, boxes: kinds.slice().sort(), links: links.slice().sort() };
        // 3. defects; none undoes another
        const at = {};
        for (const b of placed) at[b.kind] = b;
        let on = spec.boxes.slice(), drawn = spec.links.slice();
        const tray = [];
        const touching = (key, kind) => A.ends(key).includes(kind);
        for (let d = 0; d < shape.defects; d++) {
            let kind = A.pick(shape.kinds, rand);
            if (kind === 'box') {
                const can = on.filter((k) => {
                    const own = spec.links.filter(l => touching(l, k));
                    return own.length === 1 && drawn.includes(own[0]) && drawn.filter(l => touching(l, k)).length === 1;
                });
                if (can.length) {
                    const k = A.pick(can, rand);
                    on = on.filter(o => o !== k);
                    tray.push(k);
                    drawn = drawn.filter(l => !touching(l, k));
                    continue;
                }
                kind = 'cut';
            }
            if (kind === 'cut') {
                const can = [];
                for (let i = 0; i < on.length; i++) {
                    for (let j = i + 1; j < on.length; j++) {
                        const a = at[on[i]], b = at[on[j]], key = A.link(a.kind, b.kind);
                        if (spec.links.includes(key) || drawn.includes(key)) continue;
                        if (Math.abs(a.x - b.x) <= 1 && Math.abs(a.y - b.y) <= 1) can.push(key);
                    }
                }
                if (can.length) {
                    drawn = drawn.concat([A.pick(can, rand)]).sort();
                    continue;
                }
                kind = 'link';
            }
            const can = spec.links.filter(l => drawn.includes(l));
            if (can.length) {
                const key = A.pick(can, rand);
                drawn = drawn.filter(l => l !== key);
            }
        }
        // 4. the start board
        const board = {
            cols: A.COLS, rows: A.ROWS, cursor: { x: A.HOME.x, y: A.HOME.y },
            boxes: on.map(k => ({ kind: k, x: at[k].x, y: at[k].y })),
            links: drawn.slice().sort(), tray, held: null,
        };
        const plan = spec.boxes.map(k => ({ kind: k, x: at[k].x, y: at[k].y }));
        return { spec, board, plan };
    },

    /** The cursor one cell along `dir`; the same board at an edge or for an unknown `dir`. */
    move(board, dir) {
        const step = ArchitectDiagram.STEP[dir];
        if (!step) return board;
        const x = board.cursor.x + step[0], y = board.cursor.y + step[1];
        if (x < 0 || y < 0 || x >= board.cols || y >= board.rows) return board;
        return Object.assign({}, board, { cursor: { x, y } });
    },

    /** The action key, by what is under the cursor and what is held; the same board when nothing changes. */
    act(board) {
        const A = ArchitectDiagram, { x, y } = board.cursor, under = A.boxAt(board, x, y);
        if (!board.held) {
            if (under) return Object.assign({}, board, { held: under.kind });
            if (!board.tray.length) return board;
            const kind = board.tray[0];
            return Object.assign({}, board, {
                boxes: board.boxes.concat([{ kind, x, y }]), tray: board.tray.slice(1), held: kind,
            });
        }
        if (under && under.kind === board.held) return Object.assign({}, board, { held: null });
        if (under) {
            const key = A.link(board.held, under.kind);
            const links = board.links.includes(key) ? board.links.filter(l => l !== key) : board.links.concat([key]).sort();
            return Object.assign({}, board, { links, held: null });
        }
        const boxes = board.boxes.map(b => (b.kind === board.held ? { kind: b.kind, x, y } : b));
        return Object.assign({}, board, { boxes, held: null });
    },

    /**
     * The directions the cursor moves on one frame: `dirs` went down this
     * frame, `held` were down already (as Career.read gives them), `pad` is
     * "the touch pad is in use".
     *   1. no direction: none.
     *   2. more than two, or two opposite ones (Career.OPPOSITE): none.
     *   3. on the pad, each direction with one across it still held is dropped:
     *      a thumb rolling round the pad from the arrow it pressed. On a
     *      keyboard that press counts: fast typing overlaps keys.
     *   4. what is left, in `dirs` order: one step, or two for a perpendicular
     *      pair (a touch on a diagonal moves the cursor diagonally).
     */
    steps(dirs, held, pad) {
        const OPP = Career.OPPOSITE;
        if (!dirs || !dirs.length) return [];
        if (dirs.length > 2 || (dirs.length === 2 && OPP[dirs[0]] === dirs[1])) return [];
        if (!pad || !held) return dirs.slice();
        return dirs.filter(d => !held.some(h => h !== d && h !== OPP[d]));
    },

    /** The board after one frame of keys, { dirs, held, confirm }: the steps through `move`, then `act` on confirm. The same board when nothing changed. */
    frame(board, { dirs, held, confirm }, pad) {
        const A = ArchitectDiagram;
        let b = A.steps(dirs, held, pad).reduce((out, dir) => A.move(out, dir), board);
        if (confirm) b = A.act(b);
        return b;
    },

    /** A click or tap on cell (x, y): the cursor there, then `act`. Outside the grid, the same board. */
    tap(board, x, y) {
        if (x < 0 || y < 0 || x >= board.cols || y >= board.rows) return board;
        const there = board.cursor.x === x && board.cursor.y === y ? board : Object.assign({}, board, { cursor: { x, y } });
        return ArchitectDiagram.act(there);
    },

    /** How far a board has got, in words: "4 of 5 drawn", and " · 1 too many" for links that are not in the spec. */
    progress(spec, board) {
        const j = ArchitectDiagram.judge(spec, board), n = j.extra.links.length;
        return `${j.have} of ${j.of} drawn` + (n > 0 ? ` · ${n} too many` : '');
    },

    /**
     * The board against the spec, positions, cursor, tray and held ignored:
     * { match, have, of, missing: { boxes, links }, extra: { boxes, links } }.
     * A wrong link is one missing and one extra.
     */
    judge(spec, board) {
        const kinds = board.boxes.map(b => b.kind);
        const missing = { boxes: spec.boxes.filter(k => !kinds.includes(k)), links: spec.links.filter(l => !board.links.includes(l)) };
        const extra = { boxes: kinds.filter(k => !spec.boxes.includes(k)), links: board.links.filter(l => !spec.links.includes(l)) };
        const of = spec.boxes.length + spec.links.length;
        const have = of - missing.boxes.length - missing.links.length;
        const match = !missing.boxes.length && !missing.links.length && !extra.boxes.length && !extra.links.length;
        return { match, have, of, missing, extra };
    },

    /**
     * A reference player: the inputs ('up', 'down', 'left', 'right', 'act')
     * that bring the board to a match, or null when no moves can. Greedy, not
     * the shortest. It plays them through move and act as it goes.
     */
    solve(spec, board) {
        const A = ArchitectDiagram;
        const all = board.boxes.map(b => b.kind).concat(board.tray);
        if (all.some(k => !spec.boxes.includes(k)) || spec.boxes.some(k => !all.includes(k))) return null;
        const out = [];
        let b = board;
        const press = (input) => {
            out.push(input);
            b = input === 'act' ? A.act(b) : A.move(b, input);
        };
        // the steps along x, then along y
        const go = (x, y) => {
            while (b.cursor.x < x) press('right');
            while (b.cursor.x > x) press('left');
            while (b.cursor.y < y) press('down');
            while (b.cursor.y > y) press('up');
        };
        const dist = (c) => Math.abs(c.x - b.cursor.x) + Math.abs(c.y - b.cursor.y);
        const box = (kind) => b.boxes.find(o => o.kind === kind);
        const nearest = (list) => list.reduce((best, c) => (best === null || dist(c) < dist(best) ? c : best), null);
        // go to a link's nearer end, act, the other end, act
        const toggle = (key) => {
            const [p, q] = A.ends(key).map(box);
            const [near, far] = dist(q) < dist(p) ? [q, p] : [p, q];
            go(near.x, near.y); press('act');
            go(far.x, far.y); press('act');
        };
        // 1. let go
        if (b.held) { const h = box(b.held); go(h.x, h.y); press('act'); }
        // 2. undraw the extra links
        for (const key of A.judge(spec, b).extra.links) toggle(key);
        // 3. place the tray, each beside the box it links to
        while (b.tray.length) {
            const k = b.tray[0];
            const own = spec.links.find(l => A.ends(l).includes(k) && box(A.ends(l).find(e => e !== k)));
            const partner = own ? box(A.ends(own).find(e => e !== k)) : null;
            const free = A.cells(b.cols, b.rows).filter(c => !A.boxAt(b, c.x, c.y));
            const beside = partner ? free.filter(c => Math.abs(c.x - partner.x) + Math.abs(c.y - partner.y) === 1) : [];
            const cell = nearest(beside.length ? beside : free);
            go(cell.x, cell.y); press('act');
            if (partner) go(partner.x, partner.y);
            press('act');
        }
        // 4. draw the links still missing
        for (const key of A.judge(spec, b).missing.links) toggle(key);
        return out;
    },
};

if (typeof window !== 'undefined') { window.ArchitectDiagram = ArchitectDiagram; }
