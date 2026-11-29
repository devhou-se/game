/**
 * Bicycle - riding the one you bought (issue #438).
 *
 * A Bicycle is gear in the shop's catalogue with a `ride: { speed, sprite }`.
 * Using it from Items gets you on and using it again gets you off
 * (Shop.toggleRide): `shop.riding`, saved, is the id of the one you chose to
 * ride. Whether you are on it this frame, `mounted`, is one rule
 * (Bicycle.isMounted): riding, outdoors, not on a seat, not on a train, and
 * the player's sprite shown (a streetcar hides it). So a konbini, a bench, a
 * train and a tram all work as they always have, and you are back on the
 * bicycle afterwards without a trip to Items. Off it nothing is drawn and
 * nothing is parked in the world.
 *
 * Mounted, every step is `ride.speed` faster (Shop.movementModifier) and the
 * bicycle is one more image that follows the player, as Seating's covers do:
 *
 *   left / right  the pack's parked bicycle, `ride.sprite`, flipped for left,
 *                 shifted LEAD px so its saddle is under the rider;
 *   down / up     a front and a back view drawn here once into canvas
 *                 textures (there is no art of either), in that sprite's own
 *                 colours and 2px pixels; the front is drawn over the rider.
 *
 * The rider is lifted LIFT px onto the saddle with Character.setLift, the
 * lift a chair uses (Seating adds it). The walk cycle keeps playing while
 * moving: the legs pedal.
 */
class Bicycle {
    constructor(scene) {
        this.scene = scene;
        this.mounted = false;
        this.image = null;      // made on first use
    }

    /** Every frame, after the characters' depths are set and before Seating lifts the rider. */
    update() {
        const scene = this.scene, player = scene.player, rm = scene.roomManager, shop = scene.shop;
        const item = player && shop && shop.riding ? shop.itemById(shop.riding) : null;
        if (!item || !item.ride) return this.hide();
        // the two cells Seating reads: the one stepped from and the one stepped to
        const from = player.isMoving ? { x: player.startGridX, y: player.startGridY } : { x: player.gridX, y: player.gridY };
        const to = player.getTargetPosition();
        const seated = !!(rm.seatAt(from.x, from.y) || rm.seatAt(to.x, to.y));
        this.mounted = Bicycle.isMounted({
            riding: shop.riding, interior: Bicycle.indoors(scene), seated,
            visible: player.sprite.visible, onTrain: !!(scene.trainTravel && scene.trainTravel.riding),
        });
        if (!this.mounted) return this.hide();
        if (!this.image) {
            Bicycle.ensure(scene);
            this.image = scene.add.image(0, 0, item.ride.sprite).setOrigin(0.5, 0.5);
        }
        const sprite = player.sprite, view = Bicycle.view(item.ride, player.currentDirection);
        if (this.image.texture.key !== view.key) this.image.setTexture(view.key);
        this.image.setFlipX(view.flipX);
        this.image.setPosition(sprite.x + view.dx, sprite.y);
        // tile depths are whole steps and the player's is +5: half a step keeps it beside the rider
        this.image.setDepth(sprite.depth + rm.yDepth(view.over ? 0.5 : -0.5));
        this.image.setVisible(true);
    }

    hide() {
        this.mounted = false;
        if (this.image) this.image.setVisible(false);
    }
}

Bicycle.LIFT = -14;     // px the rider sits above their cell
Bicycle.LEAD = 10;      // px the side view is pushed ahead, so its saddle is under the rider

/** On the bicycle this frame: chosen, outdoors, not seated, shown and not on a train. */
Bicycle.isMounted = ({ riding, interior, seated, visible, onTrain }) =>
    !!riding && !interior && !seated && !!visible && !onTrain;

/** The current room is `interior` (DayNight's lookup: a stitched city has no config room and is outdoors). */
Bicycle.indoors = (scene) => {
    const rm = scene && scene.roomManager;
    return !!(rm && scene.config && (scene.config.rooms[rm.currentRoom] || {}).interior);
};

