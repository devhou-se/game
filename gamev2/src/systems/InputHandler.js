/**
 * InputHandler - Centralizes all keyboard input processing
 */
class InputHandler {
    /**
     * @param {GameScene} scene - The parent game scene
     */
    constructor(scene) {
        this.scene = scene;
        // this frame's input went to walking: nothing else owned it (DebugManager.free)
        this.free = false;

        // Track key states for press detection
        this.lastKeyState = {
            up: false,
            down: false,
            esc: false,
            enter: false,
            space: false,
            left: false,    // left / right on a menu's slider row (#579)
            right: false,
            side: false     // left or right, on a paged achievements overlay (the Stamp Card)
        };

        // Keys that went down since the last frame (see held())
        this.tapped = new Set();

        // Keyboard keys (initialized in setupKeys)
        this.cursors = null;
        this.shiftKey = null;
        this.escKey = null;
        this.enterKey = null;
        this.spaceKey = null;
        this.wKey = null;
        this.aKey = null;
        this.sKey = null;
        this.dKey = null;
    }

    /**
     * Set up keyboard input bindings.
     * The whole game runs on WASD/arrows + SPACE/ENTER + SHIFT, with ESC as
     * the one system key (menu / close). No other bindings.
     */
    setupKeys() {
        this.cursors = this.scene.input.keyboard.createCursorKeys();
        this.shiftKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.SHIFT);
        this.escKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.ESC);
        this.enterKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.ENTER);
        this.spaceKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.SPACE);

        // WASD keys
        this.wKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.W);
        this.aKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.A);
        this.sKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.S);
        this.dKey = this.scene.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.D);

        // Latch each keydown until the next frame has read it (see held())
        const c = this.cursors;
        for (const key of [c.up, c.down, c.left, c.right, this.escKey, this.enterKey, this.spaceKey,
            this.wKey, this.aKey, this.sKey, this.dKey]) {
            key.on('down', () => this.tapped.add(key));
        }
    }

    /**
     * Main input update - called every frame. Whatever was tapped since the
     * last frame has been seen by now, so the latches are dropped.
     */
    handleInput() {
        this.free = false;
        this.routeInput();
        // was SPACE / ENTER down this frame? (a press is fresh only if it was not: freshAction)
        this.actionDown = !!((this.spaceKey && this.spaceKey.isDown) || (this.enterKey && this.enterKey.isDown));
        this.tapped.clear();
    }

    /**
     * A SPACE / ENTER held now (`held`) is a new press only when it was not down on the frame before
     * (`wasDown`): a key still held from the overlay, dialogue or menu that just closed is not (#220).
     */
    static freshAction(held, wasDown) {
        return !!held && !wasDown;
    }

    /**
     * Is the key down, or was it tapped since the last frame? Keys are polled
     * once a frame; a keydown and keyup that both land between two frames
     * leave isDown false, so the keydown is latched until it has been read.
     * lastKeyState remembers isDown alone: a latched tap is already up again,
     * and the next tap is a new press.
     */
    held(key) {
        return key.isDown || this.tapped.has(key);
    }

    /**
     * An overlay is opening: forget every press its keys are still holding,
     * so that none of them acts inside it. Phaser raises a key's JustDown
     * once per press and keeps it until someone reads it, and nobody reads a
     * direction key while it walks the player or steps through the menu - so
     * the W held to walk up to the departures board, or the S that stepped
     * down the menu to "Character", moved the selection a row as the list
     * opened (issue #220). Reading every key here clears that: a key still
     * held does nothing until it is released and pressed again. `keys` is the
     * overlay's addKeys map; `justDown` is Phaser's (passed in by the tests).
     */
    static swallow(keys, justDown = Phaser.Input.Keyboard.JustDown) {
        for (const key of Object.values(keys)) justDown(key);
    }

    /**
     * Was any of `keys` pressed since the last frame? For a screen that is
     * asked every frame and that one press of any of its keys ends: the
     * title, a flight, a ride with a view. Phaser's JustDown alone misses a
     * quick tap: a keyup takes it back (Key.onUp), so a keydown and keyup
     * that both land between two frames were never seen, and an instant SPACE
     * did not skip the ride (issue #253). The keydown latch held() reads
     * answers for those: Phaser hands out one Key per key code, so a
     * screen's own addKeys are the keys setupKeys latched. Every key's
     * JustDown is still read, so none is left raised for the overlay that
     * opens next. `keys` is the screen's addKeys map; `justDown` is Phaser's
     * (passed in by the tests).
     */
    pressed(keys, justDown = Phaser.Input.Keyboard.JustDown) {
        let any = false;
        for (const key of Object.values(keys)) {
            if (justDown(key) || this.tapped.has(key)) any = true;
        }
        return any;
    }

    /**
     * swallow() for a screen that reads its keys with pressed(): the press
     * its keys are still holding is forgotten, and so is a tap latched for
     * this frame, so that neither acts in it.
     */
    forget(keys, justDown = Phaser.Input.Keyboard.JustDown) {
        InputHandler.swallow(keys, justDown);
        for (const key of Object.values(keys)) this.tapped.delete(key);
    }

    /**
     * Hand this frame's input to whoever owns it
     */
    routeInput() {
        // Priority 0: the title screen owns all input until it is dismissed
        // (sync the keys that dismiss it, so the same press doesn't also pop
        // the menu or activate something on the very next frame)
        if (this.scene.titleScreen && this.scene.titleScreen.isVisible()) {
            this.scene.titleScreen.handleInput();
            this.lastKeyState.esc = this.escKey.isDown;
            this.lastKeyState.space = this.spaceKey.isDown || this.enterKey.isDown;
            this.lastKeyState.enter = this.enterKey.isDown;
            return;
        }

        // Priority 0: no input at all while riding the train
        if (this.scene.trainTravel && this.scene.trainTravel.riding) return;

        // Priority 0: a flight takes no input but its own skip (the keys that
        // skip it are synced, so the press does nothing else on landing)
        if (this.scene.airTravel && this.scene.airTravel.flying) {
            this.scene.airTravel.handleInput();
            this.lastKeyState.esc = this.escKey.isDown;
            this.lastKeyState.space = this.spaceKey.isDown || this.enterKey.isDown;
            this.lastKeyState.enter = this.enterKey.isDown;
            return;
        }

        // Priority 0: and so does a ride with a view (the lift up Fukuoka Tower, a turn on Osaka's wheel)
        if (this.scene.viewRide && this.scene.viewRide.riding) {
            this.scene.viewRide.handleInput();
            this.lastKeyState.esc = this.escKey.isDown;
            this.lastKeyState.space = this.spaceKey.isDown || this.enterKey.isDown;
            this.lastKeyState.enter = this.enterKey.isDown;
            return;
        }

        // Priority 1: Dialogue input
        if (this.scene.dialogueManager.isVisible()) {
            this.handleDialogueInput();
            return;
        }

        // Priority 2: Credits input
        if (this.scene.creditsVisible) {
            this.handleCreditsInput();
            return;
        }

        // Priority 2b: Achievements overlay — ESC closes it (not the menu); on one with pages (the Stamp
        // Card and its stamp book, #561) left / right turns them
        if (this.scene.achievementsVisible) {
            const escPressed = this.held(this.escKey) && !this.lastKeyState.esc;
            if (escPressed && this.scene.achievementsCloseCallback) this.scene.achievementsCloseCallback();
            else if (this.scene.achievementsTurnCallback) {
                const side = this.held(this.cursors.left) || this.held(this.aKey) || this.held(this.cursors.right) || this.held(this.dKey);
                if (side && !this.lastKeyState.side) this.scene.achievementsTurnCallback();
            }
            this.lastKeyState.side = this.cursors.left.isDown || this.aKey.isDown || this.cursors.right.isDown || this.dKey.isDown;
            this.lastKeyState.esc = this.escKey.isDown;
            // a list longer than the panel scrolls (#542): up / down a row
            const up = this.held(this.cursors.up) || this.held(this.wKey), down = this.held(this.cursors.down) || this.held(this.sKey);
            if (this.scene.achievementsScroll) {
                if (up && !this.lastKeyState.up) this.scene.achievementsScroll(-1);
                if (down && !this.lastKeyState.down) this.scene.achievementsScroll(1);
            }
            this.lastKeyState.up = up;
            this.lastKeyState.down = down;
            return;
        }

        // Priority 2b2: Map overlay — ESC closes it (not the menu)
        if (this.scene.mapVisible) {
            const escPressed = this.held(this.escKey) && !this.lastKeyState.esc;
            if (escPressed && this.scene.mapCloseCallback) this.scene.mapCloseCallback();
            this.lastKeyState.esc = this.escKey.isDown;
            return;
        }

        // Priorities 2b3-2c: one overlay at a time owns all input while open.
        // Each branch also syncs lastKeyState.esc — the ESC that closed the
        // overlay must not read as a fresh press and pop the main menu open
        // on the very next frame.
        const overlays = [
            this.scene.intro && this.scene.intro.isVisible() && this.scene.intro,
            this.scene.stationPicker && this.scene.stationPicker.isVisible() && this.scene.stationPicker,
            this.scene.shop && this.scene.shop.isVisible() && this.scene.shop,
            this.scene.characterSelect && this.scene.characterSelect.isVisible() && this.scene.characterSelect,
            this.scene.characterCreator && this.scene.characterCreator.isVisible() && this.scene.characterCreator,
            this.scene.fishing && this.scene.fishing.isActive() && this.scene.fishing,
            this.scene.drinkingGame && this.scene.drinkingGame.isActive() && this.scene.drinkingGame,
            this.scene.career && this.scene.career.isActive() && this.scene.career,
            this.scene.datePicker && this.scene.datePicker.isVisible() && this.scene.datePicker,
            // an online screen (#561: Players), or nothing
            OnlineSeam.call('overlay'),
        ];
        const overlay = overlays.find(Boolean);
        if (overlay) {
            overlay.handleInput();
            this.lastKeyState.esc = this.escKey.isDown;
            return;
        }

        // Priority 3: Menu toggle
        this.handleMenuToggle();

        // Priority 4: Menu navigation
        if (this.scene.menuManager.isVisible()) {
            this.handleMenuInput();
            return;
        }

        // Priority 4.4: a bowl being slurped at the counter (Slurp) - the direction
        // keys do nothing until it is eaten; their states synced as the tram's are
        if (this.scene.slurp && this.scene.slurp.active) {
            this.lastKeyState.up = this.cursors.up.isDown || this.wKey.isDown;
            this.lastKeyState.down = this.cursors.down.isDown || this.sKey.isDown;
            return;
        }

        // Priority 4.5: on a streetcar the direction keys do not walk; up / down
        // at a stop gets off (TramRide). The two key states are synced as
        // handlePlayerMovement does, so an up or down held on the tram does not
        // move the menu's selection when ESC opens it.
        const tramRide = this.scene.tramRide;
        if (tramRide && tramRide.riding) {
            tramRide.handleInput(this.heading(true));
            this.lastKeyState.up = this.cursors.up.isDown || this.wKey.isDown;
            this.lastKeyState.down = this.cursors.down.isDown || this.sKey.isDown;
            return;
        }

        // Priority 5: Player movement (nothing else owned this frame's input:
        // debug mode may move the player or edit the wallet now)
        this.free = true;
        // a fresh SPACE / ENTER (touch A) does nothing in the open world offline; online it opens the
        // emote wheel (#561), and the player does not move this frame
        const action = this.held(this.spaceKey) || this.held(this.enterKey);
        if (InputHandler.freshAction(action, this.actionDown) && OnlineSeam.call('action', this.scene)) return;
        this.handlePlayerMovement();
    }

    /**
     * Handle input when dialogue is visible
     */
    handleDialogueInput() {
        const spacePressed = this.held(this.spaceKey) && !this.lastKeyState.space;
        const enterPressed = this.held(this.enterKey) && !this.lastKeyState.enter;
        const escPressed = this.held(this.escKey) && !this.lastKeyState.esc;

        // ESC to close dialogue
        if (escPressed) {
            this.scene.dialogueManager.close();
        }
        // Space or Enter to advance dialogue
        else if (spacePressed || enterPressed) {
            this.scene.dialogueManager.advance();
        }

        this.lastKeyState.space = this.spaceKey.isDown;
        this.lastKeyState.enter = this.enterKey.isDown;
        this.lastKeyState.esc = this.escKey.isDown;
    }

    /**
     * Handle input when credits are visible
     */
    handleCreditsInput() {
        const escPressed = this.held(this.escKey) && !this.lastKeyState.esc;
        if (escPressed && this.scene.creditsCloseCallback) {
            this.scene.creditsCloseCallback();
        }
        this.lastKeyState.esc = this.escKey.isDown;
    }

    /**
     * Handle ESC key for menu toggle
     */
    handleMenuToggle() {
        if (this.held(this.escKey) && !this.lastKeyState.esc) {
            this.scene.menuManager.toggle();
        }
        this.lastKeyState.esc = this.escKey.isDown;
    }

    /**
     * Handle menu navigation input
     */
    handleMenuInput() {
        const upHeld = this.held(this.wKey) || this.held(this.cursors.up);
        const downHeld = this.held(this.sKey) || this.held(this.cursors.down);
        const confirmHeld = this.held(this.spaceKey) || this.held(this.enterKey);

        // W / up - previous option
        if (upHeld && !this.lastKeyState.up) {
            this.scene.menuManager.selectPrevious();
        }

        // S / down - next option
        if (downHeld && !this.lastKeyState.down) {
            this.scene.menuManager.selectNext();
        }

        // A / left and D / right - a slider row's level down / up (other rows ignore them)
        const leftHeld = this.held(this.aKey) || this.held(this.cursors.left);
        const rightHeld = this.held(this.dKey) || this.held(this.cursors.right);
        if (leftHeld && !this.lastKeyState.left) this.scene.menuManager.adjust(-1);
        if (rightHeld && !this.lastKeyState.right) this.scene.menuManager.adjust(1);

        // SPACE / ENTER - activate selected option
        if (confirmHeld && !this.lastKeyState.space) {
            this.scene.menuManager.activate();
        }

        // Update key states for menu navigation
        this.lastKeyState.up = this.wKey.isDown || this.cursors.up.isDown;
        this.lastKeyState.down = this.sKey.isDown || this.cursors.down.isDown;
        this.lastKeyState.left = this.aKey.isDown || this.cursors.left.isDown;
        this.lastKeyState.right = this.dKey.isDown || this.cursors.right.isDown;
        this.lastKeyState.space = this.spaceKey.isDown || this.enterKey.isDown;
    }

    /**
     * The direction held down right now, { x, y } with -1 / 0 / 1 each, from
     * the arrows, WASD and the touch pad - whoever owns the input this frame.
     * It moves nobody: it is for a rule that must know a key was never let go
     * while an overlay was open (ShrineVisit.hold). `latched` also counts a key
     * tapped since the last frame (held()), for a rule that acts on the press:
     * a tap that goes down and up between two frames must still get a rider
     * off the tram (TramRide.handleInput).
     */
    heading(latched = false) {
        const t = (this.scene.touchControls && this.scene.touchControls.enabled)
            ? this.scene.touchControls.state : null;
        const down = (key) => (latched ? this.held(key) : key.isDown);
        return InputHandler.headingOf({
            left: down(this.cursors.left) || down(this.aKey) || !!(t && t.left),
            right: down(this.cursors.right) || down(this.dKey) || !!(t && t.right),
            up: down(this.cursors.up) || down(this.wKey) || !!(t && t.up),
            down: down(this.cursors.down) || down(this.sKey) || !!(t && t.down),
        });
    }

    /** { x, y } of four held flags, as handlePlayerMovement adds them up: opposite keys cancel. */
    static headingOf(held) {
        return { x: (held.right ? 1 : 0) - (held.left ? 1 : 0), y: (held.down ? 1 : 0) - (held.up ? 1 : 0) };
    }

    /**
     * Handle player movement input
     */
    handlePlayerMovement() {
        // If currently moving or transitioning, don't accept input
        if (this.scene.player.isMoving || this.scene.roomManager.isTransitioning) {
            return;
        }

        // On-screen touch d-pad state (empty object on non-touch devices), so a
        // held d-pad direction reads exactly like a held arrow/WASD key.
        const t = (this.scene.touchControls && this.scene.touchControls.enabled)
            ? this.scene.touchControls.state : null;

        const leftHeld  = this.held(this.cursors.left)  || this.held(this.aKey) || (t && t.left);
        const rightHeld = this.held(this.cursors.right) || this.held(this.dKey) || (t && t.right);
        const upHeld    = this.held(this.cursors.up)    || this.held(this.wKey) || (t && t.up);
        const downHeld  = this.held(this.cursors.down)  || this.held(this.sKey) || (t && t.down);

        // Check if any directional input is currently held (arrows, WASD, or touch)
        const anyKeyHeld = leftHeld || rightHeld || upHeld || downHeld;

        // Update last key states
        this.lastKeyState.up = this.cursors.up.isDown || this.wKey.isDown;
        this.lastKeyState.down = this.cursors.down.isDown || this.sKey.isDown;

        // If any directional input is held, move based on ALL currently held dirs
        if (anyKeyHeld) {
            let moveX = 0;
            let moveY = 0;

            if (leftHeld)  moveX -= 1;
            if (rightHeld) moveX += 1;
            if (upHeld)    moveY -= 1;
            if (downHeld)  moveY += 1;

            // sprint is x2 — a little more when well fed, nothing at all when
            // peckish (issue #209); walking speed never changes
            const shop = this.scene.shop;
            const sprinting = this.shiftKey.isDown || (t && t.sprint);
            let speedMultiplier = !sprinting ? 1 : (shop ? shop.sprintMultiplier() : Energy.SPRINT);
            if (sprinting && shop) shop.sprintHeld();   // on an empty meter it says why nothing happens

            // Drink effects (issue #12): temporary speed boost, and the
            // vodka-redbull chance of stepping somewhere you didn't ask to
            const fx = this.scene.shop ? this.scene.shop.movementModifier() : null;
            if (fx) {
                speedMultiplier *= fx.speed;
                if (fx.scramble && Math.random() < fx.scramble) {
                    const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
                    [moveX, moveY] = dirs[Math.floor(Math.random() * dirs.length)];
                }
            }

            if (moveX !== 0 || moveY !== 0) {
                this.scene.player.startMovement(moveX, moveY, speedMultiplier);
                // a cell actually walked (not a bump) costs a little energy
                if (shop && this.scene.player.isMoving) shop.walked();
            }
        }
    }
}
