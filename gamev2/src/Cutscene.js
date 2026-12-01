/**
 * Cutscene — the shared blocks of the riding pictures (issue #435).
 *
 * The train ride (TrainTravel.buildCutscene) and the flight
 * (AirTravel.buildCutscene) are built from the same pieces: the stage (a
 * container over the view with its dark surround), the cabin picture at 2k
 * on whole canvas px, the player seated in it, the sway, and the fade-in.
 * The lift and the wheel (ViewRide) take only the stage.
 *
 * The stage tells UIScale it is a backdrop exactly the size of the view. A
 * container's bounds are its children's, and a ride's run off the view (a
 * car wider than the screen, streaks flying past it) and change as they
 * move; UIScale stretches a view-covering overlay back to the view, so
 * without the rule it squeezed the train's car by a new factor every frame.
 *
 * Static functions only, no top-level use of Phaser:
 * tools/tests/cutscenes.test.js loads this file without one.
 */
class Cutscene {
    /**
     * How much a cabin picture is magnified: as much as the world is
     * (UIScale's worldZoom — 1 on a desktop, up to 2 on a phone), so the car
     * stays in proportion with the platform you boarded from, but never so
     * much that the car (carH tall as authored) is taller than the view.
     */
    static cabinScale(worldZoom, viewH, carH) {
        return Math.max(1, Math.min(worldZoom || 1, viewH / carH));
    }

    /** Where a cabin picture picW x picH (as saved) goes in a W x H view: at 2k, centred, on whole canvas px. */
    static cabinFrame(worldZoom, W, H, picW, picH) {
        const k = Cutscene.cabinScale(worldZoom, H, picH * 2);
        const width = picW * 2 * k, height = picH * 2 * k;
        return { k, width, height, left: Math.round(W / 2 - width / 2), top: Math.round(H / 2 - height / 2) };
    }

    /** How far down the cabin is, whole canvas px, `value` (0..1) of the way into a sway of `px`. */
    static swayStep(value, px) {
        return Math.round(value * px);
    }

    /** The picture's container and dark surround: to UIScale a backdrop exactly the size of the view. { c, W, H } */
    static stage(scene) {
        const cam = scene.cameras.main, W = cam.width, H = cam.height;
        const c = scene.add.container(0, 0);
        c.setDepth(Cutscene.DEPTH);
        c.setScrollFactor(0);
        // To UIScale the picture is a backdrop exactly the size of the view, whatever runs
        // off its sides: it is drawn 1:1 on the canvas at any overlay zoom, and never squeezed
        // to fit like a dimmer built for another size. Bounds taken from the children are
        // wider than the view and change as they move, so UIScale squeezed the train's car
        // by a new factor every frame (#435)
        c.getBounds = (out) => (out || new Phaser.Geom.Rectangle()).setTo(0, 0, W, H);
        c.add(scene.add.rectangle(0, 0, W, H, Cutscene.SURROUND).setOrigin(0, 0));
        return { c, W, H };
    }

    /** A stage and the cabin picture `key`, measured but not yet added (the plane's sky goes behind it). */
    static cabin(scene, key) {
        const { c, W, H } = Cutscene.stage(scene);
        const picture = scene.add.image(0, 0, key).setOrigin(0, 0);
        const f = Cutscene.cabinFrame(scene.uiScale && scene.uiScale.worldZoom, W, H, picture.width, picture.height);
        picture.setScale(2 * f.k).setPosition(f.left, f.top);
        return Object.assign({ c, W, H, picture, rider: null, seatY: 0, tweens: [] }, f);
    }

    /**
     * Adds the picture, the seated player on `seatLine` (share of the car's height)
     * and the sway ({ px at k = 1, ms, ease }). Returns the rider.
     */
    static seat(scene, cab, seatLine, sway, companions) {
        cab.c.add(cab.picture);
        // the player, riding seated: raised so his lower body lines up with
        // the bench instead of standing in the aisle. Pinned to the
        // front-facing STANDING frame (frame 0 of the 'down' sprite) —
        // the live sprite's texture could be any mid-walk frame.
        const downKey = scene.getDirectionalSpriteKey(scene.player.baseSpriteKey, 'down')
            || scene.player.baseSpriteKey;
        const standKey = scene.textures.exists(`${downKey}_frame_0`) ? `${downKey}_frame_0` : downKey;
        cab.seatY = Math.round(cab.top + cab.height * seatLine);
        const rider = scene.add.image(Math.round(cab.left + cab.width / 2), cab.seatY, standKey)
            .setOrigin(0.5, 1).setScale(Cutscene.RIDER_SCALE * cab.k);
        // legs cropped away below the bench line — reads as sitting on the seat
        rider.setCrop(0, 0, rider.frame.width, rider.frame.height * Cutscene.RIDER_CROP);
        cab.c.add(rider);
        cab.rider = rider;
        // friends riding along (the prologue's flight, #564): `companions` = { sprites, step } seats each
        // sprite base `step` px apart, either side of the player (riderOffsets), on the same bench
        const riders = [rider];
        const others = (companions && companions.sprites) || [];
        Cutscene.riderOffsets(others.length).forEach((n, i) => {
            const key = scene.getDirectionalSpriteKey(`${others[i]}_front`, 'down') || `${others[i]}_front`;
            const frame = scene.textures.exists(`${key}_frame_0`) ? `${key}_frame_0` : key;
            if (!scene.textures.exists(frame)) return;
            const friend = scene.add.image(Math.round(rider.x + n * companions.step), cab.seatY, frame)
                .setOrigin(0.5, 1).setScale(Cutscene.RIDER_SCALE * cab.k);
            friend.setCrop(0, 0, friend.frame.width, friend.frame.height * Cutscene.RIDER_CROP);
            cab.c.add(friend);
            riders.push(friend);
        });
        cab.riders = riders;

        // the sway, in whole px: picture and rider step together, in the same frame
        let last = 0;
        cab.tweens.push(scene.tweens.addCounter({
            from: 0, to: 1, duration: sway.ms, ease: sway.ease || 'Linear', yoyo: true, repeat: -1,
            onUpdate: (tween) => {
                const dy = Cutscene.swayStep(tween.getValue(), sway.px * cab.k);
                if (dy === last) return;
                last = dy;
                cab.picture.y = cab.top + dy;
                for (const r of riders) r.y = cab.seatY + dy;
            },
        }));
        return rider;
    }

    /** Where `n` companions sit, in seats from the player: one to the right, one to the left, then two away, ... */
    static riderOffsets(n) {
        const out = [];
        for (let i = 0; i < n; i++) out.push((i % 2 ? -1 : 1) * (Math.floor(i / 2) + 1));
        return out;
    }

    /** Fade the picture (and `extras`, its overlay texts) in. */
    static show(scene, c, extras = []) {
        c.setAlpha(0);
        scene.tweens.add({ targets: [c].concat(extras), alpha: 1, duration: Cutscene.FADE_IN });
    }
}
Cutscene.DEPTH = 3000;
Cutscene.SURROUND = 0x05060a;
Cutscene.FADE_IN = 220;
Cutscene.RIDER_SCALE = 1.5;    // of k
Cutscene.RIDER_CROP = 0.72;    // of the frame's height kept: legs cut at the cushion

if (typeof window !== 'undefined') window.Cutscene = Cutscene;
