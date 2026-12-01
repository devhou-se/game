/**
 * OnlineLive — the live socket of the online site (#561): `GET /v1/live` on the backend, one WebSocket carrying
 * small typed events (gamev2/docs/online.md, part 2). Only the online build loads this file; it names game
 * classes only inside methods, since the online pack runs before the game's bundle exists.
 *
 * `Online.attach(scene)` (the end of GameScene.create) hands it the scene. Once the title, the creator and the
 * intro are gone and a creation exists it connects and says `hello`, then each frame sends `at` when the
 * player's place changed (so a step is sent the frame it starts, with no hook in the game's writers), `away`
 * when the tab is hidden or shown, and `look` when the creation changes. What comes back goes to OnlinePeers
 * (the other players drawn) and OnlinePlayers (Menu → Players). A socket that fails costs nothing: play goes
 * on, and it reconnects after 1 s, doubling to 30 s.
 */
class OnlineLive {
    static MAX_BACKOFF = 30000;
    static LOOK_EVERY = 1000;
    static FACING = { up: 'u', down: 'd', left: 'l', right: 'r' };

    static scene = null;
    static ws = null;
    static open = false;
    static attempts = 0;
    static retryAt = 0;
    static stopped = null;      // why it will not connect again ('auth', 'banned', 'full', 'ended')
    static waitVisible = false; // replaced or kicked: again once the tab is shown
    static sent = null;         // the place last sent, as a key
    static lookText = null;     // the look last sent (canon)
    static lookAt = 0;
    static me = null;
    static hidden = [];
    static listening = false;

    /** The wait before reconnect attempt n (0, 1, …): 1 s doubling to 30 s. */
    static backoff(n) {
        return Math.min(OnlineLive.MAX_BACKOFF, 1000 * Math.pow(2, Math.max(0, n)));
    }

    static attach(scene) {
        OnlineLive.scene = scene;
        if (scene && scene.events && typeof scene.events.on === 'function') {
            scene.events.on('postupdate', () => OnlineLive.update());
        }
        if (!OnlineLive.listening) {
            OnlineLive.listening = true;
            const env = Online.e();
            env.on('document', 'visibilitychange', () => OnlineLive.visibility(env.hidden()));
        }
    }

    /** May the socket be open now? Signed in, a creation, no title, creator or intro on screen, not ?stitch=0. */
    static ready(scene) {
        if (!scene || !scene.player || !scene.roomManager || !Online.session || OnlineLive.stopped || OnlineLive.waitVisible) return false;
        const env = Online.e();
        const search = (env.location && env.location.search) || '';
        if (/(^|[?&])stitch=0(&|$)/.test(search)) return false;
        const on = (o) => !!(o && typeof o.isVisible === 'function' && o.isVisible());
        if (on(scene.titleScreen) || on(scene.characterCreator) || on(scene.intro)) return false;
        return !!Online.readLocal('character');
    }

    /**
     * Where the player is, as an `at` message (pure on a stub scene): the runtime room, the district cell of
     * the cell they are stepping to, their facing, the step's duration while moving (0 when standing), and
     * whether they are out of sight (a train, a flight, a tram, a ride with a view, or a hidden sprite).
     */
    static where(scene) {
        const rm = scene.roomManager, p = scene.player;
        const t = p.getTargetPosition();
        const at = rm.localize(t.x, t.y);
        const clamp = (v, hi) => Math.max(0, Math.min(hi, Math.round(v) || 0));
        const ms = p.isMoving ? clamp(p.moveDuration / (p.speedMultiplier || 1), 2000) : 0;
        const riding = (sys, flag) => !!(sys && sys[flag]);
        const h = riding(scene.trainTravel, 'riding') || riding(scene.airTravel, 'flying') ||
            riding(scene.tramRide, 'riding') || riding(scene.viewRide, 'riding') || !(p.sprite && p.sprite.visible);
        return { g: rm.currentRoom, room: at.room, x: clamp(at.x, 4095), y: clamp(at.y, 4095),
            f: OnlineLive.FACING[p.currentDirection] || 'd', ms, h };
    }

    static key(at) { return [at.g, at.room, at.x, at.y, at.f, at.h].join('|'); }

    /** The creation as the others draw it: the character part (no name). */
    static look() {
        const look = Online.readLocal('character');
        return look && typeof look === 'object' ? look : {};
    }

    /** Every frame, after the scene's update. */
    static update() {
        const scene = OnlineLive.scene;
        if (!scene) return;
        const env = Online.e(), now = env.now();
        if (!OnlineLive.ws && OnlineLive.ready(scene) && now >= OnlineLive.retryAt) OnlineLive.connect();
        if (OnlineLive.open) {
            const at = OnlineLive.where(scene), key = OnlineLive.key(at);
            if (key !== OnlineLive.sent) {
                OnlineLive.sent = key;
                OnlineLive.send({ t: 'at', ...at });
            }
            if (now - OnlineLive.lookAt >= OnlineLive.LOOK_EVERY) {
                OnlineLive.lookAt = now;
                const look = OnlineLive.look(), text = OnlineMerge.canon(look);
                if (text !== OnlineLive.lookText) {
                    OnlineLive.lookText = text;
                    OnlineLive.send({ t: 'look', look });
                }
            }
        }
        if (typeof OnlinePeers !== 'undefined') OnlinePeers.update(scene);
        if (typeof OnlineEmotes !== 'undefined') OnlineEmotes.update(scene);
        if (typeof OnlineFollow !== 'undefined') OnlineFollow.update(scene);
        if (typeof OnlinePages !== 'undefined') OnlinePages.update(scene);
        if (typeof OnlineTrade !== 'undefined') OnlineTrade.update(scene);
        if (typeof OnlineGift !== 'undefined') OnlineGift.update(scene);
        if (typeof OnlinePlayers !== 'undefined') OnlinePlayers.tick(now);
    }

