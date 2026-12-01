/**
 * OnlineTrade — swapping stamp rally stamps face to face (#561, stage 7). Facing another player, the wheel's
 * ring of them has **Swap stamps**: they are asked ("octocat wants to swap stamps"), and if they say yes both
 * get the swap screen. On the left the stamps you hold twice or more (only a duplicate can be given, so
 * nobody swaps away their only copy), on the right the one the other has put up. Each picks one (`trade.offer`),
 * then confirms (`trade.confirm { give, get }`); when the two confirmations mirror each other the server sends
 * both `trade.done`, and each browser takes one `give` from its own rally and adds one `get` (Rally.swap), once
 * nothing else that holds shop state is open (Online.busy). No yen moves: rally stamps pay nothing.
 *
 * The two must stay within one cell of each other (each browser checks); ESC, walking apart, the other leaving
 * or TIMEOUT_MS with no swap calls it off (`trade.cancel`). gamev2/docs/online.md, part 2.
 */
class OnlineTrade {
    static TIMEOUT_MS = 60000;
    static HINT = '↑/↓: what you give · SPACE: swap · ESC: call it off';
    static ASK_HINT = 'SPACE: yes · ESC: no';

    static shown = null;      // the screen or the prompt open
    static pending = null;    // a trade.done waiting for the shop to be free: { give, get, login }
    static asking = null;     // { id, login, at } while waiting for an answer

    // ------------------------------------------------------------ pure

    /** Are two cells within one cell of each other (a step in any of eight directions)? */
    static near(a, b) {
        return !!a && !!b && Math.abs(a.x - b.x) <= 1 && Math.abs(a.y - b.y) <= 1;
    }

    /** A stamp's name for the screen: '大阪 Osaka Station', or the id when this build does not have it. */
    static nameOf(stamps, id) {
        const s = stamps.find((x) => x.id === id);
        return s ? (s.ja ? `${s.ja} ${s.label}` : s.label) : id;
    }

    // ------------------------------------------------------------ asking

    static scene() { return OnlineLive.scene; }

    /** The peer's cell and ours, from the drawn character: within one cell? */
    static nearPeer(id) {
        const scene = OnlineTrade.scene(), peer = OnlinePeers.peers.get(id);
        if (!scene || !peer || !peer.ch || !peer.shown) return false;
        return OnlineTrade.near({ x: scene.player.gridX, y: scene.player.gridY }, peer.ch.getTargetPosition());
    }

    /** The wheel's Swap stamps. */
    static ask(peer) {
        const scene = OnlineTrade.scene();
        if (!scene || !peer || OnlineTrade.shown || OnlineTrade.asking) return;
        if (!Rally.duplicates(scene.shop.rally).length) return Online.toast('you have no duplicate stamps to swap: take a stamp again on another day');
        if (!OnlineTrade.nearPeer(peer.id)) return Online.toast(`stand next to ${peer.login} to swap`);
        OnlineTrade.asking = { id: peer.id, login: peer.login, at: Online.e().now() };
        OnlineLive.send({ t: 'to', id: peer.id, k: 'trade.ask', d: {} });
        Online.toast(`asked ${peer.login} to swap stamps`);
    }

    static send(id, k, d = {}) { OnlineLive.send({ t: 'to', id, k, d }); }

    /** `from` with a trade kind. */
    static from(msg) {
        const scene = OnlineTrade.scene(), peer = OnlinePeers.peers.get(msg.id);
        const login = (peer && peer.login) || 'someone', d = msg.d || {};
        const open = OnlineTrade.shown && OnlineTrade.shown.id === msg.id ? OnlineTrade.shown : null;
        switch (msg.k) {
            case 'trade.ask': {
                const busy = OnlineTrade.shown || OnlineTrade.asking || !scene || !(scene.inputHandler && scene.inputHandler.free);
                if (busy) return OnlineTrade.send(msg.id, 'trade.no');
                if (!Rally.duplicates(scene.shop.rally).length) {
                    OnlineTrade.send(msg.id, 'trade.no');
                    return Online.toast(`${login} asked to swap stamps: you have no duplicates yet`);
                }
                OnlineTrade.shown = new OnlineTrade(scene, msg.id, login, 'asked');
                return OnlineTrade.shown.show();
            }
            case 'trade.ok':
                if (!OnlineTrade.asking || OnlineTrade.asking.id !== msg.id) return OnlineTrade.send(msg.id, 'trade.cancel');
                OnlineTrade.asking = null;
                if (!(scene.inputHandler && scene.inputHandler.free)) return OnlineTrade.send(msg.id, 'trade.cancel');
                OnlineTrade.shown = new OnlineTrade(scene, msg.id, login, 'open');
                return OnlineTrade.shown.show();
            case 'trade.no':
                if (OnlineTrade.asking && OnlineTrade.asking.id === msg.id) {
                    OnlineTrade.asking = null;
                    Online.toast(`${login} can't swap right now`);
                }
                return;
            case 'trade.cancel':
                if (OnlineTrade.asking && OnlineTrade.asking.id === msg.id) OnlineTrade.asking = null;
                if (open) { open.hide(); Online.toast(`${login} called off the swap`); }
                return;
            case 'trade.offer':
                if (open) { open.theirs = d.stamp; open.mineConfirmed = false; open.theirsConfirmed = false; open.render(); }
                return;
            case 'trade.confirm':
                if (open) { open.theirsConfirmed = true; open.render(); }
                return;
            case 'trade.done':
                if (open) open.hide();
                OnlineTrade.pending = { give: d.give, get: d.get, login };
                return;
        }
    }

