/**
 * OnlineMerge — how two copies of one part of a save become one (#559). Pure: no DOM, no storage.
 *
 * The online site keeps the save as five parts (shop, painted, character, location, journey; see Online.js). When
 * this device and the server have both changed a part since the copy they last agreed on (`base`), the
 * changes are merged three-way here: changes that compose are both kept (a purchase on one device and a sale
 * on the other; walked cells and stamps add up); where they cannot, the side whose change is EARLIER wins
 * (`first`), as the owner asked. The rules are the table in gamev2/docs/online.md.
 */
class OnlineMerge {
    /** JSON text with object keys sorted: two blobs are the same save when their canon is equal. */
    static canon(value) {
        const sort = (v) => {
            if (Array.isArray(v)) return v.map(sort);
            if (v && typeof v === 'object') {
                const out = {};
                for (const k of Object.keys(v).sort()) if (v[k] !== undefined) out[k] = sort(v[k]);
                return out;
            }
            return v;
        };
        const text = JSON.stringify(sort(value === undefined ? null : value));
        return text === undefined ? 'null' : text;
    }

    /**
     * One part merged: `base` the copy both sides last agreed (null when there is none), `local` this device's,
     * `remote` the server's, `localTs` / `remoteTs` when each side changed it (device clocks, ms). `live` is
     * true while the game is running on this device (the place is then this device's).
     */
    static merge(part, base, local, remote, localTs, remoteTs, live) {
        const C = OnlineMerge.canon;
        if (C(local) === C(remote)) return OnlineMerge.copy(local);
        if (local == null) return OnlineMerge.copy(remote);
        if (remote == null) return OnlineMerge.copy(local);
        const m = new OnlineMerge(base, local, remote, localTs, remoteTs);
        if (part === 'shop') return m.shop();
        if (part === 'painted') return m.painted();
        if (part === 'journey') return m.journey();
        if (part === 'location' && live) return OnlineMerge.copy(local);
        return m.register(base, local, remote);
    }

    static copy(v) { return v == null ? null : JSON.parse(JSON.stringify(v)); }

    constructor(base, local, remote, localTs, remoteTs) {
        this.base = base;
        this.local = local;
        this.remote = remote;
        // the earlier change wins what cannot be merged (a tie goes to the server's copy)
        this.localFirst = Number(localTs) < Number(remoteTs);
    }

    first(l, r) { return OnlineMerge.copy(this.localFirst ? l : r); }

    /** The side that changed from `b`; when both changed to different values, the earlier one's. */
    register(b, l, r) {
        const C = OnlineMerge.canon;
        if (C(l) === C(r)) return OnlineMerge.copy(l);
        if (this.base != null) {
            if (C(l) === C(b)) return OnlineMerge.copy(r);
            if (C(r) === C(b)) return OnlineMerge.copy(l);
        }
        return this.first(l, r);
    }

    /** `base + (local - base) + (remote - base)` for one count; with no base, the greater. */
    static sum(b, l, r) {
        const n = (v) => (typeof v === 'number' && isFinite(v) ? v : 0);
        if (b === null) return Math.max(n(l), n(r));
        return n(b) + (n(l) - n(b)) + (n(r) - n(b));
    }

    /** Counters per id (`{ id: n }`), summed; ids at 0 or below are dropped, as Shop.load does. */
    counters(b, l, r) {
        const obj = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
        const B = this.base == null ? null : obj(b), L = obj(l), R = obj(r), out = {};
        for (const id of new Set([...Object.keys(L), ...Object.keys(R), ...Object.keys(B || {})])) {
            const n = OnlineMerge.sum(B ? (B[id] || 0) : null, L[id] || 0, R[id] || 0);
            if (n > 0) out[id] = n;
        }
        return out;
    }

    /** Ids kept as `{ id: 1 }` (stamps, hints): the union. */
    static union(l, r) {
        const out = {};
        for (const v of [l, r]) if (v && typeof v === 'object') for (const id of Object.keys(v)) out[id] = v[id];
        return out;
    }

    shop() {
        const b = this.base && typeof this.base === 'object' ? this.base : null;
        const l = this.local, r = this.remote, out = {};
        const special = new Set(['money', 'items', 'used', 'caught', 'stamps', 'hints', 'career', 'effects', 'rally']);

        // the wallet and the bag are one group: a purchase moves money into items
        const num = (v) => typeof v === 'number' && isFinite(v);
        if (b && num(b.money) && num(l.money) && num(r.money)) {
            const money = OnlineMerge.sum(b.money, l.money, r.money);
            const items = {};
            let ok = money >= 0;
            const ids = new Set([...Object.keys(l.items || {}), ...Object.keys(r.items || {}), ...Object.keys(b.items || {})]);
            for (const id of ids) {
                const n = OnlineMerge.sum((b.items || {})[id] || 0, (l.items || {})[id] || 0, (r.items || {})[id] || 0);
                if (n < 0) ok = false;
                if (n > 0) items[id] = n;
            }
            if (ok) { out.money = money; out.items = items; }
            else { const w = this.first(l, r); out.money = w.money; out.items = w.items || {}; }
        } else {
            const w = this.first(l, r);
            if (w.money !== undefined) out.money = w.money;
            out.items = w.items || {};
        }
        if (out.money === undefined) delete out.money;

        for (const key of ['used', 'caught']) {
            if (l[key] !== undefined || r[key] !== undefined) out[key] = this.counters(b && b[key], l[key], r[key]);
        }
        for (const key of ['stamps', 'hints']) {
            if (l[key] !== undefined || r[key] !== undefined) out[key] = OnlineMerge.union(l[key], r[key]);
        }

        const effects = this.fields(b && b.effects, l.effects, r.effects);
        if (effects !== undefined) out.effects = effects;
        const career = this.career(b && b.career, l.career, r.career);
        if (career !== undefined) out.career = career;
        const rally = this.rally(b && b.rally, l.rally, r.rally);
        if (rally !== undefined) out.rally = rally;

        for (const key of new Set([...Object.keys(l), ...Object.keys(r)])) {
            if (special.has(key)) continue;
            const v = this.register(b ? b[key] : undefined, l[key], r[key]);
            if (v !== undefined && v !== null) out[key] = v;
        }
        return out;
    }

