class Character {
    constructor(scene, gridX, gridY, spriteKey, config = {}) {
        this.scene = scene;
        this.gridX = gridX;
        this.gridY = gridY;
        this.gridSize = config.gridSize || 64;
        this.worldSize = config.worldSize || 1024;
        this.moveDuration = config.moveDuration || 200;

        // Movement bounds (default to full world)
        this.minGridX = config.minGridX || 0;
        this.maxGridX = config.maxGridX || (this.worldSize / this.gridSize - 1);
        this.minGridY = config.minGridY || 0;
        this.maxGridY = config.maxGridY || (this.worldSize / this.gridSize - 1);

        // Get sprite configuration (scale, anchor, animation)
        const spriteConfig = scene.getSpriteConfig ? scene.getSpriteConfig(spriteKey) : {
            scale: 1, anchorX: 0.5, anchorY: 0.5, hasAnimation: false
        };

        // Create sprite
        const pixelX = this.gridX * this.gridSize + this.gridSize / 2;
        const pixelY = this.gridY * this.gridSize + this.gridSize / 2;

        // Determine texture key - for multi-frame sprites, use frame_0
        let textureKey = spriteKey;
        if (spriteConfig.frameCount > 1 && !spriteConfig.spriteSheet) {
            textureKey = `${spriteKey}_frame_0`;
        }

        this.sprite = scene.add.sprite(pixelX, pixelY, textureKey);
        this.sprite.setDepth(1); // Above floor tiles (transporters, objects)

        // Apply sprite configuration
        this.sprite.setScale(spriteConfig.scale);
        this.sprite.setOrigin(spriteConfig.anchorX, spriteConfig.anchorY);
        this.anchorX = spriteConfig.anchorX;
        this.anchorY = spriteConfig.anchorY;
        this.lift = 0;      // pixels the sprite is drawn off its cell (setLift)

        // Characters spawn idle on their standing frame; the walk cycle only
        // plays while actually moving (see playWalkAnim/setIdleFrame).

        // Movement state
        this.isMoving = false;
        this.currentTween = null;
        this.startGridX = gridX;
        this.startGridY = gridY;
        this.targetDeltaX = 0;
        this.targetDeltaY = 0;

        // Character properties
        this.isPlayer = config.isPlayer || false;
        this.name = config.name || 'Character';

        // Facing direction (for player interaction detection)
        this.facingX = 0;
        this.facingY = 0;

        // Directional sprite support
        this.currentDirection = spriteConfig.defaultDirection || 'down';
        this.baseSpriteKey = spriteKey;
        this.isDirectional = spriteConfig.isDirectional || false;
    }

    updateDirectionSprite(deltaX, deltaY) {
        if (!this.isDirectional) return;

        // Determine new direction based on movement
        let newDirection = this.currentDirection;

        if (deltaY < 0) {
            newDirection = 'up';
        } else if (deltaY > 0) {
            newDirection = 'down';
        } else if (deltaX < 0) {
            newDirection = 'left';
        } else if (deltaX > 0) {
            newDirection = 'right';
        }

        // Only update if direction changed
        if (newDirection !== this.currentDirection) {
            this.currentDirection = newDirection;

            // Get the directional sprite key from scene
            const directionSpriteKey = this.scene.getDirectionalSpriteKey(this.baseSpriteKey, newDirection);

            if (directionSpriteKey) {
                // Get sprite config to determine texture key
                const directionSpriteConfig = this.scene.getSpriteConfig(directionSpriteKey);

                // Determine texture key - for multi-frame sprites, use frame_0
                let textureKey = directionSpriteKey;
                if (directionSpriteConfig.frameCount > 1 && !directionSpriteConfig.spriteSheet) {
                    textureKey = `${directionSpriteKey}_frame_0`;
                }

                // Update sprite texture
                this.sprite.setTexture(textureKey);

                // Check if we need to flip the sprite
                const flipInfo = this.scene.getDirectionalFlipInfo(this.baseSpriteKey, newDirection);
                if (flipInfo) {
                    this.sprite.setFlipX(flipInfo.flipX);
                    this.sprite.setFlipY(flipInfo.flipY);
                }

                // keep the walk cycle running only if we're actually walking
                // (turning on the spot — e.g. bumping into a wall — stays idle)
                if (this.isMoving) this.playWalkAnim();
            }
        }
    }

