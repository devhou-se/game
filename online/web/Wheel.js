/**
 * The emote wheel of the online site (#561, stage 2): in place of chat, a fresh SPACE or ENTER (touch A) in the
 * open world opens a wheel of eight pictures and eight fixed phrases in English and Japanese; the one chosen
 * pops up in a bubble over the player, for everyone in the room. Nothing typed ever reaches another player.
 *
 *   OnlineEmotes — the table, the 16x16 pixel icons (canvas textures `emote-<id>`, no asset file), the bubbles
 *   OnlineWheel  — the overlay (reached through Online.overlay(), opened by Online.action(scene))
 *
 * An entry may carry `unlock` (an achievement or a shop item, later): one nobody holds is drawn grey and cannot
 * be sent. A receiver ignores an id it does not know. gamev2/docs/online.md, part 2.
 */
class OnlineEmotes {
    static GAP = 1000;          // one a second at most (the server drops the rest too)
    static SHOW_MS = 3000;
    static FADE_MS = 300;
    static ICON = 16;

    static RINGS = [
        { id: 'emotes', label: 'emotes' },
        { id: 'phrases', label: 'phrases' },
    ];

    static LIST = [
        { id: 'heart', ring: 'emotes', label: 'heart', unlock: null },
        { id: 'wave', ring: 'emotes', label: 'wave', unlock: null },
        { id: 'ramen', ring: 'emotes', label: 'ramen', unlock: null },
        { id: 'beer', ring: 'emotes', label: 'beer', unlock: null },
        { id: 'question', ring: 'emotes', label: '?', unlock: null },
        { id: 'sleep', ring: 'emotes', label: 'sleepy', unlock: null },
        { id: 'laugh', ring: 'emotes', label: 'laugh', unlock: null },
        { id: 'exclaim', ring: 'emotes', label: '!', unlock: null },
        { id: 'kanpai', ring: 'phrases', label: 'Kanpai! 乾杯!', unlock: null },
        { id: 'follow', ring: 'phrases', label: 'Follow me ついてきて', unlock: null },
        { id: 'here', ring: 'phrases', label: 'Over here こっちこっち', unlock: null },
        { id: 'hello', ring: 'phrases', label: 'Hello! こんにちは', unlock: null },
        { id: 'thanks', ring: 'phrases', label: 'Thanks! ありがとう', unlock: null },
        { id: 'go', ring: 'phrases', label: "Let's go 行こう", unlock: null },
        { id: 'wait', ring: 'phrases', label: 'Wait for me 待って', unlock: null },
        { id: 'yum', ring: 'phrases', label: 'Delicious! おいしい!', unlock: null },
    ];

    static PALETTE = {
        k: '#2b2b33', r: '#e53b44', R: '#a53137', w: '#ffffff', y: '#e6af3a', Y: '#ffd962', b: '#3a6fd8',
        n: '#8a5a2b', g: '#d9d9d9', s: '#fdcba2', S: '#f2ab70',
    };

