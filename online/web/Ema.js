/**
 * OnlineEma — the ema wall at the shrines (#561, stage 6): on the online site a bump on a shrine hall's ema rack
 * opens its wall of wooden plaques, newest first, each a fixed wish with the login of who hung it and the day.
 * The first place on the wall is "hang an ema · ¥300": choose one of ten wishes and it is hung (one a player a
 * shrine a UTC day), and ¥300 leaves the wallet. Like the messages in Dark Souls, with a fixed vocabulary:
 * nothing is typed. gamev2/docs/online.md, part 2.
 *
 * A wall is `shrine:<room key>`; a shrine hall renamed since keeps its plaques, read with the keys that
 * `roomRenames` turns into it (`also=`, at most 8).
 */
class OnlineEma {
    static PRICE = 300;
    static COLS = 5;
    static ROWS = 3;
    static FETCH = 45;
    static HINT = '←/→ ↑/↓: choose · SPACE: hang an ema · ESC: close';
    static PICK_HINT = '←/→ ↑/↓: choose a wish · SPACE: hang it · ESC: back';
    static WISHES = [
        { id: 'travel', ja: '旅行安全', en: 'safe travels' },
        { id: 'health', ja: '健康祈願', en: 'good health' },
        { id: 'exam', ja: '合格祈願', en: 'passing the exam' },
        { id: 'bugs', ja: 'バグ退散', en: 'begone, bugs' },
        { id: 'luck', ja: '開運招福', en: 'good fortune' },
        { id: 'love', ja: '良縁祈願', en: 'a good match' },
        { id: 'business', ja: '商売繁盛', en: 'thriving business' },
        { id: 'family', ja: '家内安全', en: 'a safe home' },
        { id: 'peace', ja: '世界平和', en: 'world peace' },
        { id: 'together', ja: 'また皆で旅行', en: 'travel together again' },
    ];
    static shown = null;

    // ------------------------------------------------------------ pure

    static wish(id) { return OnlineEma.WISHES.find((w) => w.id === id) || null; }

    /** The wall of a shrine hall, and the older keys of it that roomRenames turns into it (at most 8). */
    static places(room, renames, renamedKey) {
        const also = Object.keys(renames || {}).filter((k) => k !== room && renamedKey(k, renames) === room).slice(0, 8);
        return { place: 'shrine:' + room, also: also.map((k) => 'shrine:' + k) };
    }

    /** The selection after a move on a wall of `count` cells, `cols` across (clamped to the wall). */
    static move(sel, dx, dy, count, cols) {
        return Math.max(0, Math.min(count - 1, sel + dx + dy * cols));
    }

    // ------------------------------------------------------------ opening

    static bump(scene, hit) {
        if (!hit || hit.kind !== 'ema' || !Online.session) return false;
        if (OnlineEma.shown || OnlineEma.opening) return true;
        if (OnlinePages.fresh(scene)) OnlineEma.open(scene);
        return true;
    }

    static async open(scene) {
        OnlineEma.opening = true;
        const room = scene.roomManager.currentRoom;
        const { place, also } = OnlineEma.places(room, scene.config.roomRenames, (k, r) => AchievementManager.renamedKey(k, r));
        const wall = new OnlineEma(scene, place, also, (scene.config.rooms[room] || {}).name || 'the shrine');
        const ok = await wall.load(0);
        OnlineEma.opening = false;
        if (!ok) { Online.toast("the ema wall can't be read right now"); return; }
        if (OnlineEma.shown) return;
        OnlineEma.shown = wall;
        wall.show();
    }

    constructor(scene, place, also, name) {
        this.scene = scene;
        this.place = place;
        this.also = also;
        this.name = name;
        this.entries = [];
        this.total = 0;
        this.signed = false;
        this.done = false;
        this.sel = 0;          // 0 is "hang an ema"; entry i is cell i + 1
        this.mode = 'wall';    // 'wall', 'pick', 'hanging'
        this.pick = 0;
        this.objs = [];
        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({ up: K.UP, down: K.DOWN, left: K.LEFT, right: K.RIGHT,
            w: K.W, a: K.A, s: K.S, d: K.D, enter: K.ENTER, space: K.SPACE, esc: K.ESC });
    }

    async load(before) {
        let res = null;
        const q = `?limit=${OnlineEma.FETCH}` + (before ? `&before=${before}` : '') + (this.also.length ? `&also=${this.also.join(',')}` : '');
        try { res = await Online.request('GET', '/v1/pages/ema/' + this.place + q, null, { timeout: 8000 }); } catch (e) { res = null; }
        if (!res || res.status !== 200 || !res.data || !Array.isArray(res.data.entries)) return false;
        const got = res.data.entries.filter((e) => e && Number.isSafeInteger(e.id));
        this.entries = before ? this.entries.concat(got) : got;
        this.total = res.data.total | 0;
        this.signed = !!res.data.signed;
        this.done = got.length < OnlineEma.FETCH;
        return true;
    }

