// Terrain - the painted-terrain rule of tools/terrain.py, for the Studio's brush: which piece a cell of a
// ground or a road takes from its four neighbours. tools/tests/terrain.test.js holds the two to each other.
// No DOM code, and nothing here touches a map: studio/edit.js `paint` does that.
const Terrain = (() => {
    const SIDES = [['n', 0, -1], ['e', 1, 0], ['s', 0, 1], ['w', -1, 0]];
    const ROLE = { '': 'center', n: 'edge-n', e: 'edge-e', s: 'edge-s', w: 'edge-w', nw: 'corner-nw', ne: 'corner-ne', sw: 'corner-sw', es: 'corner-se',
        ns: 'strip-h', ew: 'strip-v', nes: 'end-e', nsw: 'end-w', new: 'end-n', esw: 'end-s', nesw: 'single' };
    const THIN_ROLES = ['strip-h', 'strip-v', 'end-n', 'end-e', 'end-s', 'end-w', 'single'];
    const CORNERS = [['nw', -1, -1], ['ne', 1, -1], ['sw', -1, 1], ['se', 1, 1]];
    const ROAD = { n: 'edge-top', e: 'edge-right', s: 'edge-bottom', w: 'edge-left', nw: 'corner-nw', ne: 'corner-ne', sw: 'corner-sw', es: 'corner-se' };
    const WATER = ['ice-pond', 'pond'];
    const order = (sides) => 'nesw'.split('').filter(s => sides.includes(s)).join('');
    const inverse = (table) => Object.fromEntries(Object.entries(table).map(([k, v]) => [v, k]));
    const OPEN_OF = inverse(ROLE), ROAD_OPEN_OF = inverse(ROAD);

    /** The terrain a tile key is a piece of ('dirt-snow', 'road'), or null. The road's join tiles are not road. */
    function of(key) {
        if (!key) return null;
        const m = /^(.+)-autotile_/.exec(key);
        if (m) return m[1];
        return /^road-(edge|corner|div|plain)/.test(key) ? 'road' : null;
    }
    /** A role as [its base role, its inner corners]: 'edge-n-inner-sw' -> ['edge-n', ['sw']]. */
    function split(role) {
        const at = role.indexOf('inner-');
        if (at < 0) return [role, []];
        return [role.slice(0, at).replace(/-$/, '') || 'center', role.slice(at + 6).split('-')];
    }
    /** The sides a piece is open on, as a string of n, e, s, w. */
    function openOf(key) {
        const name = of(key);
        if (!name) return '';
        if (name === 'road') return ROAD_OPEN_OF[key.replace(/^road-/, '').replace(/_0_0$/, '')] || '';
        return OPEN_OF[split(key.slice(key.indexOf('-autotile_') + 10))[0]] || '';
    }
    /**
     * A ground's piece: `there(x, y)` is true where the terrain is, or runs on with no rim. An inner corner
     * is one whose two sides are terrain and whose diagonal cell is not.
     */
    function piece(x, y, there) {
        const open = order(SIDES.filter(([, dx, dy]) => !there(x + dx, y + dy)).map(([s]) => s));
        const notch = CORNERS.filter(([q, dx, dy]) => !open.includes(q[0]) && !open.includes(q[1]) && !there(x + dx, y + dy)).map(([q]) => q).join('-');
        const base = ROLE[open];
        return !notch ? base : base === 'center' ? `inner-${notch}` : `${base}-inner-${notch}`;
    }
    /** A road's piece: `road(x, y)` is a road cell, `joined(x, y)` one it runs on under. Null: one cell wide. */
    function roadPiece(x, y, road, joined) {
        const open = order(SIDES.filter(([, dx, dy]) => !road(x + dx, y + dy) && !joined(x + dx, y + dy)).map(([s]) => s));
        if (open) return ROAD[open] || null;
        const reach = (dx, dy) => {
            let n = 0;
            while (road(x + dx * (n + 1), y + dy * (n + 1))) n++;
            return n + (joined(x + dx * (n + 1), y + dy * (n + 1)) ? 1 : 0);
        };
        const across = reach(0, -1) === 1 && reach(0, 1) === 1, along = reach(-1, 0) === 1 && reach(1, 0) === 1;
        return across && !along ? 'div-horizontal' : along && !across ? 'div-vertical' : 'plain';
    }
    /** What can be painted, from the sprites there are: { name: 'thin' | 'chunky' } and the road. */
    function palette(keys) {
        const has = new Set(keys), out = {};
        for (const key of has) {
            const m = /^(.+)-autotile_center$/.exec(key);
            if (!m || !has.has(`${m[1]}-autotile_edge-n`)) continue;
            out[m[1]] = has.has(`${m[1]}-autotile_strip-h`) ? 'thin' : 'chunky';
            if (!has.has(`${m[1]}-autotile_inner-nw`)) delete out[m[1]];       // its composed pieces are not drawn yet
        }
        if (has.has('road-plain_0_0')) out.road = 'road';
        return out;
    }
    const key = (name, role) => (name === 'road' ? `road-${role}_0_0` : `${name}-autotile_${role}`);
    const layerOf = (name) => (WATER.includes(name) ? 'Water' : 'Floor');

    return { SIDES, ROLE, ROAD, THIN_ROLES, WATER, of, openOf, split, piece, roadPiece, palette, key, layerOf };
})();

if (typeof window !== 'undefined') window.Terrain = Terrain;
if (typeof module !== 'undefined') module.exports = Terrain;