    // 16 rows of 16: '.' is clear, the letters are PALETTE colours
    static PIXELS = {
        heart: [
            '................', '................', '..kkkk....kkkk..', '.krrrrk..krrrrk.',
            'krrwwrrkkrrrrrrk', 'krrwrrrrrrrrrrrk', 'krrrrrrrrrrrrrrk', 'krrrrrrrrrrrrrRk',
            '.krrrrrrrrrrrRk.', '..krrrrrrrrrRk..', '...krrrrrrrRk...', '....krrrrrRk....',
            '.....krrrRk.....', '......krRk......', '.......kk.......', '................'],
        wave: [
            '................', '.....kk.kk......', '....ksskssk.kk..', '.kk.ksskssk.ksk.',
            'kssk.ksskssk.ksk', 'kssk.ksskssk.ksk', '.kssksssssssksk.', '.ksssssssssssk..',
            '..ksssssssssssk.', '..kssssssssssk..', '...ksssssssssk..', '...kssssssssk...',
            '....ksssssssk...', '.....kSSSSSk....', '......kkkkk.....', '................'],
        ramen: [
            '................', '...g...g...g....', '....g...g...g...', '...g...g...g....',
            '....g...g...g...', '.kkkkkkkkkkkkkk.', 'kyYyywwyyyYyyyyk', 'kYyyywYwyYyyyYyk',
            'krrrrrrrrrrrrrrk', '.krwrrwrrwrrwrk.', '.krrrrrrrrrrrrk.', '..krrrrrrrrrrk..',
            '...kkkkkkkkkk...', '.....kRRRRk.....', '.....kkkkkk.....', '................'],
        beer: [
            '................', '...wwwwwwww.....', '..wwwwwwwwww....', '..kwwwwwwwwk....',
            '..kyyyyyyyyk....', '..kyYyyyyyykkk..', '..kyYyyyyyyk.k..', '..kyYyyyyyyk.k..',
            '..kyYyyyyyyk.k..', '..kyYyyyyyyk.k..', '..kyYyyyyyykkk..', '..kyYyyyyyyk....',
            '..kyyyyyyyyk....', '..kkkkkkkkkk....', '................', '................'],
        question: [
            '................', '.....kkkkkk.....', '....kbbbbbbk....', '...kbbkkkkbbk...',
            '...kbk....kbk...', '....k....kbbk...', '........kbbk....', '.......kbbk.....',
            '......kbbk......', '......kbk.......', '......kbk.......', '.......k........',
            '......kbk.......', '......kbk.......', '.......k........', '................'],
        sleep: [
            '................', '.........kkkkkk.', '.........kbbbbk.', '..........kkbk..',
            '...........kbk..', '.........kbbbbk.', '.........kkkkkk.', '....kkkkk.......',
            '....kbbbk.......', '......kk........', '.....kk.........', '....kbbbk.......',
            '....kkkkk.......', '.kkk............', '.kbk............', '.kkk............'],
        laugh: [
            '................', '.....kkkkkk.....', '...kkyyyyyykk...', '..kyyyyyyyyyyk..',
            '.kyykkyyyykkyyk.', '.kykyykyykyykyk.', 'kyyyyyyyyyyyyyyk', 'kyyyyyyyyyyyyyyk',
            'kyykkkkkkkkkkyyk', 'kyykwwwwwwwwkyyk', '.kyykrrrrrrkyyk.', '.kyyykkkkkkyyyk.',
            '..kyyyyyyyyyyk..', '...kkyyyyyykk...', '.....kkkkkk.....', '................'],
        exclaim: [
            '................', '......kkkk......', '......krrk......', '......krrk......',
            '......krrk......', '......krrk......', '......krrk......', '......krrk......',
            '.......kk.......', '................', '......kkkk......', '......krrk......',
            '......kkkk......', '................', '................', '................'],
    };

    static lastSent = -Infinity;
    static bubbles = new Map();   // character -> { box, until }

    static byId(id) { return OnlineEmotes.LIST.find((e) => e.id === id) || null; }

    static ring(ring) { return OnlineEmotes.LIST.filter((e) => e.ring === ring); }

    /** May this entry be sent? Free unless it names an unlock nobody here holds (`has(unlock)`). */
    static open(entry, has) { return !!entry && (!entry.unlock || !!(has && has(entry.unlock))); }

    /** Is a send at `now` within the gap of the last one? */
    static tooSoon(now, last) { return now - last < OnlineEmotes.GAP; }

    /** The texture of a picture, drawn on first use. */
    static texture(scene, id) {
        const key = 'emote-' + id;
        if (scene.textures.exists(key)) return key;
        const S = OnlineEmotes.ICON, rows = OnlineEmotes.PIXELS[id];
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = S;
        const ctx = canvas.getContext('2d');
        rows.forEach((row, y) => [...row].forEach((c, x) => {
            if (c === '.') return;
            ctx.fillStyle = OnlineEmotes.PALETTE[c];
            ctx.fillRect(x, y, 1, 1);
        }));
        scene.textures.addCanvas(key, canvas);
        return key;
    }

    /** The player sends `id`: their own bubble at once, and the room's through the socket. False when too soon. */
    static send(scene, id) {
        const now = Online.e().now(), entry = OnlineEmotes.byId(id);
        if (!OnlineEmotes.open(entry) || OnlineEmotes.tooSoon(now, OnlineEmotes.lastSent)) return false;
        OnlineEmotes.lastSent = now;
        OnlineEmotes.bubble(scene, scene.player, id);
        OnlineLive.send({ t: 'emote', id });
        return true;
    }

