/**
 * TrainTravel — the trains themselves.
 *
 * Every station room (config `stations`) has a train parked at its platform.
 * go(from, to) plays the ride: the player boards (disappears), the train
 * pulls out, then a riding cutscene — the car rumbling along with the player
 * visible in a window and motion streaks flying past — then the destination
 * station is revealed as its train pulls in and the player steps off.
 * Input is locked for the duration (InputHandler checks `riding`).
 */
class TrainTravel {
    constructor(scene) {
        this.scene = scene;
        this.riding = false;
        this.sprite = null;   // one train image, re-dressed per ride
        this.livery = null;   // set when entering a station, persists until
                              // the player leaves the station system — so the
                              // train you board is the train you arrive in
        this.lastRide = null; // { from, to } station keys of the last ride taken
        this.picture = null;  // the riding picture while it is up (Cutscene.cabin)
    }

    /**
     * The station the player last arrived at `roomKey` from, or null if they
     * did not get here by train this session. The departures board starts on
     * it, so the way back is one press.
     */
    cameFrom(roomKey) {
        return this.lastRide && this.lastRide.to === roomKey ? this.lastRide.from : null;
    }

    /**
     * The train parked at a station: the one you rode in on if you are still
     * in the station system, otherwise the station's own (config
     * `stations.<key>.train`).
     */
    static liveryFor(station, riding) {
        return riding || station.train;
    }

    /**
     * The column the player steps off at: the door he boarded by, counted
     * along the train (first door -> first door), not the same X - a large
     * station parks its train further along the platform than a small one
     * (config `stations.<key>.board`, issue #206), and the same X there is a
     * window or bare track. A boarding X that is no door of `from` (never the
     * case in play) takes the nearest one.
     */
    static exitDoor(from, to, enterX) {
        const doors = (st) => ((st && st.board) || []).map(([x]) => x);
        const out = doors(to), into = doors(from);
        if (!out.length) return enterX;
        let i = into.indexOf(enterX);
        if (i < 0) i = into.reduce((best, x, j) => (Math.abs(x - enterX) < Math.abs(into[best] - enterX) ? j : best), 0);
        return out[Math.min(Math.max(i, 0), out.length - 1)];
    }

    stationOf(roomKey) {
        return (this.scene.config.stations || {})[roomKey] || null;
    }

    parkedX(st) { return TrainTravel.parkedLeft(st, this.livery, this.scene.GRID_SIZE); }

    static parkedLeft(st, livery, gs) {
        const left = st.trainCell[0] * gs;
        const doors = TrainTravel.DOORS[livery];
        const cells = st.board || [];
        if (!doors || !cells.length) return left;
        const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
        return Math.round(mean(cells.map(([x]) => x * gs + gs / 2)) - mean(doors));
    }

    /** +1 when the destination town lies east of the departure town, else -1
     *  (world geometry from the map metadata) — trains move the way they're
     *  actually going. */
    dirTo(fromSt, toSt) {
        const meta = this.scene.cache.json.get('worldMap');
        const cx = (town) => {
            const r = meta && meta.rooms && meta.rooms[town];
            return r ? r.x + r.w / 2 : 0;
        };
        return cx(toSt.town) >= cx(fromSt.town) ? 1 : -1;
    }
    parkedY(st) {
        // feet on the platform-edge row: bottom of the sprite sits at trainCell[1]*GS
        const tex = this.scene.textures.get(this.livery).getSourceImage();
        return st.trainCell[1] * this.scene.GRID_SIZE - tex.height;
    }

    /** Park (or hide) the train for the room we just switched into. */
    onRoomChange(roomKey) {
        const st = this.stationOf(roomKey);
        if (!st) {
            this.livery = null;   // left the station system
            if (this.sprite) this.sprite.setVisible(false);
            return;
        }
        this.livery = TrainTravel.liveryFor(st, this.livery);
        if (!this.sprite) {
            this.sprite = this.scene.add.image(0, 0, this.livery);
            this.sprite.setOrigin(0, 0);
        }
        this.sprite.setTexture(this.livery);
        this.sprite.setPosition(this.parkedX(st), this.parkedY(st));
        this.sprite.setDepth(48);   // over the tracks, under the platform players
        this.sprite.setVisible(true);
    }

