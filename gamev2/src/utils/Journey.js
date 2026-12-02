/**
 * Journey — progression as data (#542, #564; docs/progression.md).
 *
 * config.json carries a top-level `journey` block:
 *
 *   "journey": {
 *     "live": false, "hub": "tokyo", "home": "home", "stars": [4, 7, 11, 17, 25],
 *     "regions": { "tokyo": { "name": "Tokyo", "gates": ["TokyoStation", "HanedaStation"] }, ... }
 *   }
 *
 * A REGION is everything walked to from its gates (station and airport rooms): its rooms are computed
 * (regions), never listed. The gate is the departures boards and where a player starts, so no map data is
 * involved. After landing, what is OPEN on a date is the hub, home (the flight back to San Franbourne is
 * never locked, #565), the region the date's trip is based in, and the regions on the pass (`picked` with
 * slots that stars pay for, `granted` to returning players and by the ending). With no block, or `live` false, everything is open and nothing new is shown.
 *
 * The save, `gamev2_journey` (clean): { v: 1, prologue?: "done", settled?: 1, picked: [], granted: [],
 * asked: {}, tasks: {}, met: {}, read: {}, locals: {} }. Every field only grows, so two copies merge by
 * union and maximum (online/web/Merge.js).
 *
 * Pure functions of the config, the save and a date: the game, tools/play.js, the studio and
 * tools/test_game.js run the same rules. It reads Trips (loaded everywhere this is); Trips.js never reads it.
 */
class Journey {
    /** Every config's regions (regions), kept per config object. */
    static cache = new WeakMap();

    /** config.journey when it is a block with regions, else null. */
    static block(config) {
        const j = config && config.journey;
        return j && typeof j === 'object' && j.regions && typeof j.regions === 'object' ? j : null;
    }

    /** Is the gate on? */
    static live(config) {
        const j = Journey.block(config);
        return !!(j && j.live);
    }

    /** The region ids, in config order. */
    static ids(config) {
        const j = Journey.block(config);
        return j ? Object.keys(j.regions) : [];
    }

    /**
     * A region's display name: its `name`, else the name of the town its first gate serves (home is "San
     * Franbourne" by rooms.SanFranbourne.name, written once), else the id.
     */
    static name(config, id) {
        const j = Journey.block(config), r = j && j.regions[id];
        if (r && r.name) return r.name;
        const gate = r && (r.gates || [])[0], rooms = (config && config.rooms) || {};
        const town = gate && ((((config.airports || {})[gate]) || {}).serves || (((config.stations || {})[gate]) || {}).town);
        return (town && rooms[town] && rooms[town].name) || id;
    }

    /** The key a room saved as `key` has now (roomRenames, chains followed; AchievementManager.renamedKey's rule). */
    static renamed(key, renames) {
        let to = key;
        const seen = new Set([key]);
        while (renames && Object.prototype.hasOwnProperty.call(renames, to) && !seen.has(renames[to])) {
            to = renames[to];
            seen.add(to);
        }
        return to;
    }

    /**
     * The regions' rooms: { of: { room: id }, rooms: { id: [room] }, joined: [[room, id, id]] }. A room is
     * reached from a gate through transporters (either way), a station's `town`, an airport's `serves` and
     * the districts of a city, never by a train or a flight. `joined` lists a room two regions reach (the
     * unit test holds it empty). Kept per config object.
     */
    static regions(config) {
        const cached = Journey.cache.get(config);
        if (cached) return cached;
        const rooms = (config && config.rooms) || {}, near = {};
        const link = (a, b) => {
            if (!rooms[a] || !rooms[b] || a === b) return;
            (near[a] = near[a] || new Set()).add(b);
            (near[b] = near[b] || new Set()).add(a);
        };
        for (const [key, def] of Object.entries(rooms)) for (const t of def.transporters || []) link(key, t.targetRoom);
        for (const [key, st] of Object.entries((config && config.stations) || {})) link(key, st && st.town);
        for (const [key, a] of Object.entries((config && config.airports) || {})) link(key, a && a.serves);
        for (const city of Object.values((config && config.cities) || {})) {
            const members = ((city && city.rooms) || []).map(m => m.room);
            for (let i = 1; i < members.length; i++) link(members[0], members[i]);
        }
        const j = Journey.block(config), of = {}, out = {}, joined = [];
        for (const [id, r] of Object.entries((j && j.regions) || {})) {
            out[id] = [];
            const queue = ((r && r.gates) || []).filter(g => rooms[g]);
            const seen = new Set(queue);
            for (let i = 0; i < queue.length; i++) {
                const room = queue[i];
                if (of[room] && of[room] !== id) { joined.push([room, of[room], id]); continue; }
                of[room] = id;
                out[id].push(room);
                for (const next of near[room] || []) if (!seen.has(next)) { seen.add(next); queue.push(next); }
            }
        }
        const result = { of, rooms: out, joined };
        if (config && typeof config === 'object') Journey.cache.set(config, result);
        return result;
    }