    /**
     * A bubble over a character (replacing the one it had), for SHOW_MS: an emote's picture or phrase, or
     * `item:<id>` an item's icon (a gift, #561). Unknown ids show nothing.
     */
    static bubble(scene, character, id) {
        const gift = /^item:/.test(id) && scene.shop && scene.shop.itemById(id.slice(5));
        const entry = gift ? { ring: 'item' } : OnlineEmotes.byId(id);
        if (!entry || !character || !character.sprite) return;
        OnlineEmotes.drop(character);
        const parts = [];
        let w, h;
        if (gift) {
            const img = scene.add.image(0, -24, ItemIcons.ensure(scene, gift));
            img.setDisplaySize(32, 32);
            w = 44; h = 44;
            parts.push(img);
        } else if (entry.ring === 'emotes') {
            const img = scene.add.image(0, -24, OnlineEmotes.texture(scene, id));
            img.setScale(2);
            w = 44; h = 44;
            parts.push(img);
        } else {
            const text = scene.add.text(0, -22, entry.label, { fontSize: '16px', fill: '#1a1a1a', fontFamily: 'PixelOperatorMonoBold' });
            text.setOrigin(0.5, 0.5);
            text.setResolution(1);
            JapaneseFont.fit(text);
            w = Math.ceil(text.width) + 16; h = Math.max(30, Math.ceil(text.height) + 10);
            parts.push(text);
        }
        const g = scene.add.graphics();
        const top = -2 - 6 - h;
        g.fillStyle(0x000000, 1);
        g.fillRoundedRect(-w / 2 - 2, top - 2, w + 4, h + 4, 8);
        g.fillTriangle(-8, -8 + 2, 8, -8 + 2, 0, 2);
        g.fillStyle(0xffffff, 1);
        g.fillRoundedRect(-w / 2, top, w, h, 7);
        g.fillTriangle(-6, -8, 6, -8, 0, -1);
        // centre the content in the box
        for (const p of parts) p.y = top + h / 2;
        const box = scene.add.container(0, 0, [g, ...parts]);
        box.setDepth(901);
        OnlineEmotes.bubbles.set(character, { box, until: Online.e().now() + OnlineEmotes.SHOW_MS });
        OnlineEmotes.follow(scene, character, OnlineEmotes.bubbles.get(character), Online.e().now());
    }

    static drop(character) {
        const b = OnlineEmotes.bubbles.get(character);
        if (!b) return;
        b.box.destroy();
        OnlineEmotes.bubbles.delete(character);
    }

    static follow(scene, character, b, now) {
        const s = character.sprite;
        // over the name label, which hangs from GRID_SIZE / 2 + 5 above the cell's middle
        b.box.setPosition(s.x, s.y + (character.lift || 0) - scene.GRID_SIZE / 2 - 26);
        const labels = !scene.npcManager || scene.npcManager.labelsShown();
        b.box.setVisible(!!(s.visible && s.active !== false && labels));
        const left = b.until - now;
        b.box.setAlpha(left >= OnlineEmotes.FADE_MS ? 1 : Math.max(0, left / OnlineEmotes.FADE_MS));
    }

    /** Every frame: bubbles follow their characters, fade over their last 300 ms and go. */
    static update(scene) {
        const now = Online.e().now();
        for (const [character, b] of [...OnlineEmotes.bubbles]) {
            if (now >= b.until || !character.sprite || character.sprite.active === false) { OnlineEmotes.drop(character); continue; }
            OnlineEmotes.follow(scene, character, b, now);
        }
    }

    /** Clear every bubble (the scene's peers went). */
    static clear() { for (const character of [...OnlineEmotes.bubbles.keys()]) OnlineEmotes.drop(character); }
}

class OnlineWheel {
    static HINT = '←/→: choose · ↑/↓: change ring · SPACE: send · ESC: close';
    static shown = null;
    static last = { ring: 'emotes', slot: 0 };   // it reopens where it was left (a ring of emotes)

    // ------------------------------------------------------------ pure

    /**
     * The selection after a direction: ←/→ round the ring, ↑/↓ to the next or previous ring. `sizes` is how
     * many slots each ring has; a slot past the end of the ring it lands on is that ring's last.
     */
    static turn(sel, dx, dy, sizes) {
        let { ring, slot } = sel;
        if (dy) {
            ring = (ring + dy + sizes.length) % sizes.length;
            slot = Math.min(slot, sizes[ring] - 1);
        }
        if (dx) slot = (slot + dx + sizes[ring]) % sizes[ring];
        return { ring, slot };
    }

    /**
     * The other player the wheel is about (stage 3): one standing on the cell the player faces, else on the
     * player's own cell, or null. `me` { x, y, fx, fy }; `peers` [{ id, login, x, y }] of the peers drawn.
     */
    static target(me, peers) {
        const on = (x, y) => peers.find((p) => p.x === x && p.y === y) || null;
        return ((me.fx || me.fy) && on(me.x + me.fx, me.y + me.fy)) || on(me.x, me.y);
    }