    isVisible() { return OnlineEma.shown === this; }

    show() {
        InputHandler.swallow(this.keys);
        this.render();
    }

    hide() {
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        if (OnlineEma.shown === this) OnlineEma.shown = null;
    }

    /** Hang an ema: ¥300, one a shrine a day. */
    start() {
        const shop = this.scene.shop;
        if (this.signed) return Online.toast('one ema a day at each shrine: come back tomorrow');
        if (!shop || shop.money < OnlineEma.PRICE) return Online.toast(`an ema is ¥${OnlineEma.PRICE}. not enough in the wallet`);
        this.mode = 'pick';
        this.render();
    }

    async hang(wish) {
        this.mode = 'hanging';
        this.render();
        let res = null;
        try { res = await Online.request('PUT', '/v1/pages/ema/' + this.place, JSON.stringify({ choice: wish.id }), { timeout: 8000 }); } catch (e) { res = null; }
        if (!res || res.status !== 200) {
            Online.toast(res && res.status === 429 ? 'that is enough wishing for one day' : "the ema can't be hung right now");
            this.mode = 'wall';
            if (this.isVisible()) this.render();
            return;
        }
        const scene = this.scene, shop = scene.shop;
        if (shop) {
            shop.money -= OnlineEma.PRICE;
            shop.save();
            if (typeof scene.updateHUD === 'function') scene.updateHUD();
        }
        Online.toast(`hung an ema: ${wish.ja} (${wish.en})`);
        await this.load(0);
        this.mode = 'wall';
        this.sel = 1;
        if (this.isVisible()) this.render();
    }

    /** Move to cell `next`, fetching older plaques first when it is past the ones loaded. */
    async select(next) {
        if (next > this.entries.length && !this.done) {
            const last = this.entries[this.entries.length - 1];
            await this.load(last ? last.id : 0);
        }
        this.sel = Math.max(0, Math.min(next, this.entries.length));
        if (this.isVisible()) this.render();
    }

    handleInput() {
        const JD = Phaser.Input.Keyboard.JustDown, k = this.keys;
        const dx = (JD(k.right) || JD(k.d) ? 1 : 0) - (JD(k.left) || JD(k.a) ? 1 : 0);
        const dy = (JD(k.down) || JD(k.s) ? 1 : 0) - (JD(k.up) || JD(k.w) ? 1 : 0);
        const go = JD(k.enter) || JD(k.space);
        if (this.mode === 'hanging') return;
        if (this.mode === 'pick') {
            if (JD(k.esc)) { this.mode = 'wall'; return this.render(); }
            if (go) return this.hang(OnlineEma.WISHES[this.pick]);
            if (dx || dy) { this.pick = OnlineEma.move(this.pick, dx * 5, dy, OnlineEma.WISHES.length, 1); this.render(); }
            return;
        }
        if (JD(k.esc)) return this.hide();
        if (go && this.sel === 0) return this.start();
        if (dx || dy) {
            const count = this.done ? this.entries.length + 1 : Number.MAX_SAFE_INTEGER;
            this.select(OnlineEma.move(this.sel, dx, dy, count, OnlineEma.COLS));
        }
    }

