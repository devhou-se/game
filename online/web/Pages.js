/**
 * OnlinePages — the online site's asynchronous social pages (#561), all on the backend's one table of entries
 * per place: "X was here" under a blog NPC's dialogue (stage 4), and the signature book in each Devhouse
 * (stage 5, OnlineBook below). gamev2/docs/online.md, part 2.
 *
 * `Online.heard(postId)` (DialogueManager.updatePostCaption, through OnlineSeam) answers the line for a post,
 * or null while it is not known, and starts `PUT /v1/heard/<post>` (which also records this player) once per
 * post per session; when the answer comes the open dialogue's caption is drawn again.
 */
class OnlinePages {
    static POST = /^[A-Za-z0-9_-]{1,32}$/;
    static heardLines = new Map();   // post -> line, or 'asking'
    static latch = null;             // the heading that opened the last book or wall: held on, it opens nothing

    /**
     * Is this bump a fresh one? A key still held against the book or the wall after it closed is not: it opens
     * nothing until the direction is let go (`update`). A fresh one sets the latch.
     */
    static fresh(scene) {
        const h = scene.inputHandler ? scene.inputHandler.heading() : { x: 0, y: 0 };
        if (OnlinePages.latch && OnlinePages.latch.x === h.x && OnlinePages.latch.y === h.y) return false;
        OnlinePages.latch = h;
        return true;
    }

    /** Every frame: a direction let go frees the latch. */
    static update(scene) {
        const h = scene.inputHandler ? scene.inputHandler.heading() : { x: 0, y: 0 };
        if (!h.x && !h.y) OnlinePages.latch = null;
    }

    /** The line for `count` listeners, the newest `last` (logins), `me` left out of them. */
    static heardLine(count, last, me) {
        const others = (Array.isArray(last) ? last : []).filter((l) => typeof l === 'string' && l !== me && OnlinePeers.loginOf(l));
        if (!Number.isInteger(count) || count < 1) return null;
        if (count === 1 || !others.length) return count === 1 ? '1 player has heard this story: you are the first' : `${count} players have heard this story`;
        return `${count} players have heard this story · last: ${others.join(', ')}`;
    }

    static heard(post) {
        if (typeof post !== 'string' || !OnlinePages.POST.test(post) || !Online.session) return null;
        const known = OnlinePages.heardLines.get(post);
        if (known === undefined) {
            OnlinePages.heardLines.set(post, 'asking');
            OnlinePages.askHeard(post);
            return null;
        }
        return known === 'asking' ? null : known;
    }

    static async askHeard(post) {
        let res = null;
        try { res = await Online.request('PUT', '/v1/heard/' + post, null, { timeout: 8000 }); } catch (e) { res = null; }
        if (!res || res.status !== 200 || !res.data) {
            OnlinePages.heardLines.delete(post);   // asked again the next time the post is shown
            return;
        }
        const me = (Online.user && Online.user.login) || null;
        OnlinePages.heardLines.set(post, OnlinePages.heardLine(res.data.count, res.data.last, me));
        const scene = Online.e().scene(), dm = scene && scene.dialogueManager;
        if (dm && typeof dm.isVisible === 'function' && dm.isVisible() && dm.currentNPC) dm.updatePostCaption();
    }
}

/**
 * OnlineBook — the guestbook on a table in each Devhouse (#561, stage 5): bumped on the online site it opens the
 * house's book (every floor of a house is one book, `devhouse:<House>`). Two paper pages of lines, newest first:
 * `login · 3 Dec 2026` and the stamp they signed with. ←/→ turn the page; SPACE signs (or changes today's stamp):
 * one of the eight emote pictures or none, then `PUT /v1/pages/guestbook/<place>`. One line a player a house a
 * UTC day. ESC closes. Nothing is typed: a line is a login, a date and a preset stamp.
 */
class OnlineBook {
    static LINES = 6;              // a page
    static FETCH = 48;             // entries asked for at a time
    static HINT = '←/→: turn the page · SPACE: sign · ESC: close';
    static SIGN_HINT = '←/→: choose a stamp · SPACE: sign · ESC: back';
    static MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    static shown = null;