    /** Interior art that matches the livery you're riding. */
    interiorKeyFor(trainKey) {
        return trainKey === 'train-green' ? 'train-interior-wood' : 'train-interior-metro';
    }

    /** The riding cutscene: the inside of the car (GuttyKreum Train Interiors),
     *  the player riding in the aisle, scenery streaking past the windows. */
    buildCutscene(trainKey, dir) {
        const scene = this.scene;
        // the car interior, matched to the livery, at 2x. That keeps it in
        // proportion with the world: the exterior train's doors render ~108px
        // tall, and the interior's doors at 2x are ~112px — so the character
        // (unchanged size) reads as person-height inside the car instead of
        // ankle-height under 4x furniture. The car is wider than the screen,
        // so we frame the middle of it against the dark surround. On a phone
        // the world is zoomed in; the car is magnified to match.
        const cab = Cutscene.cabin(scene, this.interiorKeyFor(trainKey));
        Cutscene.seat(scene, cab, TrainTravel.SEAT_LINE, TrainTravel.SWAY);
        this._cutTweens = cab.tweens;
        const { c, W, k } = cab, carTop = cab.top, carH = cab.height;

        // scenery whipping past the windows (the top band of the car)
        const bandTop = carTop + carH * 0.03, bandH = carH * 0.10;
        for (let i = 0; i < 6; i++) {
            const y = bandTop + (i / 5) * bandH;
            const streak = scene.add.rectangle(0, y, 120 * k, 3 * k, 0xcfe4ff, 0.45).setOrigin(0, 0.5);
            const off = 140 * k;
            streak.setX(dir > 0 ? -off : W + off);
            c.add(streak);
            this._cutTweens.push(scene.tweens.add({
                targets: streak, x: dir > 0 ? W + off : -off,
                duration: 260 + (i % 3) * 110, repeat: -1, delay: i * 70,
                onRepeat: () => streak.setX(dir > 0 ? -off : W + off),
            }));
        }

        this.picture = cab;   // what is on screen, for whoever measures it
        Cutscene.show(scene, c);
        return c;
    }

    destroyCutscene(c) {
        (this._cutTweens || []).forEach(t => t.stop());
        this._cutTweens = [];
        this.picture = null;
        c.destroy(true);
    }

    /** The player steps off the train once it has stopped: appear on the train's
     *  bottom row — in the same doorway he boarded from (enterX) — facing down so
     *  we see his face, then take a single step down onto the platform, as if
     *  stepping off. Rendered above the train (depth) so he's visible standing in
     *  the door; the depth sort is suspended while `riding` so it doesn't sink him
     *  behind the train. A plain tween (not grid movement) so the boarding trigger
     *  can't re-fire; the looping walk animation reads as walking. */
    stepOff(to, enterX) {
        const scene = this.scene, player = scene.player, GS = scene.GRID_SIZE;
        const onTrainY = to.trainCell[1] - 1;   // the train's bottom row (the doorway)
        const platformY = to.trainCell[1];      // one step down, onto the platform
        player.gridX = enterX; player.gridY = onTrainY;
        player.sprite.setPosition(enterX * GS + GS / 2, onTrainY * GS + GS / 2);
        player.sprite.setDepth(60);            // over the train (depth 48) — in the door
        player.updateDirectionSprite(0, 1);    // face down before he's revealed
        player.playWalkAnim();                 // the step-off reads as walking
        player.sprite.setVisible(true);
        if (player.nameLabel) player.nameLabel.setVisible(true);
        scene.tweens.add({
            targets: player.sprite,
            y: platformY * GS + GS / 2,
            duration: scene.MOVE_DURATION,
            ease: 'Linear',
            onComplete: () => {
                player.gridX = enterX; player.gridY = platformY;
                player.setIdleFrame();
                this.riding = false;   // depth sort resumes now he's off the train
                scene.roomManager.isTransitioning = false;
            },
        });
    }

