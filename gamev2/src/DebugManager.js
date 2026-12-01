/**
 * DebugManager - debug mode: a panel docked on the right (DebugPanel), a
 * world overlay of colliders and flagged cells, teleport and state editing.
 *
 * Everything here is deliberately undocumented in How to Play.
 * `?debug` (or `?debug=1`) turns the mode on for the page; a Time Travel
 * reload keeps the parameter. Triple-pressing backtick ( ``` within a
 * second ) turns it on or off for the session. Without the mode nothing
 * here shows or acts: the settings below are saved (localStorage, so they
 * survive the date-travel reloads) but read through on(), which is false
 * while the mode is off. On the online site (window.GAME_ONLINE, #559) the
 * mode never turns on, by ?debug or by backtick, to keep it fair to all.
 *  - grid: collidable cells tinted red, flagged cells yellow with their note
 *  - flagKeys N/E/X: N adds/edits a note on the last clicked cell (it turns
 *    into a flag, kept per district in the district's own cells), E exports
 *    every flag as CSV, X clears them
 *  - mapTravel: clicking the menu's Map overlay teleports to the nearest
 *    walkable cell (off by default — the map is a viewer otherwise)
 *  - clickTravel: a click on the world teleports there
 *  - openWorld: every region open, whatever the rail pass (#542; the boards and the Map)
 *  - tod: pin the day/night cycle to day/dusk/night/dawn (the ?tod= URL
 *    override wins), or null for the real clock
 *  - noclip: the player walks through tiles/objects/NPCs (room bounds still
 *    apply); bump interactions can't fire while it's on
 *  - panel: the panel open (false: only its header)
 * The decisions the panel needs (where a teleport lands, what a typed value
 * sets) are statics with no Phaser and no DOM (tools/tests/debug.test.js).
 */
class DebugManager {
    constructor(scene) {
        this.scene = scene;
        this.allowed = DebugManager.allowed(window);
        this.settings = this.loadSettings();
        this.enabled = false;
        this.panel = null;
        this.info = '';
        this.lastCell = null;                 // {x, y, room, tiles:[...]}: the last clicked cell, for flagging
        this.cell = null;                     // describe() of the cell under the mouse, or the pinned one
        this.pinned = false;
        this.flags = this.loadFlags();        // [{room, x, y, note, tiles:[...]}]
        // the ?tod= override, read before any pin is applied: it wins over a saved pin
        this.urlTod = scene.dayNight ? scene.dayNight.forced : null;

        // World-space overlay (collision tint + flag markers); scrolls with camera
        this.overlay = scene.add.graphics();
        this.overlay.setDepth(4000);
        this.overlay.uiScaleSkip = true;   // world-space: must stay on the world camera (UIScale)

        // Per-flag note labels (world space); rebuilt when flags/room change
        this.flagLabels = [];
        this.labelsDirty = true;

        this._backtickTimes = [];
        this._seenBackticks = new WeakSet();
        this._synced = 0;
        scene.input.keyboard.on('keydown-BACKTICK', (e) => this.onBacktick(e));
        scene.input.keyboard.on('keydown-N', () => { if (this.flagKeysActive()) this.addNote(); });
        scene.input.keyboard.on('keydown-E', () => { if (this.flagKeysActive()) this.exportCSV(); });
        scene.input.keyboard.on('keydown-X', () => { if (this.flagKeysActive()) this.clearFlags(); });
        scene.input.on('pointerdown', (pointer, over) => this.click(pointer, over));

        this.setEnabled(DebugManager.requested(window.location.search));
    }

    /** A saved toggle, which acts only while the mode is on. */
    on(key) {
        return this.enabled && !!this.settings[key];
    }

    setEnabled(on) {
        this.enabled = !!on && this.allowed;
        if (this.enabled) {
            if (!this.panel) this.panel = new DebugPanel(this);
        } else {
            if (this.panel) this.panel.destroy();
            this.panel = null;
            this.clearOverlay();
            this.cell = null;
            this.pinned = false;
            if (this.scene.shop) this.scene.shop.energyDrain = 1;
        }
        this.labelsDirty = true;
        this.applyTod();
    }

