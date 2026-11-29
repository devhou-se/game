/**
 * NPCManager - Handles NPC spawning, wandering, and interactions
 */
class NPCManager {
    /**
     * @param {GameScene} scene - The parent game scene
     */
    constructor(scene) {
        this.scene = scene;
        this.characters = [];
    }

    /**
     * The box a wanderer keeps to: `radius` cells either way of where it was
     * put, cut down to `within` ({ x, y, w, h }, a stitched district's
     * rectangle) when given. tools/play.js check holds wanderers to it too.
     */
    static wanderBox(gridX, gridY, radius, within) {
        const box = { minGridX: gridX - radius, maxGridX: gridX + radius, minGridY: gridY - radius, maxGridY: gridY + radius };
        if (within) {
            box.minGridX = Math.max(box.minGridX, within.x);
            box.minGridY = Math.max(box.minGridY, within.y);
            box.maxGridX = Math.min(box.maxGridX, within.x + within.w - 1);
            box.maxGridY = Math.min(box.maxGridY, within.y + within.h - 1);
        }
        return box;
    }

    /** True when a cell is a transporter of the list, or the cell beside one (see atDoorway). */
    static doorway(transporters, gridX, gridY) {
        return (transporters || []).some(t =>
            Math.abs(t.gridX - gridX) + Math.abs(t.gridY - gridY) <= 1);
    }

    /**
     * Spawn an NPC at the specified grid position
     * @param {number} gridX - Grid X position
     * @param {number} gridY - Grid Y position
     * @param {string} spriteKey - Sprite key for the NPC
     * @param {string} name - NPC name
     * @param {Object} options - Additional options (dialogue, etc.); `within`
     *   ({ x, y, w, h }) keeps the wander box inside a stitched district, so
     *   wandering stops at its edge, as it did when it was a room of its own
     * @returns {Character} The spawned NPC character
     */
    spawnNPC(gridX, gridY, spriteKey, name, options = {}) {
        const wanderRadius = this.scene.config.game.npcWanderRadius;
        const npc = new Character(this.scene, gridX, gridY, spriteKey, {
            gridSize: this.scene.GRID_SIZE,
            worldSize: this.scene.WORLD_WIDTH,
            moveDuration: this.scene.MOVE_DURATION,
            isPlayer: false,
            name: name,
            ...NPCManager.wanderBox(gridX, gridY, wanderRadius, options.within)
        });
        npc.stationary = !!options.stationary;
        npc.local = !!options.local;        // a townsperson, not one of the cast (see castLooks)
        npc.staff = !!options.staff;         // not the travelling cast: a receptionist, a clerk (Trips.isCast)
        npc.photo = options.photo || null;   // blog-post photo id (assets/photos/<id>.png)
        npc.voice = options.voice || null;   // spoken-dialogue clip set (assets/voice/<id>/<line>.mp3)
        npc.posts = options.posts || null;   // which blog post each dialogue line came from (see NpcStates.js)
        this.characters.push(npc);

        // Add dialogue if provided
        if (options.dialogue && options.dialogue.length > 0) {
            npc.dialogue = options.dialogue;
            npc.canInteract = true;
        } else {
            npc.canInteract = false;
        }

        // Add name label above NPC
        const pixelX = gridX * this.scene.GRID_SIZE + this.scene.GRID_SIZE / 2;
        const pixelY = gridY * this.scene.GRID_SIZE + this.scene.GRID_SIZE / 2;
        const label = this.scene.add.text(
            pixelX,
            pixelY - this.scene.GRID_SIZE / 2 - 5,
            name,
            {
                fontSize: '16px',
                fill: '#ffffff',
                fontFamily: 'PixelOperatorMonoBold',
                backgroundColor: '#000000'
            }
        );
        label.setOrigin(0.5, 1);
        label.setDepth(900); // above all Y-sorted world objects, below the HUD
        label.setResolution(1);

        npc.nameLabel = label;

        return npc;
    }

    /**
     * Check if player is trying to interact with an NPC
     * @param {number} targetGridX - Target grid X position
     * @param {number} targetGridY - Target grid Y position
     */
    checkInteraction(targetGridX, targetGridY) {
        // Don't interact if dialogue is already visible
        if (this.scene.dialogueManager.isVisible()) {
            return;
        }

        // Get NPCs in current room
        const currentRoomNPCs = this.scene.roomManager.rooms[this.scene.roomManager.currentRoom].npcs;

        // Check if the target position has an NPC
        for (let npc of currentRoomNPCs) {
            if (npc.gridX === targetGridX && npc.gridY === targetGridY) {
                if (npc.canInteract) {
                    this.scene.dialogueManager.show(npc);
                }
                return;
            }
        }
    }

    /**
     * True when a cell is a doorway of the current room: a transporter, or the
     * cell beside one. A wandering NPC keeps off those — the cell in front of
     * a shop door is the only way in, and someone standing on it turns
     * "walk in" into "talk to them" (a blog visitor at the 7-Eleven, #184).
     */
    atDoorway(gridX, gridY) {
        const room = this.scene.roomManager.rooms[this.scene.roomManager.currentRoom];
        return NPCManager.doorway(room.transporters, gridX, gridY);
    }

    /**
     * Handle NPC wandering behavior
     */
    handleWander() {
        // Get NPCs in current room
        const currentRoomNPCs = this.scene.roomManager.rooms[this.scene.roomManager.currentRoom].npcs;

        currentRoomNPCs.forEach(npc => {
            if (npc.stationary) return;
            // Skip if this NPC is currently in dialogue
            if (this.scene.dialogueManager.isVisible() && this.scene.dialogueManager.getCurrentNPC() === npc) {
                return;
            }

            // Only move if NPC is not currently moving
            if (!npc.isMoving) {
                // Randomly pick a direction: 0 = stay, 1-4 = cardinal directions
                const direction = Phaser.Math.Between(0, 4);

                let deltaX = 0;
                let deltaY = 0;

                switch (direction) {
                    case 1: // Left
                        deltaX = -1;
                        break;
                    case 2: // Right
                        deltaX = 1;
                        break;
                    case 3: // Up
                        deltaY = -1;
                        break;
                    case 4: // Down
                        deltaY = 1;
                        break;
                    // case 0: stay in place
                }

                // Attempt to move
                if ((deltaX !== 0 || deltaY !== 0) &&
                    !this.atDoorway(npc.gridX + deltaX, npc.gridY + deltaY)) {
                    npc.startMovement(deltaX, deltaY);
                }
            }
        });
    }

    /**
     * World name labels are put away while a dialogue is open: they are
     * bright enough to read through its dimmer as a smudge beside the panel.
     */
    labelsShown() {
        const dialogue = this.scene.dialogueManager;
        return !(dialogue && dialogue.isVisible());
    }

    /**
     * Update NPC labels to follow their sprites
     */
    updateLabels() {
        const currentRoomNPCs = this.scene.roomManager.rooms[this.scene.roomManager.currentRoom].npcs;
        const shown = this.labelsShown();
        currentRoomNPCs.forEach(npc => {
            if (npc.nameLabel) {
                npc.nameLabel.setPosition(
                    npc.sprite.x,
                    npc.sprite.y - this.scene.GRID_SIZE / 2 - 5
                );
                npc.nameLabel.setVisible(shown && npc.sprite.visible);
            }
        });
    }
}