    /** A Devhouse floor's book: 'DevhouseTokyo3F', 'DevhouseKitaB1' -> 'devhouse:Tokyo', 'devhouse:Kita'; else null. */
    static placeOf(room) {
        const m = /^Devhouse([A-Za-z]+?)(B\d+|\d+F)$/.exec(room || '');
        return m ? 'devhouse:' + m[1] : null;
    }

    /** '3 Dec 2026' (the player's own calendar). */
    static date(ms) {
        const d = new Date(ms);
        return `${d.getDate()} ${OnlineBook.MONTHS[d.getMonth()]} ${d.getFullYear()}`;
    }

    /** The stamps a line can carry: the eight emote pictures, then none (''). */
    static stamps() { return OnlineEmotes.ring('emotes').map((e) => e.id).concat(''); }

    /** A bump on the book (Online.bump). True: it is the online site's (open, or held against). */
    static bump(scene, hit) {
        if (!hit || hit.kind !== 'house-book' || !Online.session) return false;
        if (OnlineBook.shown || OnlineBook.opening) return true;
        const place = OnlineBook.placeOf(scene.roomManager.currentRoom);
        if (!place) return false;
        if (OnlinePages.fresh(scene)) OnlineBook.open(scene, place);
        return true;
    }

    static async open(scene, place) {
        OnlineBook.opening = true;
        const book = new OnlineBook(scene, place);
        const ok = await book.load(0);
        OnlineBook.opening = false;
        if (!ok) { Online.toast("the guestbook can't be opened right now"); return; }
        if (OnlineBook.shown) return;
        OnlineBook.shown = book;
        book.show();
    }

    constructor(scene, place) {
        this.scene = scene;
        this.place = place;
        this.entries = [];
        this.total = 0;
        this.signed = false;
        this.done = false;         // every entry is loaded
        this.spread = 0;           // which two pages are open
        this.mode = 'read';
        this.stamp = 0;
        this.objs = [];
        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({ left: K.LEFT, right: K.RIGHT, a: K.A, d: K.D,
            enter: K.ENTER, space: K.SPACE, esc: K.ESC });
    }

    /** Fetch entries: from the newest (`before` 0, replacing), or older ones after what is loaded. */
    async load(before) {
        let res = null;
        const q = `?limit=${OnlineBook.FETCH}` + (before ? `&before=${before}` : '');
        try { res = await Online.request('GET', '/v1/pages/guestbook/' + this.place + q, null, { timeout: 8000 }); } catch (e) { res = null; }
        if (!res || res.status !== 200 || !res.data || !Array.isArray(res.data.entries)) return false;
        const got = res.data.entries.filter((e) => e && Number.isSafeInteger(e.id));
        this.entries = before ? this.entries.concat(got) : got;
        this.total = res.data.total | 0;
        this.signed = !!res.data.signed;
        this.done = got.length < OnlineBook.FETCH;
        return true;
    }

    isVisible() { return OnlineBook.shown === this; }

    show() {
        InputHandler.swallow(this.keys);
        this.render();
    }

    hide() {
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        if (OnlineBook.shown === this) OnlineBook.shown = null;
    }

    /** How many spreads there are (at least one, to sign the first line on). */
    spreads() { return Math.max(1, Math.ceil(this.total / (2 * OnlineBook.LINES))); }

    async turn(by) {
        const next = Math.max(0, Math.min(this.spreads() - 1, this.spread + by));
        if (next === this.spread) return;
        const need = (next + 1) * 2 * OnlineBook.LINES;
        if (this.entries.length < need && !this.done) {
            const last = this.entries[this.entries.length - 1];
            await this.load(last ? last.id : 0);
        }
        this.spread = next;
        if (this.isVisible()) this.render();
    }

