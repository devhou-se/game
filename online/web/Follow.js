/**
 * OnlineFollow — following another player on the online site (#561, stage 3): face them, open the wheel
 * (SPACE / A), choose Follow, and walk behind them like an RPG party member — one cell behind, where they
 * walked — through doors, lifts, trains and flights, until either of you stops it. A tour of a trip without a
 * word. gamev2/docs/online.md, part 2.
 *
 * The follower keeps the leader's `trail`: the cells of the leader's `at` messages in this room. While the
 * player is free and the trail holds two cells or more, the player slides to its first (`step`, pure), never
 * onto the leader. More than CATCH_UP cells behind (a tram, a teleport) the player is put beside the leader.
 * A leader who changes room arrives as `leave` with `to`: the follower switches room after them (the usual
 * fade). While following `scene.led` is set: GameScene.checkTransporter opens no door of the player's own.
 *
 * It ends when the follower presses a direction, chooses Stop following, is shaken off (the leader's Lose
 * followers), the leader goes or is hidden, or the leader is not in the room LOST_MS after the follower is.
 */
class OnlineFollow {
    static CATCH_UP = 6;
    static LOST_MS = 5000;

    static leader = null;       // { id, login } the player follows
    static trail = [];          // [{ x, y, ms }] runtime cells of this room, oldest first
    static missingSince = null; // when the leader was last not found in this room
    static followers = new Map(); // id -> login of those following the player

    // ------------------------------------------------------------ pure

    /**
     * The follower's next move along `trail` from `me` ({ x, y }): { go: cell } a step to take, { catchUp: cell }
     * when it is more than CATCH_UP cells behind or the next cell is not beside it, or null (wait). The cells
     * the follower already stands on are dropped from the front of the trail (it is changed in place). The
     * last cell is the leader's own, so the follower stays one behind.
     */
    static step(trail, me) {
        while (trail.length && trail[0].x === me.x && trail[0].y === me.y) trail.shift();
        if (trail.length < 2) return null;
        if (trail.length > OnlineFollow.CATCH_UP) return { catchUp: trail[trail.length - 1] };
        const next = trail[0];
        if (Math.abs(next.x - me.x) + Math.abs(next.y - me.y) !== 1) return { catchUp: trail[trail.length - 1] };
        return { go: next };
    }

    /**
     * Where to put the follower by the leader's district cell (room, x, y): a walkable cell beside it (below,
     * left, right, above), else the walkable cell nearest it. `near` is GameScene.findWalkableNear.
     */
    static beside(near, room, x, y) {
        for (const [dx, dy] of [[0, 1], [-1, 0], [1, 0], [0, -1]]) {
            const c = near(room, x + dx, y + dy);
            if (c && c[0] === x + dx && c[1] === y + dy) return c;
        }
        return near(room, x, y);
    }

    // ------------------------------------------------------------ starting and stopping

    static scene() { return OnlineLive.scene; }

    /** Follow a peer ({ id, login }). */
    static start(peer) {
        if (!peer || !OnlineLive.open) return;
        if (OnlineFollow.leader) OnlineFollow.stop(null);
        OnlineFollow.leader = { id: peer.id, login: peer.login };
        OnlineFollow.trail = [];
        OnlineFollow.missingSince = null;
        const p = OnlinePeers.peers.get(peer.id), scene = OnlineFollow.scene();
        if (p && scene) {
            const cell = OnlinePeers.cellOf(p, scene);
            if (cell) OnlineFollow.trail.push({ x: cell.x, y: cell.y, ms: 0 });
        }
        if (scene) scene.led = true;
        OnlineLive.send({ t: 'to', id: peer.id, k: 'follow', d: {} });
        Online.toast(`following ${peer.login}: press a direction to stop`);
    }

    /** Stop following. `why` null is silent (another follow replaces it). */
    static stop(why) {
        const leader = OnlineFollow.leader;
        if (!leader) return;
        OnlineFollow.leader = null;
        OnlineFollow.trail = [];
        OnlineFollow.missingSince = null;
        const scene = OnlineFollow.scene();
        if (scene) scene.led = false;
        OnlineLive.send({ t: 'to', id: leader.id, k: 'unfollow', d: {} });
        if (why !== null) Online.toast(`stopped following ${leader.login}`);
    }

    /** The leader's Lose followers: every follower is shaken off. */
    static shake() {
        for (const id of OnlineFollow.followers.keys()) OnlineLive.send({ t: 'to', id, k: 'shake', d: {} });
        OnlineFollow.followers.clear();
    }