    /**
     * The region a room is in, or null: the room through roomRenames, and a stitched city's key (the
     * runtime room) by its first district.
     */
    static regionOf(config, room) {
        if (!room) return null;
        const city = ((config && config.cities) || {})[room];
        const key = city && city.rooms && city.rooms.length ? city.rooms[0].room : Journey.renamed(room, config && config.roomRenames);
        return Journey.regions(config).of[key] || null;
    }

    /** The region the date's trip is based in: the region of Trips.homeFor's room. */
    static base(config, date) {
        return Journey.regionOf(config, Trips.homeFor(config, date).room);
    }

    /** The regions a slot can buy: every one but the hub and home. */
    static pickable(config) {
        const j = Journey.block(config);
        return j ? Journey.ids(config).filter(id => id !== j.hub && id !== j.home) : [];
    }

    /** A saved journey as a clean save (anything else is dropped). */
    static clean(raw) {
        const s = raw && typeof raw === 'object' && !Array.isArray(raw) ? raw : {};
        const ids = (v) => (Array.isArray(v) ? [...new Set(v.filter(x => typeof x === 'string' && x))].sort() : []);
        const set = (v) => {
            const o = {};
            if (v && typeof v === 'object' && !Array.isArray(v)) for (const k of Object.keys(v)) if (v[k]) o[k] = 1;
            return o;
        };
        const out = { v: 1, picked: ids(s.picked), granted: ids(s.granted), asked: set(s.asked), tasks: set(s.tasks),
            met: set(s.met), read: set(s.read), locals: set(s.locals) };
        if (s.prologue === 'done') out.prologue = 'done';
        if (s.settled) out.settled = 1;
        return out;
    }

    /** Is the prologue on: the gate live, a prologue in the config, and not done in this save? */
    static inPrologue(config, save) {
        const j = Journey.block(config);
        return !!(j && j.live && j.prologue && Array.isArray(j.prologue.steps) && j.prologue.steps.length) &&
            Journey.clean(save).prologue !== 'done';
    }

    /**
     * The region ids open on `date`: every one with the gate off (or `all`, the debug panel's openWorld);
     * home alone in the prologue; else the hub, home, the date's base and the pass.
     */
    static open(config, save, date, all) {
        const ids = Journey.ids(config), j = Journey.block(config);
        if (!Journey.live(config) || all) return new Set(ids);
        if (Journey.inPrologue(config, save)) return new Set([j.home]);
        const s = Journey.clean(save), out = new Set([j.hub, j.home]);
        const base = Journey.base(config, date);
        if (base) out.add(base);
        for (const id of s.picked.concat(s.granted)) if (ids.includes(id)) out.add(id);
        return out;
    }

    /** Is a room open on `date`? Always with the gate off, and for a room in no region. */
    static roomOpen(config, save, date, room, all) {
        if (!Journey.live(config) || all) return true;
        const region = Journey.regionOf(config, room);
        return !region || Journey.open(config, save, date, all).has(region);
    }

    /** How many slots `stars` pays for: the thresholds reached. */
    static slots(config, stars) {
        const j = Journey.block(config);
        return ((j && Array.isArray(j.stars)) ? j.stars : []).filter(t => stars >= t).length;
    }

    /** Slots not yet spent, never below 0 (two devices may spend one slot each, offline). */
    static free(config, save, stars) {
        return Math.max(0, Journey.slots(config, stars) - Journey.clean(save).picked.length);
    }

    /** The star count the next slot opens at, or null past the last. */
    static nextAt(config, stars) {
        const j = Journey.block(config);
        const next = ((j && Array.isArray(j.stars)) ? j.stars : []).find(t => t > stars);
        return next === undefined ? null : next;
    }

