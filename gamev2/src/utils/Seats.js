/**
 * Seats - the furniture the player can get on (issue #227), as one table.
 *
 * Getting on is walking straight into it: the cell stays blocked for
 * everything that asks CollisionSystem.checkCollision (NPCs, the model's
 * paths and reach, lint), and only the player's own one-cell straight step is
 * let through (CollisionSystem.checkSeatStep). Nothing here needs new art:
 * the player is drawn a few pixels off the cell (`dy`), turned the way the
 * furniture faces (`face`), sorted in front of it, and - for a bed, a bath, a
 * chair seen from behind - a piece of the furniture's own sprite (`cover`) is
 * drawn again over them (src/systems/Seating.js).
 *
 * A rule is { kind, pattern, pose, open?, at? }:
 *  - `pattern` is matched against the sprite key, first rule wins;
 *  - the seat's cells are the BLOCKED cells of the sprite's footprint. With
 *    `open: true` they are its walkable cells instead (a bench drawn behind
 *    the cell you stand on): those take the pose when you stop there, and
 *    nothing about stepping, sorting or covering changes;
 *  - `at` is [[col, row], ...]: only those cells of the footprint (from its
 *    top left) are the seat, the rest are not (a stall's middle stool, painted
 *    on a sprite that is a wall everywhere else);
 *  - `pose` is { face?, dy?, cover? }, or an array of them, one per footprint
 *    row from the top. `face` is 'up' | 'down' | 'left' | 'right' (none: keep
 *    the way you came), `dy` the pixels the player is drawn below (+) or
 *    above (-) the cell, `cover` an [x, y, w, h] rectangle of the sprite, in
 *    its own pixels, drawn over the player;
 *  - `pose.eat` is { lean, bowl }: a meal can be eaten on this seat at a
 *    counter to its north (a bowl of ramen, issue #445: src/Slurp.js).
 *    `lean` is the px added to `dy` while eating (negative: toward the
 *    counter), `bowl` where the bowl's foot stands, in px from the cell's top
 *    edge (negative: above it), on the cell's centre column.
 *
 * Pure (no Phaser): tools/world-model.js and the tests load it as it is.
 */
