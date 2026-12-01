/**
 * NPCManager - Handles NPC spawning, wandering, and interactions
 *
 * Two kinds of people (issue #540). The cast (the blog authors, the Izakaya's
 * opponents) talk through the dialogue panel and wear a name label. Everybody
 * else, staff and townsfolk (isExtra), says one line a bump through the shop's
 * toast, has no label and fades no scenery (Occlusion.fadesFor). A staff NPC
 * may tend a fixture (`tends`, a cell of the counter or desk): a bump on them,
 * or on any cell of what they tend, is one thing, their line said as the
 * fixture opens.
 *
 * A townsperson may have a routine (`routine`): `stand` at the thing their
 * line is about, facing it, or `walk` up and down a straight line to `to` and
 * back (update). Anyone else who is not `stationary` wanders (handleWander).
 */
class NPCManager {
    /**
     * @param {GameScene} scene - The parent game scene
     */
    constructor(scene) {
        this.scene = scene;
        this.characters = [];
        this.bump = null;           // the last bump { cell, dx, dy } on somebody, while its key is still down (ShrineVisit.held)
    }

    /** Not one of the cast: staff (a receptionist, a clerk, a cook) or a townsperson. */
    static isExtra(npc) {
        return !!npc && !!(npc.staff || npc.local);
    }

    /** Line `i` of `dialogue` as said aloud, in quotes, and which comes next (round again after the last). */
    static line(dialogue, i) {
        const n = dialogue.length;
        return { text: '"' + dialogue[i % n] + '"', next: (i + 1) % n };
    }

    /** The box a walker keeps to: the two ends of its line ([x, y] each), and every cell between. */
    static routeBox(from, to) {
        return { minGridX: Math.min(from[0], to[0]), maxGridX: Math.max(from[0], to[0]),
            minGridY: Math.min(from[1], to[1]), maxGridY: Math.max(from[1], to[1]) };
    }

    /**
     * A walker at `at` ([x, y]) on `route` ({ from, to }, [x, y] each), heading for its end `toward`
     * ('from' or 'to'): { arrived: true } there, else the step { dx, dy } toward it.
     */
    static walkStep(at, route, toward) {
        const [tx, ty] = route[toward];
        if (at[0] === tx && at[1] === ty) return { arrived: true };
        return { dx: Math.sign(tx - at[0]), dy: Math.sign(ty - at[1]) };
    }

