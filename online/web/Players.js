/**
 * OnlinePlayers — Menu → Players on the online site (#561): who else is online and in which town, and the
 * per-player hide. An overlay built like Menu → Character (dimmer 2000, panel 2001, text 2002), reached
 * through `Online.overlay()`, which InputHandler asks for last in its overlay list.
 *
 * A row is `login · town` (the town through Places.of), players in this room first; then the players this
 * player hid, in grey. SPACE, ENTER or a tap hides or shows the row: a hide is mutual (neither sees the
 * other, anywhere) and kept by the server; the hidden player is not told. `who` is asked on opening and every
 * WHO_EVERY while open. gamev2/docs/online.md, part 2.
 */
class OnlinePlayers {
    static WHO_EVERY = 5000;
    static ROWS = 10;
    static HINT = '↑/↓: choose · SPACE: hide or show · ESC: close';

    static shown = null;    // the open overlay, or null
    static players = null;  // the last `who` (null: not asked yet)
    static hidden = [];

    // ------------------------------------------------------------ pure

    /**
     * The rows: the players online (not hidden), in this room first, each by login; then the hidden ones.
     * `town(room)` names a player's town ('' for none). Each row is { id, login, text, hidden }.
     */
    static rows(players, hidden, g, town) {
        const live = (players || []).filter((p) => p && Number.isSafeInteger(p.id))
            .map((p) => ({ id: p.id, login: OnlinePeers.loginOf(p.login), here: p.g === g, room: p.room }));
        live.sort((a, b) => (b.here - a.here) || a.login.localeCompare(b.login));
        const out = live.map((p) => {
            const t = town(p.room);
            return { id: p.id, login: p.login, text: t ? `${p.login} · ${t}` : p.login, hidden: false };
        });
        for (const h of hidden || []) {
            if (!h || !Number.isSafeInteger(h.id)) continue;
            const login = OnlinePeers.loginOf(h.login);
            out.push({ id: h.id, login, text: `${login} · hidden`, hidden: true });
        }
        return out;
    }

    /** The status line: how many others are online, or that the socket is not open. */
    static status(connected, players) {
        if (!connected) return 'not connected';
        if (players == null) return 'asking who is online…';
        const n = players.length;
        return n === 0 ? 'nobody else is online' : `${n} other${n === 1 ? '' : 's'} online`;
    }

    /** The first row shown so that `selected` is on a page of `size` rows out of `count`. */
    static scrollTo(selected, first, count, size) {
        if (count <= size) return 0;
        if (selected < first) return selected;
        if (selected >= first + size) return selected - size + 1;
        return Math.max(0, Math.min(first, count - size));
    }

    // ------------------------------------------------------------ the socket's answers

    static got(players) {
        OnlinePlayers.players = Array.isArray(players) ? players : [];
        if (OnlinePlayers.shown) OnlinePlayers.shown.render();
    }

    static hiddenNow(list) {
        OnlinePlayers.hidden = Array.isArray(list) ? list : [];
        if (OnlinePlayers.shown) {
            OnlineLive.send({ t: 'who' });
            OnlinePlayers.shown.render();
        }
    }

    static disconnected() {
        OnlinePlayers.players = null;
        if (OnlinePlayers.shown) OnlinePlayers.shown.render();
    }

    /** Every frame: ask again while open. */
    static tick(now) {
        const o = OnlinePlayers.shown;
        if (o && now - o.askedAt >= OnlinePlayers.WHO_EVERY) o.ask(now);
    }

    // ------------------------------------------------------------ the overlay

    /** Menu → Players. */
    static open() {
        const scene = OnlineLive.scene;
        if (!scene || OnlinePlayers.shown) return;
        OnlinePlayers.shown = new OnlinePlayers(scene);
        OnlinePlayers.shown.show();
    }

    constructor(scene) {
        this.scene = scene;
        this.objs = [];
        this.rowTexts = [];
        this.selected = 0;
        this.first = 0;
        this.list = [];
        this.askedAt = 0;
        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({ up: K.UP, down: K.DOWN, w: K.W, s: K.S,
            enter: K.ENTER, space: K.SPACE, esc: K.ESC });
    }

    isVisible() { return OnlinePlayers.shown === this; }

    show() {
        InputHandler.swallow(this.keys);   // the menu's ENTER, and the W / S that stepped to this row
        this.ask(Online.e().now());
        this.render();
    }

