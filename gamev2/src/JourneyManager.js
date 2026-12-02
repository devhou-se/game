/**
 * JourneyManager — the progression in the running game (#542, #564; docs/progression.md). `scene.journey`.
 *
 * Holds the `gamev2_journey` save (Journey.clean's shape), records what the rules count — the members met,
 * the posts heard to the end, the townsfolk talked to — and once a second (tick) toasts what has changed
 * through the shop's notices. The rules themselves are Journey's (src/utils/Journey.js); this only keeps the
 * save and asks them.
 *
 * Everything is recorded whether or not the gate is on (`journey.live`), so the switch counts what came
 * before it; nothing is shown while it is off.
 *
 * The prologue (#564): built before anything resolves an NPC, it turns the scope on (setPrologue) when the
 * save is in it; a step's giver says what fits the checklist (talking), a step done is toasted (tick), and
 * the prologue's flight ends it under the curtain (flew) and shows the arrival page when it lifts (landed).
 * Offline it can be skipped (skip).
 */
class JourneyManager {
    static KEY = 'gamev2_journey';

    constructor(scene) {
        this.scene = scene;
        this.config = scene.config;
        this.save = JourneyManager.read();
        this.starred = null;   // the rows complete at the last tick: a toast is for a row that was not
        this.slotsFree = null; // the free slots at the last tick: a toast when one opens
        this.arriving = false; // the prologue's flight is in the air: the arrival page when it lands
        // the first live boot settles a returning player (#542 h: offline, where they have been is granted and
        // the prologue is behind them; online only the mark), and the ending is checked, before the start
        this.update(Journey.settle(this.config, this.save, JourneyManager.stored('gamev2_painted_tiles'),
            (JourneyManager.stored('gamev2_shop') || {}).stamps, Journey.online(typeof window !== 'undefined' ? window : null)));
        this.update(Journey.finish(this.config, this.save, gameDate()));
        setPrologue(this.inPrologue() ? Journey.prologue(this.config) : null);
        if (scene.time) scene.time.addEvent({ delay: 1000, loop: true, callback: () => this.tick() });
    }

    /** The save in storage, clean (a fresh one when there is none or it cannot be read). */
    static read() {
        try { return Journey.clean(JSON.parse(localStorage.getItem(JourneyManager.KEY) || 'null')); } catch (e) { return Journey.clean(null); }
    }

    /** Another save's blob as stored (settle reads the painted cells and the stamp card before their owners load), or null. */
    static stored(key) {
        try { return JSON.parse(localStorage.getItem(key) || 'null'); } catch (e) { return null; }
    }

    live() { return Journey.live(this.config); }

    /** Where the player starts on the game date (Journey.startFor: the prologue's cell, or beside the cast where it is open). */
    startFor(played) {
        return Journey.startFor(this.config, this.save, gameDate(), { played, all: this.all() });
    }

    /** May the player be put back at a saved place in `room` (Journey.placeOk)? */
    placeOk(room) {
        return Journey.placeOk(this.config, this.save, gameDate(), room, this.all());
    }

    /** Keep `save` as the save, written at once when it differs (it is a few hundred bytes). */
    update(save) {
        const next = Journey.clean(save);
        if (JSON.stringify(next) === JSON.stringify(this.save)) return false;
        this.save = next;
        try { localStorage.setItem(JourneyManager.KEY, JSON.stringify(next)); } catch (e) { /* storage blocked: this session only */ }
        return true;
    }

    /**
     * The save as storage has it now (online: another device's merge). A prologue finished on another device
     * ends here where the player stands.
     */
    reload() {
        const was = this.inPrologue();
        this.save = JourneyManager.read();
        if (was && !this.inPrologue()) {
            this.endPrologue();
            if (this.scene.shop) this.scene.shop.notices.push('checklist done on another device');
        }
    }

    /** Is the prologue on? */
    inPrologue() { return Journey.inPrologue(this.config, this.save); }

    /** May it be skipped here (offline, in it)? */
    canSkip() { return Journey.canSkip(this.config, this.save, typeof window !== 'undefined' ? window : null); }

