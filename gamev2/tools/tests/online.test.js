// The online site (#559): online/web/Merge.js (how two copies of a save part become one), online/web/Online.js
// (the gate and the sync tick, run here on stubbed storage, fetch and clock), the game's online seams, and
// online/web/build.js (the online build, and the offline build staying offline).
module.exports = ({ test, assert, fs, path, vm, GV2, game, shopWith, require }) => {
    const os = require('os');
    const crypto = require('crypto');
    const ROOT = path.dirname(GV2), WEB = path.join(ROOT, 'online', 'web');
    const plain = (v) => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
    const settle = async (rounds = 6) => { for (let i = 0; i < rounds; i++) await new Promise((ok) => setImmediate(ok)); };
    const OCTO = { id: 583231, login: 'octocat', name: 'The Octocat', avatar_url: '' };
    const HUBOT = { id: 480938, login: 'hubot', name: 'Hubot', avatar_url: '' };

    // Merge.js and Online.js in a context of their own (window is undefined there, so nothing boots by itself)
    const fresh = () => {
        const c = vm.createContext({ console: { log() {}, warn() {}, error: console.error }, btoa, URL });
        for (const f of ['Merge.js', 'Online.js']) vm.runInContext(fs.readFileSync(path.join(WEB, f), 'utf8'), c, { filename: f });
        return c;
    };
    const M = vm.runInContext('OnlineMerge', fresh());
    const merge = (...args) => plain(M.merge(...args));

    // A backend as the Go server behaves: parts with revisions, compare and swap, a write id answered once.
    const server = (user = OCTO) => {
        const accounts = {};
        const of = (u) => (accounts[u.id] = accounts[u.id] || { parts: {}, wids: {} });
        const srv = { user, requests: [], down: false, of,
            handle(req) {
                srv.requests.push(req);
                if (srv.down) return 'network';
                const acct = of(srv.user);
                if (req.method === 'POST' && req.path === '/v1/session') return { status: 200, data: { token: 'tok-' + srv.user.login, user: srv.user } };
                if (req.method === 'GET' && req.path === '/v1/state') return { status: 200, data: { user: srv.user, parts: plain(acct.parts) } };
                if (req.method === 'DELETE' && req.path === '/v1/session') return { status: 204 };
                const m = /^\/v1\/state\/([a-z]+)$/.exec(req.path);
                if (req.method === 'PUT' && m) {
                    const part = m[1], { wid, base, ts, data } = req.body;
                    if (acct.wids[part + ':' + wid]) return { status: 200, data: { rev: acct.wids[part + ':' + wid] } };
                    const cur = acct.parts[part];
                    if ((cur ? cur.rev : 0) !== base) return { status: 409, data: plain(cur) };
                    acct.parts[part] = { rev: base + 1, ts, data: plain(data) };
                    acct.wids[part + ':' + wid] = base + 1;
                    return { status: 200, data: { rev: base + 1 } };
                }
                return { status: 404 };
            } };
        return srv;
    };

    // A browser with the online site open: its storage, clock, network (`net(req)`) and a stub game scene.
    const device = (net, opts = {}) => {
        const c = fresh(), O = vm.runInContext('Online', c);
        const local = opts.local || new Map(), session = opts.session || new Map();
        const store = (m) => ({ getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k) });
        const d = { O, local, session, clock: 1000000, loaded: [], statuses: [], replaced: [], reloads: 0, lockFree: opts.lockFree !== false,
            hash: opts.hash || '' };
        d.scene = { busy: false, loads: 0, hud: 0, toasts: [],
            shop: { isVisible: () => d.scene.busy, load() { d.scene.loads++; }, toast: (m) => d.scene.toasts.push(m) },
            updateHUD() { d.scene.hud++; } };
        O.cfg = { api: 'http://api.test', game: 'pack/game.abc.js', title: 'mmo.devhou.se', solo: 'https://game.devhou.se' };
        O.env = {
            local: store(local), session: store(session),
            fetch: async (url, init) => {
                assert.ok(url.startsWith('http://api.test/'), url);
                const req = { method: init.method, path: url.slice('http://api.test'.length), raw: init.body,
                    body: init.body ? JSON.parse(init.body) : null, keepalive: !!init.keepalive, auth: init.headers.Authorization };
                const res = await net(req);
                if (res === 'network') throw new TypeError('Failed to fetch');
                return { status: res.status, json: async () => { if (res.data === undefined) throw new Error('no body'); return plain(res.data); } };
            },
            now: () => d.clock,
            setTimeout: () => 0, clearTimeout: () => {}, setInterval: () => 1,
            random: (n) => new Uint8Array(crypto.randomBytes(n)),
            sha256: async (t) => new Uint8Array(crypto.createHash('sha256').update(t).digest()),
            locks: opts.locks === false ? null : { request: async (name, o, fn) => fn(d.lockFree ? { name } : null) },
            location: { get hash() { return d.hash; }, pathname: '/', search: '', origin: 'http://site.test' },
            replaceUrl: (u) => { d.replaced.push(u); d.hash = ''; },
            assign: (u) => { d.assigned = u; },
            reload: () => { d.reloads++; },
            document: null, on() {}, hidden: () => false,
            status: (t) => d.statuses.push(t), preload: () => {}, loadGame: (src) => d.loaded.push(src),
            scene: () => d.scene,
        };
        d.signIn = (user = OCTO) => local.set('gamev2_session', JSON.stringify({ v: 1, api: 'http://api.test', token: 'tok', user }));
        d.shop = () => JSON.parse(local.get('gamev2_shop'));
        d.setShop = (v) => local.set('gamev2_shop', JSON.stringify(v));
        d.record = () => JSON.parse(local.get('gamev2_online'));
        return d;
    };
    const booted = async (d) => { await d.O.boot(); await settle(); return d; };
    const tick = async (d, ms = 2000, flush = false) => { d.clock += ms; d.O.tick(flush); await settle(); };

    // ------------------------------------------------------------------ Merge.js

    test('online merge: canon ignores key order, and a merge of equal copies changes nothing', () => {
        assert.strictEqual(M.canon({ b: 1, a: { d: [1, { z: 1, y: 2 }], c: 2 } }), M.canon({ a: { c: 2, d: [1, { y: 2, z: 1 }] }, b: 1 }));
        assert.notStrictEqual(M.canon({ a: [1, 2] }), M.canon({ a: [2, 1] }));
        assert.strictEqual(M.canon(undefined), 'null');
        const shop = { money: 10, items: { a: 1 } };
        assert.deepStrictEqual(merge('shop', null, shop, { items: { a: 1 }, money: 10 }, 1, 2), shop);
    });

    test('online merge: a purchase on one device and a sale on the other are both kept', () => {
        const base = { v: 4, money: 5000, items: { 'tuna': 1 } };
        const local = { v: 4, money: 4200, items: { 'tuna': 1, 'onigiri': 1 } };      // bought ¥800 of onigiri
        const remote = { v: 4, money: 5300, items: {} };                               // sold the tuna for ¥300
        const out = merge('shop', base, local, remote, 10, 5);
        assert.strictEqual(out.money, 4500);
        assert.deepStrictEqual(out.items, { onigiri: 1 });
        // either way round
        assert.deepStrictEqual(merge('shop', base, remote, local, 5, 10), out);
    });

    test('online merge: two purchases that overdraw do not compose: the earlier side keeps its wallet and bag', () => {
        const base = { money: 1000, items: {} };
        const local = { money: 200, items: { a: 1 } }, remote = { money: 300, items: { b: 1 } };
        assert.deepStrictEqual(merge('shop', base, local, remote, 1, 2), { money: 200, items: { a: 1 } });
        assert.deepStrictEqual(merge('shop', base, local, remote, 3, 2), { money: 300, items: { b: 1 } });
        // two eaten from one onigiri cannot both happen either
        const one = { money: 0, items: { o: 1 } };
        assert.deepStrictEqual(merge('shop', one, { money: 0, items: {}, used: { o: 1 } }, { money: 0, items: {}, used: { o: 1 } }, 1, 2).items, {});
    });

    test('online merge: counters add up, stamps and hints are a union, the rest goes to the side that changed or the earlier one', () => {
        const base = { money: 0, items: {}, used: { o: 2 }, caught: {}, stamps: { a: 1 }, hints: {}, energy: 50, effects: {},
            career: { job: 'swe', jobs: { swe: { merged: 1, shifts: 1, earned: 100 } } } };
        const local = { ...plain(base), used: { o: 3 }, stamps: { a: 1, b: 1 }, energy: 40, effects: { food: { id: 'x', until: 9 } },
            career: { job: 'swe', jobs: { swe: { merged: 2, shifts: 2, earned: 300 } } } };
        const remote = { ...plain(base), used: { o: 4 }, caught: { carp: 1 }, hints: { h: 1 }, energy: 70,
            career: { job: 'arch', jobs: { swe: { merged: 1, shifts: 2, earned: 150 }, arch: { merged: 0, shifts: 1, earned: 10 } } } };
        const out = merge('shop', base, local, remote, 5, 9);
        assert.deepStrictEqual(out.used, { o: 5 });
        assert.deepStrictEqual(out.caught, { carp: 1 });
        assert.deepStrictEqual(out.stamps, { a: 1, b: 1 });
        assert.deepStrictEqual(out.hints, { h: 1 });
        assert.strictEqual(out.energy, 40, 'both changed the meter: the earlier change (local, ts 5) wins');
        assert.strictEqual(merge('shop', base, local, remote, 9, 5).energy, 70);
        assert.deepStrictEqual(out.effects, { food: { id: 'x', until: 9 } }, 'only one side changed the slot');
        assert.strictEqual(out.career.job, 'arch', 'only the server changed the job held');
        assert.deepStrictEqual(out.career.jobs, { swe: { merged: 2, shifts: 3, earned: 350 }, arch: { merged: 0, shifts: 1, earned: 10 } });
        // a bicycle dismounted on one side is gone; one ridden off on the other, with no base, is the earlier side's
        assert.strictEqual(merge('shop', { ...base, riding: 'bike' }, plain(base), { ...plain(base), riding: 'bike' }, 1, 2).riding, undefined);
    });

    test('online merge: with no base, unions stay unions, counters take the greater, the wallet is the earlier side\'s', () => {
        const local = { money: 100, items: { a: 1 }, used: { o: 3 }, stamps: { x: 1 } };
        const remote = { money: 900, items: { b: 2 }, used: { o: 1, p: 1 }, stamps: { y: 1 } };
        const out = merge('shop', null, local, remote, 2, 1);
        assert.deepStrictEqual([out.money, out.items], [900, { b: 2 }]);
        assert.deepStrictEqual(out.used, { o: 3, p: 1 });
        assert.deepStrictEqual(out.stamps, { x: 1, y: 1 });
    });

    test('online merge: painted cells are a union either way round, and merging the same server copy again changes nothing', () => {
        const base = { Market: ['1,1'] };
        const local = { Market: ['1,1', '2,1'], Park: ['5,5'] }, remote = { Market: ['1,1', '3,1'] };
        const a = merge('painted', base, local, remote, 1, 2), b = merge('painted', base, remote, local, 1, 2);
        assert.deepStrictEqual(a.Market.slice().sort(), ['1,1', '2,1', '3,1']);
        assert.deepStrictEqual(M.canon({ Market: a.Market.sort(), Park: a.Park }), M.canon({ Market: b.Market.sort(), Park: b.Park }));
        for (const part of ['painted', 'shop']) {
            const [bb, l, r] = part === 'painted' ? [base, local, remote]
                : [{ money: 50, items: {} }, { money: 40, items: { a: 1 } }, { money: 70, items: {}, used: { z: 1 } }];
            const m = merge(part, bb, l, r, 1, 2);
            assert.strictEqual(M.canon(merge(part, r, m, r, 1, 2)), M.canon(m), `${part}: merge(r, m, r) = m`);
        }
    });

    test('online merge: a merged shop save loads through Shop.load with the same values', () => {
        const base = { v: 4, money: 5000, items: { onigiri: 1 }, used: {}, caught: {}, energy: 80, stamps: {}, hints: {}, effects: {} };
        const out = merge('shop', base, { ...plain(base), money: 4000, items: { onigiri: 2 } }, { ...plain(base), money: 5500, stamps: { Market: 1 } }, 1, 2);
        const { shop } = shopWith(out);
        assert.strictEqual(shop.money, 4500);
        assert.deepStrictEqual(plain(shop.items), { onigiri: 2 });
        assert.deepStrictEqual(plain(shop.stamps), { Market: 1 });
    });

    test('online merge: the character is one register; the place is the earlier side\'s at boot and this device\'s while playing', () => {
        const base = { parts: { hair: 'james' } }, l = { parts: { hair: 'bailey' } }, r = { parts: { hair: 'damian' } };
        assert.deepStrictEqual(merge('character', base, l, r, 1, 2), l);
        assert.deepStrictEqual(merge('character', base, l, r, 3, 2), r);
        assert.deepStrictEqual(merge('character', base, base, r, 1, 2), r, 'only the server changed it');
        const p0 = { v: 1, room: 'Market', x: 1, y: 1 }, pl = { ...p0, x: 2 }, pr = { ...p0, x: 9 };
        assert.deepStrictEqual(merge('location', p0, pl, pr, 5, 1, false), pr);
        assert.deepStrictEqual(merge('location', p0, pl, pr, 5, 1, true), pl);
    });

    // ------------------------------------------------------------------ the gate and reconcile

    test('online gate: no session shows the login page and loads nothing', async () => {
        const srv = server(), d = device((r) => srv.handle(r));
        await booted(d);
        assert.deepStrictEqual(plain(d.O.loginShown), { message: '', retry: false, tab: false });
        assert.deepStrictEqual(d.loaded, []);
        assert.strictEqual(srv.requests.length, 0);
    });

    test('online gate: a second tab that cannot take the lock says the game is open and loads nothing', async () => {
        const srv = server(), d = device((r) => srv.handle(r), { lockFree: false });
        d.signIn();
        await booted(d);
        assert.strictEqual(d.O.loginShown.message, 'The game is already open in another tab. Close it, then reload.');
        assert.strictEqual(d.O.loginShown.tab, true);
        assert.deepStrictEqual([d.loaded, srv.requests.length], [[], 0]);
    });

    test('online gate: a #login= code with no verifier from this browser shows the error and makes no request', async () => {
        const srv = server(), d = device((r) => srv.handle(r), { hash: '#login=abc123' });
        await booted(d);
        assert.strictEqual(d.O.loginShown.message, 'Sign-in did not finish. Try again.');
        assert.deepStrictEqual(d.replaced, ['/'], 'the code is taken out of the address');
        assert.strictEqual(srv.requests.length, 0);
        const denied = device((r) => srv.handle(r), { hash: '#login_error=denied' });
        await booted(denied);
        assert.strictEqual(denied.O.loginShown.message, 'Sign-in did not finish. Try again.');
    });

    test('online gate: signing in sends the challenge, exchanges the code with the verifier, pulls the save and starts the game', async () => {
        const srv = server(), d = device((r) => srv.handle(r));
        srv.of(OCTO).parts.shop = { rev: 3, ts: 1, data: { v: 4, money: 1234, items: { onigiri: 2 } } };
        await booted(d);
        await d.O.signIn();
        const url = new URL(d.assigned);
        assert.strictEqual(url.origin + url.pathname, 'http://api.test/auth/github/login');
        assert.strictEqual(url.searchParams.get('return_to'), 'http://site.test');
        const verifier = d.session.get('gamev2_login_verifier');
        const want = crypto.createHash('sha256').update(verifier).digest('base64url');
        assert.strictEqual(url.searchParams.get('challenge'), want);
        assert.match(want, /^[A-Za-z0-9_-]{43}$/);
        // GitHub, then the backend, send the browser back with a code
        d.hash = '#login=thecode';
        await booted(d);
        const exchange = srv.requests.find((r) => r.method === 'POST');
        assert.deepStrictEqual(exchange.body, { code: 'thecode', verifier });
        assert.ok(!d.session.has('gamev2_login_verifier'), 'the verifier is used once');
        assert.deepStrictEqual(d.loaded, ['pack/game.abc.js']);
        assert.strictEqual(d.O.user.login, 'octocat');
        assert.deepStrictEqual(d.shop(), { v: 4, money: 1234, items: { onigiri: 2 } });
        assert.strictEqual(d.record().parts.shop.rev, 3);
        assert.strictEqual(srv.requests.find((r) => r.method === 'GET').auth, 'Bearer tok-octocat');
    });

    test('online gate: an expired session and an unreachable server each show the login page with their line', async () => {
        const d = device(() => ({ status: 401 }));
        d.signIn();
        await booted(d);
        assert.strictEqual(d.O.loginShown.message, 'Your session ended. Sign in again.');
        assert.ok(!d.local.has('gamev2_session'));
        const down = device(() => 'network');
        down.signIn();
        await booted(down);
        assert.deepStrictEqual(plain(down.O.loginShown), { message: "Can't reach the server.", retry: true, tab: false });
        assert.deepStrictEqual(down.loaded, []);
    });

    test('online reconcile: clean or missing parts take the server\'s, a dirty part at the same rev stays, at another rev is merged, a new one waits to be created', async () => {
        const srv = server(), d = device((r) => srv.handle(r));
        const acct = srv.of(OCTO);
        acct.parts.shop = { rev: 5, ts: 50, data: { money: 900, items: { b: 1 } } };
        acct.parts.painted = { rev: 2, ts: 20, data: { Market: ['1,1', '9,9'] } };
        acct.parts.location = { rev: 7, ts: 70, data: { v: 1, room: 'Park', x: 3, y: 3 } };
        d.signIn();
        d.local.set('gamev2_online', JSON.stringify({ v: 1, user: String(OCTO.id), parts: {
            shop: { rev: 4, ts: 1, dirtyAt: 10 }, painted: { rev: 2, ts: 1, dirtyAt: 30 }, location: { rev: 7, ts: 1, dirtyAt: null } } }));
        // shop: dirty, server moved on (rev 4 -> 5): merged
        d.local.set('gamev2_online_base_shop', M.canon({ money: 1000, items: {} }));
        d.setShop({ money: 800, items: { a: 1 } });
        // painted: dirty at the same rev: ours is newer and stays
        d.local.set('gamev2_online_base_painted', M.canon({ Market: ['1,1', '9,9'] }));
        d.local.set('gamev2_painted_tiles', JSON.stringify({ Market: ['1,1', '9,9', '2,2'] }));
        // location: clean: the server's
        d.local.set('gamev2_online_base_location', M.canon({ v: 1, room: 'Park', x: 1, y: 1 }));
        d.local.set('gamev2_location', JSON.stringify({ v: 1, room: 'Park', x: 1, y: 1 }));
        // character: the server has none, this device has one: created at rev 0 by the tick
        d.local.set('gamev2_custom_character', JSON.stringify({ name: 'x', parts: { hair: 'james' } }));
        await booted(d);
        assert.deepStrictEqual(d.shop(), { money: 700, items: { a: 1, b: 1 } });
        assert.strictEqual(d.record().parts.shop.rev, 5);
        assert.deepStrictEqual(JSON.parse(d.local.get('gamev2_painted_tiles')), { Market: ['1,1', '9,9', '2,2'] });
        assert.strictEqual(d.record().parts.painted.rev, 2);
        assert.deepStrictEqual(JSON.parse(d.local.get('gamev2_location')), { v: 1, room: 'Park', x: 3, y: 3 });
        assert.strictEqual(d.record().parts.character.rev, 0);
        // the tick sends the three that differ from the server
        await tick(d, 60000);
        const sent = srv.requests.filter((r) => r.method === 'PUT').map((r) => [r.path, r.body.base]).sort();
        assert.deepStrictEqual(sent, [['/v1/state/character', 0], ['/v1/state/painted', 2], ['/v1/state/shop', 5]]);
        assert.deepStrictEqual(acct.parts.character.data, { parts: { hair: 'james' } }, 'the creation goes up without its name');
        assert.ok(d.O.idle());
    });

    test('online reconcile: the character is played under the login, and a GitHub rename follows', async () => {
        const srv = server(), d = device((r) => srv.handle(r));
        srv.of(OCTO).parts.character = { rev: 1, ts: 1, data: { parts: { hair: 'bailey' }, colors: {} } };
        d.signIn();
        await booted(d);
        assert.deepStrictEqual(JSON.parse(d.local.get('gamev2_custom_character')), { parts: { hair: 'bailey' }, colors: {}, name: 'octocat' });
        assert.strictEqual(d.local.get('gamev2_character'), 'custom');
        assert.strictEqual(d.local.get('gamev2_creator_seen'), '1');
        srv.user = { ...OCTO, login: 'octo-renamed' };
        const again = device((r) => srv.handle(r), { local: d.local });
        again.signIn(srv.user);
        await booted(again);
        assert.strictEqual(JSON.parse(d.local.get('gamev2_custom_character')).name, 'octo-renamed');
        // with no creation anywhere the first-run creator must open: the three keys are gone
        const none = device((r) => server(HUBOT).handle(r));
        none.local.set('gamev2_character', 'james');
        none.signIn(HUBOT);
        await booted(none);
        assert.deepStrictEqual(['gamev2_custom_character', 'gamev2_character', 'gamev2_creator_seen'].filter((k) => none.local.has(k)), []);
    });

    test('online reconcile: another account\'s cache is cleared, and set aside and brought back when it had unsent changes', async () => {
        const srv = server(), d = device((r) => srv.handle(r));
        srv.of(OCTO).parts.shop = { rev: 1, ts: 1, data: { money: 5000, items: {} } };
        d.signIn();
        await booted(d);
        await tick(d);
        d.setShop({ money: 4200, items: { onigiri: 1 } });   // octocat buys, and signs out before it is sent
        d.local.set('gamev2_intro_seen', '1');
        srv.user = HUBOT;
        const h = device((r) => srv.handle(r), { local: d.local });
        h.signIn(HUBOT);
        await booted(h);
        assert.ok(!h.local.has('gamev2_shop') && !h.local.has('gamev2_intro_seen'), 'hubot starts with nothing of octocat\'s');
        assert.ok(h.local.has('gamev2_online_stash_' + OCTO.id));
        assert.strictEqual(h.record().user, String(HUBOT.id));
        // octocat again (the server meanwhile has another device's sale): the stash is back and merged
        srv.of(OCTO).parts.shop = { rev: 2, ts: 5, data: { money: 5300, items: {} } };
        srv.user = OCTO;
        const o = device((r) => srv.handle(r), { local: d.local });
        o.signIn(OCTO);
        await booted(o);
        assert.ok(!o.local.has('gamev2_online_stash_' + OCTO.id));
        assert.deepStrictEqual(o.shop(), { money: 4500, items: { onigiri: 1 } }, 'the purchase merged with the sale');
    });

    // ------------------------------------------------------------------ the tick

    const playing = async (srv, opts) => {
        const d = device((r) => srv.handle(r), opts);
        d.signIn();
        await booted(d);
        await tick(d, 60000);
        return d;
    };

    test('online tick: a changed part is pushed with a write id, its base and its time, and a 200 leaves nothing to send', async () => {
        const srv = server(), d = await playing(srv);
        d.setShop({ money: 4200, items: { onigiri: 1 } });
        const changedAt = d.clock + 2000;
        await tick(d);
        const put = srv.requests.filter((r) => r.method === 'PUT').pop();
        assert.strictEqual(put.path, '/v1/state/shop');
        assert.match(put.body.wid, /^[A-Za-z0-9_-]{22}$/);
        assert.deepStrictEqual([put.body.base, put.body.ts, put.body.data], [0, changedAt, { money: 4200, items: { onigiri: 1 } }]);
        assert.strictEqual(d.record().parts.shop.pending, null);
        assert.strictEqual(d.record().parts.shop.rev, 1);
        assert.ok(d.O.idle());
        const before = srv.requests.length;
        await tick(d);
        assert.strictEqual(srv.requests.length, before, 'nothing more to send');
    });

    test('online tick: a 409 merges with the save as it is when the answer comes (a purchase made meanwhile is kept, once)', async () => {
        const srv = server(), d = await playing(srv);
        d.setShop({ money: 5000, items: {} });
        await tick(d);
        // another device sells something for ¥300 first
        srv.of(OCTO).parts.shop = { rev: 2, ts: d.clock, data: { money: 5300, items: {} } };
        d.setShop({ money: 4200, items: { onigiri: 1 } });   // this one buys ¥800 ...
        let release;
        const gate = new Promise((ok) => { release = ok; });
        const handle = srv.handle;
        srv.handle = (r) => (r.method === 'PUT' ? gate.then(() => handle(r)) : handle(r));
        d.clock += 2000;
        d.O.tick(false);
        await settle();
        d.setShop({ money: 4000, items: { onigiri: 1, tea: 1 } });   // ... and ¥200 more while the request is out
        release();
        await settle();
        srv.handle = handle;
        assert.deepStrictEqual(d.shop(), { money: 4300, items: { onigiri: 1, tea: 1 } });
        assert.strictEqual(d.scene.loads, 1, 'the running shop reloads the merged save');
        await tick(d);
        assert.deepStrictEqual(srv.of(OCTO).parts.shop.data, { money: 4300, items: { onigiri: 1, tea: 1 } });
        assert.strictEqual(srv.of(OCTO).parts.shop.rev, 3);
    });

    test('online tick: a shop answer waits while the shop is open and is merged when it closes', async () => {
        const srv = server(), d = await playing(srv);
        d.setShop({ money: 5000, items: {} });
        await tick(d);
        srv.of(OCTO).parts.shop = { rev: 2, ts: d.clock, data: { money: 6000, items: {} } };
        d.scene.busy = true;
        d.setShop({ money: 4000, items: { a: 1 } });
        await tick(d);
        assert.strictEqual(d.scene.loads, 0);
        assert.deepStrictEqual(d.shop(), { money: 4000, items: { a: 1 } }, 'untouched while the shop is open');
        d.setShop({ money: 3000, items: { a: 2 } });
        await tick(d);
        assert.strictEqual(d.scene.loads, 0);
        d.scene.busy = false;
        await tick(d);
        assert.strictEqual(d.scene.loads, 1);
        assert.deepStrictEqual(d.shop(), { money: 4000, items: { a: 2 } });
    });

    test('online tick: unanswered, the same write is sent again until answered (later each time), then the newer change', async () => {
        const srv = server(), d = await playing(srv);
        d.setShop({ money: 4000, items: { a: 1 } });
        srv.down = true;
        await tick(d);
        const first = srv.requests.filter((r) => r.method === 'PUT').pop();
        assert.deepStrictEqual(d.scene.toasts, ["can't reach the server: progress is kept on this device until it is back"]);
        d.setShop({ money: 3000, items: { a: 2 } });
        await tick(d, 2000);
        assert.strictEqual(srv.requests.filter((r) => r.method === 'PUT').length, 1, 'waits out the doubled gap');
        await tick(d, 3000);
        const again = srv.requests.filter((r) => r.method === 'PUT').pop();
        assert.notStrictEqual(again, first);
        assert.strictEqual(again.raw, first.raw, 'byte for byte, the same write id');
        srv.down = false;
        await tick(d, 60000);
        assert.deepStrictEqual(d.scene.toasts.slice(1), ['back online: progress saved']);
        assert.deepStrictEqual(srv.of(OCTO).parts.shop.data, { money: 4000, items: { a: 1 } });
        await tick(d);
        assert.deepStrictEqual(srv.of(OCTO).parts.shop.data, { money: 3000, items: { a: 2 } });
        assert.ok(d.O.idle());
    });

    test('online tick: a write whose answer was lost is not merged in twice (the money is spent once)', async () => {
        const srv = server(), d = await playing(srv);
        d.setShop({ money: 5000, items: {} });
        await tick(d);
        d.setShop({ money: 4200, items: { onigiri: 1 } });
        const handle = srv.handle;
        srv.handle = (r) => { const res = handle(r); return r.method === 'PUT' ? 'network' : res; };   // lands, the answer is lost
        await tick(d);
        srv.handle = handle;
        // meanwhile another device writes on top
        const top = srv.of(OCTO).parts.shop;
        srv.of(OCTO).parts.shop = { rev: top.rev + 1, ts: d.clock, data: { money: 4500, items: { onigiri: 1 } } };
        await tick(d, 60000);
        assert.deepStrictEqual(d.shop(), { money: 4200, items: { onigiri: 1 } }, 'the resend is answered 200, not merged as someone else\'s change');
        await tick(d, 60000);
        // a fresh boot (the tab was closed with the write still pending) resends it before reading the state
        const srv2 = server(), b = device((r) => srv2.handle(r));
        b.signIn();
        await booted(b);
        await tick(b, 60000);
        b.setShop({ money: 100, items: {} });
        srv2.down = true;
        await tick(b);
        srv2.down = false;
        assert.ok(b.record().parts.shop.pending, 'left pending');
        const next = device((r) => srv2.handle(r), { local: b.local });
        await booted(next);
        const order = srv2.requests.slice(-2).map((r) => r.method);
        assert.deepStrictEqual(order, ['PUT', 'GET']);
        assert.strictEqual(next.record().parts.shop.pending, null);
        assert.strictEqual(srv2.of(OCTO).parts.shop.data.money, 100);
    });

    test('online tick: a 401 stops the sync and says so', async () => {
        const srv = server(), d = await playing(srv);
        srv.handle = () => ({ status: 401 });
        d.setShop({ money: 1, items: {} });
        await tick(d);
        assert.deepStrictEqual(d.scene.toasts, ['signed out: sign in again to keep saving']);
        const n = d.local.get('gamev2_online');
        await tick(d, 60000);
        assert.strictEqual(d.local.get('gamev2_online'), n, 'nothing more happens');
    });

    test('online tick: a closing page sends what fits in the keepalive budget, smallest first, ignoring the gaps', async () => {
        const srv = server(), d = await playing(srv);
        const big = {};
        for (let i = 0; i < 9000; i++) big['R' + (i % 50)] = (big['R' + (i % 50)] || []).concat([`${i},${i}`]);
        d.local.set('gamev2_painted_tiles', JSON.stringify(big));
        d.local.set('gamev2_location', JSON.stringify({ v: 1, room: 'Park', x: 1, y: 2 }));
        d.setShop({ money: 1, items: {} });
        await tick(d, 1, true);
        const puts = srv.requests.filter((r) => r.method === 'PUT');
        assert.deepStrictEqual(puts.map((r) => r.path), ['/v1/state/shop', '/v1/state/location'], 'smallest first');
        assert.ok(puts[0].raw.length <= puts[1].raw.length);
        assert.ok(puts.every((r) => r.keepalive));
        assert.ok(puts.reduce((n, r) => n + r.raw.length, 0) < 60 * 1024);
        assert.ok(!d.O.idle(), 'painted is left dirty for the next load');
    });

    test('online: two devices end on the composed wallet', async () => {
        const srv = server();
        const laptop = await playing(srv), phone = await playing(srv);
        laptop.setShop({ money: 5000, items: {} });
        await tick(laptop);
        await tick(phone, 60000);
        phone.O.reconcile(srv.handle({ method: 'GET', path: '/v1/state' }).data.parts);
        laptop.setShop({ money: 4200, items: { onigiri: 1 } });
        phone.setShop({ money: 5300, items: {} });
        await tick(laptop);
        await tick(phone);
        await tick(phone);
        assert.deepStrictEqual(srv.of(OCTO).parts.shop.data, { money: 4500, items: { onigiri: 1 } });
    });

    // ------------------------------------------------------------------ the game's online seams

    test('online seams: the menu drops Character and puts Players and Sign Out before Credits', () => {
        const rows = ['Items', 'Character', 'Create Character', 'Map', 'Credits'].map((text) => ({ text }));
        rows.splice(3, 0, { text: 'Music', label: () => 'Music', slider: 'music' }, { text: 'Voice/SFX', label: () => 'Voice/SFX', slider: 'sfx' });
        const out = game('MenuManager.forOnline')(rows);
        assert.deepStrictEqual(out.map((o) => o.text), ['Items', 'Create Character', 'Music', 'Voice/SFX', 'Map', 'Players', 'Sign Out', 'Credits']);
        assert.deepStrictEqual(out.filter((o) => o.slider).map((o) => o.slider), ['music', 'sfx']);
        assert.strictEqual(out.length, rows.length + 1);
        // the game's twelve rows are thirteen online, and the panel (110 + 50 a row) still fits the 960 px canvas
        assert.ok(110 + 13 * 50 <= 960);
    });

    test('online seams: every seam does nothing and answers nothing without window.Online', () => {
        const win = game('window');
        delete win.Online;
        for (const name of ['attach', 'overlay', 'peers', 'players']) assert.strictEqual(game('OnlineSeam.call')(name, {}), undefined);
        assert.strictEqual(game('OnlineSeam.get()'), null);
        const calls = [];
        try {
            win.Online = { attach: (s) => { calls.push(s); return 'attached'; }, title: 'not a function' };
            assert.strictEqual(game('OnlineSeam.call')('attach', 7), 'attached');
            assert.strictEqual(game('OnlineSeam.call')('title'), undefined);
            assert.strictEqual(game('OnlineSeam.call')('overlay'), undefined);
            assert.deepStrictEqual(calls, [7]);
        } finally {
            delete win.Online;
        }
        // where the game calls them
        const src = (f) => fs.readFileSync(path.join(GV2, 'src', f), 'utf8');
        assert.match(src('GameScene.js'), /OnlineSeam\.call\('attach', this\);\n\n        \} catch/);
        assert.match(src('systems/InputHandler.js'), /OnlineSeam\.call\('overlay'\),\n        \];/);
        assert.match(src('systems/Occlusion.js'), /OnlineSeam\.call\('peers'\) \|\| \[\]/);
    });

    test('online seams: the creator\'s name is the GitHub login only on the online site, and the first creation cannot be skipped', () => {
        const win = game('window');
        const store = new Map();
        game('this').localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, v), removeItem: (k) => store.delete(k) };
        try {
            delete win.Online;
            assert.strictEqual(game('CharacterCreator.lockedName()'), null);
            assert.strictEqual(game('CharacterCreator.mustCreate()'), false);
            win.Online = { user: null };
            assert.strictEqual(game('CharacterCreator.lockedName()'), null);
            win.Online = { user: { login: 'a-very-long-github-login-of-39-chars-xx' } };
            assert.strictEqual(game('CharacterCreator.lockedName()'), 'a-very-long-github-login-of-39-chars-xx');
            assert.strictEqual(game('CharacterCreator.mustCreate()'), true);
            store.set('gamev2_custom_character', JSON.stringify({ parts: { hair: 'james', top: 'james', legs: 'james' } }));
            assert.strictEqual(game('CharacterCreator.mustCreate()'), false);
        } finally {
            delete win.Online;
        }
        const src = fs.readFileSync(path.join(GV2, 'src', 'CharacterCreator.js'), 'utf8');
        assert.match(src, /if \(JD\(k\.esc\)\) return this\.cancel\(\);/);
        assert.match(src, /close\.on\('pointerdown', \(\) => this\.cancel\(\)\)/);
        assert.match(fs.readFileSync(path.join(GV2, 'src', 'TitleScreen.js'), 'utf8'), /window\.Online && window\.Online\.title/);
    });

    // ------------------------------------------------------------------ the builds and the deploys

    let builds = null;
    const built = () => {
        if (builds) return builds;
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'online-build-'));
        try {
            const read = (out) => {
                const pack = {};
                for (const name of fs.readdirSync(path.join(out, 'pack'))) pack[name] = fs.readFileSync(path.join(out, 'pack', name), 'utf8');
                return { index: fs.readFileSync(path.join(out, 'index.html'), 'utf8'), pack };
            };
            const online = require(path.join(WEB, 'build.js')).build({ out: path.join(tmp, 'online'), api: 'https://mmo.devh.se', commit: 'abc', copy: false });
            const offline = require('./build_dist').build({ out: path.join(tmp, 'offline'), commit: 'abc', copy: false });
            builds = { online: { ...read(online.out), files: online.files }, offline: { ...read(offline.out), files: offline.files } };
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
        return builds;
    };

    test('online build: the page starts the gate, which loads the game; no pack is preloaded; pack/ is the offline build plus the gate', () => {
        const { online, offline } = built();
        const settings = /<script>window\.GAME_ONLINE = (\{[^<]+\});<\/script>/.exec(online.index);
        assert.ok(settings, 'GAME_ONLINE is set');
        assert.deepStrictEqual(JSON.parse(settings[1]), { api: 'https://mmo.devh.se', game: offline.files.game, title: 'mmo.devhou.se', solo: 'https://game.devhou.se' });
        assert.ok(online.index.includes(`<script src="${online.files.online}"></script>`));
        assert.ok(!online.index.includes(`<script src="${offline.files.game}">`), 'the game is not loaded by the page itself');
        assert.ok(!online.index.includes('rel="preload"'));
        assert.match(online.index, /<title>devhou\.se online<\/title>/);
        assert.deepStrictEqual(Object.keys(online.pack).sort(), [...Object.keys(offline.pack), online.files.online.slice(5)].sort());
        assert.ok(online.pack[online.files.online.slice(5)].includes('class Online '));
        assert.throws(() => require(path.join(WEB, 'build.js')).checkApi('https://mmo.devh.se/'), /origin with no path/);
    });

    test('online build: the offline build has no online gate, and its bundle defines no Online and names no backend', () => {
        const { offline } = built();
        assert.ok(!offline.index.includes('GAME_ONLINE') && !offline.index.includes('online.'));
        const bundle = offline.pack[offline.files.game.slice(5)];
        assert.ok(!/class Online\b/.test(bundle) && !/class OnlineMerge\b/.test(bundle));
        assert.ok(!bundle.includes('devh.se') && !bundle.includes('/v1/state'));
    });

    test('online deploy: its own Firebase site with the regular headers; the regular deploy stays offline', () => {
        const root = JSON.parse(fs.readFileSync(path.join(ROOT, 'firebase.json'), 'utf8')).hosting[0];
        const mmo = JSON.parse(fs.readFileSync(path.join(ROOT, 'online', 'firebase.json'), 'utf8')).hosting;
        assert.strictEqual(mmo.site, 'devhouse-mmo');
        assert.strictEqual(mmo.public, 'dist');
        assert.deepStrictEqual(mmo.headers, root.headers);
        assert.deepStrictEqual(mmo.ignore, root.ignore);
        const regular = fs.readFileSync(path.join(ROOT, '.github', 'workflows', 'firebase-hosting-gamev2.yml'), 'utf8');
        assert.ok(!regular.includes('online/') && !regular.includes('devhouse-mmo'));
        const flow = fs.readFileSync(path.join(ROOT, '.github', 'workflows', 'deploy-online.yml'), 'utf8');
        for (const want of ['context: online/server', 'devhouse-mmo', 'entryPoint: online',
            'node online/web/build.js --api "$ONLINE_API" --commit "$GITHUB_SHA"', 'cancel-in-progress: false', 'go test ./...']) {
            assert.ok(flow.includes(want), `deploy-online.yml has ${want}`);
        }
    });

    test('online journey: the fifth part is gamev2_journey, merged by union and maximum, done if either finished (#564)', () => {
        const O = vm.runInContext('Online', fresh());
        assert.deepStrictEqual(plain(O.PARTS), ['shop', 'painted', 'character', 'location', 'journey']);
        assert.strictEqual(O.KEYS.journey, 'gamev2_journey');
        assert.ok(O.GAP.journey > 0);
        const base = { v: 1, picked: [], granted: [], asked: {}, tasks: {}, met: {}, read: {}, locals: {}, settled: 1 };
        const a = Object.assign({}, base, { picked: ['kansai'], met: { julia: 1 }, tasks: { drink: 1 } });
        const b = Object.assign({}, base, { picked: ['sendai'], granted: ['home'], read: { p1: 1 }, prologue: 'done' });
        const ab = merge('journey', base, a, b, 1, 2, true), ba = merge('journey', base, b, a, 2, 1, true);
        assert.deepStrictEqual(ab, ba, 'either order');
        assert.deepStrictEqual(ab.picked, ['kansai', 'sendai'], 'one slot spent on two devices keeps both regions');
        assert.deepStrictEqual([ab.granted, ab.met, ab.read, ab.tasks, ab.prologue, ab.settled], [['home'], { julia: 1 }, { p1: 1 }, { drink: 1 }, 'done', 1]);
        assert.deepStrictEqual(merge('journey', base, ab, ab, 1, 2, true), ab, 'idempotent');
        assert.deepStrictEqual(merge('journey', null, a, b, 1, 2, true), ab, 'with no base too');
        // nobody unfinishes the prologue: a side still in it does not win over one that landed
        const still = Object.assign({}, base, { asked: { drink: 1 } });
        assert.strictEqual(merge('journey', base, still, b, 1, 2, true).prologue, 'done');
    });
};

