/**
 * DesignerLayout — the Designer's shift (issue #460): the rules only, as pure
 * functions. Career keeps the overlay, the clock and the pay; nothing here
 * touches Phaser.
 *
 * A ticket is a layout: a small grid (COLS x ROWS) with a block and one to
 * three guides. The arrows move the block one cell a press (the edge stops
 * it); SPACE / ENTER snaps it onto the guide that is lit, the next one wanted.
 * The last guide snapped merges the ticket. A snap anywhere else is
 * MISALIGNED: the block goes back to its start and the guides come off, which
 * costs time and nothing else, as BUILD FAILED does in the engineer's row.
 *
 * A layout for rows of `len` is `targets` guides `steps` moves apart along the
 * shortest way through them, with targets + steps = len (SHAPES): the presses
 * of a row, so the clock, the pay and the balance table hold for this job too.
 *
 * A layout is plain JSON, never mutated; a function that changes nothing
 * hands back the very object it was given:
 *
 *   { name, cols, rows, start: { x, y }, targets: [{ x, y }, ...],   the ticket: never changes
 *     x, y,                                                           the block
 *     done }                                                          guides snapped: targets[done] is the lit one
 */
const DesignerLayout = {
    COLS: 5,
    ROWS: 3,
    /** The side of one cell, canvas px (5 x 3 = 240 x 144, between the ticket's name and the clock). */
    CELL: 48,
    STEP: { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] },
    OPPOSITE: { up: 'down', down: 'up', left: 'right', right: 'left' },
    /** A layout by row length. Tune here: `targets + steps` is the row length, and the tests hold it. */
    SHAPES: [
        { len: 3, targets: 1, steps: 2 },
        { len: 4, targets: 1, steps: 3 },
        { len: 5, targets: 2, steps: 3 },
        { len: 6, targets: 2, steps: 4 },
        { len: 7, targets: 3, steps: 4 },
        { len: 8, targets: 3, steps: 5 },
    ],
    /** The ready screen's line: it names no key, so it is not a hint. */
    RULES: 'move the block onto the white guide and snap it. a snap off it starts again',
    /** What the tickets are called: Career.TICKET_NAMES' rule (lower case, ASCII, 40 characters at most). */
    TICKET_NAMES: [
        'design: make the logo bigger',
        'fix: the button is two pixels off',
        'layout: centre the div',
        'design: the hero, but friendlier',
        'fix: align the icons to the grid',
        'layout: the pricing page, version 9',
        'review: can it pop more',
        'fix: the modal on small phones',
        'design: final_final_v3',
        'layout: more white space',
        'layout: less white space',
        'fix: the footer floats',
        'design: one more shade of grey',
        'review: the client liked the first one',
        'fix: kerning on the sign-up form',
        'design: empty state for the inbox',
        'layout: the settings page nobody opens',
        'fix: the carousel',
    ],

    /** One of `list` from `rand` (0..1; 1 itself is the last). */
    pick(list, rand) { return list[Math.min(list.length - 1, Math.floor(rand() * list.length))]; },

    /** `n` of `list` from `rand`, no two the same. */
    deal(list, n, rand) {
        const left = list.slice(), out = [];
        while (out.length < n) out.push(left.splice(Math.min(left.length - 1, Math.floor(rand() * left.length)), 1)[0]);
        return out;
    },

    /** Every cell of a grid, in row order (y, then x). */
    cells(cols, rows) {
        const out = [];
        for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) out.push({ x, y });
        return out;
    },

    /** Steps between two cells. */
    dist(a, b) { return Math.abs(a.x - b.x) + Math.abs(a.y - b.y); },

    /** The SHAPES row for rows of `len`: the longest not over it, the first for less. */
    shape(len) {
        return DesignerLayout.SHAPES.reduce((best, s) => (s.len <= len ? s : best), DesignerLayout.SHAPES[0]);
    },

    /** A shift's layouts for rows of `len`, from `rand`: Career.TICKETS of them, each its own name. */
    shift(len, rand) {
        const names = DesignerLayout.deal(DesignerLayout.TICKET_NAMES, Career.TICKETS, rand);
        return names.map(name => DesignerLayout.layout(name, DesignerLayout.shape(len), rand));
    },

    /**
     * One layout of `shape` from `rand`, with no retries, so it ends under any
     * rand. The legs (steps from one guide to the next) are each one, the
     * steps left over each added to a leg at random; the start is any cell;
     * each guide is a cell exactly its leg on from the one before that is not
     * a guide already. On a 5 x 3 grid every cell has two or more cells at
     * each distance 1 to 3 and only one can be taken, so there always is one.
     */
    layout(name, shape, rand) {
        const D = DesignerLayout, all = D.cells(D.COLS, D.ROWS);
        const legs = Array(shape.targets).fill(1), indices = legs.map((_, i) => i);
        for (let i = shape.targets; i < shape.steps; i++) legs[D.pick(indices, rand)]++;
        const start = D.pick(all, rand), targets = [];
        let from = start;
        for (const d of legs) {
            const free = all.filter(c => D.dist(c, from) === d && !targets.some(t => t.x === c.x && t.y === c.y));
            from = D.pick(free, rand);
            targets.push(from);
        }
        return { name, cols: D.COLS, rows: D.ROWS, start, targets, x: start.x, y: start.y, done: 0 };
    },

    /** The lit guide, or null once every one is snapped. */
    target(layout) { return layout.targets[layout.done] || null; },

    /** A step along `dir` stays on the grid and brings the block nearer the lit guide. */
    helps(layout, dir) {
        const t = DesignerLayout.target(layout), d = DesignerLayout.STEP[dir];
        if (!t || !d) return false;
        const x = layout.x + d[0], y = layout.y + d[1];
        if (x < 0 || y < 0 || x >= layout.cols || y >= layout.rows) return false;
        return DesignerLayout.dist({ x, y }, t) < DesignerLayout.dist(layout, t);
    },

    /**
     * The direction the block moves this frame, or null. `dirs` went down this
     * frame, `held` were down already (omit it and nothing is forgiven). The
     * block moves one cell a frame at most:
     *
     *   1. no direction: nothing.
     *   2. more than two, or two opposite ones: nothing (slapping every key
     *      moves nothing).
     *   3. one of them helps: the first that does. A touch on a d-pad diagonal
     *      is a perpendicular pair and moves one cell, the useful way.
     *   4. two, and neither helps: nothing.
     *   5. one that does not help, with a direction across it held: nothing.
     *      That is a thumb rolling round the pad, never a press.
     *   6. anything else: that one. The block may wander.
     */
    step(layout, dirs, held) {
        const D = DesignerLayout;
        if (!dirs || !dirs.length) return null;
        if (dirs.length > 2 || (dirs.length === 2 && D.OPPOSITE[dirs[0]] === dirs[1])) return null;
        const useful = dirs.find(dir => D.helps(layout, dir));
        if (useful) return useful;
        if (dirs.length === 2) return null;
        const dir = dirs[0];
        if (held && held.some(h => h !== dir && h !== D.OPPOSITE[dir])) return null;
        return dir;
    },

    /** The block one cell along `dir`; the same layout at an edge or for anything that is not a direction. */
    move(layout, dir) {
        const d = DesignerLayout.STEP[dir];
        if (!d) return layout;
        const x = layout.x + d[0], y = layout.y + d[1];
        if (x < 0 || y < 0 || x >= layout.cols || y >= layout.rows) return layout;
        return Object.assign({}, layout, { x, y });
    },

    /**
     * SPACE / ENTER: { layout, out }. On the lit guide it is snapped, `out`
     * 'snap', or 'done' for the last; anywhere else (a guide already snapped or
     * a later one included) the block goes back to the start, every guide comes
     * off, `out` 'miss'.
     */
    snap(layout) {
        const t = DesignerLayout.target(layout);
        if (!t) return { layout, out: null };
        if (t.x === layout.x && t.y === layout.y) {
            const done = layout.done + 1;
            return { layout: Object.assign({}, layout, { done }), out: done >= layout.targets.length ? 'done' : 'snap' };
        }
        return { layout: Object.assign({}, layout, { x: layout.start.x, y: layout.start.y, done: 0 }), out: 'miss' };
    },

    /**
     * One frame of input, as Career.read hands it over: { layout, out }, `out`
     * null, 'move', 'snap', 'done' or 'miss'; the same layout and null when
     * nothing changed. A snap and a step in one frame count in the order in
     * which the snap scores: on the lit guide the snap first, then the step
     * (judged against the next guide); off it the step first, then the snap.
     */
    frame(layout, { dirs, held, confirm }) {
        const D = DesignerLayout;
        const moved = (l) => D.move(l, D.step(l, dirs, held));
        if (!confirm) {
            const after = moved(layout);
            return { layout: after, out: after === layout ? null : 'move' };
        }
        const t = D.target(layout);
        if (t && t.x === layout.x && t.y === layout.y) {
            const snapped = D.snap(layout);
            if (snapped.out === 'done') return snapped;
            return { layout: moved(snapped.layout), out: snapped.out };
        }
        const after = moved(layout), snapped = D.snap(after);
        return snapped.out ? snapped : { layout: after, out: after === layout ? null : 'move' };
    },

    /** What to draw, in order: every guide as 'done', 'next' (the lit one) or 'later', then the block. */
    marks(layout) {
        const out = layout.targets.map((t, i) => ({ x: t.x, y: t.y, mark: i < layout.done ? 'done' : i === layout.done ? 'next' : 'later' }));
        out.push({ x: layout.x, y: layout.y, mark: 'block' });
        return out;
    },

    /** The inputs ('up' | 'down' | 'left' | 'right' | 'snap') that finish a layout from where it stands: x, then y, then the snap, a guide at a time. */
    solve(layout) {
        const out = [];
        let x = layout.x, y = layout.y;
        for (const t of layout.targets.slice(layout.done)) {
            for (; x < t.x; x++) out.push('right');
            for (; x > t.x; x--) out.push('left');
            for (; y < t.y; y++) out.push('down');
            for (; y > t.y; y--) out.push('up');
            out.push('snap');
        }
        return out;
    },
};

if (typeof window !== 'undefined') { window.DesignerLayout = DesignerLayout; }