    ask(now) {
        this.askedAt = now;
        OnlineLive.send({ t: 'who' });
    }

    hide() {
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        this.rowTexts = [];
        if (OnlinePlayers.shown === this) OnlinePlayers.shown = null;
    }

    handleInput() {
        const JD = Phaser.Input.Keyboard.JustDown, k = this.keys;
        if (JD(k.esc)) return this.hide();
        if (JD(k.enter) || JD(k.space)) return this.toggle();
        const n = this.list.length;
        if (!n) return;
        if (JD(k.up) || JD(k.w)) { this.selected = (this.selected - 1 + n) % n; this.render(); }
        if (JD(k.down) || JD(k.s)) { this.selected = (this.selected + 1) % n; this.render(); }
    }

    /** Hide the selected player, or show a hidden one again. */
    toggle() {
        const row = this.list[this.selected];
        if (!row || !OnlineLive.open) return;
        OnlineLive.send({ t: row.hidden ? 'unhide' : 'hide', id: row.id });
    }

    town(room) {
        const config = this.scene.config;
        if (typeof room !== 'string' || !config) return '';
        const key = Places.of(config, AchievementManager.renamedKey(room, config.roomRenames));
        const place = key && Places.list(config).find((p) => p.key === key);
        return place ? place.label : '';
    }

    render() {
        const scene = this.scene, cam = scene.cameras.main, W = cam.width, H = cam.height;
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        const objs = this.objs;
        const me = OnlineLive.where(scene);
        this.list = OnlinePlayers.rows(OnlinePlayers.players, OnlinePlayers.hidden, me.g, (room) => this.town(room));
        this.selected = Math.max(0, Math.min(this.selected, this.list.length - 1));
        this.first = OnlinePlayers.scrollTo(this.selected, this.first, this.list.length, OnlinePlayers.ROWS);

        const pitch = 40, shownRows = Math.max(1, Math.min(OnlinePlayers.ROWS, this.list.length));
        const pw = 560, ph = 180 + shownRows * pitch;
        const px = (W - pw) / 2, py = (H - ph) / 2;

        const overlay = scene.add.graphics();
        overlay.fillStyle(0x000000, 0.75); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        overlay.on('pointerdown', () => this.hide());
        objs.push(overlay);

        const panel = scene.add.graphics();
        panel.fillStyle(0x1a1a1a, 1); panel.fillRect(px, py, pw, ph);
        panel.lineStyle(2, 0x666666, 1); panel.strokeRect(px, py, pw, ph);
        panel.setScrollFactor(0); panel.setDepth(2001);
        panel.setInteractive(new Phaser.Geom.Rectangle(px, py, pw, ph), Phaser.Geom.Rectangle.Contains);
        objs.push(panel);

        const text = (x, y, t, size, bold, color) => {
            const o = scene.add.text(x, y, t, { fontSize: size, fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(0.5, 0.5); o.setResolution(1);
            JapaneseFont.fit(o);
            o.setScrollFactor(0); o.setDepth(2002); objs.push(o); return o;
        };
        text(W / 2, py + 34, 'PLAYERS', '32px', true);
        text(W / 2, py + 76, OnlinePlayers.status(OnlineLive.open, OnlinePlayers.players), '18px', false, '#9fe8ff');

        this.rowTexts = [];
        const page = this.list.slice(this.first, this.first + OnlinePlayers.ROWS);
        page.forEach((row, j) => {
            const i = this.first + j;
            const color = i === this.selected ? '#ffff00' : (row.hidden ? '#888888' : '#ffffff');
            const o = text(W / 2, py + 122 + j * pitch, (i === this.selected ? '> ' : '  ') + row.text, '22px', true, color);
            o.setInteractive({ useHandCursor: true });
            o.on('pointerdown', () => { this.selected = i; this.render(); this.toggle(); });
            this.rowTexts.push(o);
        });
        if (this.first > 0) text(px + pw - 24, py + 122, '▲', '16px', false, '#888888');
        if (this.first + OnlinePlayers.ROWS < this.list.length) text(px + pw - 24, py + 122 + (shownRows - 1) * pitch, '▼', '16px', false, '#888888');
        const hint = this.list.length ? OnlinePlayers.HINT : 'ESC: close';
        text(W / 2, py + ph - 26, Hints.text(scene, hint), '16px', false, '#888888');
    }
}

if (typeof window !== 'undefined') window.OnlinePlayers = OnlinePlayers;
