// node regress.js <text> [<text> ...]: which checks such a run is made of. No dependencies, so the unit tests load it.

// what a check reads that an earlier check left behind (its `need(x, 'needs <name>')`), besides its page's first
// check, which boots the page and is run for any check on it
const NEEDS = {
    'konbini-shop': ['konbini-enter'],
    'konbini-exit': ['konbini-enter'],
    'bicycle-ride': ['konbini-enter', 'konbini-exit'],   // from the street outside the door
    'devhouse-stair-held': ['devhouse-enter'],
    'tower-lift-skip': ['tower-lift'],
    'tower-deck-night': ['tower-lift', 'tower-lift-skip', 'night'],   // the skip comes back down, so night boots in the street; the deck is read on night's page
    'seam-unstitched': ['seam-stitched'],
    'trip-in-progress': ['boot-returning'],
    'trip-lead-in': ['boot-returning'],
};

/** { all, texts, wants(name), unmatched() } for the texts on the command line; no texts is every check. */
function only(texts, needs = NEEDS) {
    const hit = (name) => texts.some((t) => name.includes(t));
    const needed = new Set();
    const add = (name) => { for (const n of needs[name] || []) if (!needed.has(n)) { needed.add(n); add(n); } };
    for (const name of Object.keys(needs)) if (hit(name)) add(name);
    const matched = new Set();
    return {
        all: !texts.length,
        texts,
        wants(name) {
            for (const t of texts) if (name.includes(t)) matched.add(t);
            return !texts.length || hit(name) || needed.has(name);
        },
        unmatched: () => texts.filter((t) => !matched.has(t)),
    };
}

module.exports = { only, NEEDS };