    /** A plaque: a five-sided board of pale wood with a red cord, its wish's kanji on it. */
    plaque(add, x, y, w, h, on, color = 0xe3c08d) {
        const g = this.scene.add.graphics();
        const pts = [[x - w / 2, y - h / 2 + 14], [x, y - h / 2], [x + w / 2, y - h / 2 + 14], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]]
            .map(([px, py]) => ({ x: px, y: py }));
        g.fillStyle(0x6d483b, 1); g.fillPoints(pts.map((p) => ({ x: p.x + 3, y: p.y + 3 })), true);
        g.fillStyle(color, 1); g.fillPoints(pts, true);
        g.lineStyle(on ? 4 : 2, on ? 0xffff00 : 0x8a5a2b, 1); g.strokePoints(pts, true);
        g.fillStyle(0xe53b44, 1); g.fillRect(x - 2, y - h / 2 + 4, 4, 8);
        add(g, 2002);
        return g;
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
            return add(o, 2003);
        };
        const dim = scene.add.graphics();
        dim.fillStyle(0x000000, 0.75); dim.fillRect(0, 0, W, H);
        dim.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        dim.on('pointerdown', () => { if (this.mode === 'wall') this.hide(); else if (this.mode === 'pick') { this.mode = 'wall'; this.render(); } });
        add(dim, 2000);
        const pw = 720, ph = 560, px = (W - pw) / 2, py = (H - ph) / 2;
        const panel = scene.add.graphics();
        panel.fillStyle(0x2b2236, 1); panel.fillRoundedRect(px, py, pw, ph, 12);
        panel.lineStyle(2, 0x666666, 1); panel.strokeRoundedRect(px, py, pw, ph, 12);
        // the rack: two dark beams the plaques hang from
        panel.fillStyle(0x6d483b, 1);
        for (let r = 0; r < OnlineEma.ROWS; r++) panel.fillRect(px + 30, py + 92 + r * 110, pw - 60, 6);
        panel.setInteractive(new Phaser.Geom.Rectangle(px, py, pw, ph), Phaser.Geom.Rectangle.Contains);
        add(panel, 2001);
        text(W / 2, py + 30, `${this.name} · 絵馬 ema`, '24px', '#ffffff', true);
        text(W / 2, py + 62, this.total === 1 ? '1 wish hangs here' : `${this.total} wishes hang here`, '16px', '#cccccc');

        const per = OnlineEma.COLS * OnlineEma.ROWS, first = Math.floor(this.sel / per) * per;
        for (let i = 0; i < per; i++) {
            const cell = first + i;
            const x = px + 96 + (i % OnlineEma.COLS) * 132, y = py + 142 + Math.floor(i / OnlineEma.COLS) * 110;
            const on = cell === this.sel && this.mode === 'wall';
            if (cell === 0) {
                const g = this.plaque(add, x, y, 100, 84, on, this.signed ? 0x8a8a8a : 0xf3e9d2);
                g.setInteractive(new Phaser.Geom.Rectangle(x - 50, y - 42, 100, 84), Phaser.Geom.Rectangle.Contains);
                g.on('pointerdown', () => { this.sel = 0; this.start(); });
                text(x, y + 4, '+', '36px', '#6d483b', true);
                continue;
            }
            const e = this.entries[cell - 1];
            if (!e) continue;
            const wish = OnlineEma.wish(e.choice);
            const g = this.plaque(add, x, y, 100, 84, on);
            g.setInteractive(new Phaser.Geom.Rectangle(x - 50, y - 42, 100, 84), Phaser.Geom.Rectangle.Contains);
            g.on('pointerdown', () => { this.sel = cell; this.render(); });
            text(x, y + 4, wish ? wish.ja : '?', wish && wish.ja.length > 4 ? '14px' : '18px', '#2b2b33', true);
            text(x, y + 30, OnlinePeers.loginOf(e.login) || '?', '12px', '#5a3a2a');
        }
        // what the chosen place says
        let about;
        if (this.sel === 0) about = this.signed ? 'you hung an ema here today' : `hang an ema · ¥${OnlineEma.PRICE}`;
        else {
            const e = this.entries[this.sel - 1], wish = e && OnlineEma.wish(e.choice);
            about = e ? `${wish ? `${wish.ja} · ${wish.en}` : '?'}  —  ${OnlinePeers.loginOf(e.login) || '?'} · ${OnlineBook.date(e.at)}` : '';
        }
        text(W / 2, py + ph - 70, about, '18px', '#ffe97f', true);
        if (this.mode !== 'wall') this.renderPick(px, py, pw, ph, add, text);
        text(W / 2, py + ph - 30, Hints.text(scene, this.mode === 'wall' ? OnlineEma.HINT : OnlineEma.PICK_HINT), '16px', '#aaaaaa');
    }

    /** The ten wishes, two columns of five, over the wall. */
    renderPick(px, py, pw, ph, add, text) {
        const scene = this.scene;
        const g = scene.add.graphics();
        g.fillStyle(0x1a1a1a, 0.97); g.fillRoundedRect(px + 40, py + 80, pw - 80, ph - 170, 10);
        g.lineStyle(2, 0x666666, 1); g.strokeRoundedRect(px + 40, py + 80, pw - 80, ph - 170, 10);
        add(g, 2004);
        text(px + pw / 2, py + 108, this.mode === 'hanging' ? 'hanging it…' : `what do you wish for? (¥${OnlineEma.PRICE})`, '20px', '#ffffff', true).setDepth(2005);
        OnlineEma.WISHES.forEach((w, i) => {
            const x = px + pw / 2 + (i < 5 ? -152 : 152), y = py + 160 + (i % 5) * 54;
            const on = i === this.pick;
            const b = scene.add.graphics();
            b.fillStyle(on ? 0xffff00 : 0xe3c08d, 1); b.fillRoundedRect(x - 145, y - 22, 290, 44, 6);
            b.setInteractive(new Phaser.Geom.Rectangle(x - 145, y - 22, 290, 44), Phaser.Geom.Rectangle.Contains);
            b.on('pointerdown', () => { if (this.mode === 'pick') { this.pick = i; this.hang(w); } });
            add(b, 2005);
            text(x, y, `${w.ja}  ${w.en}`, '16px', '#2b2b33', true).setDepth(2006);
        });
    }
}

if (typeof window !== 'undefined') window.OnlineEma = OnlineEma;
