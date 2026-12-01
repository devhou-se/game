/**
 * Online — the online site's gate and save sync (#559). Only the online build loads this file
 * (online/web/build.js); the game on game.devhou.se never defines `window.Online`, and the few places in the
 * game that read it (the menu, the creator's name, the title) do nothing without it.
 *
 * The gate runs before the game: it takes the one-tab lock, signs the player in through the backend
 * (GitHub OAuth, a PKCE-style verifier binding the sign-in to this browser), pulls the save into
 * localStorage, and only then loads the unchanged game bundle, which boots from localStorage as it always
 * has. Then a tick every 2 s compares the save keys with what the server last agreed and pushes what
 * changed, merging (Merge.js) when another device got there first.
 *
 * The save is five parts, each with a server revision (gamev2/docs/online.md has the whole design):
 *   shop      gamev2_shop
 *   painted   gamev2_painted_tiles
 *   character gamev2_custom_character without its name (the name is the GitHub login)
 *   location  gamev2_location
 *   journey   gamev2_journey (the prologue, the rail pass and what it counts: #542, #564)
 * Storage, fetch and the clock are reached through `Online.env`, which the unit tests replace.
 *
 * Playing together (#561) rides the same pack: the live socket (Live.js), the other players drawn
 * (Peers.js), Menu → Players (Players.js) and the emote wheel (Wheel.js). The game reaches them only through the seam statics below,
 * which `OnlineSeam.call` finds on `window.Online`; offline there is no `Online` and every seam does nothing.
 */
class Online {
    static PARTS = ['shop', 'painted', 'character', 'location', 'journey'];
    static KEYS = { shop: 'gamev2_shop', painted: 'gamev2_painted_tiles', character: 'gamev2_custom_character', location: 'gamev2_location',
        journey: 'gamev2_journey' };
    /** The least time between two pushes of a part, ms. */
    static GAP = { shop: 2000, character: 2000, location: 10000, painted: 30000, journey: 2000 };
    static MAX_RETRY = 60000;
    /** All keepalive requests of a closing page together stay under the browser's 64 KB. */
    static KEEPALIVE_BUDGET = 60 * 1024;
    static SESSION_KEY = 'gamev2_session';
    static RECORD_KEY = 'gamev2_online';
    static BASE_KEY = 'gamev2_online_base_';
    static STASH_KEY = 'gamev2_online_stash_';
    static VERIFIER_KEY = 'gamev2_login_verifier';
    /** Cleared with another account's save, besides the five part keys. */
    static FLAGS = ['gamev2_character', 'gamev2_creator_seen', 'gamev2_intro_seen'];
    static MSG = {
        tab: 'The game is already open in another tab. Close it, then reload.',
        unfinished: 'Sign-in did not finish. Try again.',
        ended: 'Your session ended. Sign in again.',
        unreachable: "Can't reach the server.",
        offline: "can't reach the server: progress is kept on this device until it is back",
        back: 'back online: progress saved',
        signedOut: 'signed out: sign in again to keep saving',
        banned: "This account can't play online.",
    };

    static env = null;
    static cfg = null;
    static title = null;
    static user = null;
    static session = null;

