/**
 * OnlinePeers — the other players in the room, drawn (#561). A peer is a `Character` outside `room.npcs`: it
 * has no collision (nobody idle ever shuts a doorway, #184) and no NPC talk. Its look is the creation it sent,
 * checked (`cleanLook`) and built under its own texture prefix `peer<id>`; its login hangs over it in pale
 * blue; it fades to half when idle for IDLE_MS or away. Scenery fades for it as for the cast (Online.peers()
 * is in Occlusion's list). gamev2/docs/online.md, part 2.
 *
 * The data (`peers`) follows the socket: `room` replaces it, `join`, `leave`, `at`, `look`, `away` change it.
 * Each frame `update` draws the nearest MAX_DRAWN (at most BUILDS_PER_FRAME new looks a frame) and walks
 * them. The pure parts (`cleanLook`, `place`, `step`, `nearest`, `idle`) are unit-tested on stubs.
 */
class OnlinePeers {
    static IDLE_MS = 180000;
    static MAX_DRAWN = 24;
    static BUILDS_PER_FRAME = 2;
    static PICK_EVERY = 1000;
    static SNAP_CELLS = 3;
    static MAX_QUEUE = 3;
    static LABEL_COLOR = '#9fe8ff';
    static LOGIN = /^[A-Za-z0-9-]{1,39}$/;
    static HEX = /^#[0-9a-fA-F]{6}$/;
    static DIRS = ['front', 'back', 'side'];
    static STEP = { u: [0, -1], d: [0, 1], l: [-1, 0], r: [1, 0] };

    static peers = new Map();   // id -> peer
    static g = null;            // the runtime room the peers are in
    static drawn = new Set();   // ids chosen to be drawn
    static pickedAt = -Infinity;

    // ------------------------------------------------------------ pure