    /** The directional sprite key for the way we currently face. */
    currentDirKey() {
        if (!this.isDirectional || !this.scene.getDirectionalSpriteKey) return this.baseSpriteKey;
        return this.scene.getDirectionalSpriteKey(this.baseSpriteKey, this.currentDirection) || this.baseSpriteKey;
    }

    /** Loop the walk cycle (used while a movement tween is running).
     *  ignoreIfPlaying keeps chained steps from restarting the cycle — a
     *  restart every step would snap back to frame 0 and walk on one leg. */
    playWalkAnim() {
        const animKey = this.currentDirKey() + '_anim';
        if (this.scene.anims && this.scene.anims.exists(animKey)) {
            this.sprite.play(animKey, true);
        }
    }

    /** Stop the walk cycle IF the character is standing still this frame.
     *  Called from the scene update after input had its chance to chain the
     *  next step, so held movement never flickers to the idle frame. */
    settleIdle() {
        if (!this.isMoving && this.sprite.anims && this.sprite.anims.isPlaying) {
            this.setIdleFrame();
        }
    }

    /** Stop on the standing frame — characters don't jog on the spot. */
    setIdleFrame() {
        if (this.sprite.anims) this.sprite.anims.stop();
        const dirKey = this.currentDirKey();
        // side sheets are [mid-stride, feet-together]; front/back sheets
        // start on the standing pose — idle on the feet-together frame
        const idle = /_side$/.test(dirKey) ? 1 : 0;
        const frameKey = `${dirKey}_frame_${idle}`;
        if (this.scene.textures.exists(frameKey)) this.sprite.setTexture(frameKey);
        else if (this.scene.textures.exists(dirKey)) this.sprite.setTexture(dirKey);
    }

    /** Turn on the spot to face dx, dy (each -1 / 0 / 1), on the standing frame. */
    face(dx, dy) {
        if (!dx && !dy) return;
        this.facingX = Math.sign(dx);
        this.facingY = Math.sign(dy);
        this.updateDirectionSprite(dx, dy);
        this.setIdleFrame();
    }

    /**
     * Draw the sprite `dy` pixels below (+) or above (-) its cell, as someone
     * on a chair or in a bed is (Seating). Only the origin moves: sprite.x/y
     * stay the cell's, so movement, collision, the camera and Occlusion see
     * the character where they stand.
     */
    setLift(dy) {
        if (dy === this.lift) return;
        this.lift = dy;
        this.sprite.setOrigin(this.anchorX, this.anchorY - dy / this.sprite.displayHeight);
    }

    startMovement(deltaX, deltaY, speedMultiplier = 1) {
        const targetGridX = this.gridX + deltaX;
        const targetGridY = this.gridY + deltaY;

        // Update facing direction
        if (deltaX !== 0 || deltaY !== 0) {
            this.facingX = Math.sign(deltaX);
            this.facingY = Math.sign(deltaY);

            // Update directional sprite
            this.updateDirectionSprite(deltaX, deltaY);
        }

        // Check collision before moving
        if (!this.canMoveTo(targetGridX, targetGridY, this.gridX, this.gridY)) {
            // If this is the player and collision happened, check for NPC interaction
            // (never through a wall on the line between two rows, #558: no bumping a bath through it)
            if (this.isPlayer && !this.scene.roomManager.wallBetween(this.gridX, this.gridY, targetGridX, targetGridY)) {
                this.scene.checkNPCInteraction(targetGridX, targetGridY);
            }
            return; // Movement blocked
        }

        this.isMoving = true;
        this.startGridX = this.gridX;
        this.startGridY = this.gridY;
        this.targetDeltaX = deltaX;
        this.targetDeltaY = deltaY;
        this.speedMultiplier = speedMultiplier;
        this.playWalkAnim();
        this.executeMovement();
    }