    /**
     * The rings: a peer's (Follow or Stop following, Swap stamps, Give, Hide) when the player faces one, the followers' (Lose
     * followers) while anyone follows the player, then the emotes and the phrases.
     */
    static ringsFor(peer, following, followers) {
        const rings = [];
        if (peer) {
            const short = peer.login.length > 12 ? peer.login.slice(0, 11) + '…' : peer.login;
            rings.push({ id: 'peer', label: short || 'player', kind: 'plates', entries: [
                following === peer.id
                    ? { id: 'unfollow', label: 'Stop following', act: () => OnlineFollow.stop('you stopped') }
                    : { id: 'follow', label: 'Follow', act: () => OnlineFollow.start(peer) },
                { id: 'swap', label: 'Swap stamps', act: () => OnlineTrade.ask(peer) },
                { id: 'give', label: 'Give', act: () => OnlineGift.open(peer) },
                { id: 'hide', label: `Hide ${short}`, act: () => OnlineLive.send({ t: 'hide', id: peer.id }) },
            ] });
        }
        if (followers > 0) {
            rings.push({ id: 'followers', label: 'followers', kind: 'plates', entries: [
                { id: 'shake', label: 'Lose followers', act: () => OnlineFollow.shake() },
            ] });
        }
        for (const r of OnlineEmotes.RINGS) {
            rings.push({ id: r.id, label: r.label, kind: r.id === 'emotes' ? 'pictures' : 'plates', entries: OnlineEmotes.ring(r.id) });
        }
        return rings;
    }

    /** Where slot i of n sits on a circle (or an ellipse) round (cx, cy), the first at the top, then clockwise. */
    static spot(i, n, cx, cy, rx, ry) {
        const a = -Math.PI / 2 + (2 * Math.PI * i) / n;
        return { x: Math.round(cx + rx * Math.cos(a)), y: Math.round(cy + ry * Math.sin(a)) };
    }

    // ------------------------------------------------------------ opening

    /** A fresh SPACE / ENTER with the player free: open the wheel. True when it opened. */
    static open(scene) {
        if (!scene || OnlineWheel.shown || !scene.player) return false;
        OnlineWheel.shown = new OnlineWheel(scene);
        OnlineWheel.shown.show();
        return true;
    }

    constructor(scene) {
        this.scene = scene;
        this.objs = [];
        const me = scene.player, rm = scene.roomManager;
        const peers = typeof OnlinePeers !== 'undefined'
            ? [...OnlinePeers.peers.values()].filter((p) => p.ch && p.shown).map((p) => ({ id: p.id, login: p.login, ...p.ch.getTargetPosition() }))
            : [];
        const peer = rm ? OnlineWheel.target({ x: me.gridX, y: me.gridY, fx: me.facingX || 0, fy: me.facingY || 0 }, peers) : null;
        this.rings = OnlineWheel.ringsFor(peer, OnlineFollow.leader && OnlineFollow.leader.id, OnlineFollow.followers.size);
        const last = this.rings.findIndex((r) => r.id === OnlineWheel.last.ring);
        this.sel = peer ? { ring: 0, slot: 0 }
            : { ring: Math.max(0, last), slot: Math.min(OnlineWheel.last.slot, this.rings[Math.max(0, last)].entries.length - 1) };
        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({ up: K.UP, down: K.DOWN, left: K.LEFT, right: K.RIGHT,
            w: K.W, a: K.A, s: K.S, d: K.D, enter: K.ENTER, space: K.SPACE, esc: K.ESC });
    }

    isVisible() { return OnlineWheel.shown === this; }

    show() {
        InputHandler.swallow(this.keys);   // the SPACE that opened it
        this.render();
    }

    hide() {
        const ring = this.rings[this.sel.ring];
        if (ring && (ring.id === 'emotes' || ring.id === 'phrases')) OnlineWheel.last = { ring: ring.id, slot: this.sel.slot };
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        if (OnlineWheel.shown === this) OnlineWheel.shown = null;
    }

    entries(ring) { return this.rings[ring].entries; }

    selected() { return this.entries(this.sel.ring)[this.sel.slot] || null; }

    handleInput() {
        const JD = Phaser.Input.Keyboard.JustDown, k = this.keys;
        if (JD(k.esc)) return this.hide();
        if (JD(k.enter) || JD(k.space)) return this.send(this.selected());
        const dx = (JD(k.right) || JD(k.d) ? 1 : 0) - (JD(k.left) || JD(k.a) ? 1 : 0);
        const dy = (JD(k.down) || JD(k.s) ? 1 : 0) - (JD(k.up) || JD(k.w) ? 1 : 0);
        if (dx || dy) {
            this.sel = OnlineWheel.turn(this.sel, dx, dy, this.rings.map((r) => r.entries.length));
            this.render();
        }
    }