    applyTod() {
        const dn = this.scene.dayNight;
        if (!dn) return;
        dn.forced = this.urlTod || (this.enabled ? this.settings.tod : null) || null;
        dn.apply();
    }

    /** null (the real clock) | 'day' | 'dusk' | 'night' | 'dawn' */
    setTod(v) {
        this.settings.tod = ['day', 'dusk', 'night', 'dawn'].includes(v) ? v : null;
        this.saveSettings();
        this.applyTod();
    }

    set(key, value) {
        this.settings[key] = value;
        this.saveSettings();
        this.labelsDirty = true;
        if (key === 'grid' && !value) this.clearOverlay();
    }

    clearOverlay() {
        this.overlay.clear();
        this.flagLabels.forEach(l => l.destroy());
        this.flagLabels = [];
    }

    flagKeysActive() {
        return this.on('flagKeys');
    }

    // ---- settings persistence ----
    loadSettings() {
        const defaults = { grid: false, flagKeys: false, mapTravel: false, clickTravel: false, openWorld: false,
                           tod: null, noclip: false, panel: true };
        try {
            return Object.assign(defaults,
                JSON.parse(localStorage.getItem('gamev2_debug_settings') || '{}'));
        } catch (e) { return defaults; }
    }
    saveSettings() {
        try { localStorage.setItem('gamev2_debug_settings', JSON.stringify(this.settings)); }
        catch (e) { /* ignore quota/availability */ }
    }

    // ---- the chord (triple-backtick) ----
    onBacktick(e) {
        // Phaser hands a keydown out again while later keys land in the same frame: count each press once
        if (e && typeof e === 'object') {
            if (this._seenBackticks.has(e)) return;
            this._seenBackticks.add(e);
        }
        if (!this.allowed) return;
        // the title screen owns all input; don't open the panel hidden behind it
        const title = this.scene.titleScreen;
        if (title && title.isVisible()) { this._backtickTimes = []; return; }
        // ...nor on top of the new-player intro
        if (this.scene.intro && this.scene.intro.isVisible()) { this._backtickTimes = []; return; }
        const now = Date.now();
        this._backtickTimes = this._backtickTimes.filter(t => now - t < 900);
        this._backtickTimes.push(now);
        if (this._backtickTimes.length >= 3) {
            this._backtickTimes = [];
            this.setEnabled(!this.enabled);
        }
    }

    /** Is the player free to be moved or edited: this frame's input went to walking, and no step or fade is running. */
    free() {
        const s = this.scene;
        return !!(s.inputHandler && s.inputHandler.free) && !s.player.isMoving && !s.roomManager.isTransitioning;
    }

    // ---- the cell inspector, teleport and state edits ----

    /** A runtime cell of the current room: where it is authored, what is on it. */
    describe(gx, gy) {
        const s = this.scene, rm = s.roomManager;
        const at = rm.localize(gx, gy);
        const room = rm.rooms[rm.currentRoom];
        const door = (room.transporters || []).find(t => t.gridX === gx && t.gridY === gy);
        const bump = rm.interactionAt(gx, gy);
        const npc = (room.npcs || []).find(n => n.gridX === gx && n.gridY === gy);
        const flag = this.findFlag(at.room, at.x, at.y);
        return {
            x: gx, y: gy, room: at.room, lx: at.x, ly: at.y,
            blocked: rm.isBlocked(gx, gy),
            tiles: this.tilesAt(gx, gy),
            door: door ? { targetRoom: door.targetRoom, targetX: door.targetX, targetY: door.targetY } : null,
            bump: bump ? { kind: bump.kind, group: bump.group } : null,
            seat: !!rm.seatAt(gx, gy),
            npc: npc ? { name: npc.name, homeRoom: npc.homeRoom, staff: !!npc.staff, local: !!npc.local } : null,
            flag: flag ? (flag.note || '(flagged)') : null,
        };
    }