    /**
     * What the checklist's needs and the progression's ladders are read from: the stamp card, the tickets
     * merged over every job, and things eaten or drunk and fish landed (0 with no shop).
     */
    state() {
        const shop = this.scene.shop, jobs = (shop && shop.career && shop.career.jobs) || {};
        const sum = (counts, ids) => ids.reduce((n, id) => n + ((counts || {})[id] || 0), 0);
        return { stamps: (shop && shop.stamps) || {}, paychecks: Object.keys(jobs).reduce((n, id) => n + (jobs[id].merged || 0), 0),
            eaten: shop && shop.consumables ? sum(shop.used, shop.consumables().map(i => i.id)) : 0,
            caught: shop ? sum(shop.caught, Object.keys(shop.caught || {})) : 0 };
    }

    /** Mark the steps done now, each with a toast ("checklist: travel money done, 2 of 4"). */
    progress() {
        if (!this.inPrologue()) return;
        const r = Journey.progress(this.config, this.save, this.state());
        if (!r.done.length) return;
        this.update(r.save);
        const list = Journey.checklist(this.config, this.save), n = list.filter(st => st.done).length, shop = this.scene.shop;
        for (const st of r.done) if (shop) shop.notices.push(`checklist: ${st.label} done, ${n} of ${list.length}`);
        if (Journey.ready(this.config, this.save) && shop) shop.notices.push('everyone is ready: the flight is boarding at the airport gate');
    }

    /**
     * A conversation is starting (DialogueManager.show): a member is met; a prologue step's giver is asked,
     * and says what fits (Journey.lines: the task, waiting for the rest, or done).
     */
    talking(npc) {
        const member = Journey.memberOf(this.config, npc);
        if (member && !this.save.met[member]) this.update(Object.assign({}, this.save, { met: Object.assign({}, this.save.met, { [member]: 1 }) }));
        if (!npc || !npc.step || !this.inPrologue()) return;
        const p = Journey.prologue(this.config), step = p && p.steps.find(st => st.id === npc.step);
        if (!step) return;
        if (!this.save.asked[step.id]) this.update(Object.assign({}, this.save, { asked: Object.assign({}, this.save.asked, { [step.id]: 1 }) }));
        this.progress();
        const lines = Journey.lines(this.config, step, this.save);
        if (lines && lines.length) npc.dialogue = lines.slice();
    }

    /** The friends who fly with you: the other step-givers on the prologue's flight (none on any other). */
    companions(from, to) {
        const p = Journey.prologue(this.config);
        if (!this.inPrologue() || !p || !p.flight || p.flight.from !== from || p.flight.to !== to) return [];
        const played = Trips.baseOf(this.scene.player && this.scene.player.baseSpriteKey);
        return p.steps.map(st => (st.member === played ? p.standIn : st.member)).filter(Boolean);
    }

    /** The prologue's scope ends: the cast back to the date, the menu with Time Travel again. */
    endPrologue() {
        setPrologue(null);
        const s = this.scene;
        if (s.player && s.syncNpcPresence) s.syncNpcPresence();
        if (s.menuManager) s.menuManager.rebuild();
        if (s.layoutHUD && s.hudText) s.layoutHUD();
    }

    /** A flight took off; the room is already the destination (AirTravel.go, under the curtain). */
    flew(from, to) {
        const p = Journey.prologue(this.config);
        if (!this.inPrologue() || !p || !p.flight || p.flight.from !== from || p.flight.to !== to) return;
        this.update(Journey.land(this.config, this.save));
        this.endPrologue();
        this.arriving = true;
    }

    /** The curtain lifted after a flight: the arrival page, after the prologue's. */
    landed() {
        if (!this.arriving) return;
        this.arriving = false;
        if (this.scene.intro) this.scene.intro.show({ arrival: true });
    }

    /** Menu → Skip Prologue (offline): every step done, and the player in Japan as if they had flown. */
    skip() {
        if (!this.canSkip()) return;
        const p = Journey.prologue(this.config), s = this.scene;
        this.update(Journey.skip(this.config, this.save));
        const to = p && p.flight && AirTravel.registry(this.config)[p.flight.to];
        if (to && s.roomManager) s.roomManager.switchRoomInstant(p.flight.to, to.arrive[0], to.arrive[1]);
        this.endPrologue();
        if (s.intro) s.intro.show({ arrival: true });
    }

