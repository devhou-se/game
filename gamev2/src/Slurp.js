/**
 * Slurp - a bowl of ramen eaten at the counter (issue #445).
 *
 * An order of a bowl (an item with `slurp: true`, Shop.slurps) closes the
 * list and plays this once, about 2.7 s, on the counter's stool. Money,
 * energy, the effect, the toast and the save were all done by Shop.use at the
 * order; this is only the picture, with no frame of anybody drawn:
 *
 *   bowl     `slurp-bowl-<n>`, full to empty, stands on the counter where the
 *            seat's `pose.eat.bowl` says (src/utils/Seats.js), half a depth
 *            step under the player, so over the counter;
 *   noodles  `slurp-noodles-<n>` hang from the bowl toward the eater and are
 *            drawn under them: seen from behind, the head hides their end;
 *   fx       `slurp-fx-<n>` - steam, the lifted noodles, flecks, a sparkle -
 *            over the player, beside and above the bowl only;
 *   lean     the player keeps the back idle frame and leans toward the bowl,
 *            dipping with each pull: `scene.seating.lean`, which Seating adds
 *            to the seat's lift.
 *
 * The timeline is one table, Slurp.STEPS. Ordered standing at a stall or a
 * yatai, the player slides onto its stool first (Character.slideTo). While it
 * plays the direction keys do nothing (InputHandler); a room or cell change
 * ends it. Afterwards the player is on the stool in its ordinary pose.
 */
class Slurp {
    constructor(scene) {
        this.scene = scene;
        this.active = false;
        this.images = null;     // { bowl, noodles, fx }, made on first use
    }

    /**
     * Begin the sequence for a bowl ordered at the furniture on cell `at`
     * (null: the cell is not known). False, and nothing done, when it cannot
     * play: already playing, the player moving, or no seat to eat it on.
     */
    start(at) {
        const scene = this.scene, player = scene.player, rm = scene.roomManager;
        if (this.active || !player || player.isMoving) return false;
        const seat = rm.mealSeat({ x: player.gridX, y: player.gridY }, at || null);
        if (!seat) return false;
        this.room = rm.currentRoom;
        this.seat = { x: seat.x, y: seat.y };
        this.ms = 0;
        this.leanNow = 0;
        this.active = true;
        if (seat.x !== player.gridX || seat.y !== player.gridY) player.slideTo(seat.x, seat.y);
        else this.faceCounter();
        return true;
    }

    /** Turn the player to the counter, north, as Seating.settle turns one to a seat. */
    faceCounter() {
        const player = this.scene.player;
        if (player.facingX === 0 && player.facingY === -1) return;
        player.facingX = 0;
        player.facingY = -1;
        player.updateDirectionSprite(0, -1);
        player.setIdleFrame();
    }

    /** Every frame, after Seating: `delta` ms have passed. */
    update(delta) {
        if (!this.active) return;
        const scene = this.scene, player = scene.player, rm = scene.roomManager;
        if (player.isMoving) return;        // the slide onto the stool
        const seat = rm.currentRoom === this.room && player.gridX === this.seat.x && player.gridY === this.seat.y
            ? rm.seatAt(this.seat.x, this.seat.y) : null;
        const eat = seat && seat.pose && seat.pose.eat;
        if (!eat) return this.stop();
        this.faceCounter();
        this.ms += delta || 0;
        const step = Slurp.at(this.ms);
        if (!step) return this.stop();

        const target = step.lean * eat.lean, most = Math.abs(eat.lean) * (delta || 0) / Slurp.LEAN_MS;
        this.leanNow += Math.max(-most, Math.min(most, target - this.leanNow));
        scene.seating.lean = Math.round(this.leanNow) - (step.dip || 0);

        const GS = scene.GRID_SIZE, X = (this.seat.x + 0.5) * GS, Y = this.seat.y * GS + eat.bowl;
        const d = player.sprite.depth, im = this.ensure();
        Slurp.place(im.bowl, `slurp-bowl-${step.bowl}`, X, Y, d - rm.yDepth(0.5));
        Slurp.place(im.noodles, step.noodles == null ? null : `slurp-noodles-${step.noodles}`, X, Y + Slurp.NOODLES_DY, d - rm.yDepth(0.25));
        Slurp.place(im.fx, step.fx == null ? null : `slurp-fx-${step.fx}`, X, Y, d + rm.yDepth(0.5));
    }

    /** The three images, made once and kept, as Seating's covers are. */
    ensure() {
        if (!this.images) {
            const add = (key, oy) => this.scene.add.image(0, 0, key).setOrigin(0.5, oy).setVisible(false);
            this.images = { bowl: add('slurp-bowl-0', 1), noodles: add('slurp-noodles-0', 0), fx: add('slurp-fx-0', 1) };
        }
        return this.images;
    }

    /** End it: nothing drawn, the player's ordinary pose. */
    stop() {
        if (this.images) for (const im of Object.values(this.images)) im.setVisible(false);
        this.scene.seating.lean = 0;
        this.active = false;
    }
}

/**
 * The timeline, one row a step: `ms` long, `bowl` the bowl's frame (0 full ..
 * 3 empty), `noodles` and `fx` a frame or absent, `lean` the share of the
 * seat's `eat.lean`, `dip` px more toward the bowl.
 */
Slurp.STEPS = (() => {
    const steps = [
        { ms: 300, bowl: 0, fx: 0, lean: 0 },                       // served
        { ms: 200, bowl: 0, fx: 1, lean: 1 },                       // leans in
    ];
    for (let i = 0; i < 3; i++) {                                   // three slurps, the bowl going down
        steps.push({ ms: 140, bowl: i, fx: 2, lean: 1 },            // ...the noodles lifted
            { ms: 130, bowl: i, noodles: 0, fx: 3, lean: 1, dip: 2 },   // ...pulled in
            { ms: 130, bowl: i, noodles: 1, fx: 4, lean: 1, dip: 3 });
    }
    for (const [fx, dip] of [[3, 3], [4, 1], [3, 3], [4, 1]]) steps.push({ ms: 90, bowl: 2, fx, lean: 1, dip });   // devoured
    steps.push({ ms: 450, bowl: 3, fx: 5, lean: 0 },                // sits back
        { ms: 200, bowl: 3, lean: 0 });                             // done
    return steps;
})();
Slurp.TOTAL = Slurp.STEPS.reduce((sum, s) => sum + s.ms, 0);
Slurp.LEAN_MS = 120;        // the lean moves to its target over this
Slurp.NOODLES_DY = -6;      // the noodles start this far above the bowl's foot

/** The step at `ms` into the sequence, or null at or past its end. */
Slurp.at = (ms) => {
    let end = 0;
    for (const step of Slurp.STEPS) {
        end += step.ms;
        if (ms < end) return step;
    }
    return null;
};

/** Show `image` as texture `key` at (x, y), depth `depth`; a null key hides it. */
Slurp.place = (image, key, x, y, depth) => {
    if (!key) return image.setVisible(false);
    if (image.texture.key !== key) image.setTexture(key);
    image.setPosition(x, y).setDepth(depth).setVisible(true);
};

if (typeof window !== 'undefined') window.Slurp = Slurp;