    /** A region a slot can buy today: pickable, not open, and a slot free. */
    static canPick(config, save, date, id, stars) {
        return Journey.live(config) && !Journey.inPrologue(config, save) && Journey.pickable(config).includes(id) &&
            !Journey.open(config, save, date).has(id) && Journey.free(config, save, stars) > 0;
    }

    /** The save with region `id` on the pass, or null when it cannot be picked (canPick). */
    static pick(config, save, date, id, stars) {
        if (!Journey.canPick(config, save, date, id, stars)) return null;
        const s = Journey.clean(save);
        s.picked = [...new Set(s.picked.concat(id))].sort();
        return s;
    }

    /**
     * The ending: when every region but home is open on `date`, home is granted for good (the souvenir shelf
     * fills; the flight home is open all along, #565). The save, changed or not.
     */
    static finish(config, save, date) {
        const j = Journey.block(config), s = Journey.clean(save);
        if (!Journey.live(config) || Journey.inPrologue(config, s) || s.granted.includes(j.home)) return s;
        const open = Journey.open(config, s, date);
        if (!Journey.ids(config).every(id => id === j.home || open.has(id))) return s;
        s.granted = [...s.granted, j.home].sort();
        return s;
    }

    /** Has the ending been reached in this save? */
    static ended(config, save) {
        const j = Journey.block(config);
        return !!j && Journey.clean(save).granted.includes(j.home);
    }

    /**
     * A returning player's first live boot (#542 h): every region in which `painted` ({ room: cells }) has a
     * cell or `stamps` ({ id: 1 }) a stamp is granted, a save with any of either is past the prologue, and the
     * save is marked `settled`. Online (`online`) only the mark: there only the prologue and the pass open a
     * region. A marked save, or the gate off, is returned as it is.
     */
    static settle(config, save, painted, stamps, online) {
        const s = Journey.clean(save), j = Journey.block(config);
        if (!Journey.live(config) || s.settled) return s;
        s.settled = 1;
        if (online) return s;
        const renames = config.roomRenames, rooms = new Set();
        for (const [key, cells] of Object.entries(painted || {})) {
            const n = cells && typeof cells.size === 'number' ? cells.size : (Array.isArray(cells) ? cells.length : 0);
            if (n) rooms.add(Journey.renamed(key, renames));
        }
        for (const id of Object.keys(stamps || {})) {
            if (!stamps[id]) continue;
            rooms.add(Journey.renamed(id.startsWith('vending:') ? id.slice(8) : id, renames));
        }
        const granted = new Set(s.granted);
        for (const room of rooms) {
            const region = Journey.regionOf(config, room);
            if (region && region !== j.hub) granted.add(region);
        }
        s.granted = [...granted].sort();
        if (rooms.size) s.prologue = 'done';
        return s;
    }

    // ------------------------------------------------------------------ the boards (#542 g)

    /** The places a region has, by their Map labels ("Kanazawa, Shirakawa-go, Toyama"), Japan's only. */
    static placesIn(config, id) {
        if (typeof Places === 'undefined') return [];
        return Places.list(config).filter(p => !p.overseas && p.rooms.some(r => Journey.regionOf(config, r) === id)).map(p => p.label);
    }

    /**
     * The locked rows of a departures board: { key: { region, tag, ask?, hint? } } for each of `keys` (station
     * or airport rooms) whose region is not open on `date`. `ask` is the question a row that can be picked
     * puts (a slot is free); `hint` says why one cannot be. In the prologue every row is locked but the
     * prologue flight's destination once every step is done, and that row's hint names the step missing.
     * `opts.all`: debug's openWorld, nothing locked.
     */
    static lockedOn(config, save, date, keys, stars, opts) {
        const o = opts || {}, out = {}, j = Journey.block(config);
        if (!Journey.live(config) || o.all) return out;
        const s = Journey.clean(save);
        if (Journey.inPrologue(config, s)) {
            const p = Journey.prologue(config), list = Journey.checklist(config, s), ready = Journey.ready(config, s);
            const missing = Journey.missing(config, s), count = list.filter(st => st.done).length;
            for (const key of keys) {
                if (p.flight && key === p.flight.to && ready) continue;
                out[key] = { region: Journey.regionOf(config, key), tag: 'not yet',
                    hint: p.flight && key === p.flight.to && missing
                        ? `not yet: ${missing.label}${missing.where ? `, ${missing.where}` : ''}`
                        : `finish getting ready first: ${count} of ${list.length}` };
            }
            return out;
        }
        const open = Journey.open(config, s, date), free = Journey.free(config, s, stars), next = Journey.nextAt(config, stars);
        for (const key of keys) {
            const region = Journey.regionOf(config, key);
            if (!region || open.has(region)) continue;
            const name = Journey.name(config, region);
            if (free > 0 && Journey.pickable(config).includes(region)) {
                const places = Journey.placesIn(config, region);
                out[key] = { region, tag: 'not on pass', ask: `add ${name} to your pass?${places.length ? ` ${places.join(', ')}` : ''}` };
            } else {
                out[key] = { region, tag: 'not on pass',
                    hint: next !== null ? `next region at ${next} stars, you have ${stars}` : 'no slot left on your pass' };
            }
        }
        return out;
    }