    /** A click on the world: pins (or unpins) the cell, and with clickTravel teleports there. */
    click(pointer, over) {
        if (!this.enabled || (over && over.length) || !this.scene.inputHandler || !this.scene.inputHandler.free) return;
        const GS = this.scene.GRID_SIZE;
        const gx = Math.floor(pointer.worldX / GS), gy = Math.floor(pointer.worldY / GS);
        if (this.pinned && this.cell && this.cell.x === gx && this.cell.y === gy) {
            this.pinned = false;
            if (this.panel) this.panel.renderCell();
            return;
        }
        this.cell = this.describe(gx, gy);
        this.pinned = true;
        this.lastCell = { x: this.cell.lx, y: this.cell.ly, room: this.cell.room, tiles: this.cell.tiles };
        if (this.panel) this.panel.renderCell();
        if (this.on('clickTravel') && this.panel) this.panel.status(this.teleport(this.cell.room, this.cell.lx, this.cell.ly));
    }

    /** Go to a room (and a cell of it, or its arrival cell). Returns the status line. */
    teleport(room, x, y) {
        if (!this.free()) return 'close what is open first';
        const s = this.scene, rm = s.roomManager;
        const t = DebugManager.target(s.config, room, x, y);
        if (!t) return 'no such room';
        const cell = (t.given && this.on('noclip')) ? [t.x, t.y] : s.findWalkableNear(room, t.x, t.y) || [t.x, t.y];
        const at = rm.resolve(room, cell[0], cell[1]);
        if (at.room === rm.currentRoom) rm.switchRoomInstant(room, cell[0], cell[1]);
        else rm.switchRoom(room, cell[0], cell[1]);
        this.pinned = false;
        return `→ ${room} (${cell[0]},${cell[1]})`;
    }

    /** Apply one of the state setters to the shop and save it. Returns the status line. */
    edit(fn) {
        if (!this.free()) return 'close what is open first';
        const shop = this.scene.shop;
        if (!fn(shop)) return 'not a valid value';
        shop.save();
        shop.updateEffectChip();
        this.scene.updateHUD();
        return 'saved';
    }

    /** The Where readout: [label, value] pairs. */
    where() {
        const s = this.scene, rm = s.roomManager, p = s.player, GS = s.GRID_SIZE;
        const district = rm.currentDistrict(), here = rm.localize(p.gridX, p.gridY);
        const dcfg = s.config.rooms[district] || {};
        const room = rm.currentRoom + (district !== rm.currentRoom || dcfg.name ? ` › ${district}${dcfg.name ? ` "${dcfg.name}"` : ''}` : '');
        const local = here.x !== p.gridX || here.y !== p.gridY ? `  = ${here.room} (${here.x},${here.y})` : '';
        const cells = DebugManager.roomCells(s.config, dcfg);
        const live = rm.rooms[rm.currentRoom];
        const dn = s.dayNight;
        const forced = dn && dn.forced ? (this.urlTod && dn.forced === this.urlTod ? ' (?tod)' : ' (pinned)') : '';
        return [
            ['room', room],
            ['cell', `${p.gridX},${p.gridY}${local}  px ${Math.round(p.sprite.x)},${Math.round(p.sprite.y)}`],
            ['facing', `${p.currentDirection}  depth ${Math.round(p.sprite.depth)}${p.isMoving ? '  moving' : ''}`],
            ['size', `${cells[0]}x${cells[1]} cells (${Math.round(live.worldWidth / GS)}x${Math.round(live.worldHeight / GS)} live)`],
            ['live', `${rm.floorSprites.length} tile sprites, ${live.npcs.length} NPCs, ${(live.transporters || []).length} doors`],
            ['date', typeof gameDate === 'function' ? gameDate() : '?'],
            ['time', dn ? dn.period() + forced : '?'],
            ['fps', String(Math.round(s.game.loop.actualFps))],
            ['build', window.GAME_BUILD && window.GAME_BUILD.commit ? String(window.GAME_BUILD.commit).slice(0, 10) : 'source'],
            ['flags', `${this.flags.length} total, ${this.flags.filter(f => this.flagCell(f)).length} here`],
        ];
    }

