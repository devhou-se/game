// Playing together on the online site (#561): online/web/Live.js (the live socket), Peers.js (the other players
// drawn) and Players.js (Menu → Players), run here on a stub scene, a fake socket and a stubbed clock; and the
// online pack carrying them while the offline build stays without.
module.exports = ({ test, assert, fs, path, vm, GV2, game, require }) => {
    const ROOT = path.dirname(GV2), WEB = path.join(ROOT, 'online', 'web');
    const plain = (v) => JSON.parse(JSON.stringify(v));

    // The online pack's files in a context of their own (no window: nothing boots), with what the game
    // gives them: Character and AchievementManager from the game, a CharacterCreator that records.
    const fresh = () => {
        const c = vm.createContext({ console: { log() {}, warn() {}, error: console.error }, btoa, URL });
        const game = (f) => vm.runInContext(fs.readFileSync(path.join(GV2, 'src', f), 'utf8'), c, { filename: f });
        game('Character.js');
        game('AchievementManager.js');
        for (const f of require(path.join(WEB, 'build.js')).SOURCES) vm.runInContext(fs.readFileSync(path.join(WEB, f), 'utf8'), c, { filename: f });
        vm.runInContext('var JapaneseFont = { fit() {} };', c);
        vm.runInContext(`var CharacterCreator = { DONORS: { james: {}, bailey: {}, damian: {}, dylan: {}, julia: {} }, BEARDS: ['bailey', 'damian'],
            made: [], injectMetadata(sm, body, prefix) { for (const d of ['front', 'back', 'side']) sm[prefix + '_' + d] = { frameCount: 4 }; },
            buildTextures(scene, look, prefix) { this.made.push([prefix, look]); } };`, c);
        return c;
    };

    // A stub world: one 100x10 room 'City' made of two districts (A at x 0, B at x 50), a blocked cell, a seat.
    const roomManager = () => ({
        currentRoom: 'City',
        resolve(room, x, y) { return room === 'A' ? { room: 'City', x, y } : room === 'B' ? { room: 'City', x: x + 50, y } : { room, x, y }; },
        localize(x, y) { return x >= 50 ? { room: 'B', x: x - 50, y } : { room: 'A', x, y }; },
        checkBoundary(x, y) { return x >= 0 && x < 100 && y >= 0 && y < 10; },
        isBlocked(x, y) { return (x === 5 && y === 5) || (x === 6 && y === 5); },
        seatAt(x, y) { return x === 6 && y === 5 ? { x, y } : null; },
    });
    const sprite = () => ({ x: 0, y: 0, alpha: 1, visible: true, depth: 0, texture: null, anims: { isPlaying: false, stop() {} },
        setDepth(d) { this.depth = d; return this; }, setScale() { return this; }, setOrigin() { return this; },
        setTexture(t) { this.texture = t; return this; }, setFlipX() { return this; }, setFlipY() { return this; },
        setPosition(x, y) { this.x = x; this.y = y; return this; }, setVisible(v) { this.visible = v; return this; },
        setAlpha(a) { this.alpha = a; return this; }, setDisplaySize() { return this; }, play() {}, destroy() { this.destroyed = true; } });
    const scene = (c, opts = {}) => {
        const tweens = [];
        const s = {
            GRID_SIZE: 64, WORLD_WIDTH: 3776, MOVE_DURATION: 200, roomManager: roomManager(), tweens: { add: (t) => { tweens.push(t); return { remove() {} }; } },
            config: { roomRenames: { OldB: 'B' } },
            spriteSystem: { spriteMetadata: {}, createAnimations() {} },
            anims: { exists: () => false, remove() {} }, textures: { exists: () => false, remove() {} },
            add: { sprite: () => sprite(), text: () => ({ ...sprite(), width: 80, height: 20, setResolution() { return this; } }),
                container: (x, y, list) => ({ ...sprite(), list }), image: () => sprite(),
                graphics: () => ({ ...sprite(), fillStyle() {}, fillRoundedRect() {}, fillTriangle() {} }) },
            getSpriteConfig: (k) => ({ scale: 1, anchorX: 0.5, anchorY: 0.5, frameCount: 4, isDirectional: true, defaultDirection: 'down' }),
            getDirectionalSpriteKey: (b, d) => b, getDirectionalFlipInfo: () => ({ flipX: false, flipY: false }),
            feetDepth: () => 5, npcManager: { labelsShown: () => true }, game: { loop: { delta: 16 } },
            events: { on() {} },
            ...opts,
        };
        s.player = { gridX: 10, gridY: 3, isMoving: false, moveDuration: 200, speedMultiplier: 1, currentDirection: 'down',
            minGridX: 0, maxGridX: 99, minGridY: 0, maxGridY: 9, sprite: { visible: true },
            getTargetPosition() { return this.isMoving ? { x: this.tx, y: this.ty } : { x: this.gridX, y: this.gridY }; } };
        s.tweensRun = tweens;
        return s;
    };

    // The live socket on a fake WebSocket and a stubbed clock.
    const live = (c, opts = {}) => {
        const O = vm.runInContext('Online', c), L = vm.runInContext('OnlineLive', c);
        const d = { clock: 1000, sockets: [], hidden: false };
        const store = new Map([['gamev2_custom_character', JSON.stringify({ name: 'octocat', parts: { hair: 'damian', top: 'james', legs: 'james', beard: null }, colors: {} })]]);
        O.cfg = { api: 'http://api.test' };
        O.session = { token: 't'.repeat(43), user: { id: 1, login: 'octocat' } };
        O.env = {
            local: { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, v), removeItem: (k) => store.delete(k) },
            now: () => d.clock, location: { search: opts.search || '' }, on: (t, ev, fn) => { d.onVisibility = (h) => { d.hidden = h; fn(); }; }, hidden: () => d.hidden,
            socket: (url) => {
                const ws = { url, sent: [], closed: null, send(t) { this.sent.push(JSON.parse(t)); }, close(code) { this.closed = code; } };
                d.sockets.push(ws);
                return ws;
            },
        };
        d.store = store;
        d.scene = scene(c);
        L.attach(d.scene);
        d.frame = (ms = 16) => { d.clock += ms; L.update(); };
        d.ws = () => d.sockets[d.sockets.length - 1];
        d.L = L;
        return d;
    };

    // ------------------------------------------------------------------ the socket

    test('online live: the reconnect waits 1 s, doubling to 30 s', () => {
        const L = vm.runInContext('OnlineLive', fresh());
        assert.deepStrictEqual([0, 1, 2, 3, 4, 5, 6, 10].map((n) => L.backoff(n)), [1000, 2000, 4000, 8000, 16000, 30000, 30000, 30000]);
    });

    test('online live: where the player is — a step is its target cell and pace, a district\'s own cell, a ride hides', () => {
        const c = fresh(), L = vm.runInContext('OnlineLive', c), s = scene(c);
        assert.deepStrictEqual(plain(L.where(s)), { g: 'City', room: 'A', x: 10, y: 3, f: 'd', ms: 0, h: false });
        Object.assign(s.player, { isMoving: true, tx: 52, ty: 3, currentDirection: 'right', speedMultiplier: 2 });
        assert.deepStrictEqual(plain(L.where(s)), { g: 'City', room: 'B', x: 2, y: 3, f: 'r', ms: 100, h: false });
        s.player.isMoving = false;
        for (const [sys, flag] of [['trainTravel', 'riding'], ['airTravel', 'flying'], ['tramRide', 'riding'], ['viewRide', 'riding']]) {
            assert.strictEqual(L.where({ ...s, [sys]: { [flag]: true } }).h, true, sys);
        }
        s.player.sprite.visible = false;
        assert.strictEqual(L.where(s).h, true, 'a hidden sprite');
    });

    test('online live: hello first, then `at` only when the place changes, `look` when the creation does, `away` with the tab', () => {
        const c = fresh(), d = live(c);
        d.frame();
        assert.strictEqual(d.sockets.length, 1);
        assert.strictEqual(d.ws().url, 'ws://api.test/v1/live');
        d.frame();
        assert.strictEqual(d.sockets.length, 1, 'one socket while it opens');
        d.ws().onopen();
        assert.deepStrictEqual(plain(d.ws().sent), [{ t: 'hello', v: 1, token: 't'.repeat(43),
            look: { parts: { hair: 'damian', top: 'james', legs: 'james', beard: null }, colors: {} },
            at: { g: 'City', room: 'A', x: 10, y: 3, f: 'd', h: false } }], 'no name, no ms');
        d.frame();
        d.frame();
        assert.strictEqual(d.ws().sent.length, 1, 'nothing changed');
        Object.assign(d.scene.player, { isMoving: true, tx: 11, ty: 3, currentDirection: 'right' });
        d.frame();
        d.frame();
        assert.deepStrictEqual(plain(d.ws().sent.slice(1)), [{ t: 'at', g: 'City', room: 'A', x: 11, y: 3, f: 'r', ms: 200, h: false }]);
        Object.assign(d.scene.player, { isMoving: false, gridX: 11 });
        d.frame();
        assert.strictEqual(d.ws().sent.length, 2, 'arriving where the step was going says nothing');
        d.store.set('gamev2_custom_character', JSON.stringify({ name: 'octocat', parts: { hair: 'julia', top: 'james', legs: 'james', beard: null }, colors: {} }));
        d.frame(1000);
        assert.deepStrictEqual(plain(d.ws().sent[2]), { t: 'look', look: { parts: { hair: 'julia', top: 'james', legs: 'james', beard: null }, colors: {} } });
        d.onVisibility(true);
        assert.deepStrictEqual(plain(d.ws().sent[3]), { t: 'away', on: true });
    });

    test('online live: not before the title, creator and intro are gone, a creation exists, or with ?stitch=0', () => {
        const c = fresh(), d = live(c);
        d.scene.titleScreen = { isVisible: () => true };
        d.frame();
        assert.strictEqual(d.sockets.length, 0);
        d.scene.titleScreen = { isVisible: () => false };
        d.scene.characterCreator = { isVisible: () => true };
        d.frame();
        assert.strictEqual(d.sockets.length, 0);
        d.scene.characterCreator = { isVisible: () => false };
        d.store.delete('gamev2_custom_character');
        d.frame();
        assert.strictEqual(d.sockets.length, 0);
        const e = live(fresh(), { search: '?stitch=0' });
        e.frame();
        assert.strictEqual(e.sockets.length, 0);
    });

    test('online live: a closed socket reconnects after the backoff, a welcome resets it, and bye stops it or waits for the tab', () => {
        const c = fresh(), d = live(c);
        d.frame();
        d.ws().onclose();
        d.frame(500);
        assert.strictEqual(d.sockets.length, 1, 'not before 1 s');
        d.frame(600);
        assert.strictEqual(d.sockets.length, 2);
        d.ws().onclose();
        d.frame(1500);
        assert.strictEqual(d.sockets.length, 2, 'then 2 s');
        d.frame(600);
        assert.strictEqual(d.sockets.length, 3);
        d.ws().onopen();
        d.ws().onmessage({ data: JSON.stringify({ t: 'welcome', you: { id: 1, login: 'octocat' }, hidden: [] }) });
        assert.strictEqual(d.L.attempts, 0);
        // replaced: again once the tab is shown
        d.ws().onmessage({ data: JSON.stringify({ t: 'bye', why: 'replaced' }) });
        d.ws().onclose();
        d.frame(60000);
        assert.strictEqual(d.sockets.length, 3);
        d.onVisibility(false);
        d.frame();
        assert.strictEqual(d.sockets.length, 4);
        // banned: never again
        d.ws().onmessage({ data: JSON.stringify({ t: 'bye', why: 'banned' }) });
        d.ws().onclose();
        d.onVisibility(false);
        d.frame(120000);
        assert.strictEqual(d.sockets.length, 4);
        // the session ending closes it for good too
        const e = live(fresh());
        e.frame();
        e.ws().onopen();
        e.L.stop('ended');
        assert.strictEqual(e.sockets[0].closed, 1000);
        e.frame(120000);
        assert.strictEqual(e.sockets.length, 1);
    });

    // ------------------------------------------------------------------ the peers

    test('online peers: a look another browser sent is the creator\'s parts and #rrggbb colours, or the default look', () => {
        const c = fresh(), P = vm.runInContext('OnlinePeers', c), CC = vm.runInContext('CharacterCreator', c);
        const clean = (look) => plain(P.cleanLook(look, CC.DONORS, CC.BEARDS));
        const plainLook = { parts: { hair: 'james', top: 'james', legs: 'james', beard: null }, colors: {} };
        assert.deepStrictEqual(clean({ parts: { hair: 'damian', top: 'julia', legs: 'bailey', beard: 'bailey' }, colors: { skin: '#AABBCC', hair: null }, extra: 1 }),
            { parts: { hair: 'damian', top: 'julia', legs: 'bailey', beard: 'bailey' }, colors: { skin: '#aabbcc' } });
        for (const bad of [null, 'x', {}, { parts: { hair: 'nobody', top: 'james', legs: 'james' } }, { parts: { hair: 'james', top: 'james', legs: 'james', beard: 'julia' } },
            { parts: { hair: 'james', top: 'james', legs: 'james' }, colors: { skin: 'red' } }, { parts: { hair: '__proto__', top: 'james', legs: 'james' } },
            { parts: { hair: 'james', top: 'james', legs: 'james' }, colors: { top: '#12345' } }]) {
            assert.deepStrictEqual(clean(bad), plainLook, JSON.stringify(bad));
        }
        assert.strictEqual(P.loginOf('octo-cat9'), 'octo-cat9');
        assert.strictEqual(P.loginOf('<b>x</b>'), '');
        assert.strictEqual(P.loginOf('a'.repeat(40)), '');
    });

    test('online peers: where a peer stands — another room, off the map, blocked, a seat, a renamed district, riding', () => {
        const c = fresh(), P = vm.runInContext('OnlinePeers', c), AM = vm.runInContext('AchievementManager', c);
        const rm = roomManager(), renames = { OldB: 'B' }, rk = (k, r) => AM.renamedKey(k, r);
        const place = (msg) => { const p = P.place(msg, rm, renames, rk); return p && plain(p); };
        assert.deepStrictEqual(place({ room: 'B', x: 3, y: 4 }), { x: 53, y: 4 });
        assert.deepStrictEqual(place({ room: 'OldB', x: 3, y: 4 }), { x: 53, y: 4 }, 'a room key from an older build');
        assert.strictEqual(place({ room: 'Osaka', x: 3, y: 4 }), null, 'another room');
        assert.strictEqual(place({ room: 'A', x: 3, y: 40 }), null, 'off the map');
        assert.strictEqual(place({ room: 'A', x: 5, y: 5 }), null, 'a wall');
        assert.deepStrictEqual(place({ room: 'A', x: 6, y: 5 }), { x: 6, y: 5 }, 'a seat on a blocked cell');
        assert.strictEqual(place({ room: 'A', x: 3, y: 4, h: true }), null, 'riding');
        assert.strictEqual(place({ room: 'A', x: 3.5, y: 4 }), null);
    });

    test('online peers: a step queues, a gap past 3 or a placement snaps, the same cell turns, a long queue snaps to its end', () => {
        const P = vm.runInContext('OnlinePeers', fresh());
        const at = (x, y) => ({ x, y });
        assert.strictEqual(P.step(null, 200, at(1, 1), 0, false), 'hide');
        assert.strictEqual(P.step(at(2, 1), 200, at(1, 1), 0, false), 'queue');
        assert.strictEqual(P.step(at(2, 1), 0, at(1, 1), 0, false), 'snap', 'a placement');
        assert.strictEqual(P.step(at(2, 1), 200, at(1, 1), 0, true), 'snap', 'it was hidden');
        assert.strictEqual(P.step(at(5, 1), 200, at(1, 1), 0, false), 'snap', 'a teleport');
        assert.strictEqual(P.step(at(4, 1), 200, at(1, 1), 0, false), 'queue', 'three cells is still a walk');
        assert.strictEqual(P.step(at(1, 1), 200, at(1, 1), 0, false), 'turn');
        assert.strictEqual(P.step(at(2, 1), 200, at(1, 1), 3, false), 'snap', 'a queue past 3');
        assert.deepStrictEqual(Array.from(P.nearest([[1, at(10, 0)], [2, at(1, 1)], [3, at(0, 5)], [4, at(2, 0)]], at(0, 0), 2)), [2, 4]);
        assert.strictEqual(P.idle({ away: true, activeAt: 1000 }, 1000), true);
        assert.strictEqual(P.idle({ away: false, activeAt: 1000 }, 1000 + 179999), false);
        assert.strictEqual(P.idle({ away: false, activeAt: 1000 }, 1000 + 180000), true);
    });

    test('online peers: a peer is drawn with the player\'s room bounds (a slide past cell 58), walks its queue at the sender\'s pace, and snaps', () => {
        const c = fresh(), d = live(c), P = vm.runInContext('OnlinePeers', c), CC = vm.runInContext('CharacterCreator', c);
        P.clear();
        P.room({ g: 'City', peers: [{ id: 7, login: 'hubot', look: { parts: { hair: 'julia', top: 'james', legs: 'james' } }, room: 'B', x: 10, y: 3, f: 'd', h: false, away: false, idle: 0 }] });
        d.frame();
        const peer = P.peers.get(7);
        assert.ok(peer.ch, 'drawn');
        assert.deepStrictEqual(plain(CC.made[0]), ['peer7', { parts: { hair: 'julia', top: 'james', legs: 'james', beard: null }, colors: {} }]);
        assert.strictEqual(peer.ch.maxGridX, 99, 'the player\'s bounds, not 3776 / 64 - 1 = 58');
        assert.deepStrictEqual([peer.ch.gridX, peer.ch.gridY, peer.ch.sprite.x], [60, 3, 60 * 64 + 32]);
        assert.strictEqual(P.pairs().length, 1);
        // two steps east: the first slides at once, at the sender's pace; the second waits
        P.at({ id: 7, room: 'B', x: 11, y: 3, f: 'r', ms: 100, h: false });
        P.at({ id: 7, room: 'B', x: 12, y: 3, f: 'r', ms: 100, h: false });
        d.frame();
        const tw = d.scene.tweensRun;
        assert.strictEqual(tw.length, 1);
        assert.deepStrictEqual([tw[0].x, tw[0].duration], [61 * 64 + 32, 100]);
        assert.strictEqual(peer.queue.length, 1);
        tw[0].onComplete();
        d.frame();
        assert.deepStrictEqual([tw[1].x, peer.ch.gridX], [62 * 64 + 32, 61]);
        tw[1].onComplete();
        // a jump snaps; a wall hides; back on the map it snaps in
        P.at({ id: 7, room: 'B', x: 40, y: 8, f: 'u', ms: 200, h: false });
        assert.deepStrictEqual([peer.ch.gridX, peer.ch.gridY, peer.ch.sprite.y, peer.shown], [90, 8, 8 * 64 + 32, true]);
        P.at({ id: 7, room: 'A', x: 5, y: 5, f: 'u', ms: 200, h: false });
        assert.strictEqual(peer.shown, false);
        assert.strictEqual(peer.ch.sprite.visible, false);
        P.at({ id: 7, room: 'A', x: 4, y: 5, f: 'u', ms: 200, h: false });
        assert.deepStrictEqual([peer.shown, peer.ch.gridX], [true, 4]);
        // idle: half after the wait, whole again when it steps
        d.frame(180000);
        for (let i = 0; i < 60; i++) d.frame();
        assert.strictEqual(peer.ch.sprite.alpha, 0.5);
        P.at({ id: 7, room: 'A', x: 4, y: 6, f: 'd', ms: 200, h: false });
        for (let i = 0; i < 20; i++) d.frame();
        assert.strictEqual(peer.ch.sprite.alpha, 1);
        // another room for this player: every peer goes until the server answers with the new room
        d.scene.roomManager.currentRoom = 'Osaka';
        d.frame();
        assert.strictEqual(P.peers.size, 0);
        assert.ok(peer.ch === null);
    });

    test('online peers: at most 24 are drawn, the nearest, and at most 2 new looks a frame', () => {
        const c = fresh(), d = live(c), P = vm.runInContext('OnlinePeers', c);
        P.clear();
        const peers = [];
        for (let i = 1; i <= 30; i++) peers.push({ id: i, login: 'p' + i, look: {}, room: 'A', x: 10 + i, y: 3, f: 'd', h: false, away: false, idle: 0 });
        P.room({ g: 'City', peers });
        d.frame();
        assert.strictEqual(P.pairs().length, 2);
        for (let i = 0; i < 20; i++) d.frame();
        assert.strictEqual(P.pairs().length, 24);
        assert.deepStrictEqual(plain(P.pairs().map(([ch]) => ch.gridX - 10).sort((a, b) => a - b)), Array.from({ length: 24 }, (_, i) => i + 1));
        P.leave({ id: 1 });
        d.frame(1000);
        d.frame();
        assert.ok(P.pairs().some(([ch]) => ch.gridX === 35), 'the 25th nearest comes in');
    });

    // ------------------------------------------------------------------ the emote wheel (stage 2)

    test('online emotes: eight pictures and eight phrases, each picture 16x16 in the palette, ids the server accepts', () => {
        const E = vm.runInContext('OnlineEmotes', fresh());
        const pics = E.ring('emotes'), phrases = E.ring('phrases');
        assert.deepStrictEqual(plain(pics.map((e) => e.id)), ['heart', 'wave', 'ramen', 'beer', 'question', 'sleep', 'laugh', 'exclaim']);
        assert.deepStrictEqual(plain(phrases.map((e) => e.id)), ['kanpai', 'follow', 'here', 'hello', 'thanks', 'go', 'wait', 'yum']);
        for (const e of E.LIST) {
            assert.match(e.id, /^[A-Za-z0-9_.:-]{1,64}$/);
            assert.strictEqual(e.unlock, null, 'nothing is locked yet');
        }
        for (const e of phrases) assert.match(e.label, /[\u3040-\u30ff\u4e00-\u9fff]/, `${e.id} has its Japanese`);
        for (const e of pics) {
            const rows = E.PIXELS[e.id];
            assert.strictEqual(rows.length, 16, e.id);
            for (const row of rows) {
                assert.strictEqual(row.length, 16, `${e.id}: ${row}`);
                for (const c of row) assert.ok(c === '.' || E.PALETTE[c], `${e.id}: ${c}`);
            }
        }
        assert.strictEqual(E.open({ unlock: 'ach:x' }, () => false), false);
        assert.strictEqual(E.open({ unlock: 'ach:x' }, () => true), true);
        assert.strictEqual(E.tooSoon(1999, 1000), true);
        assert.strictEqual(E.tooSoon(2000, 1000), false);
    });

    test('online wheel: ←/→ go round the ring, ↑/↓ change ring, the slots go clockwise from the top', () => {
        const Wh = vm.runInContext('OnlineWheel', fresh());
        const two = [8, 8];
        assert.deepStrictEqual(plain(Wh.turn({ ring: 0, slot: 0 }, -1, 0, two)), { ring: 0, slot: 7 });
        assert.deepStrictEqual(plain(Wh.turn({ ring: 0, slot: 7 }, 1, 0, two)), { ring: 0, slot: 0 });
        assert.deepStrictEqual(plain(Wh.turn({ ring: 0, slot: 3 }, 0, 1, two)), { ring: 1, slot: 3 });
        assert.deepStrictEqual(plain(Wh.turn({ ring: 1, slot: 3 }, 0, 1, two)), { ring: 0, slot: 3 });
        assert.deepStrictEqual(plain(Wh.turn({ ring: 0, slot: 3 }, 0, -1, two)), { ring: 1, slot: 3 });
        // a ring of two (a peer's) and one of one (followers): the slot is kept to the ring
        assert.deepStrictEqual(plain(Wh.turn({ ring: 2, slot: 5 }, 0, -1, [2, 1, 8, 8])), { ring: 1, slot: 0 });
        assert.deepStrictEqual(plain(Wh.turn({ ring: 0, slot: 1 }, 1, 0, [2, 1, 8, 8])), { ring: 0, slot: 0 });
        assert.deepStrictEqual(plain(Wh.spot(0, 8, 100, 100, 50, 50)), { x: 100, y: 50 });
        assert.deepStrictEqual(plain(Wh.spot(2, 8, 100, 100, 50, 50)), { x: 150, y: 100 });
        assert.deepStrictEqual(plain(Wh.spot(4, 8, 100, 100, 50, 50)), { x: 100, y: 150 });
    });

    test('online wheel: a fresh SPACE opens it, a SPACE still held from what just closed does not (#220)', () => {
        if (!game('typeof InputHandler !== "undefined"')) game(fs.readFileSync(path.join(GV2, 'src', 'systems', 'InputHandler.js'), 'utf8'));
        assert.strictEqual(game('InputHandler.freshAction')(true, false), true);
        assert.strictEqual(game('InputHandler.freshAction')(true, true), false, 'held over from the frame before');
        assert.strictEqual(game('InputHandler.freshAction')(false, false), false);
        const src = fs.readFileSync(path.join(GV2, 'src', 'systems', 'InputHandler.js'), 'utf8');
        assert.match(src, /this\.free = true;\n[^]*?InputHandler\.freshAction\(action, this\.actionDown\) && OnlineSeam\.call\('action', this\.scene\)\) return;\n        this\.handlePlayerMovement\(\);/);
        // offline the seam is nothing, so the press does what it always did: nothing
        const c = fresh(), O = vm.runInContext('Online', c);
        assert.strictEqual(O.overlay(), null);
    });

    test('online emotes: the sender\'s bubble shows at once and the room is told; one a second; a peer\'s bubble over them, an unknown id nothing', () => {
        const c = fresh(), d = live(c), E = vm.runInContext('OnlineEmotes', c), P = vm.runInContext('OnlinePeers', c);
        d.frame();
        d.ws().onopen();
        d.scene.player.sprite = sprite();
        d.scene.textures = { exists: () => true, remove() {} };
        E.lastSent = -Infinity;
        assert.strictEqual(E.send(d.scene, 'kanpai'), true);
        assert.deepStrictEqual(plain(d.ws().sent.slice(-1)), [{ t: 'emote', id: 'kanpai' }]);
        assert.ok(E.bubbles.has(d.scene.player));
        assert.strictEqual(E.send(d.scene, 'heart'), false, 'within the second');
        assert.strictEqual(d.ws().sent.filter((m) => m.t === 'emote').length, 1);
        d.clock += 1000;
        assert.strictEqual(E.send(d.scene, 'nonsense'), false);
        assert.strictEqual(E.send(d.scene, 'heart'), true);
        // it lasts 3 s, fading over the last 300 ms
        d.frame(2800);
        const b = E.bubbles.get(d.scene.player);
        assert.ok(b.box.alpha > 0 && b.box.alpha < 1, String(b.box.alpha));
        d.frame(300);
        assert.ok(!E.bubbles.has(d.scene.player));
        // a peer's
        P.clear();
        P.room({ g: 'City', peers: [{ id: 7, login: 'hubot', look: {}, room: 'A', x: 12, y: 3, f: 'd', h: false, away: false, idle: 999999 }] });
        d.frame();
        const peer = P.peers.get(7);
        P.emote({ id: 7, e: 'wave' });
        assert.ok(E.bubbles.has(peer.ch));
        assert.ok(peer.activeAt === d.clock, 'an emote is activity');
        E.drop(peer.ch);
        P.emote({ id: 7, e: 'beer' });
        assert.ok(!E.bubbles.has(peer.ch), 'one a second from each');
        d.clock += 1000;
        P.emote({ id: 7, e: 'from-a-newer-build' });
        assert.ok(!E.bubbles.has(peer.ch));
    });

    // ------------------------------------------------------------------ following (stage 3)

    test('online follow: the wheel is about the player faced (or on one\'s cell); its ring has Follow or Stop following, and Hide; followers can be lost', () => {
        const c = fresh(), Wh = vm.runInContext('OnlineWheel', c);
        const peers = [{ id: 7, login: 'hubot', x: 5, y: 3 }, { id: 8, login: 'monalisa', x: 4, y: 4 }];
        assert.strictEqual(Wh.target({ x: 4, y: 3, fx: 1, fy: 0 }, peers).id, 7);
        assert.strictEqual(Wh.target({ x: 4, y: 4, fx: -1, fy: 0 }, peers).id, 8, 'on the player\'s own cell');
        assert.strictEqual(Wh.target({ x: 4, y: 3, fx: -1, fy: 0 }, peers), null);
        const ids = (rings) => plain(rings.map((r) => r.id + ':' + r.entries.map((e) => e.id).join(',')));
        assert.deepStrictEqual(ids(Wh.ringsFor(null, null, 0)), ['emotes:heart,wave,ramen,beer,question,sleep,laugh,exclaim', 'phrases:kanpai,follow,here,hello,thanks,go,wait,yum']);
        const r = Wh.ringsFor(peers[0], null, 2);
        assert.deepStrictEqual(ids(r).slice(0, 2), ['peer:follow,swap,give,hide', 'followers:shake']);
        assert.strictEqual(r[0].label, 'hubot');
        assert.deepStrictEqual(ids(Wh.ringsFor(peers[0], 7, 0))[0], 'peer:unfollow,swap,give,hide');
        assert.strictEqual(Wh.ringsFor({ id: 9, login: 'a-very-long-login-indeed', x: 0, y: 0 }, null, 0)[0].label, 'a-very-long…');
    });

    test('online follow: the follower walks the leader\'s trail one cell behind, catches up from far behind, and never steps onto the leader', () => {
        const F = vm.runInContext('OnlineFollow', fresh());
        const at = (x, y) => ({ x, y, ms: 200 });
        assert.strictEqual(F.step([at(5, 5)], at(4, 5)), null, 'only the leader\'s cell: wait beside them');
        const t = [at(4, 5), at(5, 5), at(6, 5)];
        assert.deepStrictEqual(plain(F.step(t, at(4, 5))), { go: at(5, 5) }, 'the cell under the follower is dropped');
        assert.strictEqual(t.length, 2);
        assert.deepStrictEqual(plain(F.step([at(5, 5), at(6, 5)], at(4, 5))), { go: at(5, 5) });
        assert.strictEqual(F.step([at(6, 5)], at(5, 5)), null);
        const far = [1, 2, 3, 4, 5, 6, 7].map((x) => at(x, 9));
        assert.deepStrictEqual(plain(F.step(far, at(0, 9))), { catchUp: at(7, 9) });
        assert.deepStrictEqual(plain(F.step([at(9, 9), at(10, 9)], at(0, 9))), { catchUp: at(10, 9) }, 'a gap: put beside them');
        // beside the leader when a cell next to them is walkable, else the nearest
        const open = new Set(['5,6', '4,5', '9,9']);
        const near = (r, x, y) => (open.has(x + ',' + y) ? [x, y] : [9, 9]);
        assert.deepStrictEqual(plain(F.beside(near, 'A', 5, 5)), [5, 6]);
        open.delete('5,6');
        assert.deepStrictEqual(plain(F.beside(near, 'A', 5, 5)), [4, 5]);
        open.delete('4,5');
        assert.deepStrictEqual(plain(F.beside(near, 'A', 5, 5)), [9, 9]);
    });

    test('online follow: follow, walk after the leader, through their door after them, and every way it ends', () => {
        const c = fresh(), d = live(c), F = vm.runInContext('OnlineFollow', c), P = vm.runInContext('OnlinePeers', c);
        const switched = [], toasts = [];
        vm.runInContext('Online', c).toast = (m) => toasts.push(m);
        Object.assign(d.scene, { inputHandler: { free: true, heading: () => d.heading || { x: 0, y: 0 } },
            findWalkableNear: (room, x, y) => [x, y + 1], led: false });
        d.scene.roomManager.isTransitioning = false;
        d.scene.roomManager.switchRoom = (room, x, y) => switched.push([room, x, y]);
        d.scene.config.rooms = { A: {}, B: {}, Konbini1: {} };
        const slid = [];
        d.scene.player.slideTo = (x, y, m) => slid.push([x, y, m]);
        d.scene.player.sprite = sprite();
        d.frame();
        d.ws().onopen();
        P.clear();
        P.room({ g: 'City', peers: [{ id: 7, login: 'hubot', look: {}, room: 'A', x: 12, y: 3, f: 'd', h: false, away: false, idle: 0 }] });
        F.start({ id: 7, login: 'hubot' });
        assert.deepStrictEqual(plain(d.ws().sent.slice(-1)), [{ t: 'to', id: 7, k: 'follow', d: {} }]);
        assert.strictEqual(d.scene.led, true);
        // the leader walks east two cells while the follower stands at 10,3, two short of the trail's first
        P.at({ id: 7, room: 'A', x: 13, y: 3, f: 'r', ms: 100, h: false });
        P.at({ id: 7, room: 'A', x: 14, y: 3, f: 'r', ms: 100, h: false });
        d.frame();
        assert.deepStrictEqual(slid, [], 'two cells from the trail\'s first: a catch-up, not a step');
        assert.deepStrictEqual([d.scene.player.gridX, d.scene.player.gridY], [14, 4], 'put beside the leader');
        P.at({ id: 7, room: 'A', x: 15, y: 3, f: 'r', ms: 100, h: false });
        P.at({ id: 7, room: 'A', x: 16, y: 3, f: 'r', ms: 100, h: false });
        Object.assign(d.scene.player, { gridX: 14, gridY: 3 });
        d.frame();
        assert.deepStrictEqual(plain(slid), [[15, 3, 2]], 'one cell behind, at the leader\'s pace');
        // through a door: the follower goes into that room after them
        P.leave({ id: 7, to: { g: 'Konbini1', room: 'Konbini1', x: 3, y: 2 } });
        assert.deepStrictEqual(plain(switched), [['Konbini1', 3, 3]]);
        assert.ok(F.leader, 'still following');
        // ...and is not found there within 5 s: lost
        d.frame(100);
        d.frame(5000);
        assert.strictEqual(F.leader, null);
        assert.strictEqual(d.scene.led, false);
        assert.deepStrictEqual(toasts.slice(-1), ['stopped following hubot']);
        assert.deepStrictEqual(plain(d.ws().sent.slice(-1)), [{ t: 'to', id: 7, k: 'unfollow', d: {} }]);
        // a direction pressed ends it; so does a shake from the leader, and the leader going
        P.room({ g: 'City', peers: [{ id: 7, login: 'hubot', look: {}, room: 'A', x: 12, y: 3, f: 'd', h: false, away: false, idle: 0 }] });
        F.start({ id: 7, login: 'hubot' });
        d.heading = { x: 1, y: 0 };
        d.frame();
        assert.strictEqual(F.leader, null);
        d.heading = null;
        F.start({ id: 7, login: 'hubot' });
        F.from({ id: 7, k: 'shake', d: {} });
        assert.strictEqual(F.leader, null);
        F.start({ id: 7, login: 'hubot' });
        P.leave({ id: 7 });
        assert.strictEqual(F.leader, null);
        // the leader's side: told who follows, and loses them
        P.room({ g: 'City', peers: [{ id: 8, login: 'mona', look: {}, room: 'A', x: 12, y: 3, f: 'd', h: false, away: false, idle: 0 }] });
        F.from({ id: 8, k: 'follow', d: {} });
        assert.deepStrictEqual(toasts.slice(-1), ['mona is following you']);
        assert.strictEqual(F.followers.size, 1);
        F.shake();
        assert.deepStrictEqual(plain(d.ws().sent.slice(-1)), [{ t: 'to', id: 8, k: 'shake', d: {} }]);
        assert.strictEqual(F.followers.size, 0);
    });

    test('online follow: a led player opens no door of their own', () => {
        const src = fs.readFileSync(path.join(GV2, 'src', 'GameScene.js'), 'utf8');
        assert.match(src, /checkTransporter\(\) \{\n[^\n]*\n        if \(this\.led\) return false;/);
    });

    // ------------------------------------------------------------------ "X was here" (stage 4)

    test('online heard: the line under a blog NPC — the first, then how many and who last (not oneself)', () => {
        const Pg = vm.runInContext('OnlinePages', fresh());
        assert.strictEqual(Pg.heardLine(1, ['octocat'], 'octocat'), '1 player has heard this story: you are the first');
        assert.strictEqual(Pg.heardLine(14, ['octocat', 'alice', 'bob'], 'octocat'), '14 players have heard this story · last: alice, bob');
        assert.strictEqual(Pg.heardLine(14, ['alice', 'bob', 'carol'], 'octocat'), '14 players have heard this story · last: alice, bob, carol');
        assert.strictEqual(Pg.heardLine(2, ['octocat'], 'octocat'), '2 players have heard this story');
        assert.strictEqual(Pg.heardLine(3, ['<script>', 'bob'], 'x'), '3 players have heard this story · last: bob');
        assert.strictEqual(Pg.heardLine(0, [], 'x'), null);
    });

    test('online heard: asked once a post a session, null until answered, then the open dialogue is captioned again', async () => {
        const c = fresh(), O = vm.runInContext('Online', c), Pg = vm.runInContext('OnlinePages', c);
        const asked = [];
        let redraws = 0, answer = { status: 200, data: { count: 3, last: ['octocat', 'bob', 'carol'] } };
        O.cfg = { api: 'http://api.test' };
        O.session = { token: 't' };
        O.user = { login: 'octocat' };
        O.env = { fetch: async (url, init) => { asked.push([init.method, url]); const a = answer; return { status: a.status, json: async () => a.data }; },
            setTimeout: () => 0, clearTimeout() {},
            scene: () => ({ dialogueManager: { isVisible: () => true, currentNPC: {}, updatePostCaption: () => { redraws++; } } }) };
        assert.strictEqual(O.heard('693'), null);
        assert.strictEqual(O.heard('693'), null, 'asking');
        await new Promise((ok) => setImmediate(ok));
        await new Promise((ok) => setImmediate(ok));
        assert.deepStrictEqual(plain(asked), [['PUT', 'http://api.test/v1/heard/693']]);
        assert.strictEqual(redraws, 1);
        assert.strictEqual(O.heard('693'), '3 players have heard this story · last: bob, carol');
        assert.strictEqual(asked.length, 1, 'once a session');
        assert.strictEqual(O.heard('not a post!'), null);
        // a failure is asked again next time
        answer = { status: 503, data: null };
        assert.strictEqual(Pg.heard('700'), null);
        await new Promise((ok) => setImmediate(ok));
        await new Promise((ok) => setImmediate(ok));
        assert.strictEqual(Pg.heardLines.has('700'), false);
        const src = fs.readFileSync(path.join(GV2, 'src', 'DialogueManager.js'), 'utf8');
        assert.match(src, /OnlineSeam\.call\('heard', String\(post\.id\)\)/);
        assert.match(src, /this\.heardNote = this\.scene\.add\.text\(\n\s+this\.panelX \+ this\.panelWidth - 16,\n\s+this\.panelY \+ this\.panelHeight \+ 8,/);
    });

    // ------------------------------------------------------------------ the signature book (stage 5)

    test('online book: every floor of a house is one book; a line is a login, a date and one of the eight pictures or none', () => {
        const B = vm.runInContext('OnlineBook', fresh());
        assert.strictEqual(B.placeOf('DevhouseTokyo3F'), 'devhouse:Tokyo');
        assert.strictEqual(B.placeOf('DevhouseTokyo1F'), 'devhouse:Tokyo');
        assert.strictEqual(B.placeOf('DevhouseKitaB1'), 'devhouse:Kita');
        assert.strictEqual(B.placeOf('DevhouseShiogama2F'), 'devhouse:Shiogama');
        assert.strictEqual(B.placeOf('Park'), null);
        assert.strictEqual(B.date(new Date(2026, 11, 3, 15).getTime()), '3 Dec 2026');
        assert.deepStrictEqual(plain(B.stamps()), ['heart', 'wave', 'ramen', 'beer', 'question', 'sleep', 'laugh', 'exclaim', '']);
        for (const id of B.stamps()) assert.match(id, /^[a-z0-9-]{0,24}$/, 'a choice the server takes');
    });

    test('online book: a bump opens the house\'s book once (not again while the key is held), a failure says so, and signing puts the stamp', async () => {
        const c = fresh(), O = vm.runInContext('Online', c), B = vm.runInContext('OnlineBook', c);
        const settle = async () => { for (let i = 0; i < 6; i++) await new Promise((ok) => setImmediate(ok)); };
        const asked = [], toasts = [];
        let entries = [{ id: 2, login: 'hubot', at: 1, choice: 'wave' }], down = false;
        O.cfg = { api: 'http://api.test' };
        O.session = { token: 't' };
        O.toast = (m) => toasts.push(m);
        O.env = { setTimeout: () => 0, clearTimeout() {}, fetch: async (url, init) => {
            asked.push([init.method, url.slice('http://api.test'.length), init.body || null]);
            if (down) throw new TypeError('Failed to fetch');
            if (init.method === 'PUT') entries = [{ id: 3, login: 'octocat', at: 2, choice: JSON.parse(init.body).choice }].concat(entries);
            return { status: 200, json: async () => ({ total: entries.length, entries, signed: entries.some((e) => e.login === 'octocat') }) };
        } };
        vm.runInContext('OnlineBook.prototype.show = function () { this.shown = true; }; OnlineBook.prototype.render = function () {};', c);
        let heading = { x: 0, y: -1 };
        const scene = { inputHandler: { heading: () => heading }, roomManager: { currentRoom: 'DevhouseTokyo3F' },
            input: { keyboard: { addKeys: () => ({}) } } };
        vm.runInContext('var Phaser = { Input: { Keyboard: { KeyCodes: {} } } };', c);
        const hit = { kind: 'house-book', group: 'social' };
        assert.strictEqual(O.bump(scene, { kind: 'bath' }), false, 'not ours');
        assert.strictEqual(O.bump(scene, hit), true);
        assert.strictEqual(O.bump(scene, hit), true, 'held: taken, nothing opened');
        await settle();
        assert.deepStrictEqual(plain(asked), [['GET', '/v1/pages/guestbook/devhouse:Tokyo?limit=48', null]]);
        const book = B.shown;
        assert.ok(book && book.total === 1 && book.entries[0].login === 'hubot');
        book.hide();
        assert.strictEqual(O.bump(scene, hit), true, 'still held against it after closing: not opened again');
        await settle();
        assert.strictEqual(asked.length, 1);
        heading = { x: 0, y: 0 };
        vm.runInContext('OnlinePages', c).update(scene);
        heading = { x: 0, y: -1 };
        O.bump(scene, hit);
        await settle();
        assert.strictEqual(asked.length, 2, 'a new bump opens it again');
        // sign with the beer
        await B.shown.sign('beer');
        assert.deepStrictEqual(plain(asked.slice(2)), [['PUT', '/v1/pages/guestbook/devhouse:Tokyo', '{"choice":"beer"}'], ['GET', '/v1/pages/guestbook/devhouse:Tokyo?limit=48', null]]);
        assert.ok(B.shown.signed && B.shown.entries[0].choice === 'beer' && B.shown.total === 2);
        B.shown.hide();
        // the server away: a toast, no book
        down = true;
        heading = { x: 1, y: 0 };
        O.bump(scene, hit);
        await settle();
        assert.strictEqual(B.shown, null);
        assert.deepStrictEqual(toasts, ["the guestbook can't be opened right now"]);
        // offline (no session) the game says its own line
        O.session = null;
        heading = { x: -1, y: 0 };
        assert.strictEqual(O.bump(scene, hit), false);
    });

    // ------------------------------------------------------------------ ema (stage 6)

    test('online ema: ten fixed wishes; a wall is its shrine hall\'s, read with the keys renamed into it; moving round the wall', () => {
        const c = fresh(), E = vm.runInContext('OnlineEma', c), AM = vm.runInContext('AchievementManager', c);
        assert.strictEqual(E.WISHES.length, 10);
        for (const w of E.WISHES) {
            assert.match(w.id, /^[a-z0-9-]{1,24}$/);
            assert.match(w.ja, /[\u3040-\u30ff\u4e00-\u9fff]/);
        }
        assert.deepStrictEqual(plain(E.wish('bugs')), { id: 'bugs', ja: 'バグ退散', en: 'begone, bugs' });
        const renames = { ShrineOld: 'ShrinePark_41_13', ShrineOlder: 'ShrineOld', Other: 'Elsewhere' };
        assert.deepStrictEqual(plain(E.places('ShrinePark_41_13', renames, (k, r) => AM.renamedKey(k, r))),
            { place: 'shrine:ShrinePark_41_13', also: ['shrine:ShrineOld', 'shrine:ShrineOlder'] });
        assert.deepStrictEqual(plain(E.places('ShrineNara_44_30', renames, (k, r) => AM.renamedKey(k, r)).also), []);
        assert.strictEqual(E.move(0, 1, 0, 20, 5), 1);
        assert.strictEqual(E.move(1, 0, 1, 20, 5), 6);
        assert.strictEqual(E.move(2, 0, -1, 20, 5), 0, 'kept on the wall');
        assert.strictEqual(E.move(18, 0, 1, 20, 5), 19);
    });

    test('online ema: hanging one costs ¥300 once it is hung, once a shrine a day; too little in the wallet or the server away says so', async () => {
        const c = fresh(), O = vm.runInContext('Online', c), E = vm.runInContext('OnlineEma', c);
        const settle = async () => { for (let i = 0; i < 6; i++) await new Promise((ok) => setImmediate(ok)); };
        const asked = [], toasts = [];
        let plaques = [{ id: 5, login: 'hubot', at: 1, choice: 'luck' }], status = 200;
        O.cfg = { api: 'http://api.test' };
        O.session = { token: 't' };
        O.toast = (m) => toasts.push(m);
        O.env = { setTimeout: () => 0, clearTimeout() {}, fetch: async (url, init) => {
            asked.push([init.method, url.slice('http://api.test'.length), init.body || null]);
            if (init.method === 'PUT' && status === 200) plaques = [{ id: 6, login: 'octocat', at: 2, choice: JSON.parse(init.body).choice }].concat(plaques);
            return { status, json: async () => ({ total: plaques.length, entries: plaques, signed: plaques.some((p) => p.login === 'octocat') }) };
        } };
        vm.runInContext('var Phaser = { Input: { Keyboard: { KeyCodes: {} } } }; OnlineEma.prototype.show = function () {}; OnlineEma.prototype.render = function () {};', c);
        let saved = 0, hud = 0;
        const scene = { inputHandler: { heading: () => ({ x: 0, y: -1 }) }, roomManager: { currentRoom: 'ShrinePark_41_13' },
            config: { roomRenames: { ShrineOld: 'ShrinePark_41_13' }, rooms: { ShrinePark_41_13: { name: 'Hikawa Shrine' } } },
            input: { keyboard: { addKeys: () => ({}) } }, shop: { money: 450, save() { saved++; } }, updateHUD() { hud++; } };
        assert.strictEqual(O.bump(scene, { kind: 'ema', group: 'social' }), true);
        await settle();
        assert.deepStrictEqual(plain(asked), [['GET', '/v1/pages/ema/shrine:ShrinePark_41_13?limit=45&also=shrine:ShrineOld', null]]);
        const wall = E.shown;
        assert.ok(wall && wall.total === 1 && wall.name === 'Hikawa Shrine' && !wall.signed);
        assert.strictEqual(O.busy(scene), true, 'a shop answer waits while the wall is open');
        wall.start();
        assert.strictEqual(wall.mode, 'pick');
        await wall.hang(E.wish('bugs'));
        assert.deepStrictEqual(plain(asked[1]), ['PUT', '/v1/pages/ema/shrine:ShrinePark_41_13', '{"choice":"bugs"}']);
        assert.deepStrictEqual([scene.shop.money, saved, hud], [150, 1, 1]);
        assert.ok(wall.signed && wall.entries[0].choice === 'bugs' && wall.mode === 'wall');
        assert.deepStrictEqual(toasts.slice(-1), ['hung an ema: バグ退散 (begone, bugs)']);
        // a second the same day: not even asked
        wall.start();
        assert.strictEqual(wall.mode, 'wall');
        assert.deepStrictEqual(toasts.slice(-1), ['one ema a day at each shrine: come back tomorrow']);
        // not enough in the wallet
        wall.signed = false;
        wall.start();
        assert.strictEqual(wall.mode, 'wall');
        assert.match(toasts[toasts.length - 1], /^an ema is ¥300/);
        // the server refuses: nothing is taken
        scene.shop.money = 1000;
        status = 503;
        await wall.hang(E.wish('luck'));
        assert.strictEqual(scene.shop.money, 1000);
        assert.deepStrictEqual(toasts.slice(-1), ["the ema can't be hung right now"]);
        wall.hide();
        assert.strictEqual(O.busy(scene), false);
    });

    // ------------------------------------------------------------------ swapping stamps (stage 7)

    test('online trade: asked, accepted, offered, confirmed both ways, then applied once the shop is free; only next to each other', () => {
        const c = fresh(), d = live(c), T = vm.runInContext('OnlineTrade', c), P = vm.runInContext('OnlinePeers', c), O = vm.runInContext('Online', c);
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'Rally.js'), 'utf8'), c);
        vm.runInContext('var Phaser = { Input: { Keyboard: { KeyCodes: {} } } }; var InputHandler = { swallow() {} }; OnlineTrade.prototype.render = function () {};', c);
        assert.strictEqual(T.near({ x: 3, y: 3 }, { x: 4, y: 4 }), true);
        assert.strictEqual(T.near({ x: 3, y: 3 }, { x: 5, y: 3 }), false);
        const toasts = [];
        O.toast = (m) => toasts.push(m);
        let saved = 0;
        Object.assign(d.scene, { input: { keyboard: { addKeys: () => ({}) } }, inputHandler: { free: true, heading: () => ({ x: 0, y: 0 }) },
            config: { ...d.scene.config, stations: { OsakaStation: { label: 'Osaka Station', ja: '大阪', order: 1 } },
                rally: { landmarks: [{ id: 'himeji', room: 'R', sprite: 's', label: 'Himeji Castle', ja: '姫路城' }] } },
            shop: { rally: { got: { 'st:OsakaStation': 2 }, last: {} }, save() { saved++; }, isVisible: () => false } });
        d.frame();
        d.ws().onopen();
        P.clear();
        P.room({ g: 'City', peers: [{ id: 7, login: 'hubot', look: {}, room: 'A', x: 11, y: 3, f: 'd', h: false, away: false, idle: 0 }] });
        d.frame();
        const sent = () => d.ws().sent.filter((m) => m.t === 'to').map((m) => m.k + (m.d.stamp ? ':' + m.d.stamp : m.d.give ? `:${m.d.give}>${m.d.get}` : ''));
        T.ask({ id: 7, login: 'hubot' });
        assert.deepStrictEqual(plain(sent()), ['trade.ask']);
        T.from({ id: 7, k: 'trade.ok', d: {} });
        assert.ok(T.shown && T.shown.phase === 'open');
        assert.deepStrictEqual(plain(sent()), ['trade.ask', 'trade.offer:st:OsakaStation'], 'the first duplicate is put up at once');
        T.from({ id: 7, k: 'trade.offer', d: { stamp: 'lm:himeji' } });
        T.shown.confirm();
        assert.deepStrictEqual(plain(sent()).slice(-1), ['trade.confirm:st:OsakaStation>lm:himeji']);
        assert.strictEqual(O.busy(d.scene), true, 'the screen holds the shop');
        T.from({ id: 7, k: 'trade.done', d: { give: 'st:OsakaStation', get: 'lm:himeji' } });
        assert.strictEqual(T.shown, null);
        d.frame();
        assert.deepStrictEqual(plain(d.scene.shop.rally.got), { 'st:OsakaStation': 1, 'lm:himeji': 1 });
        assert.strictEqual(saved, 1);
        assert.deepStrictEqual(toasts.slice(-1), ['swapped with hubot: gave 大阪 Osaka Station, got 姫路城 Himeji Castle']);
        // asked with no duplicates left: declined, and said
        T.from({ id: 7, k: 'trade.ask', d: {} });
        assert.strictEqual(T.shown, null);
        assert.deepStrictEqual(plain(sent()).slice(-1), ['trade.no']);
        assert.match(toasts[toasts.length - 1], /you have no duplicates yet/);
        T.ask({ id: 7, login: 'hubot' });
        assert.match(toasts[toasts.length - 1], /^you have no duplicate stamps to swap/);
        // asked with one: the prompt; walking apart calls it off
        d.scene.shop.rally.got['lm:himeji'] = 3;
        T.from({ id: 7, k: 'trade.ask', d: {} });
        assert.strictEqual(T.shown.phase, 'asked');
        T.shown.accept();
        assert.deepStrictEqual(plain(sent()).slice(-2), ['trade.ok', 'trade.offer:lm:himeji']);
        P.at({ id: 7, room: 'A', x: 20, y: 3, f: 'r', ms: 0, h: false });
        d.frame();
        assert.strictEqual(T.shown, null);
        assert.deepStrictEqual(plain(sent()).slice(-1), ['trade.cancel']);
        assert.deepStrictEqual(toasts.slice(-1), ['too far apart to swap']);
    });

    // ------------------------------------------------------------------ gifts (stage 8)

    test('online gift: food and drink you carry can be given; nothing kept, ridden, eaten in or sold, so a gift never becomes yen', () => {
        const c = fresh();
        vm.runInContext('var Shop = { categoryOf: ' + game('Shop.categoryOf').toString() + ' };', c);
        const G = vm.runInContext('OnlineGift', c);
        const catalogue = game('Shop.DEFAULT_ITEMS.concat(Shop.fishItems())');
        const all = {};
        for (const i of catalogue) all[i.id] = 1;
        const ids = plain(G.giftable(catalogue, all).map((r) => r.item.id));
        assert.ok(ids.length > 5, ids.join());
        for (const id of ids) {
            const item = catalogue.find((i) => i.id === id);
            assert.ok(!item.permanent && !item.ride && !(item.sell > 0) && !item.eatIn, id);
        }
        assert.ok(ids.includes('onigiri'), 'an onigiri can be given');
        assert.ok(!catalogue.some((i) => i.sell > 0 && ids.includes(i.id)), 'no fish');
        assert.deepStrictEqual(plain(G.giftable(catalogue, {})), [], 'only what is in the bag');
    });

    test('online gift: offered, taken by the other once their shop is free (a bubble over the giver, a toast), and only then out of the giver\'s bag; five a day', () => {
        const c = fresh(), d = live(c), G = vm.runInContext('OnlineGift', c), P = vm.runInContext('OnlinePeers', c), O = vm.runInContext('Online', c);
        const E = vm.runInContext('OnlineEmotes', c);
        vm.runInContext('var ItemIcons = { ensure: () => "icon" };', c);
        const toasts = [];
        O.toast = (m) => toasts.push(m);
        let saved = 0, busy = false;
        const onigiri = { id: 'onigiri', name: 'Onigiri' };
        Object.assign(d.scene, { shop: { items: { onigiri: 2 }, itemById: (id) => (id === 'onigiri' ? onigiri : null), save() { saved++; },
            isVisible: () => busy }, updateHUD() {}, textures: { exists: () => true, remove() {} } });
        O.env.random = (n) => new Uint8Array(n).fill(7);
        d.frame();
        d.ws().onopen();
        P.clear();
        P.room({ g: 'City', peers: [{ id: 7, login: 'hubot', look: {}, room: 'A', x: 11, y: 3, f: 'd', h: false, away: false, idle: 0 }] });
        d.frame();
        // giving: offered, the bag untouched until it is taken
        G.give({ id: 7, login: 'hubot' }, onigiri);
        const msg = plain(d.ws().sent.slice(-1)[0]);
        assert.deepStrictEqual([msg.k, msg.d.item], ['gift', 'onigiri']);
        assert.strictEqual(d.scene.shop.items.onigiri, 2);
        G.from({ id: 7, k: 'gift.ok', d: { n: msg.d.n } });
        assert.strictEqual(d.scene.shop.items.onigiri, 1);
        assert.deepStrictEqual(toasts.slice(-1), ['hubot took your Onigiri']);
        G.from({ id: 7, k: 'gift.ok', d: { n: msg.d.n } });
        assert.strictEqual(d.scene.shop.items.onigiri, 1, 'once');
        // never more on offer than in the bag
        G.give({ id: 7, login: 'hubot' }, onigiri);
        G.give({ id: 7, login: 'hubot' }, onigiri);
        assert.deepStrictEqual(toasts.slice(-1), ['no more Onigiri to give']);
        assert.strictEqual(G.sent.size, 1);
        G.sent.clear();
        G.from({ id: 7, k: 'gift.no', d: { n: 'x', why: 'cap' } });
        assert.deepStrictEqual(toasts.slice(-1), ['five gifts a day: give more tomorrow']);
        // receiving: held while the shop list is open, then taken
        busy = true;
        G.from({ id: 7, k: 'gift', d: { item: 'onigiri', n: 'abc' } });
        G.from({ id: 7, k: 'gift', d: { item: 'something-new', n: 'def' } });
        d.frame();
        assert.strictEqual(d.scene.shop.items.onigiri, 1, 'waits for the shop to close');
        busy = false;
        d.frame();
        assert.strictEqual(d.scene.shop.items.onigiri, 2);
        assert.deepStrictEqual(toasts.slice(-1), ['hubot gave you Onigiri']);
        assert.deepStrictEqual(plain(d.ws().sent.slice(-1)), [{ t: 'to', id: 7, k: 'gift.got', d: { n: 'abc' } }]);
        assert.ok(E.bubbles.has(P.peers.get(7).ch), 'its icon over the giver');
        d.frame();
        assert.strictEqual(d.ws().sent.filter((m) => m.k === 'gift.got').length, 1, 'an item this build lacks is not taken');
    });

    // ------------------------------------------------------------------ Menu → Players

    test('online players: the rows — this room first, then by login, then the hidden in grey; the status; the page follows the selection', () => {
        const Pl = vm.runInContext('OnlinePlayers', fresh());
        const town = (room) => ({ Osaka: 'Osaka', Market: 'Tokyo' }[room] || '');
        const rows = Pl.rows([{ id: 3, login: 'zed', g: 'City', room: 'Market' }, { id: 2, login: 'amy', g: 'Osaka', room: 'Osaka' },
            { id: 4, login: 'bob', g: 'City', room: 'Nowhere' }], [{ id: 9, login: 'troll' }], 'City', town);
        assert.deepStrictEqual(plain(rows), [
            { id: 4, login: 'bob', text: 'bob', hidden: false },
            { id: 3, login: 'zed', text: 'zed · Tokyo', hidden: false },
            { id: 2, login: 'amy', text: 'amy · Osaka', hidden: false },
            { id: 9, login: 'troll', text: 'troll · hidden', hidden: true },
        ]);
        assert.strictEqual(Pl.status(false, null), 'not connected');
        assert.strictEqual(Pl.status(true, []), 'nobody else is online');
        assert.strictEqual(Pl.status(true, [{}]), '1 other online');
        assert.strictEqual(Pl.status(true, [{}, {}, {}]), '3 others online');
        assert.strictEqual(Pl.scrollTo(3, 0, 5, 10), 0);
        assert.strictEqual(Pl.scrollTo(12, 0, 20, 10), 3);
        assert.strictEqual(Pl.scrollTo(2, 5, 20, 10), 2);
        assert.strictEqual(Pl.scrollTo(19, 3, 20, 10), 10);
    });

    // ------------------------------------------------------------------ the builds

    test('online live: the online pack carries the live classes and their seams; the offline bundle has none of it', () => {
        const os = require('os');
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'online-live-build-'));
        try {
            const online = require(path.join(WEB, 'build.js')).build({ out: path.join(tmp, 'online'), api: 'https://mmo.devh.se', commit: 'abc', copy: false });
            const pack = fs.readFileSync(path.join(online.out, online.files.online), 'utf8');
            for (const cls of ['OnlineLive', 'OnlinePeers', 'OnlinePlayers', 'OnlineEmotes', 'OnlineWheel', 'OnlineFollow', 'OnlinePages', 'OnlineBook', 'OnlineEma', 'OnlineTrade', 'OnlineGift', 'Online']) assert.ok(pack.includes(`class ${cls} `), cls);
            assert.ok(pack.indexOf('class OnlineGift ') < pack.indexOf('class Online '), 'Online.js is last: it starts the gate');
            const game = fs.readFileSync(path.join(online.out, online.files.game), 'utf8');
            assert.ok(game.includes('class OnlineSeam '), 'the seam is in the game, on both sites');
            assert.ok(!/class Online(Live|Peers|Players|Emotes|Wheel|Follow|Pages|Book|Ema|Trade|Gift)?\b/.test(game) && !game.includes('/v1/live') && !game.includes('/v1/pages') && !game.includes('/v1/heard'));
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
        // the seams are declared in Online.js and delegate
        const src = fs.readFileSync(path.join(WEB, 'Online.js'), 'utf8');
        for (const seam of ['attach(scene)', 'overlay()', 'peers()', 'players()', 'action(scene)', 'heard(postId)', 'bump(scene, hit)']) assert.ok(src.includes(`static ${seam} {`), seam);
    });
};