    /**
     * The lines over the Achievements list: the pass ("RAIL PASS 2 of 6 regions · 5 stars · next region at
     * 6", home not counted) and a free slot; in the prologue the checklist count. [] while the gate is off.
     */
    static header(config, save, date, stars) {
        if (!Journey.live(config)) return [];
        const s = Journey.clean(save), j = Journey.block(config);
        if (Journey.inPrologue(config, s)) {
            const list = Journey.checklist(config, s);
            return [{ text: `GETTING READY ${list.filter(st => st.done).length} of ${list.length} · ${stars} stars`, color: '#ffd700' }];
        }
        const open = Journey.open(config, s, date), ids = Journey.ids(config).filter(id => id !== j.home);
        const next = Journey.nextAt(config, stars), free = Journey.free(config, s, stars);
        const lines = [{ text: `RAIL PASS ${ids.filter(id => open.has(id)).length} of ${ids.length} regions · ${stars} stars` +
            (next !== null && ids.some(id => !open.has(id)) ? ` · next region at ${next}` : ''), color: '#ffd700' }];
        const locked = Journey.pickable(config).some(id => !open.has(id));
        if (free > 0 && locked) lines.push({ text: `${free} region${free === 1 ? '' : 's'} to pick at any departures board`, color: '#66ff88' });
        else if (Journey.ended(config, s)) lines.push({ text: 'every region is on your pass', color: '#66ff88' });
        return lines;
    }

    // ------------------------------------------------------------------ stars (#542 e)

    /** Explorer's ladder: one star at each of these shares of a region's outdoor cells (#574). */
    static EXPLORE = [0.03, 0.1, 0.25];
    /**
     * The other ladders (#574), in the overlay's order: one star at each goal, read from a count of the save
     * (Small Talk, Reader), the painted rooms (Sightseer) or the shop's counters (`state`, JourneyManager.state).
     */
    static LADDERS = [
        { id: 'sightseer', title: 'Sightseer', goals: [3, 6, 12], desc: (g) => `Set foot in ${g} towns or districts` },
        { id: 'smalltalk', title: 'Small Talk', goals: [3, 8, 15, 30], desc: (g) => `Talk to ${g} townsfolk` },
        { id: 'reader', title: 'Reader', goals: [1, 5, 15, 30],
          desc: (g) => (g === 1 ? 'Hear a blog post to the end' : `Hear ${g} blog posts to the end`) },
        { id: 'stamps', title: 'Stamp Collector', goals: [3, 6, 10], desc: (g) => `Collect ${g} stamps on your stamp card` },
        { id: 'snacks', title: 'Snack Break', goals: [1, 5, 12], desc: (g) => (g === 1 ? 'Eat or drink something' : `Eat or drink ${g} things`) },
        { id: 'fishing', title: 'Gone Fishing', goals: [1, 5, 15], desc: (g) => (g === 1 ? 'Land a fish' : `Land ${g} fish`) },
        { id: 'work', title: 'On the Clock', goals: [5, 20, 50], desc: (g) => `Merge ${g} tickets at work` },
    ];

    /** A ladder's tier: "I", "II", ... (then the number). */
    static numeral(i) {
        return ['I', 'II', 'III', 'IV'][i] || String(i + 1);
    }

    /** The member a runtime NPC is (Hello): one of config.members, of the travelling cast, never a stand-in. */
    static memberOf(config, npc) {
        if (!npc || npc.staff || npc.local || npc.standIn || npc.opponent || npc.drinkingGameOpponent) return null;
        const base = Trips.baseOf(npc.baseSpriteKey || npc.sprite);
        return ((config && config.members) || []).includes(base) ? base : null;
    }