    /**
     * A look another browser sent, as the creator would build it: parts the creator has (`donors`), a beard
     * it lends (`beards`) or none, colours `#rrggbb` or none. Anything else is the default look.
     */
    static cleanLook(look, donors, beards) {
        const plain = { parts: { hair: 'james', top: 'james', legs: 'james', beard: null }, colors: {} };
        if (!look || typeof look !== 'object' || !look.parts || typeof look.parts !== 'object') return plain;
        const p = look.parts, has = (k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(donors, k);
        if (!has(p.hair) || !has(p.top) || !has(p.legs)) return plain;
        if (p.beard != null && !(typeof p.beard === 'string' && beards.includes(p.beard))) return plain;
        const colors = {};
        const c = look.colors && typeof look.colors === 'object' ? look.colors : {};
        for (const slot of ['skin', 'hair', 'top', 'legs', 'beard']) {
            const v = c[slot];
            if (v == null) continue;
            if (typeof v !== 'string' || !OnlinePeers.HEX.test(v)) return plain;
            colors[slot] = v.toLowerCase();
        }
        return { parts: { hair: p.hair, top: p.top, legs: p.legs, beard: p.beard || null }, colors };
    }

    /** The login as drawn: a GitHub login, or nothing. */
    static loginOf(login) {
        return typeof login === 'string' && OnlinePeers.LOGIN.test(login) ? login : '';
    }

    /**
     * Where a peer stands in this browser's world, or null when it is not to be drawn: riding (`h`), in
     * another room (its district read through the renames, then resolved), outside the room's boundary, or
     * on a blocked cell that is not a seat (two builds can disagree about a wall).
     */
    static place(msg, rm, renames, renamedKey) {
        if (!msg || msg.h || typeof msg.room !== 'string' || !Number.isInteger(msg.x) || !Number.isInteger(msg.y)) return null;
        const room = renamedKey(msg.room, renames);
        const at = rm.resolve(room, msg.x, msg.y);
        if (at.room !== rm.currentRoom) return null;
        if (!rm.checkBoundary(at.x, at.y)) return null;
        if (rm.isBlocked(at.x, at.y) && !rm.seatAt(at.x, at.y)) return null;
        return { x: at.x, y: at.y };
    }

    /**
     * What a peer's character does with a new cell (`cell`, or null to hide it) sent with a step of `ms`:
     *   { hide } — not drawn; { snap } — put there at once (a placement, a peer that was hidden, a gap past
     *   SNAP_CELLS from where it is heading, or a queue that grew past MAX_QUEUE); { turn } — the same cell
     *   again; { queue } — walked to after the cells before it. `from` is the last cell it was given (its
     *   target, or the end of its queue), `queued` how many wait.
     */
    static step(cell, ms, from, queued, wasHidden) {
        if (!cell) return 'hide';
        if (!from || ms <= 0 || wasHidden) return 'snap';
        const d = Math.abs(cell.x - from.x) + Math.abs(cell.y - from.y);
        if (d === 0) return 'turn';
        if (d > OnlinePeers.SNAP_CELLS || queued >= OnlinePeers.MAX_QUEUE) return 'snap';
        return 'queue';
    }

    /** The ids of the `max` peers nearest `me` among `cells` ([id, {x, y}]), nearest first. */
    static nearest(cells, me, max) {
        return cells.slice()
            .sort((a, b) => (Math.abs(a[1].x - me.x) + Math.abs(a[1].y - me.y)) - (Math.abs(b[1].x - me.x) + Math.abs(b[1].y - me.y)) || a[0] - b[0])
            .slice(0, max).map((e) => e[0]);
    }

    /** Is a peer idle: away, or nothing active from it for IDLE_MS? */
    static idle(peer, now) {
        return !!peer.away || now - peer.activeAt >= OnlinePeers.IDLE_MS;
    }

    // ------------------------------------------------------------ the data, from the socket

    static now() { return Online.e().now(); }

    static add(raw) {
        if (!raw || typeof raw !== 'object' || !Number.isSafeInteger(raw.id)) return null;
        const old = OnlinePeers.peers.get(raw.id);
        if (old) OnlinePeers.undraw(old);
        const peer = { id: raw.id, login: OnlinePeers.loginOf(raw.login), look: raw.look, room: raw.room, x: raw.x, y: raw.y,
            f: raw.f, h: !!raw.h, away: !!raw.away, activeAt: OnlinePeers.now() - (Number(raw.idle) || 0),
            ch: null, label: null, text: null, queue: [], shown: false, cell: null };
        OnlinePeers.peers.set(peer.id, peer);
        OnlinePeers.pickedAt = -Infinity;
        return peer;
    }

    /** `room`: everyone in the runtime room the server has us in. */
    static room(msg) {
        OnlinePeers.clear();
        OnlinePeers.g = msg.g;
        for (const raw of Array.isArray(msg.peers) ? msg.peers : []) {
            if (OnlinePeers.add(raw)) OnlineFollow.saw(raw);
        }
    }

    static join(raw) {
        const peer = OnlinePeers.add(raw);
        if (!peer) return;
        peer.activeAt = OnlinePeers.now();
        OnlineFollow.saw(raw);
    }

    static leave(msg) {
        const peer = OnlinePeers.peers.get(msg.id);
        if (peer) {
            OnlinePeers.undraw(peer);
            OnlinePeers.peers.delete(msg.id);
        }
        OnlineFollow.left(msg);
    }

    static at(msg) {
        const peer = OnlinePeers.peers.get(msg.id);
        if (!peer) return;
        Object.assign(peer, { room: msg.room, x: msg.x, y: msg.y, f: msg.f, h: !!msg.h });
        if (msg.ms > 0) peer.activeAt = OnlinePeers.now();
        if (peer.ch) OnlinePeers.move(peer, msg.ms || 0);
        OnlineFollow.saw(msg);
    }

    static look(msg) {
        const peer = OnlinePeers.peers.get(msg.id);
        if (!peer) return;
        peer.look = msg.look;
        OnlinePeers.undraw(peer);   // built again with the new look
        OnlinePeers.pickedAt = -Infinity;
    }

    static away(msg) {
        const peer = OnlinePeers.peers.get(msg.id);
        if (!peer) return;
        peer.away = !!msg.on;
        if (!peer.away) peer.activeAt = OnlinePeers.now();
    }

    /** `emote`: a bubble over the peer (one a second from each; an id this build lacks shows nothing). */
    static emote(msg) {
        const peer = OnlinePeers.peers.get(msg.id);
        if (!peer || typeof msg.e !== 'string') return;
        const now = OnlinePeers.now();
        peer.activeAt = now;
        if (now - (peer.emotedAt || -Infinity) < OnlineEmotes.GAP) return;
        peer.emotedAt = now;
        if (peer.ch && peer.shown) OnlineEmotes.bubble(peer.ch.scene, peer.ch, msg.e);
    }

    /** Forget every peer (the socket closed, or this player changed room). */
    static clear() {
        for (const peer of OnlinePeers.peers.values()) OnlinePeers.undraw(peer);
        OnlinePeers.peers.clear();
        OnlinePeers.drawn.clear();
        OnlinePeers.g = null;
    }

    // ------------------------------------------------------------ drawing

    /** [character, label] of every peer drawn and shown, for Occlusion. */
    static pairs() {
        const out = [];
        for (const peer of OnlinePeers.peers.values()) if (peer.ch && peer.shown) out.push([peer.ch, peer.label]);
        return out;
    }

    static scene() { return typeof OnlineLive !== 'undefined' ? OnlineLive.scene : null; }

    static cellOf(peer, scene) {
        const rm = scene.roomManager;
        return OnlinePeers.place(peer, rm, scene.config && scene.config.roomRenames,
            (k, r) => AchievementManager.renamedKey(k, r));
    }

    /** Every frame. */
    static update(scene) {
        const rm = scene.roomManager;
        if (!rm || !scene.player) return;
        if (OnlinePeers.g !== null && rm.currentRoom !== OnlinePeers.g) {
            // this player changed room: the `room` answering the `at` just sent brings the new room's peers
            OnlinePeers.clear();
        }
        const now = OnlinePeers.now();
        if (now - OnlinePeers.pickedAt >= OnlinePeers.PICK_EVERY) {
            OnlinePeers.pickedAt = now;
            const cells = [];
            for (const peer of OnlinePeers.peers.values()) {
                const cell = OnlinePeers.cellOf(peer, scene);
                if (cell) cells.push([peer.id, cell]);
            }
            const me = { x: scene.player.gridX, y: scene.player.gridY };
            OnlinePeers.drawn = new Set(OnlinePeers.nearest(cells, me, OnlinePeers.MAX_DRAWN));
            for (const peer of OnlinePeers.peers.values()) if (peer.ch && !OnlinePeers.drawn.has(peer.id)) OnlinePeers.undraw(peer);
        }
        let builds = 0;
        const labels = !scene.npcManager || scene.npcManager.labelsShown();
        const delta = (scene.game && scene.game.loop && scene.game.loop.delta) || 16;
        for (const peer of OnlinePeers.peers.values()) {
            if (!OnlinePeers.drawn.has(peer.id)) continue;
            if (!peer.ch) {
                if (builds >= OnlinePeers.BUILDS_PER_FRAME) continue;
                builds++;
                OnlinePeers.draw(scene, peer);
                OnlinePeers.move(peer, 0);
            }
            const ch = peer.ch;
            if (!ch.isMoving && peer.queue.length) {
                const next = peer.queue.shift();
                ch.slideTo(next.x, next.y, ch.moveDuration / next.ms);
            }
            ch.settleIdle();
            ch.sprite.setDepth(scene.feetDepth(ch.sprite));
            peer.label.setPosition(ch.sprite.x, ch.sprite.y - scene.GRID_SIZE / 2 - 5);
            peer.label.setVisible(peer.shown && labels && !!peer.login);
            // idle: to half over 600 ms; active: back over 200 ms
            const target = OnlinePeers.idle(peer, now) ? 0.5 : 1;
            const a = ch.sprite.alpha, rate = target < a ? 0.5 / 600 : 0.5 / 200;
            const next = target < a ? Math.max(target, a - rate * delta) : Math.min(target, a + rate * delta);
            ch.sprite.setAlpha(next);
            peer.text.setAlpha(next);
        }
    }

    /** Build the peer's look and character (textures `peer<id>_<dir>_frame_<i>`). */
    static draw(scene, peer) {
        const prefix = 'peer' + peer.id;
        const look = OnlinePeers.cleanLook(peer.look, CharacterCreator.DONORS, CharacterCreator.BEARDS);
        const sm = scene.spriteSystem.spriteMetadata;
        CharacterCreator.injectMetadata(sm, look.parts.hair, prefix);
        CharacterCreator.buildTextures(scene, look, prefix);
        const meta = sm[prefix + '_front'];
        if (meta) {
            meta.isDirectional = true;
            meta.directions = { down: prefix + '_front', up: prefix + '_back', right: prefix + '_side', left: '' };
            meta.autoFlip = { horizontal: true, vertical: false };
        }
        for (const dir of OnlinePeers.DIRS) {
            const key = `${prefix}_${dir}_anim`;
            if (scene.anims.exists(key)) scene.anims.remove(key);
        }
        scene.spriteSystem.createAnimations();
        const p = scene.player;
        const at = OnlinePeers.cellOf(peer, scene) || { x: p.gridX, y: p.gridY };
        const ch = new Character(scene, at.x, at.y, prefix + '_front', {
            gridSize: scene.GRID_SIZE, worldSize: scene.WORLD_WIDTH, moveDuration: scene.MOVE_DURATION,
            isPlayer: false, name: peer.login,
            // the player's bounds for the room: without them a Character stops at cell 58
            minGridX: p.minGridX, maxGridX: p.maxGridX, minGridY: p.minGridY, maxGridY: p.maxGridY,
        });
        ch.currentDirection = 'none';
        ch.updateDirectionSprite(0, 1);
        ch.setIdleFrame();
        ch.sprite.setAlpha(OnlinePeers.idle(peer, OnlinePeers.now()) ? 0.5 : 1);
        // the label is a container: Occlusion fades the container, idleness the text in it
        const text = scene.add.text(0, 0, peer.login, {
            fontSize: '16px', fill: OnlinePeers.LABEL_COLOR, fontFamily: 'PixelOperatorMonoBold', backgroundColor: '#000000',
        });
        text.setOrigin(0.5, 1);
        text.setResolution(1);
        text.setAlpha(ch.sprite.alpha);
        const label = scene.add.container(ch.sprite.x, ch.sprite.y - scene.GRID_SIZE / 2 - 5, [text]);
        label.setDepth(900);
        peer.ch = ch;
        peer.label = label;
        peer.text = text;
        peer.queue = [];
        peer.shown = false;
        peer.cell = null;
    }

    /** Release a peer's character, label, animations, textures and metadata. */
    static undraw(peer) {
        if (!peer.ch) return;
        const scene = peer.ch.scene, prefix = 'peer' + peer.id;
        if (typeof OnlineEmotes !== 'undefined') OnlineEmotes.drop(peer.ch);
        peer.ch.destroy();
        peer.label.destroy();
        peer.ch = peer.label = peer.text = null;
        peer.queue = [];
        peer.shown = false;
        if (!scene) return;
        const sm = scene.spriteSystem && scene.spriteSystem.spriteMetadata;
        for (const dir of OnlinePeers.DIRS) {
            if (scene.anims && scene.anims.exists(`${prefix}_${dir}_anim`)) scene.anims.remove(`${prefix}_${dir}_anim`);
            for (let i = 0; i < 8; i++) {
                const key = `${prefix}_${dir}_frame_${i}`;
                if (scene.textures && scene.textures.exists(key)) scene.textures.remove(key);
            }
            if (sm) delete sm[`${prefix}_${dir}`];
        }
    }

    /** The peer's character takes its latest place (see step). */
    static move(peer, ms) {
        const ch = peer.ch, scene = ch.scene;
        const cell = OnlinePeers.cellOf(peer, scene);
        const from = peer.queue.length ? peer.queue[peer.queue.length - 1] : (peer.shown ? ch.getTargetPosition() : null);
        const what = OnlinePeers.step(cell, ms, from, peer.queue.length, !peer.shown);
        const [dx, dy] = OnlinePeers.STEP[peer.f] || [0, 1];
        if (what === 'hide') {
            peer.shown = false;
            peer.queue = [];
            ch.sprite.setVisible(false);
            peer.label.setVisible(false);
            return;
        }
        if (what === 'snap') {
            if (ch.currentTween) ch.currentTween.remove();
            ch.currentTween = null;
            ch.isMoving = false;
            ch.speedMultiplier = 1;
            ch.gridX = ch.startGridX = cell.x;
            ch.gridY = ch.startGridY = cell.y;
            ch.targetDeltaX = ch.targetDeltaY = 0;
            ch.sprite.setPosition(cell.x * scene.GRID_SIZE + scene.GRID_SIZE / 2, cell.y * scene.GRID_SIZE + scene.GRID_SIZE / 2);
            peer.queue = [];
            peer.shown = true;
            ch.sprite.setVisible(true);
            ch.face(dx, dy);
            return;
        }
        if (what === 'turn') {
            if (!ch.isMoving && !peer.queue.length) ch.face(dx, dy);
            return;
        }
        peer.queue.push({ x: cell.x, y: cell.y, ms });
    }
}

if (typeof window !== 'undefined') window.OnlinePeers = OnlinePeers;
