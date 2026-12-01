/**
 * OnlineGift — gifts between players (#561, stage 8). Facing another player within one cell, the wheel's ring
 * of them has **Give**: a list of what in the bag can be given - food and drink to carry, nothing kept for
 * good, nothing ridden and nothing with a sell price (so a gift can never be turned into yen) - and choosing
 * one sends `gift { item, n }` (n a nonce). The other player, once nothing that holds shop state is open
 * (Online.busy), gets it in their bag, a bubble of it over the giver and "bailey gave you Onigiri", and
 * answers `gift.got`; only then does the server tell the giver `gift.ok` and one leaves the giver's bag. Five
 * gifts given a UTC day (the server counts them: `gift.no` past that). An item this build does not sell is
 * not taken. gamev2/docs/online.md, part 2.
 */
class OnlineGift {
    static HINT = '↑/↓: choose · SPACE: give · ESC: close';
    static shown = null;
    static sent = new Map();     // n -> { item, id, login } offered and not yet taken
    static incoming = [];        // gifts waiting for the shop to be free: { id, login, item, n }

    // ------------------------------------------------------------ pure

    /** What of the bag can be given: [{ item, n }] in catalogue order. */
    static giftable(catalogue, items) {
        return (catalogue || []).filter((i) => {
            const cat = Shop.categoryOf(i);
            return (cat === 'food' || cat === 'drink') && !i.permanent && !i.ride && !(i.sell > 0) && !i.eatIn && (items[i.id] || 0) > 0;
        }).map((item) => ({ item, n: items[item.id] }));
    }

    // ------------------------------------------------------------ giving

    static scene() { return OnlineLive.scene; }

    /** The wheel's Give: the list, when they are next to you and there is something to give. */
    static open(peer) {
        const scene = OnlineGift.scene();
        if (!scene || !peer || OnlineGift.shown) return;
        if (!OnlineTrade.nearPeer(peer.id)) return Online.toast(`stand next to ${peer.login} to give them something`);
        if (!OnlineGift.giftable(scene.shop.catalogue, scene.shop.items).length) return Online.toast('nothing in the bag to give: food and drink you carry can be given');
        OnlineGift.shown = new OnlineGift(scene, peer);
        OnlineGift.shown.show();
    }

    /** How many of an item are on offer and not yet taken. */
    static offered(id) {
        let n = 0;
        for (const g of OnlineGift.sent.values()) if (g.item === id) n++;
        return n;
    }

    static give(peer, item) {
        const shop = OnlineGift.scene().shop;
        if (OnlineGift.offered(item.id) >= (shop.items[item.id] || 0)) return Online.toast(`no more ${item.name} to give`);
        const n = Online.b64url(Online.e().random(6));
        OnlineGift.sent.set(n, { item: item.id, id: peer.id, login: peer.login });
        OnlineLive.send({ t: 'to', id: peer.id, k: 'gift', d: { item: item.id, n } });
        Online.toast(`offered ${peer.login} ${item.name}`);
    }

    /** `from` with a gift kind. */
    static from(msg) {
        const scene = OnlineGift.scene(), d = msg.d || {}, peer = OnlinePeers.peers.get(msg.id);
        const login = (peer && peer.login) || 'someone';
        if (!scene) return;
        if (msg.k === 'gift') {
            if (typeof d.item !== 'string' || typeof d.n !== 'string' || !scene.shop.itemById(d.item)) return;
            OnlineGift.incoming.push({ id: msg.id, login, item: d.item, n: d.n });
        } else if (msg.k === 'gift.ok') {
            const g = OnlineGift.sent.get(d.n);
            if (!g) return;
            OnlineGift.sent.delete(d.n);
            const shop = scene.shop, item = shop.itemById(g.item);
            if ((shop.items[g.item] || 0) > 0) {
                shop.items[g.item] -= 1;
                if (!shop.items[g.item]) delete shop.items[g.item];
                shop.save();
                if (typeof scene.updateHUD === 'function') scene.updateHUD();
            }
            Online.toast(`${g.login} took your ${item ? item.name : g.item}`);
        } else if (msg.k === 'gift.no') {
            OnlineGift.sent.delete(d.n);
            Online.toast(d.why === 'cap' ? 'five gifts a day: give more tomorrow' : 'the gift did not go');
        }
    }