    /** Every frame: a swap that was done is applied once the shop is free; the screen keeps to its rules. */
    static update(scene) {
        const now = Online.e().now();
        if (OnlineTrade.asking && now - OnlineTrade.asking.at > OnlineTrade.TIMEOUT_MS) OnlineTrade.asking = null;
        const p = OnlineTrade.pending;
        if (p && !Online.busy(scene)) {
            OnlineTrade.pending = null;
            const next = Rally.swap(scene.shop.rally, p.give, p.get);
            if (next) {
                scene.shop.rally = next;
                scene.shop.save();
                const stamps = Rally.stamps(scene.config);
                Online.toast(`swapped with ${p.login}: gave ${OnlineTrade.nameOf(stamps, p.give)}, got ${OnlineTrade.nameOf(stamps, p.get)}`);
            }
        }
        const t = OnlineTrade.shown;
        if (!t) return;
        let why = null;
        if (!OnlinePeers.peers.has(t.id)) why = `${t.login} has gone`;
        else if (!OnlineTrade.nearPeer(t.id)) why = 'too far apart to swap';
        else if (now - t.startedAt > OnlineTrade.TIMEOUT_MS) why = 'the swap took too long';
        if (why) {
            OnlineTrade.send(t.id, 'trade.cancel');
            t.hide();
            Online.toast(why);
        }
    }

    // ------------------------------------------------------------ the prompt and the screen

    constructor(scene, id, login, phase) {
        this.scene = scene;
        this.id = id;
        this.login = login;
        this.phase = phase;       // 'asked' (a prompt), 'open' (the screen)
        this.startedAt = Online.e().now();
        this.mine = 0;            // which of my duplicates is put up
        this.theirs = null;       // the stamp they put up
        this.mineConfirmed = false;
        this.theirsConfirmed = false;
        this.objs = [];
        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({ up: K.UP, down: K.DOWN, w: K.W, s: K.S, enter: K.ENTER, space: K.SPACE, esc: K.ESC });
    }

    isVisible() { return OnlineTrade.shown === this; }

    dups() { return Rally.duplicates(this.scene.shop.rally); }

    show() {
        InputHandler.swallow(this.keys);
        if (this.phase === 'open') this.offer();
        this.render();
    }

    hide() {
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        if (OnlineTrade.shown === this) OnlineTrade.shown = null;
    }

    offer() {
        const d = this.dups()[this.mine];
        this.mineConfirmed = false;
        if (d) OnlineTrade.send(this.id, 'trade.offer', { stamp: d.id });
    }

    accept() {
        this.phase = 'open';
        this.startedAt = Online.e().now();
        OnlineTrade.send(this.id, 'trade.ok');
        this.offer();
        this.render();
    }

    confirm() {
        const d = this.dups()[this.mine];
        if (!d || !this.theirs || this.mineConfirmed) return;
        this.mineConfirmed = true;
        OnlineTrade.send(this.id, 'trade.confirm', { give: d.id, get: this.theirs });
        this.render();
    }

    cancel() {
        OnlineTrade.send(this.id, this.phase === 'asked' ? 'trade.no' : 'trade.cancel');
        this.hide();
    }

    handleInput() {
        const JD = Phaser.Input.Keyboard.JustDown, k = this.keys;
        if (JD(k.esc)) return this.cancel();
        const go = JD(k.enter) || JD(k.space);
        if (this.phase === 'asked') { if (go) this.accept(); return; }
        if (go) return this.confirm();
        const dy = (JD(k.down) || JD(k.s) ? 1 : 0) - (JD(k.up) || JD(k.w) ? 1 : 0);
        const n = this.dups().length;
        if (dy && n) { this.mine = (this.mine + dy + n) % n; this.offer(); this.render(); }
    }