    static connect() {
        const env = Online.e();
        if (typeof env.socket !== 'function') return;
        const url = Online.cfg.api.replace(/^http/, 'ws') + '/v1/live';
        let ws;
        try { ws = env.socket(url); } catch (e) { OnlineLive.closed(null); return; }
        OnlineLive.ws = ws;
        OnlineLive.open = false;
        ws.onopen = () => {
            if (OnlineLive.ws !== ws) return;
            OnlineLive.open = true;
            const at = OnlineLive.where(OnlineLive.scene), look = OnlineLive.look();
            const { ms, ...place } = at;
            OnlineLive.sent = OnlineLive.key(at);
            OnlineLive.lookText = OnlineMerge.canon(look);
            OnlineLive.lookAt = env.now();
            OnlineLive.send({ t: 'hello', v: 1, token: Online.session.token, look, at: place });
            if (env.hidden && env.hidden()) OnlineLive.send({ t: 'away', on: true });
        };
        ws.onmessage = (ev) => { if (OnlineLive.ws === ws) OnlineLive.receive(Online.parse(ev.data)); };
        ws.onclose = () => OnlineLive.closed(ws);
        ws.onerror = () => {};
    }

    /** The socket closed (or could not open): try again after the backoff, unless told not to. */
    static closed(ws) {
        if (ws && OnlineLive.ws !== ws) return;
        OnlineLive.ws = null;
        OnlineLive.open = false;
        OnlineLive.sent = null;
        if (typeof OnlinePeers !== 'undefined') OnlinePeers.clear();
        if (typeof OnlineFollow !== 'undefined') OnlineFollow.reset();
        if (typeof OnlinePlayers !== 'undefined') OnlinePlayers.disconnected();
        OnlineLive.retryAt = Online.e().now() + OnlineLive.backoff(OnlineLive.attempts++);
    }

    static send(msg) {
        const ws = OnlineLive.ws;
        if (!ws || !OnlineLive.open) return false;
        try { ws.send(JSON.stringify(msg)); return true; } catch (e) { return false; }
    }

    /** Close the socket and never open it again (the session ended, or signing out). */
    static stop(why = 'ended') {
        OnlineLive.stopped = why;
        const ws = OnlineLive.ws;
        OnlineLive.ws = null;
        OnlineLive.open = false;
        if (typeof OnlineFollow !== 'undefined') OnlineFollow.reset();
        if (ws) { try { ws.close(1000); } catch (e) { /* gone */ } }
        if (typeof OnlinePeers !== 'undefined') OnlinePeers.clear();
    }

    static visibility(hidden) {
        OnlineLive.send({ t: 'away', on: !!hidden });
        if (!hidden && OnlineLive.waitVisible) {
            OnlineLive.waitVisible = false;
            OnlineLive.attempts = 0;
            OnlineLive.retryAt = 0;
        }
    }

    static receive(msg) {
        if (!msg || typeof msg !== 'object') return;
        const peers = typeof OnlinePeers !== 'undefined' ? OnlinePeers : null;
        switch (msg.t) {
            case 'welcome':
                OnlineLive.attempts = 0;
                OnlineLive.me = msg.you || null;
                OnlineLive.hidden = Array.isArray(msg.hidden) ? msg.hidden : [];
                if (typeof OnlinePlayers !== 'undefined') OnlinePlayers.hiddenNow(OnlineLive.hidden);
                break;
            case 'room': if (peers) peers.room(msg); break;
            case 'join': if (peers) peers.join(msg.peer); break;
            case 'leave': if (peers) peers.leave(msg); break;
            case 'at': if (peers) peers.at(msg); break;
            case 'look': if (peers) peers.look(msg); break;
            case 'away': if (peers) peers.away(msg); break;
            case 'emote': if (peers) peers.emote(msg); break;
            case 'from':
                if (typeof msg.k === 'string' && msg.k.startsWith('trade.')) { if (typeof OnlineTrade !== 'undefined') OnlineTrade.from(msg); }
                else if (typeof msg.k === 'string' && /^gift(\.|$)/.test(msg.k)) { if (typeof OnlineGift !== 'undefined') OnlineGift.from(msg); }
                else if (typeof OnlineFollow !== 'undefined') OnlineFollow.from(msg);
                break;
            case 'who': if (typeof OnlinePlayers !== 'undefined') OnlinePlayers.got(msg.players); break;
            case 'hidden':
                OnlineLive.hidden = Array.isArray(msg.list) ? msg.list : [];
                if (typeof OnlinePlayers !== 'undefined') OnlinePlayers.hiddenNow(OnlineLive.hidden);
                break;
            case 'bye':
                if (msg.why === 'replaced' || msg.why === 'kicked') OnlineLive.waitVisible = true;
                else OnlineLive.stopped = msg.why || 'bye';
                break;
        }
    }
}

if (typeof window !== 'undefined') window.OnlineLive = OnlineLive;