    async sign(choice) {
        let res = null;
        try { res = await Online.request('PUT', '/v1/pages/guestbook/' + this.place, JSON.stringify({ choice }), { timeout: 8000 }); } catch (e) { res = null; }
        if (!res || res.status !== 200) {
            Online.toast(res && res.status === 429 ? 'that is enough signing for one day' : "the guestbook can't be signed right now");
            this.mode = 'read';
            if (this.isVisible()) this.render();
            return;
        }
        await this.load(0);
        this.mode = 'read';
        this.spread = 0;
        if (this.isVisible()) this.render();
    }

    handleInput() {
        const JD = Phaser.Input.Keyboard.JustDown, k = this.keys;
        const dx = (JD(k.right) || JD(k.d) ? 1 : 0) - (JD(k.left) || JD(k.a) ? 1 : 0);
        const go = JD(k.enter) || JD(k.space);
        if (this.mode === 'sign') {
            if (JD(k.esc)) { this.mode = 'read'; return this.render(); }
            if (go) { this.mode = 'signing'; this.render(); return this.sign(OnlineBook.stamps()[this.stamp]); }
            if (dx) { const n = OnlineBook.stamps().length; this.stamp = (this.stamp + dx + n) % n; this.render(); }
            return;
        }
        if (this.mode === 'signing') return;
        if (JD(k.esc)) return this.hide();
        if (go) { this.mode = 'sign'; return this.render(); }
        if (dx) this.turn(dx);
    }

