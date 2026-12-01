/**
 * Rally - the stamp rally (#561): Japan's eki stamps, on both sites.
 *
 * Every station has a stamp on its concourse (the `station-stamp-stand` that tools/generate_stations.py puts
 * there; its Interactions rule is `stamp-stand`, group `rally`) and so does each landmark of config.json
 * `rally.landmarks` ({ id, room, sprite, label, ja }: the sprite a fixture of that landmark's interior you
 * already bump). A bump takes one of that place's stamp, once a real day (`todayIso()`, not the game date),
 * so coming back another day gives a duplicate - which, on the online site, can be swapped face to face for
 * a stamp you lack (online/web/Trade.js). The stamps are kept in the shop's save blob:
 *
 *   gamev2_shop.rally = { got: { <stamp id>: count }, last: { <stamp id>: 'YYYY-MM-DD' } }
 *
 * Rally stamps pay nothing and are not the store card's stamps (Stamps.MILESTONES), so a swap can never be
 * turned into yen. Menu → Stamp Card's second page is the stamp book. Pure functions of the config and the
 * blob, but bump() and the card's page; tools/tests/rally.test.js runs them.
 */
class Rally {
    static said = null;     // the last line a bump said

    /** Every stamp there is: the stations in departures order, then the landmarks. */
    static stamps(config) {
        const out = [];
        const stations = Object.entries((config && config.stations) || {})
            .sort((a, b) => (a[1].order || 0) - (b[1].order || 0));
        for (const [key, st] of stations) {
            out.push({ id: 'st:' + key, kind: 'station', room: key, label: st.label || key, ja: st.ja || '' });
        }
        const lm = (config && config.rally && Array.isArray(config.rally.landmarks)) ? config.rally.landmarks : [];
        for (const l of lm) {
            if (!l || typeof l.id !== 'string' || !l.room || !l.sprite) continue;
            out.push({ id: 'lm:' + l.id, kind: 'landmark', room: l.room, sprite: l.sprite, label: l.label || l.id, ja: l.ja || '' });
        }
        return out;
    }

    /** A saved rally, cleaned: counts of whole positive numbers, days as YYYY-MM-DD. */
    static clean(raw) {
        const out = { got: {}, last: {} };
        if (!raw || typeof raw !== 'object') return out;
        const got = raw.got && typeof raw.got === 'object' ? raw.got : {};
        for (const [id, n] of Object.entries(got)) {
            if (typeof id === 'string' && Number.isInteger(n) && n > 0) out.got[id] = n;
        }
        const last = raw.last && typeof raw.last === 'object' ? raw.last : {};
        for (const [id, d] of Object.entries(last)) {
            if (typeof d === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(d)) out.last[id] = d;
        }
        return out;
    }

    /** Is a rally empty (nothing collected): then it is left out of the save blob. */
    static empty(rally) {
        return !rally || (!Object.keys(rally.got).length && !Object.keys(rally.last).length);
    }

    /**
     * Take a stamp `id` on `today`: { rally, took } - one more of it, unless today's has been taken already.
     * The rally passed in is not changed.
     */
    static collect(rally, id, today) {
        const r = Rally.clean(rally);
        if (r.last[id] === today) return { rally: r, took: false };
        r.got[id] = (r.got[id] || 0) + 1;
        r.last[id] = today;
        return { rally: r, took: true };
    }

    /** The stamp a bumped sprite `key` in `room` stands for, or null. */
    static at(config, room, key) {
        for (const s of Rally.stamps(config)) {
            if (s.room !== room) continue;
            if (s.kind === 'station' && /^station-stamp-stand/.test(key)) return s;
            if (s.kind === 'landmark' && key.startsWith(s.sprite)) return s;
        }
        return null;
    }

    /** The stamps held twice or more, the only ones that can be swapped away: [{ id, n }]. */
    static duplicates(rally) {
        const r = Rally.clean(rally);
        return Object.entries(r.got).filter(([, n]) => n >= 2).map(([id, n]) => ({ id, n }));
    }

    /**
     * A swap: one `give` away (only a duplicate), one `get` in. The new rally, or null when `give` is not a
     * duplicate here (the swap is then not applied).
     */
    static swap(rally, give, get) {
        const r = Rally.clean(rally);
        if (!(r.got[give] >= 2) || typeof get !== 'string' || give === get) return null;
        r.got[give] -= 1;
        r.got[get] = (r.got[get] || 0) + 1;
        return r;
    }

    /** What a bump says: a new stamp, another of one held, or that today's is taken (a stand only). */
    static line(stamp, took, count) {
        const name = stamp.ja ? `${stamp.ja} ${stamp.label}` : stamp.label;
        if (!took) return stamp.kind === 'station' ? `you have today's ${name} stamp. come back tomorrow for another` : null;
        return count === 1 ? `stamp: ${name}! it is in your stamp book (Menu → Stamp Card)` : `another ${name} stamp: ×${count}. a duplicate to swap`;
    }

    /**
     * A bump on (x, y): a rally stamp there is taken (once a real day), and said. True while what it said is
     * on screen, so the fixture's own line (Interactions `say`) does not replace it as the key is held.
     */
    static bump(scene, x, y) {
        const rm = scene.roomManager, shop = scene.shop;
        if (!rm || !shop || typeof rm.interactionsAt !== 'function') return false;
        const room = rm.currentDistrict();
        for (const hit of rm.interactionsAt(x, y)) {
            const stamp = hit.key && Rally.at(scene.config, room, hit.key);
            if (!stamp) continue;
            const { rally, took } = Rally.collect(shop.rally, stamp.id, todayIso());
            if (took) {
                shop.rally = rally;
                shop.save();
            }
            const line = Rally.line(stamp, took, rally.got[stamp.id] || 0);
            if (line) {
                if (shop.toastText() !== line) shop.toast(line);
                Rally.said = line;
            }
            return !!Rally.said && shop.toastText() === Rally.said;
        }
        return false;
    }
}

if (typeof window !== 'undefined') window.Rally = Rally;
