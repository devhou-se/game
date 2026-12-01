/**
 * Souvenirs — the shelf at home (#564, the progression's ending; docs/progression.md).
 *
 * The player's home in San Franbourne has an open shelf (home-souvenir-shelf, tools/generate_houses.py
 * EXTRAS). With the progression on, one thing from each region the player has reached stands on it: the
 * hub and every region on the pass, and home's too once every region is on the pass. What each thing is, is
 * data: config `journey.regions.<id>.souvenir` = { name, shape }, `shape` eight rows of eight characters
 * drawn in PALETTE (`.` is empty), at SCALE screen px a character. With the gate off the shelf is empty.
 *
 * The rules are statics (tools/tests/journey.test.js); the instance draws them when the room loads
 * (RoomManager's room change) and says what is on the shelf when it is bumped (Interactions `souvenirs`).
 */
class Souvenirs {
    /** Screen px per character of a shape. */
    static SCALE = 3;
    /** The colours a shape is drawn in, from the house look. */
    static PALETTE = { k: 0x2c2d3a, w: 0xf4f0e0, r: 0xc8503c, y: 0xe8b84a, o: 0xf0943a, n: 0x8a5a3c, s: 0xf2c9a0,
        b: 0x5c80b4, g: 0x6a9a4a, p: 0xd98f96 };
    /** Where the things stand on the shelf's picture, in its own (half-size) px: the middle of the foot, in order. */
    static SLOTS = [[11, 32], [23, 32], [40, 32], [52, 32], [11, 57], [23, 57], [40, 57], [52, 57]];
    static SHELF = /^home-souvenir-shelf/;

    /**
     * The regions whose souvenir is on the shelf, in shelf order (the hub, then the regions in config order,
     * home last): none with the gate off or in the prologue; the hub and the pass (picked, granted) after it;
     * every one once the ending has granted home. Only regions with a souvenir in config.
     */
    static shown(config, save) {
        const j = Journey.block(config);
        if (!j || !Journey.live(config) || Journey.inPrologue(config, save)) return [];
        const s = Journey.clean(save), all = Journey.ended(config, s);
        const have = new Set([j.hub].concat(s.picked, s.granted));
        const order = [j.hub].concat(Journey.ids(config).filter(id => id !== j.hub && id !== j.home), [j.home]);
        return order.filter(id => (all || have.has(id)) && Souvenirs.of(config, id));
    }

    /** A region's souvenir { name, shape } when it has a well-formed one, else null. */
    static of(config, id) {
        const j = Journey.block(config), r = j && j.regions[id], s = r && r.souvenir;
        const ok = s && typeof s.name === 'string' && Array.isArray(s.shape) && s.shape.length === 8 &&
            s.shape.every(row => typeof row === 'string' && row.length === 8);
        return ok ? s : null;
    }

    /** What a bump on the shelf says: a toast's line, so a few things by name and more by count. */
    static text(config, save) {
        const ids = Souvenirs.shown(config, save);
        if (!ids.length) return 'an empty shelf, for the things you bring home';
        if (Journey.ended(config, save)) return 'a souvenir from every region on the shelf. you made it home';
        if (ids.length > 3) return `${ids.length} souvenirs on the shelf, one from every region on your pass`;
        return `on the shelf: ${Trips.list(ids.map(id => Souvenirs.of(config, id).name))}`;
    }

    constructor(scene) {
        this.scene = scene;
        this.objs = [];
        this.onRoomChange();
    }

    /** The room changed (or the pass did): draw what is on any shelf in it. */
    onRoomChange() {
        this.objs.forEach(o => o.destroy());
        this.objs = [];
        const scene = this.scene, rm = scene.roomManager, journey = scene.journey;
        if (!rm || !journey) return;
        const shelves = (rm.tileRecords || []).filter(r => Souvenirs.SHELF.test(r.key) && r.sprite);
        if (!shelves.length) return;
        const ids = Souvenirs.shown(scene.config, journey.save);
        for (const shelf of shelves) {
            const b = shelf.sprite.getBounds(), k = b.width / 64;   // the picture is drawn at half size, 64 px wide
            ids.slice(0, Souvenirs.SLOTS.length).forEach((id, i) => {
                const [sx, sy] = Souvenirs.SLOTS[i], key = this.texture(id);
                if (!key) return;
                const img = scene.add.image(Math.round(b.x + sx * k), Math.round(b.y + sy * k), key).setOrigin(0.5, 1);
                img.setDepth(shelf.sprite.depth + 0.01);
                this.objs.push(img);
            });
        }
    }

    /** The texture of a region's souvenir, made once from its shape. */
    texture(id) {
        const key = `souvenir-${id}`, scene = this.scene, s = Souvenirs.of(scene.config, id);
        if (!s) return null;
        if (scene.textures.exists(key)) return key;
        const n = Souvenirs.SCALE, g = scene.make.graphics({ x: 0, y: 0 }, false);
        s.shape.forEach((row, y) => [...row].forEach((ch, x) => {
            const c = Souvenirs.PALETTE[ch];
            if (c === undefined) return;
            g.fillStyle(c, 1);
            g.fillRect(x * n, y * n, n, n);
        }));
        g.generateTexture(key, 8 * n, 8 * n);
        g.destroy();
        return key;
    }

    /** What a bump on the shelf says (Interactions `souvenirs`). */
    say() {
        return Souvenirs.text(this.scene.config, this.scene.journey ? this.scene.journey.save : {});
    }
}

if (typeof window !== 'undefined') window.Souvenirs = Souvenirs;