    /** The browser's storage, network and clock (the unit tests set Online.env instead). */
    static browserEnv() {
        const w = window, d = w.document;
        return {
            local: w.localStorage,
            session: w.sessionStorage,
            fetch: (url, opts) => w.fetch(url, opts),
            now: () => Date.now(),
            setTimeout: (fn, ms) => w.setTimeout(fn, ms),
            clearTimeout: (id) => w.clearTimeout(id),
            setInterval: (fn, ms) => w.setInterval(fn, ms),
            socket: (url) => new w.WebSocket(url),
            random: (n) => w.crypto.getRandomValues(new Uint8Array(n)),
            sha256: async (text) => new Uint8Array(await w.crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))),
            locks: w.navigator.locks || null,
            location: w.location,
            replaceUrl: (url) => w.history.replaceState(null, '', url),
            assign: (url) => w.location.assign(url),
            reload: () => w.location.reload(),
            document: d,
            on: (target, event, fn) => (target === 'document' ? d : w).addEventListener(event, fn),
            hidden: () => d.visibilityState === 'hidden',
            status: (text) => { const el = d.getElementById('loader-status'); if (el) el.textContent = text; },
            preload: (files) => {
                for (const file of files) {
                    const link = d.createElement('link');
                    Object.assign(link, { rel: 'preload', as: 'fetch', href: file, crossOrigin: 'anonymous' });
                    d.head.appendChild(link);
                }
            },
            loadGame: (src) => {
                const s = d.createElement('script');
                s.src = src;
                d.body.appendChild(s);
            },
            scene: () => (w.game && w.game.scene && w.game.scene.scenes && w.game.scene.scenes[0]) || null,
        };
    }

    static e() { return Online.env || (Online.env = Online.browserEnv()); }

    // ------------------------------------------------------------ helpers

    static b64url(bytes) {
        let bin = '';
        for (const b of bytes) bin += String.fromCharCode(b);
        return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    }

    static parse(text) {
        if (text == null) return null;
        try { return JSON.parse(text); } catch (e) { return null; }
    }

    static get(key) { try { return Online.e().local.getItem(key); } catch (e) { return null; } }
    static set(key, value) { try { Online.e().local.setItem(key, value); } catch (e) { /* storage full or blocked */ } }
    static remove(key) { try { Online.e().local.removeItem(key); } catch (e) { /* blocked */ } }

    /** A part as the game has it now: the parsed key, the character without its name; null when there is none. */
    static readLocal(part) {
        const v = Online.parse(Online.get(Online.KEYS[part]));
        if (part === 'character') {
            if (!v || typeof v !== 'object') return null;
            const { name, ...look } = v;
            return look;
        }
        return v == null ? null : v;
    }

    /** Put a part where the game reads it. The character is saved under the login, as the game's own creation. */
    static writeLocal(part, value) {
        const key = Online.KEYS[part];
        if (part === 'character') {
            if (value == null) {
                Online.remove(key);
                Online.remove('gamev2_character');
                Online.remove('gamev2_creator_seen');
                return;
            }
            const login = (Online.user && Online.user.login) || '';
            Online.set(key, JSON.stringify({ ...value, name: login }));
            Online.set('gamev2_character', 'custom');
            Online.set('gamev2_creator_seen', '1');
            return;
        }
        if (value == null) Online.remove(key);
        else Online.set(key, JSON.stringify(value));
    }

    static baseText(part) {
        const t = Online.get(Online.BASE_KEY + part);
        return t == null ? 'null' : t;
    }
    static setBase(part, text) {
        if (text === 'null') Online.remove(Online.BASE_KEY + part);
        else Online.set(Online.BASE_KEY + part, text);
    }

    static isDirty(part) { return OnlineMerge.canon(Online.readLocal(part)) !== Online.baseText(part); }

    // ------------------------------------------------------------ the record

    static readRecord() {
        const r = Online.parse(Online.get(Online.RECORD_KEY));
        return r && r.v === 1 && typeof r.user === 'string' && r.parts && typeof r.parts === 'object' ? r : null;
    }
    static saveRecord() { if (Online.rec) Online.set(Online.RECORD_KEY, JSON.stringify(Online.rec)); }
    static st(part) {
        const parts = Online.rec.parts;
        if (!parts[part] || typeof parts[part] !== 'object') parts[part] = { rev: 0, ts: 0, dirtyAt: null, pending: null };
        return parts[part];
    }

    /**
     * Make the cache this account's (`uid`) before anything is sent or read. Another account's cache is set
     * aside whole when it has unsent changes, then cleared; this account's set-aside cache comes back.
     */
    static switchAccount(uid) {
        const rec = Online.readRecord();
        if (rec && rec.user === uid) { Online.rec = rec; return; }
        if (rec) {
            const unsent = Online.PARTS.some((p) => (rec.parts[p] && rec.parts[p].pending) || Online.isDirty(p));
            if (unsent) {
                const stash = { record: rec, keys: {}, bases: {} };
                for (const p of Online.PARTS) {
                    stash.keys[Online.KEYS[p]] = Online.get(Online.KEYS[p]);
                    stash.bases[p] = Online.get(Online.BASE_KEY + p);
                }
                Online.set(Online.STASH_KEY + rec.user, JSON.stringify(stash));
            }
        }
        if (rec) {
            for (const p of Online.PARTS) { Online.remove(Online.KEYS[p]); Online.remove(Online.BASE_KEY + p); }
            for (const k of Online.FLAGS) Online.remove(k);
            Online.remove(Online.RECORD_KEY);
        }
        const stash = Online.parse(Online.get(Online.STASH_KEY + uid));
        if (stash && stash.record && stash.record.user === uid) {
            for (const [k, v] of Object.entries(stash.keys || {})) if (v != null) Online.set(k, v);
            for (const [p, v] of Object.entries(stash.bases || {})) if (v != null) Online.set(Online.BASE_KEY + p, v);
            Online.rec = stash.record;
        } else {
            Online.rec = { v: 1, user: uid, parts: {} };
        }
        Online.remove(Online.STASH_KEY + uid);
        Online.saveRecord();
    }

    // ------------------------------------------------------------ the network

    /** One request to the backend: { status, data } (data null when the body is not JSON); throws on no answer. */
    static async request(method, path, body, opts = {}) {
        const env = Online.e();
        const headers = {};
        if (body != null) headers['Content-Type'] = 'application/json';
        if (opts.auth !== false && Online.session) headers.Authorization = 'Bearer ' + Online.session.token;
        const init = { method, headers, mode: 'cors', cache: 'no-store' };
        if (body != null) init.body = body;
        if (opts.keepalive) init.keepalive = true;
        let timer = null;
        const timeout = new Promise((ok, fail) => {
            timer = env.setTimeout(() => fail(new Error('timeout')), opts.timeout || 15000);
        });
        try {
            const res = await Promise.race([env.fetch(Online.cfg.api + path, init), timeout]);
            let data = null;
            try { data = await res.json(); } catch (e) { /* 204, or not JSON */ }
            return { status: res.status, data };
        } finally {
            env.clearTimeout(timer);
        }
    }

    static readSession() {
        const s = Online.parse(Online.get(Online.SESSION_KEY));
        if (!s || s.v !== 1 || s.api !== Online.cfg.api || typeof s.token !== 'string' || !s.user || s.user.id == null) return null;
        return s;
    }

    // ------------------------------------------------------------ the gate

    /** Run the gate (window.GAME_ONLINE set by the build). Resolves once the game is loading or the login page is up. */
    static async boot() {
        const env = Online.e();
        Online.cfg = Online.cfg || (typeof window !== 'undefined' && window.GAME_ONLINE) || {};
        Online.title = Online.cfg.title || null;
        // one tab at a time: two games over one localStorage undo each other's saves
        if (env.locks && !(await Online.takeLock())) return Online.showLogin(Online.MSG.tab, { tab: true });

        const hash = (env.location && env.location.hash) || '';
        const clean = () => env.replaceUrl(env.location.pathname + env.location.search);
        const login = /^#login=([A-Za-z0-9_-]{1,128})$/.exec(hash);
        if (login) {
            clean();
            let verifier = null;
            try { verifier = env.session.getItem(Online.VERIFIER_KEY); env.session.removeItem(Online.VERIFIER_KEY); } catch (e) { /* blocked */ }
            if (!verifier) return Online.showLogin(Online.MSG.unfinished);
            let res = null;
            try {
                res = await Online.request('POST', '/v1/session', JSON.stringify({ code: login[1], verifier }), { auth: false, timeout: 8000 });
            } catch (e) { return Online.showLogin(Online.MSG.unreachable); }
            if (res.status !== 200 || !res.data || typeof res.data.token !== 'string' || !res.data.user) {
                return Online.showLogin(Online.MSG.unfinished);
            }
            Online.set(Online.SESSION_KEY, JSON.stringify({ v: 1, api: Online.cfg.api, token: res.data.token, user: res.data.user }));
        } else if (/^#login_error=/.test(hash)) {
            clean();
            return Online.showLogin(hash === '#login_error=banned' ? Online.MSG.banned : Online.MSG.unfinished);
        }
        Online.session = Online.readSession();
        if (!Online.session) return Online.showLogin();
        return Online.start();
    }

    /** The Web Lock held for the page's life; false when another tab has it. */
    static takeLock() {
        return new Promise((resolve) => {
            try {
                Online.e().locks.request('gamev2_online', { ifAvailable: true }, (lock) => {
                    if (!lock) { resolve(false); return null; }
                    resolve(true);
                    return new Promise(() => {});   // never released: the page holds it until it goes
                }).catch(() => resolve(true));
            } catch (e) { resolve(true); }
        });
    }

    /** Signed in: resend what a closed tab left unanswered, pull the save, reconcile, start the game. */
    static async start() {
        const env = Online.e();
        Online.hideLogin();
        if (!Online.preloaded) {
            Online.preloaded = true;
            const b = (typeof window !== 'undefined' && window.GAME_BUILD) || {};
            env.preload([b.data, b.images].filter(Boolean));
        }
        env.status('loading your save…');
        Online.switchAccount(String(Online.session.user.id));
        let res;
        try {
            for (const part of Online.PARTS) {
                const st = Online.st(part);
                if (!st.pending) continue;
                const sent = await Online.request('PUT', '/v1/state/' + part, st.pending.body, { timeout: 8000 });
                if (sent.status === 401) return Online.ended();
                if (sent.status === 200 && sent.data) Online.landed(part, st.pending, sent.data.rev);
                else if (sent.status === 409 || (sent.status >= 400 && sent.status < 500)) st.pending = null;
                else throw new Error('status ' + sent.status);
                Online.saveRecord();
            }
            res = await Online.request('GET', '/v1/state', null, { timeout: 8000 });
        } catch (e) {
            return Online.showLogin(Online.MSG.unreachable, { retry: true });
        }
        if (res.status === 401) return Online.ended();
        if (res.status !== 200 || !res.data || !res.data.user) return Online.showLogin(Online.MSG.unreachable, { retry: true });
        Online.user = res.data.user;
        Online.reconcile(res.data.parts || {});
        env.loadGame(Online.cfg.game);
        Online.startSync();
    }

    static ended() {
        Online.remove(Online.SESSION_KEY);
        Online.session = null;
        if (typeof OnlineLive !== 'undefined') OnlineLive.stop('ended');
        return Online.showLogin(Online.MSG.ended);
    }

    /** A write the server took: what it sent is the base now, at `rev`. */
    static landed(part, pending, rev) {
        const st = Online.st(part);
        const sent = Online.parse(pending.body) || {};
        Online.setBase(part, OnlineMerge.canon(sent.data));
        st.rev = rev;
        st.ts = pending.ts;
        st.pending = null;
        if (!Online.isDirty(part)) st.dirtyAt = null;
    }

    /** The server's save (`parts`: { part: { rev, ts, data } }) brought into localStorage, part by part. */
    static reconcile(parts) {
        const now = Online.e().now();
        for (const part of Online.PARTS) {
            const st = Online.st(part), server = parts[part];
            const local = Online.readLocal(part), dirty = Online.isDirty(part);
            if (server && !(dirty && server.rev === st.rev)) {   // (dirty at the same rev: ours is newer, the tick pushes it)
                if (!dirty) {
                    Online.writeLocal(part, server.data);
                } else {
                    const base = Online.parse(Online.baseText(part));
                    Online.writeLocal(part, OnlineMerge.merge(part, base, local, server.data, st.dirtyAt || now, server.ts, false));
                }
                Online.setBase(part, OnlineMerge.canon(server.data));
                st.rev = server.rev;
                st.ts = server.ts;
            } else if (!server && st.rev) {
                // the server has none (a new database): ours is a new part
                st.rev = 0;
                Online.setBase(part, 'null');
            }
            st.dirtyAt = Online.isDirty(part) ? (st.dirtyAt || now) : null;
        }
        // the creation is played under the login, which a GitHub rename changes
        const look = Online.readLocal('character');
        Online.writeLocal('character', look);
        Online.saveRecord();
    }

    // ------------------------------------------------------------ the sync tick

    static startSync() {
        const env = Online.e();
        Online.stopped = false;
        Online.inflight = {};
        Online.held = {};
        Online.nextAt = {};
        Online.retry = {};
        Online.rejected = {};
        Online.lastRaw = {};
        Online.lastCanon = {};
        Online.offline = false;
        for (const p of Online.PARTS) {
            Online.lastRaw[p] = Online.get(Online.KEYS[p]);
            Online.lastCanon[p] = OnlineMerge.canon(Online.readLocal(p));
        }
        if (Online.timer == null) {
            Online.timer = env.setInterval(() => Online.tick(false), 2000);
            env.on('document', 'visibilitychange', () => { if (env.hidden()) Online.tick(true); });
            env.on('window', 'pagehide', () => Online.tick(true));
        }
    }

    /** True while nothing is changed and unsent, waiting for an answer, or held for later. */
    static idle() {
        if (!Online.rec || !Online.inflight) return false;
        return Online.PARTS.every((p) => !Online.inflight[p] && !Online.held[p] && !Online.st(p).pending && !Online.isDirty(p));
    }

    /** Is the player in something that holds shop state (an answer for the shop then waits for it to close)? */
    static busy(scene) {
        if (!scene) return false;
        const on = (sys, fn) => !!(sys && typeof sys[fn] === 'function' && sys[fn]());
        return on(scene.shop, 'isVisible') || on(scene.fishing, 'isActive') ||
            on(scene.drinkingGame, 'isActive') || on(scene.career, 'isActive') ||
            // the ema wall takes ¥300, the swap screen changes the rally, the gift list the bag (#561)
            !!(typeof OnlineEma !== 'undefined' && OnlineEma.shown) || !!(typeof OnlineTrade !== 'undefined' && OnlineTrade.shown) ||
            !!(typeof OnlineGift !== 'undefined' && OnlineGift.shown);
    }

    static toast(msg) {
        const scene = Online.e().scene();
        if (scene && scene.shop && typeof scene.shop.toast === 'function') {
            try { scene.shop.toast(msg); } catch (e) { /* the scene is not up yet */ }
        }
    }

    /** Note a change of a part since the last tick: it is dirty from now. */
    static notice(part, now) {
        const raw = Online.get(Online.KEYS[part]);
        if (raw === Online.lastRaw[part]) return;
        Online.lastRaw[part] = raw;
        const c = OnlineMerge.canon(Online.readLocal(part));
        if (c === Online.lastCanon[part]) return;
        Online.lastCanon[part] = c;
        const st = Online.st(part);
        st.dirtyAt = c !== Online.baseText(part) ? now : null;
        Online.saveRecord();
    }

    /**
     * One tick: note changes, apply held answers, push what is due. `flush` (the page is hidden or going)
     * pushes everything due now, ignoring the gaps, with keepalive, smallest first, within the budget.
     */
    static tick(flush) {
        if (Online.stopped || !Online.rec) return;
        const env = Online.e(), now = env.now(), scene = env.scene();
        const due = [];
        for (const part of Online.PARTS) {
            if (Online.held[part] && !(part === 'shop' && Online.busy(scene))) {
                const answer = Online.held[part];
                delete Online.held[part];
                Online.applyConflict(part, answer);
            }
            if (Online.inflight[part] || Online.held[part]) continue;
            Online.notice(part, now);
            const st = Online.st(part);
            if (!flush && now < (Online.nextAt[part] || 0)) continue;
            if (st.pending) { due.push([part, st.pending]); continue; }
            if (!Online.isDirty(part)) continue;
            const data = Online.readLocal(part);
            if (Online.rejected[part] === OnlineMerge.canon(data)) continue;
            const wid = Online.b64url(env.random(16));
            const ts = st.dirtyAt || now;
            due.push([part, { wid, base: st.rev, ts, body: JSON.stringify({ wid, base: st.rev, ts, data }) }]);
        }
        if (flush) due.sort((a, b) => a[1].body.length - b[1].body.length);
        let budget = Online.KEEPALIVE_BUDGET;
        for (const [part, pending] of due) {
            if (flush) {
                if (pending.body.length + 512 > budget) continue;   // stays dirty (or pending) for the next load
                budget -= pending.body.length + 512;
            }
            Online.send(part, pending, flush);
        }
    }

    /** Push one write (a new one, or the unanswered one again, byte for byte). */
    static async send(part, pending, keepalive) {
        const env = Online.e(), st = Online.st(part);
        st.pending = pending;
        Online.saveRecord();
        Online.inflight[part] = true;
        Online.nextAt[part] = env.now() + Online.GAP[part];
        let res = null;
        try { res = await Online.request('PUT', '/v1/state/' + part, pending.body, { keepalive }); } catch (e) { res = null; }
        Online.inflight[part] = false;
        if (Online.stopped) return;
        if (!res || res.status >= 500 || res.status === 408 || res.status === 429) {
            // unanswered: the same write again, later and later, until it is answered
            Online.retry[part] = Math.min(Online.MAX_RETRY, (Online.retry[part] || Online.GAP[part]) * 2);
            Online.nextAt[part] = env.now() + Online.retry[part];
            if (!Online.offline) { Online.offline = true; Online.toast(Online.MSG.offline); }
            return;
        }
        Online.retry[part] = 0;
        if (res.status === 401) {
            Online.stopped = true;
            if (typeof OnlineLive !== 'undefined') OnlineLive.stop('ended');
            Online.toast(Online.MSG.signedOut);
            return;
        }
        if (Online.offline) { Online.offline = false; Online.toast(Online.MSG.back); }
        if (res.status === 200 && res.data) {
            Online.landed(part, pending, res.data.rev);
        } else if (res.status === 409 && res.data) {
            st.pending = null;
            if (part === 'shop' && Online.busy(env.scene())) Online.held[part] = res.data;
            else Online.applyConflict(part, res.data);
        } else {
            // refused (too big, malformed): not sent again until the part changes
            st.pending = null;
            Online.rejected[part] = OnlineMerge.canon(Online.parse(pending.body) && Online.parse(pending.body).data);
            console.warn(`[online] the server refused the ${part} save (${res.status})`);
        }
        Online.saveRecord();
    }

    /**
     * Another device wrote first: merge its copy with the part as it is NOW (the game may have saved since
     * the write went out) and hand the result to the running game. Synchronous, so no game write falls between.
     */
    static applyConflict(part, server) {
        const env = Online.e(), now = env.now(), st = Online.st(part), scene = env.scene();
        const am = scene && scene.achievementManager;
        if (part === 'painted' && am && am._saveTimer) {
            // the throttled write of cells already walked goes in first
            env.clearTimeout(am._saveTimer);
            am._saveTimer = null;
            am.write(am.painted);
        }
        const base = Online.parse(Online.baseText(part));
        const merged = OnlineMerge.merge(part, base, Online.readLocal(part), server.data, st.dirtyAt || now, server.ts, true);
        Online.writeLocal(part, merged);
        Online.setBase(part, OnlineMerge.canon(server.data));
        st.rev = server.rev;
        st.ts = server.ts;
        Online.lastRaw[part] = Online.get(Online.KEYS[part]);
        Online.lastCanon[part] = OnlineMerge.canon(Online.readLocal(part));
        st.dirtyAt = Online.isDirty(part) ? (st.dirtyAt || now) : null;
        Online.nextAt[part] = 0;   // the merged copy goes up on the next tick
        Online.saveRecord();
        if (!scene) return;
        if (part === 'shop' && scene.shop) {
            scene.shop.load();
            if (typeof scene.updateHUD === 'function') scene.updateHUD();
        } else if (part === 'painted' && am) {
            am.painted = am.load();
        } else if (part === 'journey' && scene.journey) {
            scene.journey.reload();   // a pick or the prologue's end from another device
        }
    }

    /** Menu → Sign Out: push what is unsent (3 s at most), end the session, back to the login page. */
    static async signOut() {
        const env = Online.e(), until = env.now() + 3000;
        Online.tick(true);
        while (!Online.idle() && !Online.stopped && env.now() < until) {
            await new Promise((ok) => env.setTimeout(ok, 100));
            Online.tick(true);
        }
        Online.stopped = true;
        if (typeof OnlineLive !== 'undefined') OnlineLive.stop('signed out');
        try { await Online.request('DELETE', '/v1/session', null, { timeout: 3000 }); } catch (e) { /* gone anyway */ }
        Online.remove(Online.SESSION_KEY);
        env.reload();
    }

    // ------------------------------------------------------------ the game's seams (#561)
    // OnlineSeam.call(name, ...) in the game reaches these; each delegates to the file that does the work.

    /** The end of GameScene.create: the live socket and the other players start with the scene. */
    static attach(scene) { return OnlineLive.attach(scene); }

    /** InputHandler's overlay list: the online screen that is open (Players, the emote wheel), or nothing. */
    static overlay() { return OnlinePlayers.shown || OnlineWheel.shown || OnlineBook.shown || OnlineEma.shown || OnlineTrade.shown || OnlineGift.shown; }

    /** A bump on something social (GameScene.checkNPCInteraction): the house guestbook, a shrine's ema rack. True when it took it. */
    static bump(scene, hit) { return OnlineBook.bump(scene, hit) || OnlineEma.bump(scene, hit); }

    /** A fresh SPACE / ENTER (touch A) with the player free: the emote wheel. True when it opened. */
    static action(scene) { return OnlineWheel.open(scene); }

    /** Occlusion's list of characters: [character, label] of every other player drawn. */
    static peers() { return OnlinePeers.pairs(); }

    /** Menu → Players. */
    static players() { return OnlinePlayers.open(); }

    /** DialogueManager's post caption: "14 players have heard this story · last: …", or null. */
    static heard(postId) { return OnlinePages.heard(postId); }

    // ------------------------------------------------------------ the login page

    /** Show the login page with `message` in its status line ({ retry }: the button tries again; { tab }: no button). */
    static showLogin(message, opts = {}) {
        Online.loginShown = { message: message || '', retry: !!opts.retry, tab: !!opts.tab };
        const d = Online.e().document;
        if (!d) return;
        let root = d.getElementById('online-login');
        if (!root) root = Online.buildLogin(d);
        root.style.display = 'flex';
        const button = d.getElementById('online-signin');
        button.textContent = opts.retry ? 'Try again' : 'Sign in with GitHub';
        button.style.display = opts.tab ? 'none' : '';
        d.getElementById('online-status').textContent = message || '';
    }

    static hideLogin() {
        Online.loginShown = null;
        const d = Online.e().document, root = d && d.getElementById('online-login');
        if (root) root.style.display = 'none';
    }

    /** The sign-in link: a new verifier for this browser, then off to GitHub through the backend. */
    static async signIn() {
        const env = Online.e();
        const verifier = Online.b64url(env.random(32));
        try { env.session.setItem(Online.VERIFIER_KEY, verifier); } catch (e) { /* the code exchange will say */ }
        const challenge = Online.b64url(await env.sha256(verifier));
        const back = env.location.origin;
        env.assign(`${Online.cfg.api}/auth/github/login?return_to=${encodeURIComponent(back)}&challenge=${challenge}`);
    }

    static buildLogin(d) {
        const style = d.createElement('style');
        style.textContent = `
@font-face { font-family: 'PressStart2P'; src: url('fonts/PressStart2P-Regular.ttf'); }
@font-face { font-family: 'PixelOperatorMono'; src: url('fonts/PixelOperatorMono.ttf'); }
@font-face { font-family: 'PixelOperatorMonoBold'; src: url('fonts/PixelOperatorMono-Bold.ttf'); }
#online-login { position: fixed; inset: 0; z-index: 10001; background: #0a0a12; display: flex;
  flex-direction: column; align-items: center; justify-content: center; padding: 16px; box-sizing: border-box;
  font-family: 'PixelOperatorMono', monospace; color: #fff; overflow-y: auto; }
#online-login h1 { font-family: 'PressStart2P', monospace; font-weight: normal; margin: 0 0 40px;
  font-size: clamp(16px, 4.4vw, 44px); text-shadow: 0.12em 0.12em 0 #1f7a3d; text-align: center; letter-spacing: 0; }
#online-login a.online-btn { display: flex; flex-direction: column; align-items: center; justify-content: center;
  box-sizing: border-box; width: 100%; max-width: 440px; min-height: 58px; padding: 10px 14px; background: #1a1a1a;
  border: 2px solid #666; text-decoration: none; text-align: center; color: #fff; }
#online-login a.online-btn:hover, #online-login a.online-btn:focus { border-color: #ffff00; outline: none; }
#online-signin { font-family: 'PixelOperatorMonoBold', monospace; font-size: 22px; color: #ffff00 !important; }
#online-status { min-height: 22px; margin: 16px 0 34px; color: #ff6666; font-size: 16px; text-align: center; max-width: 440px; }
#online-solo .online-small { font-size: 14px; color: #999; }
#online-solo .online-big { font-size: 18px; margin-top: 6px; }
@media (max-height: 460px) { #online-login h1 { margin-bottom: 20px; } #online-status { margin: 8px 0 14px; } }`;
        d.head.appendChild(style);
        const root = d.createElement('div');
        root.id = 'online-login';
        const title = d.createElement('h1');
        title.textContent = Online.title || 'mmo.devhou.se';
        const signin = d.createElement('a');
        signin.id = 'online-signin';
        signin.className = 'online-btn';
        signin.href = `${Online.cfg.api}/auth/github/login`;
        signin.addEventListener('click', (ev) => {
            ev.preventDefault();
            if (Online.loginShown && Online.loginShown.retry) Online.start();
            else Online.signIn();
        });
        const status = d.createElement('div');
        status.id = 'online-status';
        status.setAttribute('role', 'status');
        const solo = d.createElement('a');
        solo.id = 'online-solo';
        solo.className = 'online-btn';
        solo.href = Online.cfg.solo || 'https://game.devhou.se';
        const small = d.createElement('span');
        small.className = 'online-small';
        small.textContent = "Don't have a GitHub account?";
        const big = d.createElement('span');
        big.className = 'online-big';
        big.textContent = 'You can still play solo';
        solo.append(small, big);
        root.append(title, signin, status, solo);
        d.body.appendChild(root);
        return root;
    }
}

if (typeof window !== 'undefined') {
    window.Online = Online;
    if (window.GAME_ONLINE) Online.boot();
}