    /** An object whose every field is a register (`effects.<slot>`); undefined when neither side has it. */
    fields(b, l, r) {
        if (l === undefined && r === undefined) return undefined;
        const obj = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
        const B = obj(b), L = obj(l), R = obj(r), out = {};
        for (const k of new Set([...Object.keys(L), ...Object.keys(R)])) {
            const v = this.register(B[k], L[k], R[k]);
            if (v !== undefined && v !== null) out[k] = v;
        }
        return out;
    }

    /** The jobs: each job's counters summed, the job held a register; an old single record is a register. */
    career(b, l, r) {
        if (l === undefined && r === undefined) return undefined;
        const jobsOf = (c) => c && typeof c === 'object' && c.jobs && typeof c.jobs === 'object';
        if (!jobsOf(l) || !jobsOf(r)) {
            const v = this.register(b, l, r);
            return v == null ? undefined : v;
        }
        const B = jobsOf(b) ? b : null, out = {};
        for (const k of new Set([...Object.keys(l), ...Object.keys(r)])) {
            if (k === 'jobs') continue;
            const v = this.register(B ? B[k] : undefined, l[k], r[k]);
            if (v !== undefined) out[k] = v;
        }
        out.jobs = {};
        for (const id of new Set([...Object.keys(l.jobs), ...Object.keys(r.jobs)])) {
            const bj = B && B.jobs[id], lj = l.jobs[id], rj = r.jobs[id];
            if (!lj || !rj) { out.jobs[id] = OnlineMerge.copy(lj || rj); continue; }
            const job = {};
            for (const f of new Set([...Object.keys(lj), ...Object.keys(rj)])) {
                job[f] = OnlineMerge.sum(this.base == null ? null : (bj ? (bj[f] || 0) : 0), lj[f] || 0, rj[f] || 0);
            }
            out.jobs[id] = job;
        }
        return out;
    }

    /**
     * The progression (#542, #564; gamev2_journey): every field only grows. `picked` and `granted` are sorted
     * unions (two devices spending one slot each keep both regions: the free slots stop at 0), `asked`,
     * `tasks`, `met`, `read` and `locals` unions, `settled` and `v` the greater, the prologue done if either
     * side finished it; any other field a register.
     */
    journey() {
        const l = this.local || {}, r = this.remote || {}, b = this.base && typeof this.base === 'object' ? this.base : {}, out = {};
        const list = (v) => (Array.isArray(v) ? v.filter((x) => typeof x === 'string') : []);
        for (const key of ['picked', 'granted']) out[key] = [...new Set(list(l[key]).concat(list(r[key])))].sort();
        for (const key of ['asked', 'tasks', 'met', 'read', 'locals']) out[key] = OnlineMerge.union(l[key], r[key]);
        const num = (v) => (typeof v === 'number' && isFinite(v) ? v : 0);
        out.v = Math.max(num(l.v), num(r.v), 1);
        if (l.settled || r.settled) out.settled = Math.max(num(l.settled), num(r.settled), 1);
        if (l.prologue === 'done' || r.prologue === 'done') out.prologue = 'done';
        const known = new Set(['picked', 'granted', 'asked', 'tasks', 'met', 'read', 'locals', 'v', 'settled', 'prologue']);
        for (const key of new Set([...Object.keys(l), ...Object.keys(r)])) {
            if (known.has(key)) continue;
            const v = this.register(b[key], l[key], r[key]);
            if (v !== undefined && v !== null) out[key] = v;
        }
        return out;
    }

    /** The stamp rally (#561): the stamps held are counters (summed); the day each was last taken, the later. */
    rally(b, l, r) {
        if (l === undefined && r === undefined) return undefined;
        const obj = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
        const L = obj(l), R = obj(r), B = obj(b);
        const last = {};
        for (const side of [obj(L.last), obj(R.last)]) {
            for (const [id, d] of Object.entries(side)) if (typeof d === 'string' && !(last[id] >= d)) last[id] = d;
        }
        return { got: this.counters(B.got, L.got, R.got), last };
    }

    /** Each room's walked cells: the union. */
    painted() {
        const out = {}, l = this.local || {}, r = this.remote || {};
        for (const room of new Set([...Object.keys(l), ...Object.keys(r)])) {
            const cells = new Set(Array.isArray(l[room]) ? l[room] : []);
            for (const c of Array.isArray(r[room]) ? r[room] : []) cells.add(c);
            out[room] = [...cells];
        }
        return out;
    }
}

if (typeof window !== 'undefined') window.OnlineMerge = OnlineMerge;