/** Which picture, flipped or not, how far ahead and whether it is drawn over the rider, for a facing. */
Bicycle.view = (ride, direction) => {
    if (direction === 'left') return { key: ride.sprite, flipX: true, dx: -Bicycle.LEAD, over: false };
    if (direction === 'down') return { key: 'bicycle-ride-front', flipX: false, dx: 0, over: true };
    if (direction === 'up') return { key: 'bicycle-ride-back', flipX: false, dx: 0, over: false };
    return { key: ride.sprite, flipX: false, dx: Bicycle.LEAD, over: false };
};

/** The toast for getting on (`on`; indoors it waits by the door) or off. */
Bicycle.line = (item, on, interior) => {
    if (!on) return `${item.name}: you get off. use it again to ride`;
    if (interior) return `${item.name}: it waits by the door. you are on it as soon as you are outside`;
    return `${item.name}: on you get. ${Shop.EFFECT_KINDS.speed.describe(item.ride.speed)} outdoors. use it again to get off`;
};

/** The colours of the pack's bicycle-blue_0_0, by the characters of SHAPES. */
Bicycle.PALETTE = {
    o: '#0a1627',                                       // outline
    a: '#588cc6', b: '#556a96', g: '#2e2f54',           // frame
    t: '#848295', u: '#50577a',                         // tyre
    c: '#d1e2eb', d: '#a2a3bd', h: '#78768a', i: '#565c7a', j: '#413f53',   // basket, saddle, grips
    r: '#e23a3a',                                       // reflector
};

/**
 * The front and back views: 32 rows of 32 characters, each a 2x2 px block of
 * the 64x64 texture, '.' transparent. Ink in rows 8-29 only with the tyre's
 * bottom on row 29, as the pack sprite, so all three views stand on one line.
 */
Bicycle.SHAPES = {
    front: [
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '......jjbbbbbbbbbbbbbbbbjj......',
        '......jjggggggggggggggggjj......',
        '..........oooooooooooo..........',
        '..........occcccccccco..........',
        '..........ocdcdccdcdco..........',
        '..........odcdcddcdcdo..........',
        '..........ocdcdccdcdco..........',
        '..........ohhhhhhhhhho..........',
        '..........oooooooooooo..........',
        '.............oabbao.............',
        '.............obggbo.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '..............oooo..............',
        '................................',
        '................................',
    ],
    back: [
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '................................',
        '......jjjj............jjjj......',
        '......jjgg............ggjj......',
        '...........oooooooooo...........',
        '...........occcccccco...........',
        '...........oddddddddo...........',
        '...........oooooooooo...........',
        '.............oaggao.............',
        '.............oabbao.............',
        '.............oarrao.............',
        '.............oabbao.............',
        '.............oooooo.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '.............otuuto.............',
        '..............oooo..............',
        '................................',
        '................................',
    ],
};

/** A view as a 32x32 grid of CSS colours (null = transparent), or null for an unknown name. Pure. */
Bicycle.pixels = (name) => {
    const rows = Bicycle.SHAPES[name];
    return rows ? rows.map(row => Array.from(row, ch => (ch === '.' ? null : Bicycle.PALETTE[ch]))) : null;
};

/** Draw the front and back views into textures, once. */
Bicycle.ensure = (scene) => {
    for (const name of Object.keys(Bicycle.SHAPES)) {
        const key = `bicycle-ride-${name}`;
        if (scene.textures.exists(key)) continue;
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = 64;
        const ctx = canvas.getContext('2d');
        Bicycle.pixels(name).forEach((row, y) => row.forEach((colour, x) => {
            if (!colour) return;
            ctx.fillStyle = colour;
            ctx.fillRect(x * 2, y * 2, 2, 2);
        }));
        scene.textures.addCanvas(key, canvas);
    }
};

if (typeof window !== 'undefined') window.Bicycle = Bicycle;