    // ---- flag persistence (localStorage so flags survive the frequent reloads) ----
    loadFlags() {
        try { return JSON.parse(localStorage.getItem('gamev2_debug_flags') || '[]'); }
        catch (e) { return []; }
    }
    saveFlags() {
        try { localStorage.setItem('gamev2_debug_flags', JSON.stringify(this.flags)); }
        catch (e) { /* ignore quota/availability */ }
        this.labelsDirty = true;
    }
    findFlag(room, x, y) {
        return this.flags.find(f => f.room === room && f.x === x && f.y === y);
    }

    /** Where a flag sits in the room on screen (a district's flag shows in its stitched city), or null. */
    flagCell(f) {
        const rm = this.scene.roomManager;
        const at = rm.resolve(f.room, f.x, f.y);
        return at.room === rm.currentRoom ? at : null;
    }

    /** List every tile occupying a cell, formatted like the inspector. */
    tilesAt(gx, gy) {
        const GS = this.scene.GRID_SIZE;
        const names = (this.scene.config && this.scene.config.tileNames) || {};
        const hits = [];
        this.scene.roomManager.floorSprites.forEach(t => {
            const tx = t.getData('gridX'), ty = t.getData('gridY');
            const fw = Math.max(1, Math.round(t.width / GS));
            const fh = Math.max(1, Math.round(t.height / GS));
            if (gx >= tx && gx < tx + fw && gy >= ty && gy < ty + fh) {
                const label = names[t.texture.key] || t.texture.key;
                const anchor = (tx === gx && ty === gy) ? '' : ` (@${tx},${ty})`;
                hits.push(`${label} z${t.getData('layerZ')} d${Math.round(t.depth)}${t.getData('layerCollision') ? ' [COLL]' : ''}${anchor}`);
            }
        });
        // collider markers have no sprite: the cell is simply in the blocked set
        if (this.scene.roomManager.isBlocked(gx, gy)) hits.push('collider [COLL]');
        return hits;
    }

    /** Add/edit a note on the last-inspected cell (turns it into a flag). */
    addNote() {
        if (!this.lastCell) { this.info = 'click a cell first'; return; }
        const { x, y, room, tiles } = this.lastCell;
        const existing = this.findFlag(room, x, y);
        const note = window.prompt(`Note for ${room} (${x},${y}):`, existing ? existing.note : '');
        // the blocking prompt can swallow keyup events — unstick everything
        if (this.scene.input.keyboard.resetKeys) this.scene.input.keyboard.resetKeys();
        if (note === null) return;   // cancelled
        if (existing) { existing.note = note; existing.tiles = tiles; }
        else { this.flags.push({ room, x, y, note, tiles }); }
        this.saveFlags();
        this.info = `flagged (${x},${y}): ${note || '(no note)'}`;
    }

    clearFlags() {
        if (!this.flags.length) return;
        if (!window.confirm(`Clear all ${this.flags.length} flags?`)) return;
        this.flags = [];
        this.saveFlags();
        this.info = 'flags cleared';
    }