    /** A conversation was heard to its last line (DialogueManager.advance): its posts are read. */
    heard(npc) {
        const ids = ((npc && npc.posts) || []).map(p => p && p.id).filter(id => typeof id === 'string' && id);
        if (!ids.some(id => !this.save.read[id])) return;
        const read = Object.assign({}, this.save.read);
        for (const id of ids) read[id] = 1;
        this.update(Object.assign({}, this.save, { read }));
    }

    /** A townsperson said a line (NPCManager.say). Names are unique in the world. */
    chatted(npc) {
        if (!npc || !npc.local || !npc.name || this.save.locals[npc.name]) return;
        this.update(Object.assign({}, this.save, { locals: Object.assign({}, this.save.locals, { [npc.name]: 1 }) }));
    }

    /** Every achievement row (AchievementManager.rows) and the star count. */
    stars() {
        const am = this.scene.achievementManager;
        return am ? Journey.stars(am.rows()) : 0;
    }

    /** Is debug's openWorld on (every region open; offline only, debug never turns on online)? */
    all() {
        const d = this.scene.debugManager;
        return !!(d && d.on && d.on('openWorld'));
    }

    /** The open regions today. */
    open() {
        return Journey.open(this.config, this.save, gameDate(), this.all());
    }

    /** The locked rows of a departures board listing `keys` (Journey.lockedOn). */
    lockedOn(keys) {
        return Journey.lockedOn(this.config, this.save, gameDate(), keys, this.stars(), { all: this.all() });
    }

    /**
     * Put region `id` on the pass (a board's second SPACE). The ending is checked at once (the souvenir shelf
     * may fill). True when it was added.
     */
    pick(id) {
        const picked = Journey.pick(this.config, this.save, gameDate(), id, this.stars());
        if (!picked) return false;
        this.update(picked);
        this.finish();
        if (this.scene.souvenirs) this.scene.souvenirs.onRoomChange();
        const shop = this.scene.shop;
        if (shop) shop.notices.push(`${Journey.name(this.config, id)} is on your rail pass`);
        this.slotsFree = Journey.free(this.config, this.save, this.stars());
        return true;
    }

    /** The ending (Journey.finish): when every region is open, home is granted for good, with a toast. */
    finish() {
        const was = Journey.ended(this.config, this.save);
        this.update(Journey.finish(this.config, this.save, gameDate()));
        if (!was && Journey.ended(this.config, this.save) && this.scene.shop) {
            const j = Journey.block(this.config);
            this.scene.shop.notices.push(`every region is on your pass: a souvenir from each waits at home in ${Journey.name(this.config, j.home)}`);
        }
    }

    /** The lines over the Achievements list (the rail pass, #542 g): none while the gate is off. */
    header() {
        return Journey.header(this.config, this.save, gameDate(), this.stars());
    }

    /** Once a second: a star earned on one of the progression's rows is toasted (the others toast themselves). */
    tick() {
        if (!this.live()) return;
        this.progress();
        const am = this.scene.achievementManager, shop = this.scene.shop;
        if (!am || !shop) return;
        const rows = am.rows(), stars = Journey.stars(rows);
        // the progression's rows come after Paint the Board and before the shop's (AchievementManager.rows)
        const done = new Set(rows.slice(1, rows.length - am.itemProgress().length).filter(r => r.complete).map(r => r.name));
        if (this.starred) for (const name of done) if (!this.starred.has(name)) shop.notices.push(`★ achievement: ${name}`);
        this.starred = done;
        // a slot opening while some region is still locked
        if (Journey.inPrologue(this.config, this.save)) return;
        const free = Journey.free(this.config, this.save, stars);
        const locked = Journey.pickable(this.config).some(id => !this.open().has(id));
        if (this.slotsFree != null && free > this.slotsFree && locked) shop.notices.push('a new slot on your rail pass: pick a region at any departures board');
        this.slotsFree = free;
    }
}

if (typeof window !== 'undefined') window.JourneyManager = JourneyManager;