    /** A region's outdoor rooms: those of a `places` entry (a town, a city's districts). */
    static outdoor(config, id) {
        const cities = (config && config.cities) || {}, out = new Set();
        for (const key of Object.keys((config && config.places) || {})) {
            for (const room of cities[key] ? (cities[key].rooms || []).map(m => m.room) : [key]) out.add(room);
        }
        return (Journey.regions(config).rooms[id] || []).filter(room => out.has(room));
    }

    /**
     * The progression's achievement rows ({ name, desc, value, total, complete }, the overlay's shape, with
     * `ladder` on each tier of a ladder and `region` on an Explorer's), listed before the shop's: Explorer per
     * region at each EXPLORE share (`perRoom`, AchievementManager.paintProgress's), the LADDERS, Hello per
     * member. `state` is JourneyManager.state ({ stamps, paychecks, eaten, caught }; missing counts 0). None
     * while the gate is off.
     */
    static rows(config, save, perRoom, state) {
        if (!Journey.live(config)) return [];
        const s = Journey.clean(save), st = state || {}, per = perRoom || {}, out = [];
        const tier = (ladder, title, i, goal, desc, n, extra) => Object.assign({ name: `${title} ${Journey.numeral(i)}`,
            desc, value: Math.min(n, goal), total: goal, complete: n >= goal, ladder }, extra || {});
        let visited = 0;
        for (const id of Journey.ids(config)) {
            let painted = 0, total = 0;
            for (const room of Journey.outdoor(config, id)) {
                const r = per[room];
                if (!r) continue;
                painted += r.painted; total += r.total;
                if (r.painted > 0) visited++;
            }
            const name = Journey.name(config, id);
            Journey.EXPLORE.forEach((share, i) => {
                const goal = Math.max(1, Math.ceil(total * share));
                out.push(tier(`explorer:${id}`, `Explorer: ${name}`, i, goal, `Step on ${goal} street tiles in ${name}`,
                    total > 0 ? painted : 0, { region: id }));
            });
        }
        const counts = {
            sightseer: visited,
            smalltalk: Object.keys(s.locals).length,
            reader: Object.keys(s.read).length,
            stamps: Object.keys(st.stamps || {}).filter(k => st.stamps[k]).length,
            snacks: st.eaten || 0,
            fishing: st.caught || 0,
            work: st.paychecks || 0,
        };
        for (const l of Journey.LADDERS) l.goals.forEach((goal, i) => out.push(tier(l.id, l.title, i, goal, l.desc(goal), counts[l.id])));
        // a member on some trips but not all is met only on those: the row says which
        const trips = Trips.of(config);
        for (const m of (config.members || [])) {
            const name = Trips.displayName(m), on = trips.filter(t => t.members.includes(m));
            const desc = on.length && on.length < trips.length ? `Talk to ${name} on ${Trips.list(on.map(t => t.name))}` : `Talk to ${name}`;
            out.push({ name: `Hello, ${name}`, desc, value: s.met[m] ? 1 : 0, total: 1, complete: !!s.met[m] });
        }
        return out;
    }

    /** How many stars: the rows complete. */
    static stars(rows) {
        return (rows || []).filter(r => r && r.complete).length;
    }

    // ------------------------------------------------------------------ the prologue (#564)

    /**
     * The prologue's scope, from config `journey.prologue`, or null when there is none (or it names a room
     * that is not there): { room, x, y, standIn, flight: { from, to }, intro, steps }. Each step is
     * { id, member, room, x, y, label, where, needs, ask, wait, done }. The cast itself is
     * Trips.prologueCast (built in Trips.js, which every page loads).
     */
    static prologue(config) {
        const j = Journey.block(config), p = j && j.prologue, rooms = (config && config.rooms) || {};
        if (!p || !rooms[p.room] || !Array.isArray(p.steps)) return null;
        const steps = p.steps.filter(s => s && s.id && s.member && rooms[s.room]).map(s => Object.assign({}, s, {
            member: String(s.member).toLowerCase(), needs: s.needs || {},
            ask: s.ask || [], wait: s.wait || s.ask || [], done: s.done || s.ask || [],
        }));
        if (!steps.length) return null;
        return { room: p.room, x: p.x, y: p.y, standIn: p.standIn || null, flight: p.flight || null,
            intro: p.intro || {}, steps };
    }