const Seats = {
    RULES: [
        // a ramen counter's middle stool (issue #367): its outer stools are drawn too far off their cells to sit on
        { kind: 'stool', pattern: /^(susukino-ramen-stall-[ab]|yatai-ramen)_/, at: [[1, 2]], pose: { face: 'up', dy: -6, eat: { lean: -4, bowl: -4 } } },
        // a stool at a bar (the ramen bars', the Izakaya's, CoCo's): the bowl stands on the bar across its front face
        { kind: 'stool', pattern: /^izakaya-stool_/, pose: { dy: -14, eat: { lean: -10, bowl: -40 } } },
        { kind: 'stool', pattern: /^(devhouse-stool|devhouse-garden-seat)_/, pose: { dy: -14 } },
        // a dining chair is named for the side of the table it stands on, and faces the table (the Devhouses',
        // MOS Burger's in Osaka, issue #377, and Sendai's pub's, issue #549)
        { kind: 'chair', pattern: /^devhouse-chair-n_/, pose: { face: 'down', dy: -10 } },
        { kind: 'chair', pattern: /^devhouse-chair-s_/, pose: { face: 'up', dy: -12, cover: [0, 0, 64, 64] } },
        { kind: 'chair', pattern: /^(devhouse|mos-in|pub-in)-chair-w_/, pose: { face: 'right', dy: -10 } },
        { kind: 'chair', pattern: /^(devhouse|mos-in|pub-in)-chair-e_/, pose: { face: 'left', dy: -10 } },
        // an office chair at a desk to its north (issue #462), its back to you and drawn over you as devhouse-chair-s
        { kind: 'chair', pattern: /^office-chair_/, pose: { face: 'up', dy: -12, cover: [0, 0, 64, 64] } },
        // the Devhouses' armchair, and the cocktail lounge's wing chairs by the fire in Karuizawa (issue #562)
        { kind: 'armchair', pattern: /^(devhouse|karuizawa-lounge-in)-armchair_/, pose: { face: 'down', dy: -8 } },
        { kind: 'toilet', pattern: /^devhouse-toilet_/, pose: { face: 'down', dy: -8 } },
        { kind: 'sofa', pattern: /^lobby-sofa_/, pose: { face: 'down', dy: -12 } },
        // seen from behind: its back is drawn over the player
        { kind: 'sofa', pattern: /^lobby-sofa-back_/, pose: { face: 'up', dy: -22, cover: [0, 0, 128, 64] } },
        { kind: 'sofa', pattern: /^devhouse-sofa_/, pose: { face: 'right' } },
        // Susukino's karaoke bar (issue #372) and Kanazawa's whisky bar (issue #477, the same stool in leather and
        // brass): a stool at the bar; and the karaoke sofa seen from behind, facing the screen
        { kind: 'stool', pattern: /^(karaoke|whisky)-in-stool_/, pose: { face: 'up', dy: -10 } },
        // Sendai's pub and the Nikka tasting bar (issue #549): a stool at the bar to its north, as the karaoke stool
        { kind: 'stool', pattern: /^(pub|distillery)-in-stool_/, pose: { face: 'up', dy: -10 } },
        // the ramen bars' stool (issue #443): at the counter to its north, the karaoke stool's build
        { kind: 'stool', pattern: /^ramenya-in-stool_/, pose: { face: 'up', dy: -10, eat: { lean: -4, bowl: -4 } } },
        { kind: 'sofa', pattern: /^karaoke-in-sofa_/, pose: { face: 'up', dy: -28, cover: [0, 0, 128, 64] } },
        // Shinsekai's retro arcade (issue #470): a stool either side of a table cabinet, named for its side, facing the game
        { kind: 'stool', pattern: /^arcade-in-stool-w_/, pose: { face: 'right', dy: -10 } },
        { kind: 'stool', pattern: /^arcade-in-stool-e_/, pose: { face: 'left', dy: -10 } },
        // the office floors' lounge (issue #551): a beanbag either side of the table, named for its side, facing it
        { kind: 'beanbag', pattern: /^openplan-beanbag-w_/, pose: { face: 'right', dy: -8 } },
        { kind: 'beanbag', pattern: /^openplan-beanbag-e_/, pose: { face: 'left', dy: -8 } },
        // Arbory Afloat (San Franbourne): a cabana's daybed, and the stool either side of an umbrella table; the rows
        // above them are canopy over the water
        { kind: 'daybed', pattern: /^sfb-afloat-cabana-/, at: [[0, 1], [1, 1]], pose: { face: 'down', dy: -14 } },
        { kind: 'stool', pattern: /^sfb-afloat-table-/, at: [[0, 1], [1, 1]], pose: { dy: -10 } },
        { kind: 'bench', pattern: /^station-bench_/, pose: { face: 'down', dy: -20 } },
        // the bench with its back to you is drawn on the cells you walk on
        { kind: 'bench', pattern: /^station-bench-back_/, open: true, pose: { face: 'up', dy: 6 } },
        // a floor cushion (issue #488): flat on the floor you walk on, so sat on where you stop, cross-legged and low,
        // still facing the way you came (onto it from the table's far side is facing the table)
        { kind: 'cushion', pattern: /^home-zabuton-/, open: true, pose: { dy: 6 } },
        { kind: 'bench', pattern: /^odori-bench_/, pose: { face: 'down', dy: -16 } },
        { kind: 'bench', pattern: /^temple-in-bench_/, pose: { dy: -22 } },
        // the airport pub's five stools, painted along the bottom row of the bar (issue #566), facing it as the karaoke stool
        { kind: 'stool', pattern: /^airport-bar_/, at: [[0, 2], [1, 2], [2, 2], [3, 2], [4, 2]], pose: { face: 'up', dy: -10 } },
        { kind: 'seats', pattern: /^airport-seats_/, pose: { face: 'down', dy: -12 } },
        // the bench up Fukuoka Tower faces the glass (issue #242): you are seen from behind, and its front is drawn over your legs
        { kind: 'bench', pattern: /^deck-in-bench_/, pose: { face: 'up', dy: -20, cover: [0, 30, 128, 34] } },
        // lying down: the pillow row carries the pose, and the blanket is the cover
        { kind: 'bed', pattern: /^home-bed_/, pose: [{ face: 'down', dy: 14, cover: [0, 56, 64, 72] }, {}] },
        // the bed lying east-west (#558): you sit up in it under the blanket, at the pillow end only (the foot
        // cell stays a plain solid cell, or you would sit up at the footboard)
        { kind: 'bed', pattern: /^devhouse-bed-h_/, at: [[0, 0]], pose: { face: 'down', dy: -6, cover: [0, 36, 128, 28] } },
        { kind: 'futon', pattern: /^home-futon-/, pose: [{ face: 'down', dy: 12, cover: [0, 46, 64, 82] }, {}] },
        { kind: 'bunk', pattern: /^devhouse-bunk_/, pose: [{ face: 'down', dy: 4, cover: [0, 40, 64, 40] }, {}] },
        { kind: 'bath', pattern: /^devhouse-bath_/, pose: [{ face: 'down', dy: 10, cover: [0, 52, 64, 76] }, { face: 'down', cover: [0, 100, 64, 28] }] },
    ],

    /** The rule for a sprite key, or null. */
    match(key) {
        if (typeof key !== 'string') return null;
        return Seats.RULES.find(r => r.pattern.test(key)) || null;
    },

    /**
     * Every seat cell of a room: Map "x,y" -> { kind, key, x, y, w, h, row,
     * pose, solid }. x, y, w, h are the furniture's footprint (`sizeOf(key)`
     * cells from the cell it is placed on), `row` this cell's row in it,
     * `pose` that row's pose ({} when it has none) and `solid` whether the
     * cell is blocked (so getting on it takes the seat step). Where two
     * pieces of furniture overlap, the first to claim a cell keeps it.
     */
    index(room, opts) {
        const { sizeOf, isBlocked } = opts || {};
        const cells = new Map();
        // each sprite key is matched against the rules once (as Interactions.all)
        const hits = new Map();
        for (const layer of (room.layers || [])) {
            for (const xy in (layer.tiles || {})) {
                const key = layer.tiles[xy];
                let rule = hits.get(key);
                if (rule === undefined) hits.set(key, rule = Seats.match(key));
                if (!rule) continue;
                const [x, y] = xy.split(',').map(Number);
                const [w, h] = sizeOf ? sizeOf(key) : [1, 1];
                for (let row = 0; row < h; row++) {
                    const pose = (Array.isArray(rule.pose) ? rule.pose[row] : rule.pose) || {};
                    for (let cx = x; cx < x + w; cx++) {
                        if (rule.at && !rule.at.some(([c, r]) => c === cx - x && r === row)) continue;
                        const at = cx + ',' + (y + row);
                        const blocked = !!(isBlocked && isBlocked(cx, y + row));
                        if (blocked === !!rule.open || cells.has(at)) continue;
                        cells.set(at, { kind: rule.kind, key, x, y, w, h, row, pose, solid: blocked });
                    }
                }
            }
        }
        return cells;
    },

    /** The seat cell at a cell of an index(), or null. */
    lookup(index, gridX, gridY) {
        return index.get(gridX + ',' + gridY) || null;
    },

    /** Whether a step from one cell to the next may end on this seat cell: a solid one, one cell away, straight. */
    canStepOn(cell, fromX, fromY, toX, toY) {
        return !!cell && cell.solid && Math.abs(toX - fromX) + Math.abs(toY - fromY) === 1;
    },

    /** The lift `t` (0..1) of the way from one cell to the next; either may be null, the floor. */
    dyAt(from, to, t) {
        const a = (from && from.pose.dy) || 0, b = (to && to.pose.dy) || 0;
        return a + (b - a) * Math.max(0, Math.min(1, t));
    },

    /**
     * Where a meal ordered at the furniture on cell `at` is eaten by someone on
     * cell `from` (issue #445): { x, y, cell } of a solid seat cell with a
     * `pose.eat`, or null. The seat `from` is on wins; else, of the seat cells
     * whose furniture's footprint covers `at`, the nearest to `from`
     * (Manhattan, the first on a tie). `at` may be null: then only the first.
     */
    mealSeat(index, from, at) {
        const eats = (cell) => !!(cell && cell.solid && cell.pose && cell.pose.eat);
        const here = Seats.lookup(index, from.x, from.y);
        if (eats(here)) return { x: from.x, y: from.y, cell: here };
        if (!at) return null;
        let best = null, bestD = Infinity;
        for (const [xy, cell] of index) {
            if (!eats(cell)) continue;
            if (at.x < cell.x || at.x >= cell.x + cell.w || at.y < cell.y || at.y >= cell.y + cell.h) continue;
            const [x, y] = xy.split(',').map(Number);
            const d = Math.abs(x - from.x) + Math.abs(y - from.y);
            if (d < bestD) { best = { x, y, cell }; bestD = d; }
        }
        return best;
    },

    /**
     * The row someone on these seat cells sorts by: their own feet row, or
     * the foot of the lowest solid furniture they are on - so they are drawn
     * in front of what they sit on, not behind it.
     */
    footRow(cells, feetRow) {
        let row = feetRow;
        for (const c of cells) if (c && c.solid) row = Math.max(row, c.y + c.h);
        return row;
    },
};

if (typeof window !== 'undefined') window.Seats = Seats;