    render() {
        const scene = this.scene, cam = scene.cameras.main, W = cam.width, H = cam.height;
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        const objs = this.objs, add = (o, depth) => { o.setScrollFactor(0); o.setDepth(depth); objs.push(o); return o; };
        const text = (x, y, t, size, color, bold) => {
            const o = scene.add.text(x, y, t, { fontSize: size, fill: color, fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(0.5, 0.5); o.setResolution(1);
            JapaneseFont.fit(o);
            return add(o, 2002);
        };
        const dim = scene.add.graphics();
        dim.fillStyle(0x000000, 0.75); dim.fillRect(0, 0, W, H);
        dim.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        add(dim, 2000);
        const asked = this.phase === 'asked';
        const pw = asked ? 560 : 720, ph = asked ? 220 : 480, px = (W - pw) / 2, py = (H - ph) / 2;
        const g = scene.add.graphics();
        g.fillStyle(0x1a1a1a, 1); g.fillRect(px, py, pw, ph);
        g.lineStyle(2, 0x666666, 1); g.strokeRect(px, py, pw, ph);
        g.setInteractive(new Phaser.Geom.Rectangle(px, py, pw, ph), Phaser.Geom.Rectangle.Contains);
        add(g, 2001);
        if (asked) {
            text(W / 2, py + 50, 'SWAP STAMPS?', '28px', '#ffffff', true);
            text(W / 2, py + 100, `${this.login} wants to swap rally stamps with you`, '20px', '#9fe8ff');
            const yes = text(W / 2 - 90, py + 150, 'yes', '24px', '#ffff00', true), no = text(W / 2 + 90, py + 150, 'no', '24px', '#cccccc', true);
            yes.setInteractive({ useHandCursor: true }); yes.on('pointerdown', () => this.accept());
            no.setInteractive({ useHandCursor: true }); no.on('pointerdown', () => this.cancel());
            text(W / 2, py + ph - 24, Hints.text(scene, OnlineTrade.ASK_HINT), '16px', '#aaaaaa');
            return;
        }
        const stamps = Rally.stamps(scene.config), dups = this.dups(), have = scene.shop.rally.got;
        text(W / 2, py + 34, `SWAP STAMPS WITH ${this.login.toUpperCase()}`, '24px', '#ffffff', true);
        text(px + pw / 4, py + 80, 'you give (your duplicates)', '18px', '#bbbbbb');
        text(px + 3 * pw / 4, py + 80, `${this.login} gives`, '18px', '#bbbbbb');
        dups.slice(0, 7).forEach((d, i) => {
            const on = i === this.mine;
            const t = text(px + pw / 4, py + 124 + i * 40, `${on ? '> ' : '  '}${OnlineTrade.nameOf(stamps, d.id)} ×${d.n}`, '18px', on ? '#ffff00' : '#ffffff', on);
            t.setInteractive({ useHandCursor: true });
            t.on('pointerdown', () => { this.mine = i; this.offer(); this.render(); });
        });
        if (!dups.length) text(px + pw / 4, py + 124, 'no duplicates', '18px', '#888888');
        if (this.theirs) {
            text(px + 3 * pw / 4, py + 124, OnlineTrade.nameOf(stamps, this.theirs), '20px', '#ff8a80', true);
            text(px + 3 * pw / 4, py + 158, have[this.theirs] ? `you have ${have[this.theirs]}` : 'new for your book!', '16px', have[this.theirs] ? '#888888' : '#66ff88');
        } else {
            text(px + 3 * pw / 4, py + 124, 'choosing…', '18px', '#888888');
        }
        const state = this.mineConfirmed ? (this.theirsConfirmed ? 'swapping…' : `waiting for ${this.login} to say yes`)
            : this.theirsConfirmed ? `${this.login} is ready: SPACE to swap` : 'both choose, then both say yes';
        const swap = text(W / 2, py + ph - 70, state, '20px', '#66ff88', true);
        swap.setInteractive({ useHandCursor: true });
        swap.on('pointerdown', () => this.confirm());
        text(W / 2, py + ph - 26, Hints.text(scene, OnlineTrade.HINT), '16px', '#aaaaaa');
    }
}

if (typeof window !== 'undefined') window.OnlineTrade = OnlineTrade;