    /**
     * Does a step's `needs` hold in `state` ({ stamps, paychecks, steps })? `{ stamp: id }` a stamp on the
     * card, `{ paychecks: n }` that many tickets merged over every job, `{ steps: true }` every other step
     * done (`state.steps`). No needs: nothing to do but be asked.
     */
    static met(needs, state) {
        const st = state || {};
        if (!needs) return true;
        if (needs.stamp && !(st.stamps || {})[needs.stamp]) return false;
        if (needs.paychecks && !((st.paychecks || 0) >= needs.paychecks)) return false;
        if (needs.steps && !st.steps) return false;
        return true;
    }

    /**
     * Mark the steps that are done now: asked, and their needs met. Marks stick, and a step that is done
     * may finish the one that waits on the rest. { save, done: [step] } with `done` the steps newly marked.
     */
    static progress(config, save, state) {
        const p = Journey.prologue(config), s = Journey.clean(save), done = [];
        if (!p) return { save: s, done };
        for (let changed = true; changed;) {
            changed = false;
            for (const step of p.steps) {
                if (s.tasks[step.id] || !s.asked[step.id]) continue;
                const rest = p.steps.every(o => o === step || s.tasks[o.id]);
                if (!Journey.met(step.needs, Object.assign({}, state, { steps: rest }))) continue;
                s.tasks[step.id] = 1;
                done.push(step);
                changed = true;
            }
        }
        return { save: s, done };
    }

    /** The checklist: [{ id, member, label, where, done }] in step order. */
    static checklist(config, save) {
        const p = Journey.prologue(config), s = Journey.clean(save);
        return p ? p.steps.map(st => ({ id: st.id, member: st.member, label: st.label || st.id, where: st.where || '',
            done: !!s.tasks[st.id] })) : [];
    }

    /** Is every step done (the flight may go)? */
    static ready(config, save) {
        const list = Journey.checklist(config, save);
        return list.length > 0 && list.every(st => st.done);
    }

    /** The first step not done yet, or null. */
    static missing(config, save) {
        return Journey.checklist(config, save).find(st => !st.done) || null;
    }

    /**
     * What a step's giver says, talked to with the save as it is: `done` once it is done; `wait` for a step
     * that waits on the rest before they are; `ask` otherwise (the first time, and as a reminder).
     */
    static lines(config, step, save) {
        const s = Journey.clean(save);
        if (s.tasks[step.id]) return step.done;
        const p = Journey.prologue(config);
        const rest = !!p && p.steps.every(o => o.id === step.id || s.tasks[o.id]);
        return step.needs && step.needs.steps && !rest ? step.wait : step.ask;
    }

    /** May the prologue be skipped? Offline, in it. Online there is no skip. */
    static canSkip(config, save, win) {
        return Journey.inPrologue(config, save) && !Journey.online(win);
    }

    /** The save with the prologue skipped: every step asked and done, and the mark. */
    static skip(config, save) {
        const p = Journey.prologue(config), s = Journey.clean(save);
        for (const st of (p ? p.steps : [])) { s.asked[st.id] = 1; s.tasks[st.id] = 1; }
        s.prologue = 'done';
        return s;
    }

    /** The save with the prologue done (landed). */
    static land(config, save) {
        const s = Journey.clean(save);
        s.prologue = 'done';
        return s;
    }

    /**
     * Where the player starts: the prologue's cell in the prologue (whatever the date); after it beside the
     * cast in an open room (Trips.startFor with the pass as its filter). `opts.played` as startFor's,
     * `opts.all` debug's openWorld.
     */
    static startFor(config, save, date, opts) {
        const o = opts || {}, p = Journey.prologue(config);
        if (p && Journey.inPrologue(config, save)) return { room: p.room, x: p.x, y: p.y };
        return Trips.startFor(config, date, { played: o.played, open: (room) => Journey.roomOpen(config, save, date, room, o.all) });
    }

    /**
     * May the player be put back at their saved place in `room`? In the prologue only at home; after it only
     * in a region open today.
     */
    static placeOk(config, save, date, room, all) {
        if (!Journey.live(config) || all) return true;
        return Journey.roomOpen(config, save, date, room, all);
    }

    /** Is this page the online site? Only its build defines window.GAME_ONLINE and window.Online. */
    static online(win) {
        return !!(win && (win.GAME_ONLINE || win.Online));
    }
}

if (typeof window !== 'undefined') window.Journey = Journey;