    send(entry) {
        if (entry && entry.act) {
            this.hide();
            entry.act();
            return;
        }
        if (!OnlineEmotes.open(entry)) return;
        this.hide();
        OnlineEmotes.send(this.scene, entry.id);
    }

    render() {
        const scene = this.scene, cam = scene.cameras.main, W = cam.width, H = cam.height;
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        const objs = this.objs, cx = W / 2, cy = H / 2 + 10;
        const add = (o, depth) => { o.setScrollFactor(0); o.setDepth(depth); objs.push(o); return o; };
        const text = (x, y, t, size, color, bold = true) => {
            const o = scene.add.text(x, y, t, { fontSize: size, fill: color, fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(0.5, 0.5); o.setResolution(1);
            JapaneseFont.fit(o);
            return add(o, 2002);
        };

        const dim = scene.add.graphics();
        dim.fillStyle(0x000000, 0.6); dim.fillRect(0, 0, W, H);
        dim.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        dim.on('pointerdown', () => this.hide());
        add(dim, 2000);
        // the wheel's box (720 x 560): what UIScale fits to a phone
        const box = scene.add.graphics();
        box.fillStyle(0x1a1a1a, 0.92); box.fillRoundedRect(cx - 360, cy - 290, 720, 560, 16);
        box.lineStyle(2, 0x666666, 1); box.strokeRoundedRect(cx - 360, cy - 290, 720, 560, 16);
        box.setInteractive(new Phaser.Geom.Rectangle(cx - 360, cy - 290, 720, 560), Phaser.Geom.Rectangle.Contains);
        add(box, 2001);

        // the ring names above: tap one to switch
        const pitch = this.rings.length > 2 ? 165 : 180;
        this.rings.forEach((r, i) => {
            const t = text(cx + (i - (this.rings.length - 1) / 2) * pitch, cy - 262, r.label, '22px', i === this.sel.ring ? '#ffff00' : '#888888');
            t.setInteractive({ useHandCursor: true });
            t.on('pointerdown', () => { this.sel = { ring: i, slot: Math.min(this.sel.slot, this.entries(i).length - 1) }; this.render(); });
        });

        const list = this.entries(this.sel.ring), pictures = this.rings[this.sel.ring].kind === 'pictures';
        this.spots = [];   // each slot's centre, in overlay space (the browser check taps them)
        list.forEach((entry, i) => {
            const on = i === this.sel.slot, free = !!entry.act || OnlineEmotes.open(entry);
            const p = pictures ? OnlineWheel.spot(i, list.length, cx, cy, 185, 185) : OnlineWheel.spot(i, list.length, cx, cy, 235, 190);
            this.spots.push(p);
            const g = scene.add.graphics();
            let hit;
            if (pictures) {
                g.fillStyle(free ? 0xffffff : 0x666666, 1); g.fillCircle(p.x, p.y, 42);
                if (on) { g.lineStyle(5, 0xffff00, 1); g.strokeCircle(p.x, p.y, 45); }
                add(g, 2001);
                const img = scene.add.image(p.x, p.y, OnlineEmotes.texture(scene, entry.id));
                img.setScale(4);
                if (!free) img.setAlpha(0.4);
                add(img, 2002);
                hit = new Phaser.Geom.Circle(p.x, p.y, 44);
                g.setInteractive(hit, Phaser.Geom.Circle.Contains);
            } else {
                const t = text(p.x, p.y, entry.label, '18px', free ? '#1a1a1a' : '#888888');
                const w = Math.ceil(t.width) + 20, h = 40;
                g.fillStyle(free ? 0xffffff : 0x444444, 1); g.fillRoundedRect(p.x - w / 2, p.y - h / 2, w, h, 8);
                if (on) { g.lineStyle(4, 0xffff00, 1); g.strokeRoundedRect(p.x - w / 2 - 2, p.y - h / 2 - 2, w + 4, h + 4, 9); }
                add(g, 2001);
                hit = new Phaser.Geom.Rectangle(p.x - w / 2, p.y - h / 2, w, h);
                g.setInteractive(hit, Phaser.Geom.Rectangle.Contains);
            }
            g.on('pointerdown', () => { this.sel = { ring: this.sel.ring, slot: i }; this.send(entry); });
        });

        const sel = this.selected();
        if (sel) text(cx, cy, pictures ? sel.label : '', '22px', '#ffffff');
        text(cx, cy + 248, Hints.text(scene, OnlineWheel.HINT), '16px', '#aaaaaa', false);
    }
}

if (typeof window !== 'undefined') {
    window.OnlineEmotes = OnlineEmotes;
    window.OnlineWheel = OnlineWheel;
}