    /** The socket closed or the scene's peers went: following ends; nobody follows any more. */
    static reset() {
        if (OnlineFollow.leader) OnlineFollow.stop('gone');
        OnlineFollow.followers.clear();
    }

    // ------------------------------------------------------------ what the socket says

    /** `from`: a directed event. */
    static from(msg) {
        const id = msg.id, peer = OnlinePeers.peers.get(id), login = (peer && peer.login) || 'someone';
        if (msg.k === 'follow') {
            OnlineFollow.followers.set(id, login);
            Online.toast(`${login} is following you`);
        } else if (msg.k === 'unfollow') {
            OnlineFollow.followers.delete(id);
        } else if (msg.k === 'shake' && OnlineFollow.leader && OnlineFollow.leader.id === id) {
            OnlineFollow.stop('shaken');
        }
    }

    /** The leader's place in this room (an `at`, a `join`, the `room` snapshot): onto the trail. */
    static saw(peer) {
        if (!OnlineFollow.leader || peer.id !== OnlineFollow.leader.id) return;
        const scene = OnlineFollow.scene();
        const cell = scene && OnlinePeers.cellOf(peer, scene);
        if (!cell) return;
        const trail = OnlineFollow.trail, last = trail[trail.length - 1];
        if (last && last.x === cell.x && last.y === cell.y) return;
        trail.push({ x: cell.x, y: cell.y, ms: peer.ms || 0 });
    }

    /** A `leave`: a leader into another room is followed there; one who went or was hidden is not. */
    static left(msg) {
        if (OnlineFollow.followers.has(msg.id) && !msg.to) OnlineFollow.followers.delete(msg.id);
        if (!OnlineFollow.leader || msg.id !== OnlineFollow.leader.id) return;
        const scene = OnlineFollow.scene(), to = msg.to;
        if (!to || !scene) return OnlineFollow.stop('gone');
        const room = AchievementManager.renamedKey(to.room, scene.config.roomRenames);
        if (!scene.config.rooms[room] || !Number.isInteger(to.x) || !Number.isInteger(to.y)) return OnlineFollow.stop('gone');
        const cell = OnlineFollow.beside((r, x, y) => scene.findWalkableNear(r, x, y), room, to.x, to.y) || [to.x, to.y];
        OnlineFollow.trail = [];
        OnlineFollow.missingSince = null;
        scene.roomManager.switchRoom(room, cell[0], cell[1]);
    }

    // ------------------------------------------------------------ every frame

    static update(scene) {
        const leader = OnlineFollow.leader;
        if (!leader) return;
        const ih = scene.inputHandler, rm = scene.roomManager, p = scene.player, now = Online.e().now();
        // a direction pressed: the player walks off on their own
        const h = ih && typeof ih.heading === 'function' ? ih.heading() : { x: 0, y: 0 };
        if (h.x || h.y) return OnlineFollow.stop('walked off');
        if (rm.isTransitioning) { OnlineFollow.missingSince = null; return; }
        // the leader is in this room, or soon is
        if (!OnlinePeers.peers.has(leader.id)) {
            if (OnlineFollow.missingSince === null) OnlineFollow.missingSince = now;
            else if (now - OnlineFollow.missingSince >= OnlineFollow.LOST_MS) OnlineFollow.stop('lost');
            return;
        }
        OnlineFollow.missingSince = null;
        if (!ih || !ih.free || p.isMoving) return;
        const next = OnlineFollow.step(OnlineFollow.trail, { x: p.gridX, y: p.gridY });
        if (!next) return;
        if (next.go) {
            const ms = next.go.ms > 0 ? next.go.ms : p.moveDuration;
            p.slideTo(next.go.x, next.go.y, p.moveDuration / ms);
            return;
        }
        // far behind: beside the leader at once
        const at = rm.localize(next.catchUp.x, next.catchUp.y);
        const cell = OnlineFollow.beside((r, x, y) => scene.findWalkableNear(r, x, y), at.room, at.x, at.y);
        if (!cell) return;
        const to = rm.resolve(at.room, cell[0], cell[1]);
        p.gridX = p.startGridX = to.x;
        p.gridY = p.startGridY = to.y;
        p.sprite.setPosition(to.x * scene.GRID_SIZE + scene.GRID_SIZE / 2, to.y * scene.GRID_SIZE + scene.GRID_SIZE / 2);
        OnlineFollow.trail = [next.catchUp];
    }
}

if (typeof window !== 'undefined') window.OnlineFollow = OnlineFollow;