    /** The ride. */
    go(fromKey, toKey) {
        if (this.riding) return;
        const scene = this.scene, cam = scene.cameras.main, W = cam.width, H = cam.height;
        const from = this.stationOf(fromKey), to = this.stationOf(toKey);
        if (!from || !to) return;
        this.riding = true;
        this.lastRide = { from: fromKey, to: toKey };
        scene.roomManager.isTransitioning = true;

        const player = scene.player;
        const setPlayerVisible = (v) => {
            player.sprite.setVisible(v);
            if (player.nameLabel) player.nameLabel.setVisible(v);
        };

        // the door the player boarded from — he steps back out of the same one
        // (the same door of the train: its column at the destination)
        const enterX = TrainTravel.exitDoor(from, to, player.getGridPosition().x);
        // face down now (while hidden), so he faces the camera both in the ride
        // cutscene window and when he steps off — not moon-walking on his back
        player.updateDirectionSprite(0, 1);

        // board: the player steps out of sight, the train pulls away toward the
        // destination (east -> right, west -> left)
        const dir = this.dirTo(from, to);
        const offset = dir * (W + this.sprite.width);
        setPlayerVisible(false);

        // A full-screen black curtain we fade by hand. The camera's own fade is
        // NOT used for the ride, so the room can be swapped invisibly underneath
        // and the train never flashes onto either platform. Sits just below the
        // cutscene (depth 3000).
        const curtain = scene.add.rectangle(0, 0, W, H, 0x000000)
            .setOrigin(0, 0).setScrollFactor(0).setDepth(2999).setAlpha(0);

        // PHASE 1 — depart: the train pulls out of the platform...
        scene.tweens.add({
            targets: this.sprite, x: this.sprite.x + offset,
            duration: 1100, ease: 'Cubic.easeIn',
        });
        // ...and the screen fades to black over the tail of that pull-out, so
        // there's no empty-platform beat and no hard cut into the cutscene.
        scene.tweens.add({
            targets: curtain, alpha: 1, duration: 550, delay: 550,
            onComplete: () => {
                // Swap to the destination room under the black curtain (its own
                // camera fade is skipped). onRoomChange parks the dest train at
                // the platform; move it off-screen immediately so it's not in
                // frame when the curtain lifts — it arrives by pulling in.
                scene.roomManager.switchRoomInstant(toKey, enterX, to.trainCell[1]);
                setPlayerVisible(false);              // stay aboard until we arrive
                this.sprite.setX(this.parkedX(to) - offset);   // waiting off-screen
                this.sprite.setVisible(true);

                // PHASE 2 — the riding cutscene, fading up over the black curtain.
                const cut = this.buildCutscene(this.livery, dir);

                scene.time.delayedCall(1800, () => {
                    // PHASE 3 — fade the cutscene back to black (curtain still
                    // solid behind it).
                    scene.tweens.add({
                        targets: cut, alpha: 0, duration: 350,
                        onComplete: () => {
                            this.destroyCutscene(cut);
                            // PHASE 4 — lift the curtain onto the dest interior
                            // (the train is still off-screen, not yet in frame).
                            scene.tweens.add({
                                targets: curtain, alpha: 0, duration: 300,
                                onComplete: () => {
                                    curtain.destroy();
                                    // PHASE 5 — the train pulls in, still moving
                                    // the same way, and stops at the platform.
                                    scene.tweens.add({
                                        targets: this.sprite, x: this.parkedX(to),
                                        duration: 1100, ease: 'Cubic.easeOut',
                                        // PHASE 6 — the player steps off the train.
                                        onComplete: () => this.stepOff(to, enterX),
                                    });
                                },
                            });
                        },
                    });
                });
            },
        });
    }
}
TrainTravel.DOORS = { 'train-green': [92, 532], 'train-orange': [116, 556] };   // door centres, px from the sprite's left
TrainTravel.DOOR_WIDTH = 56;
TrainTravel.SEAT_LINE = 0.52;              // the bench line, as a share of the car's height
TrainTravel.SWAY = { px: 3, ms: 130 };     // the rumble of the whole car: px at k = 1, each way