    render() {
        const scene = this.scene, cam = scene.cameras.main, W = cam.width, H = cam.height;
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        const objs = this.objs, add = (o, depth) => { o.setScrollFactor(0); o.setDepth(depth); objs.push(o); return o; };
        const text = (x, y, t, size, color, opts = {}) => {
            const o = scene.add.text(x, y, t, { fontSize: size, fill: color, fontFamily: opts.bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(opts.ox == null ? 0.5 : opts.ox, 0.5); o.setResolution(1);
            JapaneseFont.fit(o);
            return add(o, 2003);
        };
        const dim = scene.add.graphics();
        dim.fillStyle(0x000000, 0.75); dim.fillRect(0, 0, W, H);
        dim.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        dim.on('pointerdown', () => { if (this.mode === 'read') this.hide(); else { this.mode = 'read'; this.render(); } });
        add(dim, 2000);

        // the book: a red cloth cover, two cream pages, the gutter between them
        const bw = 740, bh = 470, bx = (W - bw) / 2, by = (H - bh) / 2 - 10;
        const g = scene.add.graphics();
        g.fillStyle(0x7a1f26, 1); g.fillRoundedRect(bx - 14, by - 14, bw + 28, bh + 28, 10);
        g.fillStyle(0xf3e9d2, 1); g.fillRect(bx, by, bw / 2 - 3, bh); g.fillRect(bx + bw / 2 + 3, by, bw / 2 - 3, bh);
        g.fillStyle(0xd8c9a6, 1); g.fillRect(bx + bw / 2 - 10, by, 20, bh);
        g.fillStyle(0xc9b892, 1);
        for (let i = 0; i <= OnlineBook.LINES; i++) {
            const y = by + 86 + i * 56;
            if (i < OnlineBook.LINES) { g.fillRect(bx + 24, y + 22, bw / 2 - 52, 2); g.fillRect(bx + bw / 2 + 28, y + 22, bw / 2 - 52, 2); }
        }
        g.setInteractive(new Phaser.Geom.Rectangle(bx - 14, by - 14, bw + 28, bh + 28), Phaser.Geom.Rectangle.Contains);
        add(g, 2001);
        const house = this.place.replace(/^devhouse:/, '');
        text(bx + bw / 4, by + 36, `${house} Devhouse`, '24px', '#5a1a20', { bold: true });
        text(bx + 3 * bw / 4, by + 36, this.total === 1 ? '1 signature' : `${this.total} signatures`, '18px', '#5a1a20');

        const first = this.spread * 2 * OnlineBook.LINES;
        for (let i = 0; i < 2 * OnlineBook.LINES; i++) {
            const e = this.entries[first + i];
            const left = i < OnlineBook.LINES, row = i % OnlineBook.LINES;
            const x = left ? bx + 28 : bx + bw / 2 + 32, y = by + 96 + row * 56;
            if (!e) {
                if (first + i === 0) text(x, y, 'nobody has signed yet', '18px', '#8a7a5a', { ox: 0 });
                continue;
            }
            const login = OnlinePeers.loginOf(e.login) || '?';
            text(x, y, `${login} · ${OnlineBook.date(e.at)}`, '18px', '#2b2b33', { ox: 0 });
            if (e.choice && OnlineEmotes.byId(e.choice) && OnlineEmotes.PIXELS[e.choice]) {
                const img = scene.add.image(x + bw / 2 - 74, y, OnlineEmotes.texture(scene, e.choice));
                img.setScale(2);
                add(img, 2003);
            }
        }
        text(bx + bw / 4, by + bh - 22, String(this.spread * 2 + 1), '16px', '#8a7a5a');
        text(bx + 3 * bw / 4, by + bh - 22, String(this.spread * 2 + 2), '16px', '#8a7a5a');
        if (this.spread > 0) text(bx + 30, by + bh - 22, '◀', '16px', '#5a1a20');
        if (this.spread < this.spreads() - 1) text(bx + bw - 30, by + bh - 22, '▶', '16px', '#5a1a20');

        if (this.mode !== 'read') this.renderStamps(bx, by, bw, bh, add, text);
        const hint = this.mode === 'read' ? (this.signed ? OnlineBook.HINT.replace('SPACE: sign', 'SPACE: change your stamp') : OnlineBook.HINT) : OnlineBook.SIGN_HINT;
        text(W / 2, by + bh + 38, Hints.text(scene, hint), '16px', '#cccccc');
    }

    /** The row of stamps to sign with, over the pages. */
    renderStamps(bx, by, bw, bh, add, text) {
        const scene = this.scene, stamps = OnlineBook.stamps(), slot = 64, gap = 10;
        const rw = stamps.length * (slot + gap) - gap, rx = bx + (bw - rw) / 2, ry = by + bh / 2 - 30;
        const g = scene.add.graphics();
        g.fillStyle(0x1a1a1a, 0.96); g.fillRoundedRect(rx - 24, ry - 70, rw + 48, slot + 110, 10);
        g.lineStyle(2, 0x666666, 1); g.strokeRoundedRect(rx - 24, ry - 70, rw + 48, slot + 110, 10);
        add(g, 2004);
        const t = text(bx + bw / 2, ry - 42, this.mode === 'signing' ? 'signing…' : 'sign with a stamp', '20px', '#ffffff', { bold: true });
        t.setDepth(2005);
        stamps.forEach((id, i) => {
            const x = rx + i * (slot + gap) + slot / 2, y = ry + slot / 2;
            const b = scene.add.graphics();
            b.fillStyle(0xf3e9d2, 1); b.fillRoundedRect(x - slot / 2, y - slot / 2, slot, slot, 8);
            if (i === this.stamp) { b.lineStyle(4, 0xffff00, 1); b.strokeRoundedRect(x - slot / 2 - 2, y - slot / 2 - 2, slot + 4, slot + 4, 9); }
            b.setInteractive(new Phaser.Geom.Rectangle(x - slot / 2, y - slot / 2, slot, slot), Phaser.Geom.Rectangle.Contains);
            b.on('pointerdown', () => { if (this.mode !== 'sign') return; this.stamp = i; this.mode = 'signing'; this.render(); this.sign(id); });
            add(b, 2005);
            if (id) {
                const img = scene.add.image(x, y, OnlineEmotes.texture(scene, id));
                img.setScale(3);
                add(img, 2006);
            } else {
                text(x, y, 'none', '16px', '#5a1a20').setDepth(2006);
            }
        });
    }
}

if (typeof window !== 'undefined') {
    window.OnlinePages = OnlinePages;
    window.OnlineBook = OnlineBook;
}