    /** Every frame: a gift that came is taken once the shop is free. */
    static update(scene) {
        if (!OnlineGift.incoming.length || Online.busy(scene)) return;
        const g = OnlineGift.incoming.shift(), shop = scene.shop, item = shop.itemById(g.item);
        if (!item) return;
        shop.items[g.item] = (shop.items[g.item] || 0) + 1;
        shop.save();
        if (typeof scene.updateHUD === 'function') scene.updateHUD();
        const peer = OnlinePeers.peers.get(g.id);
        if (peer && peer.ch && peer.shown) OnlineEmotes.bubble(scene, peer.ch, 'item:' + g.item);
        Online.toast(`${g.login} gave you ${item.name}`);
        OnlineLive.send({ t: 'to', id: g.id, k: 'gift.got', d: { n: g.n } });
    }

    // ------------------------------------------------------------ the list

    constructor(scene, peer) {
        this.scene = scene;
        this.peer = peer;
        this.sel = 0;
        this.objs = [];
        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({ up: K.UP, down: K.DOWN, w: K.W, s: K.S, enter: K.ENTER, space: K.SPACE, esc: K.ESC });
    }

    isVisible() { return OnlineGift.shown === this; }

    /** What can be given now: the bag, less what is on offer already. */
    list() {
        const items = { ...this.scene.shop.items };
        for (const id of Object.keys(items)) items[id] -= OnlineGift.offered(id);
        return OnlineGift.giftable(this.scene.shop.catalogue, items);
    }

    show() {
        InputHandler.swallow(this.keys);
        this.render();
    }

    hide() {
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        if (OnlineGift.shown === this) OnlineGift.shown = null;
    }

    pick(i) {
        const row = this.list()[i];
        this.hide();
        if (row) OnlineGift.give(this.peer, row.item);
    }

    handleInput() {
        const JD = Phaser.Input.Keyboard.JustDown, k = this.keys;
        if (JD(k.esc)) return this.hide();
        if (JD(k.enter) || JD(k.space)) return this.pick(this.sel);
        const dy = (JD(k.down) || JD(k.s) ? 1 : 0) - (JD(k.up) || JD(k.w) ? 1 : 0);
        const n = this.list().length;
        if (dy && n) { this.sel = (this.sel + dy + n) % n; this.render(); }
    }

    render() {
        const scene = this.scene, cam = scene.cameras.main, W = cam.width, H = cam.height;
        this.objs.forEach((o) => o.destroy());
        this.objs = [];
        const objs = this.objs, add = (o, depth) => { o.setScrollFactor(0); o.setDepth(depth); objs.push(o); return o; };
        const rows = this.list().slice(0, 8);
        const dim = scene.add.graphics();
        dim.fillStyle(0x000000, 0.75); dim.fillRect(0, 0, W, H);
        dim.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        dim.on('pointerdown', () => this.hide());
        add(dim, 2000);
        const pw = 520, ph = 150 + Math.max(1, rows.length) * 56, px = (W - pw) / 2, py = (H - ph) / 2;
        const g = scene.add.graphics();
        g.fillStyle(0x1a1a1a, 1); g.fillRect(px, py, pw, ph);
        g.lineStyle(2, 0x666666, 1); g.strokeRect(px, py, pw, ph);
        g.setInteractive(new Phaser.Geom.Rectangle(px, py, pw, ph), Phaser.Geom.Rectangle.Contains);
        add(g, 2001);
        const text = (x, y, t, size, color, bold, ox = 0.5) => {
            const o = scene.add.text(x, y, t, { fontSize: size, fill: color, fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(ox, 0.5); o.setResolution(1);
            JapaneseFont.fit(o);
            return add(o, 2002);
        };
        text(W / 2, py + 34, `GIVE ${this.peer.login.toUpperCase()}`, '28px', '#ffffff', true);
        rows.forEach((row, i) => {
            const y = py + 96 + i * 56, on = i === this.sel;
            for (const o of ItemIcons.add(scene, row.item, px + 56, y, 2002)) add(o, 2002);
            const t = text(px + 96, y, `${on ? '> ' : ''}${row.item.name} ×${row.n}`, '22px', on ? '#ffff00' : '#ffffff', on, 0);
            t.setInteractive({ useHandCursor: true });
            t.on('pointerdown', () => this.pick(i));
        });
        text(W / 2, py + ph - 24, Hints.text(scene, OnlineGift.HINT), '16px', '#aaaaaa');
    }
}

if (typeof window !== 'undefined') window.OnlineGift = OnlineGift;