    /** Is `hit` (an interaction) part of the fixture `own` is: the same group and kind? */
    static tends(own, hit) {
        return !!own && !!hit && own.group === hit.group && own.kind === hit.kind;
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
        const routine = options.routine || null;
        const route = routine && routine.kind === 'walk' ? { from: [gridX, gridY], to: [routine.to[0], routine.to[1]] } : null;
        const npc = new Character(this.scene, gridX, gridY, spriteKey, {
            gridSize: this.scene.GRID_SIZE,
            worldSize: this.scene.WORLD_WIDTH,
            moveDuration: this.scene.MOVE_DURATION,
            isPlayer: false,
            name: name,
            ...(route ? NPCManager.routeBox(route.from, route.to) : NPCManager.wanderBox(gridX, gridY, wanderRadius, options.within))
        });
        npc.stationary = !!options.stationary;
        npc.local = !!options.local;        // a townsperson, not one of the cast (see castLooks)
        npc.staff = !!options.staff;         // not the travelling cast: a receptionist, a clerk (Trips.isCast)
        npc.step = options.step || null;     // the prologue step this NPC gives (#564, Journey)
        npc.standIn = options.standIn || null;   // the member James stands in for in the prologue
        npc.opponent = !!options.opponent;   // the izakaya's drinking-game opponent: never met (Journey.memberOf)
        npc.photo = options.photo || null;   // blog-post photo id (assets/photos/<id>.png)
        npc.voice = options.voice || null;   // spoken-dialogue clip set (assets/voice/<id>/<line>.mp3)
        npc.posts = options.posts || null;   // which blog post each dialogue line came from (see NpcStates.js)
        npc.tends = options.tends || null;   // { x, y }: a cell of the counter or desk a staff NPC serves at
        npc.depthRows = options.depthRows || 0;
        npc.routine = routine;               // { kind: 'stand', face } or { kind: 'walk', to, pace } (update)
        npc.route = route;
        npc.toward = 'to';
        npc.blocked = 0;                     // steps refused in a row (update)
        if (routine && routine.kind === 'stand' && npc.face) npc.face(...Seating.FACE[routine.face]);   // sorted this many rows nearer (behind an opaque counter: GameScene.updateCharacterDepths)
        this.characters.push(npc);

        // Add dialogue if provided
        if (options.dialogue && options.dialogue.length > 0) {
            npc.dialogue = options.dialogue;
            npc.canInteract = true;
        } else {
            npc.canInteract = false;
        }

        // Add name label above NPC: the cast only, staff and townsfolk go unnamed
        if (options.staff || options.local) {
            npc.nameLabel = null;
            return npc;
        }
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
     * Every frame (GameScene.update), with the direction held right now: a
     * bump on somebody whose key is still down is still that bump, so a key
     * held against a townsperson says one line, not one a frame.
     */
    hold(heading) {
        this.bump = ShrineVisit.held(this.bump, heading);
    }

    /**
     * Staff or a townsperson was bumped on `cell` ("x,y"): their next line in
     * the toast, once a bump. They stop wandering while it is up, and one who
     * walks about turns to the player.
     */
    say(npc, cell) {
        const scene = this.scene, from = scene.player || {};
        const fresh = ShrineVisit.fresh(this.bump, cell);
        // Character.startMovement turns the player before it bumps
        this.bump = { cell, dx: from.facingX || 0, dy: from.facingY || 0 };
        if (!fresh || !scene.shop || !(npc.dialogue || []).length) return;
        if (scene.journey) scene.journey.chatted(npc);   // Small Talk (#542)
        const out = NPCManager.line(npc.dialogue, npc.said || 0);
        npc.said = out.next;
        scene.shop.toast(out.text);
        npc.restUntil = scene.time.now + Shop.toastMs(out.text);
        // someone standing to look at something goes on looking at it
        if (!npc.stationary && !(npc.routine && npc.routine.kind === 'stand') && npc.face) {
            npc.face(0 - (from.facingX || 0), 0 - (from.facingY || 0));
        }
    }

    /** The interaction a staff NPC serves at: the till on its `tends` cell, else the job desk (null without). */
    served(npc) {
        if (!npc || !npc.tends) return null;
        const rm = this.scene.roomManager, { x, y } = npc.tends;
        return rm.interactionAt(x, y, 'shop') || rm.interactionAt(x, y, 'career');
    }

    /** The staff NPC of the current room who tends whatever is on x,y, or null. */
    tending(x, y) {
        const rm = this.scene.roomManager;
        for (const npc of rm.rooms[rm.currentRoom].npcs) {
            if (!npc.staff || !npc.tends) continue;
            const own = this.served(npc);
            if (own && NPCManager.tends(own, rm.interactionAt(x, y, own.group))) return npc;
        }
        return null;
    }

    /**
     * The player bumped a cell: talk to whoever is on it. Returns the cell the
     * rest of the bump table should look at, { x, y }, or null when the bump
     * was spent on a person (the panel opened, or a line was said): a toast
     * opens nothing, so without that a townsperson on a tram stop would be
     * talked to and the tram boarded in one bump. A staff NPC who tends a
     * fixture hands on its cell, so the desk opens as the receptionist speaks.
     * @param {number} targetGridX - Target grid X position
     * @param {number} targetGridY - Target grid Y position
     */
    checkInteraction(targetGridX, targetGridY) {
        const bumped = { x: targetGridX, y: targetGridY }, cell = `${targetGridX},${targetGridY}`;
        // Don't interact if dialogue is already visible
        if (this.scene.dialogueManager.isVisible()) return bumped;

        // Get NPCs in current room
        const currentRoomNPCs = this.scene.roomManager.rooms[this.scene.roomManager.currentRoom].npcs;

        // Check if the target position has an NPC
        const npc = currentRoomNPCs.find(n => n.gridX === targetGridX && n.gridY === targetGridY);
        if (npc) {
            if (npc.tends) {
                this.say(npc, cell);
                return { x: npc.tends.x, y: npc.tends.y };
            }
            if (!npc.canInteract) return bumped;
            if (NPCManager.isExtra(npc)) this.say(npc, cell);
            else this.scene.dialogueManager.show(npc);
            return null;
        }
        const clerk = this.tending(targetGridX, targetGridY);
        if (clerk) this.say(clerk, cell);
        return bumped;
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

        const now = this.scene.time ? this.scene.time.now : 0;
        currentRoomNPCs.forEach(npc => {
            if (npc.stationary || npc.routine) return;   // a routine is update's
            if (now < (npc.restUntil || 0)) return;     // saying a line (say)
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
     * Every frame (GameScene.update): each walker of the current room that is
     * standing still and not resting takes its next step along its line. At an
     * end it turns round and rests REST_MS; a step somebody is in the way of
     * waits half a second, and the third time running it turns back.
     */
    update() {
        const rm = this.scene.roomManager, now = this.scene.time.now;
        for (const npc of rm.rooms[rm.currentRoom].npcs) {
            if (!npc.route || npc.isMoving || now < (npc.restUntil || 0)) continue;
            const turn = () => {
                npc.toward = npc.toward === 'to' ? 'from' : 'to';
                npc.blocked = 0;
                const [tx, ty] = npc.route[npc.toward];
                if (npc.face) npc.face(Math.sign(tx - npc.gridX), Math.sign(ty - npc.gridY));
            };
            const step = NPCManager.walkStep([npc.gridX, npc.gridY], npc.route, npc.toward);
            if (step.arrived) {
                turn();
                npc.restUntil = now + NPCManager.REST_MS;
                continue;
            }
            npc.startMovement(step.dx, step.dy, npc.routine.pace || 0.5);
            if (npc.isMoving) {
                npc.blocked = 0;
                continue;
            }
            npc.restUntil = now + 500;
            if (++npc.blocked >= 3) turn();
        }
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

/** How long a walker stands at either end of its line before it turns back, in ms. */
NPCManager.REST_MS = 2500;