    /** Export every flag as CSV and download it. */
    exportCSV() {
        if (!this.flags.length) { this.info = 'no flags to export'; return; }
        const esc = (v) => `"${String(v).replace(/"/g, '""')}"`;
        const rows = [['room', 'x', 'y', 'note', 'tiles'].join(',')];
        this.flags.forEach(f => {
            rows.push([esc(f.room), f.x, f.y, esc(f.note || ''), esc((f.tiles || []).join(' ; '))].join(','));
        });
        const csv = rows.join('\n');
        try {
            const blob = new Blob([csv], { type: 'text/csv' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `gamev2_debug_flags_${Date.now()}.csv`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
            this.info = `exported ${this.flags.length} flags to CSV`;
        } catch (e) {
            console.log('[debug] CSV:\n' + csv);
            this.info = 'export failed; CSV dumped to console';
        }
    }

    rebuildLabels() {
        this.flagLabels.forEach(l => l.destroy());
        this.flagLabels = [];
        if (!this.on('grid')) return;
        const GS = this.scene.GRID_SIZE;
        this.flags.forEach(f => {
            const at = this.flagCell(f);
            if (!at) return;
            const label = this.scene.add.text(at.x * GS + 2, at.y * GS - 2, f.note || '(flag)', {
                fontSize: '12px', fill: '#ffff00', fontFamily: 'monospace',
                backgroundColor: 'rgba(0,0,0,0.75)', padding: { x: 2, y: 1 }
            });
            label.setOrigin(0, 1);
            label.setDepth(4002);
            label.uiScaleSkip = true;
            label.setResolution(1);
            this.flagLabels.push(label);
        });
        this.labelsDirty = false;
    }

    update() {
        if (!this.enabled) return;
        const s = this.scene, GS = s.GRID_SIZE, cam = s.cameras.main;

        // the cell under the mouse (in world space, so it follows a scrolling camera)
        if (!this.pinned && this.panel) {
            const ptr = s.input.activePointer;
            const w = ptr.positionToCamera ? ptr.positionToCamera(cam) : { x: ptr.worldX, y: ptr.worldY };
            const gx = Math.floor(w.x / GS), gy = Math.floor(w.y / GS);
            if (!this.cell || this.cell.x !== gx || this.cell.y !== gy || this.cellRoom !== s.roomManager.currentRoom) {
                this.cell = this.describe(gx, gy);
                this.cellRoom = s.roomManager.currentRoom;
                this.panel.renderCell();
            }
        }
        const now = Date.now();
        if (this.panel && now - this._synced >= 250) {
            this._synced = now;
            this.panel.sync();
        }

        if (!this.settings.grid) return;
        if (this.labelsDirty) this.rebuildLabels();

        // Redraw overlay: red = collidable cells, yellow = flagged cells.
        this.overlay.clear();
        const x0 = cam.scrollX, y0 = cam.scrollY, x1 = x0 + cam.width, y1 = y0 + cam.height;
        this.overlay.fillStyle(0xff0000, 0.3);
        this.overlay.lineStyle(1, 0xff0000, 0.5);
        // colliders are a set of cells, not sprites: ask it for the cells in view
        for (let gy = Math.floor(y0 / GS); gy * GS < y1; gy++) {
            for (let gx = Math.floor(x0 / GS); gx * GS < x1; gx++) {
                if (!s.roomManager.isBlocked(gx, gy)) continue;
                this.overlay.fillRect(gx * GS, gy * GS, GS, GS);
                this.overlay.strokeRect(gx * GS, gy * GS, GS, GS);
            }
        }
        // a wall on the line between two rows (#558): a line along the south side of its cell
        this.overlay.lineStyle(3, 0xff0000, 0.9);
        for (const xy of s.roomManager.blockedEdges) {
            const [gx, gy] = xy.split(',').map(Number);
            if ((gx + 1) * GS < x0 || gx * GS > x1 || (gy + 1) * GS < y0 || (gy + 1) * GS > y1) continue;
            this.overlay.lineBetween(gx * GS, (gy + 1) * GS, (gx + 1) * GS, (gy + 1) * GS);
        }
        this.overlay.fillStyle(0xffff00, 0.35);
        this.overlay.lineStyle(2, 0xffff00, 0.9);
        this.flags.forEach(f => {
            const at = this.flagCell(f);
            if (!at) return;
            const px = at.x * GS, py = at.y * GS;
            if (px < x1 && px + GS > x0 && py < y1 && py + GS > y0) {
                this.overlay.fillRect(px, py, GS, GS);
                this.overlay.strokeRect(px, py, GS, GS);
            }
        });
    }
}

/** Whether debug mode may be on at all: not on the online site, whose build sets window.GAME_ONLINE. */
DebugManager.allowed = (win) => !(win && win.GAME_ONLINE);

/** Is debug mode asked for by the URL: `?debug` or `?debug=<anything but 0>`. */
DebugManager.requested = (search) => {
    const p = new URLSearchParams(search || '');
    return p.has('debug') && p.get('debug') !== '0';
};

/** Every config room as { key, name }, sorted by key; with `filter`, those whose key or name contains it (any case). */
DebugManager.roomList = (config, filter) => {
    const f = String(filter || '').trim().toLowerCase();
    return Object.keys(config.rooms).sort()
        .map(key => ({ key, name: config.rooms[key].name || '' }))
        .filter(r => !f || r.key.toLowerCase().includes(f) || r.name.toLowerCase().includes(f));
};

/** A config room's size in cells, [w, h] (as GameScene.findWalkableNear counts it). */
DebugManager.roomCells = (config, room) => [
    Math.round((room.worldWidth || config.game.worldWidth) / config.game.gridSize),
    Math.round((room.worldHeight || config.game.worldHeight) / config.game.gridSize),
];

/**
 * Where a teleport to `room` aims, { x, y, given }, or null for a room config does not have. A cell given (x and
 * y both numbers) is floored and kept inside the room; otherwise the room's arrival cell: the player's start in
 * the start room, else where the first door into it lands, else the middle of the room.
 */
DebugManager.target = (config, room, x, y) => {
    const r = config.rooms[room];
    if (!r) return null;
    const [w, h] = DebugManager.roomCells(config, r);
    const clamp = (v, n) => Math.max(0, Math.min(n - 1, Math.floor(v)));
    if (Number.isFinite(x) && Number.isFinite(y)) return { x: clamp(x, w), y: clamp(y, h), given: true };
    const pl = config.player || {};
    if (room === pl.startRoom && Number.isFinite(pl.startX) && Number.isFinite(pl.startY)) {
        return { x: clamp(pl.startX, w), y: clamp(pl.startY, h), given: false };
    }
    for (const key of Object.keys(config.rooms)) {
        const door = (config.rooms[key].transporters || []).find(t => t.targetRoom === room);
        if (door) return { x: clamp(door.targetX, w), y: clamp(door.targetY, h), given: false };
    }
    return { x: Math.floor(w / 2), y: Math.floor(h / 2), given: false };
};

/** A typed whole number ("12,500", "¥300"), or null. */
DebugManager.amount = (raw) => {
    const n = parseInt(String(raw == null ? '' : raw).replace(/[^\d]/g, ''), 10);
    return isNaN(n) ? null : n;
};

/*
 * The state setters, each on a Shop: true when the value was set, false for bad input (nothing touched).
 * None saves; DebugManager.edit does.
 */
DebugManager.setMoney = (shop, raw) => {
    const n = DebugManager.amount(raw);
    if (n === null) return false;
    shop.money = n;
    return true;
};

DebugManager.setEnergy = (shop, raw) => {
    if (raw === '' || raw == null) return false;
    const n = Number(raw);
    if (!Number.isFinite(n)) return false;
    shop.energy = Energy.clamp(n);
    return true;
};

/** A count (0-99) of a catalogue item; 0 takes it away (and gets off it, when it is the bicycle being ridden). */
DebugManager.setItem = (shop, id, raw) => {
    const item = shop.itemById(id), n = DebugManager.amount(raw);
    if (!item || Shop.eatsIn(item) || n === null) return false;
    if (n > 0) shop.items[id] = Math.min(99, n);
    else {
        delete shop.items[id];
        if (shop.riding === id) shop.riding = null;
    }
    return true;
};

/** Hold `jobId` with `raw` merged tickets (blank: the job's saved count, or 0); '' quits the job. Other jobs' records are kept. */
DebugManager.setCareer = (shop, jobId, raw) => {
    if (jobId === '' || jobId == null) { shop.career = null; return true; }
    if (!Career.JOBS.some(job => job.id === jobId)) return false;
    const jobs = shop.career ? shop.career.jobs : {};
    const had = jobs[jobId] || null;
    const typed = DebugManager.amount(raw);
    const merged = typed !== null ? typed : (had ? had.merged : 0);
    shop.career = Shop.careerOf({ job: jobId, jobs: Object.assign({}, jobs,
        { [jobId]: { merged, shifts: had ? had.shifts : 0, earned: had ? had.earned : 0 } }) });
    return true;
};