    /**
     * A straight move to a cell that asks no collision: the caller has a seat
     * for the character there (Slurp, onto a counter's stool, issue #445).
     */
    /** Glide to a cell without a collision check (a seat, a tram); the online site's
     *  other players walk with it at the pace their own browser stepped (#561). */
    slideTo(gridX, gridY, speedMultiplier = 1) {
        if (this.isMoving) return;
        const deltaX = gridX - this.gridX, deltaY = gridY - this.gridY;
        if (!deltaX && !deltaY) return;
        this.facingX = Math.sign(deltaX);
        this.facingY = Math.sign(deltaY);
        this.updateDirectionSprite(deltaX, deltaY);
        this.isMoving = true;
        this.startGridX = this.gridX;
        this.startGridY = this.gridY;
        this.targetDeltaX = deltaX;
        this.targetDeltaY = deltaY;
        this.speedMultiplier = speedMultiplier;
        this.playWalkAnim();
        this.executeMovement();
    }

    addToMovement(deltaX, deltaY) {
        if (!this.isMoving) {
            this.startMovement(deltaX, deltaY);
            return;
        }

        const newTargetGridX = this.startGridX + this.targetDeltaX + deltaX;
        const newTargetGridY = this.startGridY + this.targetDeltaY + deltaY;

        // Check collision for new target
        if (!this.canMoveTo(newTargetGridX, newTargetGridY, this.startGridX, this.startGridY)) {
            return; // Movement blocked
        }

        this.targetDeltaX += deltaX;
        this.targetDeltaY += deltaY;
        this.updateMovementTarget();
    }

    canMoveTo(targetGridX, targetGridY, fromGridX, fromGridY) {
        // Ask the scene to check collision
        return this.scene.checkCollision(this, targetGridX, targetGridY, fromGridX, fromGridY);
    }

    updateMovementTarget() {
        if (this.currentTween) {
            this.currentTween.remove();
        }
        this.executeMovement();
    }

    executeMovement() {
        const targetGridX = this.startGridX + this.targetDeltaX;
        const targetGridY = this.startGridY + this.targetDeltaY;

        // Clamp to movement bounds
        const clampedGridX = Math.max(this.minGridX, Math.min(this.maxGridX, targetGridX));
        const clampedGridY = Math.max(this.minGridY, Math.min(this.maxGridY, targetGridY));

        const targetX = clampedGridX * this.gridSize + this.gridSize / 2;
        const targetY = clampedGridY * this.gridSize + this.gridSize / 2;

        // Apply speed multiplier (higher multiplier = shorter duration = faster movement)
        const duration = this.moveDuration / (this.speedMultiplier || 1);

        this.currentTween = this.scene.tweens.add({
            targets: this.sprite,
            x: targetX,
            y: targetY,
            duration: duration,
            ease: 'Linear',
            onComplete: () => {
                this.gridX = clampedGridX;
                this.gridY = clampedGridY;
                this.isMoving = false;
                this.currentTween = null;
                this.targetDeltaX = 0;
                this.targetDeltaY = 0;
                this.speedMultiplier = 1;
                // NOTE: the walk cycle is NOT stopped here — chained steps
                // (held key, sprint) must keep the loop running so the legs
                // keep alternating. settleIdle() (GameScene.update) stops it
                // on the first frame with no follow-up movement.

                // Check for transporter if this is the player
                if (this.isPlayer) {
                    this.scene.checkTransporter();
                }
            }
        });
    }

    getTargetPosition() {
        if (!this.isMoving) {
            return { x: this.gridX, y: this.gridY };
        }
        return {
            x: this.startGridX + this.targetDeltaX,
            y: this.startGridY + this.targetDeltaY
        };
    }

    getPixelPosition() {
        return { x: this.sprite.x, y: this.sprite.y };
    }

    getGridPosition() {
        return { x: this.gridX, y: this.gridY };
    }

    destroy() {
        if (this.currentTween) {
            this.currentTween.remove();
        }
        this.sprite.destroy();
    }
}
