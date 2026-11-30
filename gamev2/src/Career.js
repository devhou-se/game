/**
 * Career — a software job in the office towers (issue #226): a way to earn
 * that is not fishing.
 *
 *   bump the desk, or the    it asks which job (Career.JOBS, issue #459) as the
 *   receptionist             receptionist says a line (issue #540): one more
 *                            screen of this overlay. Taking a job signs you
 *                            on to it (the saved `career` in the shop's blob is
 *                            the staff pass) or goes back to it; a toast says so.
 *   bump a lift, or step     it asks which floor of the tower (issue #452): the
 *   into its doors           `lift` screen of this overlay, top floor first, and
 *                            the floor picked is a door fade to its lift stop
 *                            (RoomManager.liftFloors). Without the pass the lobby's
 *                            lifts say a line pointing at the desk instead; upstairs
 *                            they answer anyone, so nobody is shut in. Stepping into
 *                            the doors is RoomManager.checkTransporter calling boardLift().
 *   sit at an office desk    the shift's ready screen (issue #454, Career.computer);
 *   and bump its computer    without the pass, or standing, a line instead.
 *
 * No shift starts at a lift: the office computer is the one way to the ready
 * screen (clockOn).
 *
 * Each job keeps its own record, {merged, shifts, earned}: the saved career is
 * { job, jobs: { id: record } }, `job` the one held. Taking a job again goes
 * back to its record as it was left; nothing is ever reset.
 *
 * A shift is Career.TICKETS tickets against a clock. Each ticket is a commit
 * line and a row of arrows: press them in order (arrows / WASD / the d-pad). A
 * wrong press fails the build and the row starts again, which costs time and
 * nothing else. Every ticket merged pays the level's `pay`; all of them before
 * the clock runs out is a clean shift, which ends there and pays the level's
 * `bonus` on top. The money reaches the wallet once, when the shift ends, and
 * nothing is saved while it runs.
 *
 * Lifetime tickets merged decide the title (Career.LEVELS): a higher one has
 * longer rows and better pay. The clock is one second an arrow, never under
 * twenty (Career.clockMs), so every level asks the same pace and what gets
 * harder is how much a miss throws away. The level is locked in as a shift
 * starts, as are the seconds a coffee adds (the `focus` effect kind).
 *
 * The Software Architect's shift (#491) is a diagram to fix instead of a row
 * (src/ArchitectDiagram.js, its JOBS row's `game: 'diagram'`): each ticket is
 * the spec drawn small and grey beside a board that draws it nearly right.
 * The arrows move a cursor, SPACE / ENTER picks up, places and links, and a
 * click or tap on a cell moves there and acts. Nothing is a miss; a progress
 * line says what is still off. The clock, the pay, the bonus, the result and
 * the one save are the shift's as above.
 *
 * The Designer's shift (issue #460) is the same shift of other tickets: each
 * is a layout (src/DesignerLayout.js), a small grid where the arrows move a
 * block a cell a press and SPACE / ENTER snaps it onto the guide that is lit.
 * The last guide snapped merges the ticket; a snap anywhere else is
 * MISALIGNED and the layout starts again. A job row's `game` says which game
 * its shift plays.
 *
 * One go is a "shift", never a sprint: SHIFT sprints.
 *
 * Presses are judged as directions, not keys, by Career.press. All the keys
 * are read in one place (Career.read), every frame the overlay is up, so no
 * press outlives its frame (#220): an arrow tapped on the ready screen is not
 * the first press of the shift.
 *
 * The desk, the lift and the computer are rules in the Interactions table (group 'career').
 * One answer per bump: a key held against the desk is the same bump until it
 * is let go, by the rule the offering box uses (ShrineVisit.fresh / .held).
 *
 * To take it out: delete this file, src/ArchitectDiagram.js, src/DesignerLayout.js and their lines in
 * index.html, the three 'career' rules in Interactions.js (give the lift its
 * `flavour` line back), the lines in GameScene (constructor, checkNPCInteraction, update, showCareer), the line in
 * InputHandler's overlay list, the Career branch in RoomManager.checkTransporter, the Career row in MenuManager, careerProgress in
 * AchievementManager, the `career` field in Shop.load / Shop.save, Shop.careerOf
 * and the `focus` effect kind (Canned Coffee has it).
 */
class Career {
    constructor(scene) {
        this.scene = scene;
        this.state = 'idle';        // idle | desk | lift | ready | playing | result
        this.objs = [];
        this.bump = null;           // the last bump { cell, dx, dy }, while its key is still down: a held key bumps every frame
        this.clockEvent = null;
        this.finishEvent = null;
        this.job = Career.JOBS[0];  // the job the shift in play is in, locked in with the level
        this.pick = 0;              // the desk's row picked, or the lift's
        this.floors = [];           // the lift's rows, RoomManager.liftFloors with a name each
        this.level = Career.LEVELS[0];
        this.merged = 0;            // tickets merged in the shift in play
        this.names = [];            // the shift's ticket names
        this.seq = [];              // the row being typed
        this.layouts = null;        // the Designer's shift: its five layouts
        this.layout = null;         // the one in play; null in a job that types rows
        this.at = 0;                // how far along it
        this.tickets = null;        // an architect's shift: its five tickets (ArchitectDiagram.shift)
        this.board = null;          // the board in play; null in a job that types rows
        this.diagram = null;        // what render built for the board: labels and cell rectangles
        this.flashUntil = 0;        // when BUILD FAILED / MERGED comes down
        this.outcome = null;        // the result screen's lines

        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({
            w: K.W, a: K.A, s: K.S, d: K.D,
            up: K.UP, down: K.DOWN, left: K.LEFT, right: K.RIGHT,
            space: K.SPACE, enter: K.ENTER, esc: K.ESC,
        });
    }

    isActive() { return this.state !== 'idle'; }

    /** Every key, read once: what went down since the last read. The only reader of the keys. */
    read() { return Career.read(this.keys, this.justDown); }

    money(n) { return this.scene.shop ? this.scene.shop.fmt(n) : `¥${n}`; }

    /** Pay into the persistent wallet and return the actual delta. */
    adjustWallet(delta) {
        if (!this.scene.shop) return 0;
        const before = this.scene.shop.money;
        this.scene.shop.money = Math.max(0, before + delta);
        this.scene.shop.save();
        this.scene.updateHUD();
        return this.scene.shop.money - before;
    }

    /**
     * Every frame, with the direction held right now: a bump whose key is still
     * down is still that bump. While the overlay is up the arrows are the
     * shift's, so the bump that opened it waits: closed with the lift's
     * direction down it is still that bump, not a new one.
     */
    hold(heading) {
        if (!this.isActive()) this.bump = ShrineVisit.held(this.bump, heading);
    }

    /**
     * The player bumped a cell: the desk's choice of jobs / the computer's shift / the lift's floors. True when there was something.
     * `bumped` is the cell the player walked into, when that was not the desk itself but the
     * receptionist who tends it (NPCManager.checkInteraction): the key held is judged by it.
     */
    check(gridX, gridY, bumped = { x: gridX, y: gridY }) {
        const scene = this.scene, shop = scene.shop;
        if (this.isActive() || scene.roomManager.isTransitioning) return false;
        if (scene.dialogueManager.isVisible() || (shop && shop.isVisible())) return false;
        const hit = scene.roomManager.interactionAt(gridX, gridY, 'career');
        if (!hit || !shop) return false;
        const cell = `${gridX},${gridY}`, fresh = ShrineVisit.fresh(this.bump, cell);
        const from = scene.player || {};
        this.bump = { cell, dx: Math.sign(bumped.x - from.gridX), dy: Math.sign(bumped.y - from.gridY) };
        if (!fresh) return true;
        if (hit.kind === 'desk') {
            this.read();    // the key held against the desk is not a press in the choice
            this.pick = Career.desk(shop.career).pick;
            this.state = 'desk';
            this.render();
            return true;
        }
        if (hit.kind === 'computer') {
            const out = Career.computer(shop.career, !!scene.roomManager.seatAt(from.gridX, from.gridY));
            if (out.line) shop.toast(out.line);
            else this.clockOn();
            return true;
        }
        return this.callLift();
    }

    /**
     * The player has stepped onto a tower lift's doors (RoomManager.checkTransporter):
     * the lift asks, as a bump does. The key that walked in is remembered as a bump
     * on the cell ahead, the lift's back wall, so held on after the list is left it
     * does not open it again. True when the lift answered.
     */
    boardLift() {
        const scene = this.scene, p = scene.player || {};
        if (this.isActive() || !scene.shop) return false;
        const dx = p.facingX || 0, dy = p.facingY || 0;
        this.bump = { cell: `${p.gridX + dx},${p.gridY + dy}`, dx, dy };
        return this.callLift();
    }

    /** The lift asks which floor: the list, or a line (no pass in the lobby). */
    callLift() {
        const scene = this.scene, rm = scene.roomManager;
        const out = Career.lift(scene.shop.career, RoomManager.liftFloors(rm.rooms, scene.config.rooms, rm.currentRoom));
        if (out.line) {
            scene.shop.toast(out.line);
            return true;
        }
        this.read();    // the key that bumped or walked in is not a press in the list
        this.floors = out.rows;
        this.pick = out.pick;
        this.state = 'lift';
        this.render();
        return true;
    }

    /** Take the lift to row `i` (the one picked, or tapped): a door fade to its stop; the floor you are on does nothing. */
    go(i = this.pick) {
        const floor = this.floors[i];
        this.leave();
        if (floor && !floor.here) this.scene.roomManager.switchRoom(floor.room, floor.x, floor.y);
    }

    /** The shift's ready screen. The office computer opens it, from its chair (issue #454). */
    clockOn() {
        this.read();    // the key that got here is not a press in the overlay
        this.state = 'ready';
        this.render();
    }

    /** Take the desk's job `i` (the row picked, or the one tapped): signed on, or back to its record. */
    take(i = this.pick) {
        const shop = this.scene.shop, out = Career.signOn(shop.career, Career.JOBS[i].id);
        if (out.career) {
            shop.career = out.career;
            shop.save();
        }
        this.leave();
        shop.toast(out.line);
    }

    begin() {
        const shop = this.scene.shop;
        this.clearTimers();
        // the job, the title and the coffee are locked in as the shift starts
        this.job = Career.jobOf(shop.career);
        this.level = Career.levelOf(Career.recordOf(shop.career).merged, this.job.levels);
        this.clockMs = Career.clockMs(this.level.len, shop.buff('focus'));
        this.merged = 0;
        this.tickets = this.job.game === 'diagram' ? ArchitectDiagram.shift(this.level.len, Math.random) : null;
        this.board = this.tickets ? this.tickets[0].board : null;
        this.layouts = this.job.game === 'layout' ? DesignerLayout.shift(this.level.len, Math.random) : null;
        this.layout = this.layouts ? this.layouts[0] : null;
        const sheet = this.tickets || this.layouts;
        this.names = this.tickets ? this.tickets.map(t => t.spec.name) : this.layouts ? this.layouts.map(l => l.name) : Career.names(Math.random);
        this.seq = sheet ? [] : Career.sequence(this.level.len, Math.random);
        this.at = 0;
        this.state = 'playing';
        this.deadline = this.scene.time.now + this.clockMs;
        this.clockEvent = this.scene.time.addEvent({
            delay: 100,
            loop: true,
            callback: () => this.updateClock(),
        });
        this.finishEvent = this.scene.time.delayedCall(this.clockMs, () => this.finish(false));
        this.paint();
    }

    updateClock() {
        if (this.state !== 'playing') return;
        const remainingMs = Math.max(0, this.deadline - this.scene.time.now);
        this.clockText.setText(`${(remainingMs / 1000).toFixed(1)}s`);
        if (this.flashUntil && this.scene.time.now >= this.flashUntil) {
            this.flashUntil = 0;
            this.statusText.setText('');
        }
    }

    /** BUILD FAILED / MERGED under the clock, for a moment. */
    flash(value, color) {
        this.flashUntil = this.scene.time.now + Career.FLASH_MS;
        this.statusText.setText(value);
        this.statusText.setFill(color);
    }

    /** The shift is over: by the fifth merge (`clean`), the clock, or ESC (`quit`). Pays once. */
    finish(clean, quit) {
        if (this.state !== 'playing') return;
        const shop = this.scene.shop, achievements = this.scene.achievementManager;
        this.clearTimers();
        const done = () => (achievements ? achievements.careerProgress() : []).filter(a => a.complete).map(a => a.name);
        const before = done();
        const out = Career.settle(Career.recordOf(shop.career), this.level, this.merged, clean, this.job.levels);
        shop.career = Career.booked(shop.career, out.record);
        this.adjustWallet(out.pay + out.bonus);
        this.outcome = {
            head: clean ? 'SHIFT COMPLETE' : quit ? 'CLOCKED OFF' : 'TIME\'S UP',
            merged: this.merged, pay: out.pay, bonus: out.bonus, promoted: out.promoted,
        };
        this.state = 'result';
        this.paint();
        const fresh = done().filter(name => !before.includes(name));
        if (fresh.length) shop.toast('★ achievement: ' + fresh.join(' + '));
    }

    clearTimers() {
        for (const event of [this.clockEvent, this.finishEvent]) {
            if (event) event.remove();
        }
        this.clockEvent = null;
        this.finishEvent = null;
    }

    /** Close the overlay. A shift still running is dropped unpaid (only a reset does that: ESC clocks off first). */
    leave() {
        this.clearTimers();
        this.state = 'idle';
        this.objs.forEach(o => o.destroy());
        this.objs = [];
        this.row = null;
        this.jobRows = null;
        this.floorRows = null;
        this.tickets = null;
        this.board = null;
        this.diagram = null;
        this.layout = null;
        this.layouts = null;
        this.read();    // the key that closed it is not a press in the world
    }

    handleInput() { this.act(this.read()); }

    /** One frame of input, as Career.read hands it over: { dirs, held, confirm, esc }. */
    act({ dirs, held, confirm, esc }) {
        if (this.state === 'desk') {
            if (esc) return this.leave();
            if (confirm) return this.take();
            const next = Career.choose(this.pick, dirs);
            if (next !== this.pick) {
                this.pick = next;
                this.paint();
            }
            return;
        }
        if (this.state === 'lift') {
            if (esc) return this.leave();
            if (confirm) return this.go();
            const next = Career.choose(this.pick, dirs, this.floors.length);
            if (next !== this.pick) {
                this.pick = next;
                this.paint();
            }
            return;
        }
        if (this.state === 'ready') {
            if (esc) return this.leave();
            if (confirm) return this.begin();
            return;
        }
        if (this.state === 'result') {
            if (esc) return this.leave();
            if (confirm) {
                this.state = 'ready';
                this.paint();
            }
            return;
        }
        if (this.state !== 'playing') return;
        if (esc) return this.finish(false, true);
        if (this.board) return this.setBoard(ArchitectDiagram.frame(this.board, { dirs, held, confirm }, Hints.touch(this.scene)));
        if (this.layout) return this.actLayout({ dirs, held, confirm });
        const out = Career.press(this.seq, this.at, dirs, held);
        if (!out) return;
        if (out === 'step') {
            this.at++;
            return this.paintRow();
        }
        if (out === 'miss') {
            this.at = 0;
            this.flash('BUILD FAILED', '#ff6b6b');
            return this.paintRow();
        }
        this.merged++;
        if (this.merged >= Career.TICKETS) return this.finish(true);
        this.seq = Career.sequence(this.level.len, Math.random);
        this.at = 0;
        this.paint();
        this.flash('MERGED', '#5fd38d');
    }

    /** A click or tap on board cell (x, y) in an architect's shift: the cursor goes there and acts. */
    tapCell(x, y) {
        if (this.state !== 'playing' || !this.board) return;
        this.setBoard(ArchitectDiagram.tap(this.board, x, y));
    }

    /** The board after a frame or a tap: drawn again, or the ticket merged when it matches its spec. */
    setBoard(next) {
        if (next === this.board) return;
        this.board = next;
        if (!ArchitectDiagram.judge(this.tickets[this.merged].spec, next).match) return this.paintRow();
        this.merged++;
        if (this.merged >= Career.TICKETS) return this.finish(true);
        this.board = this.tickets[this.merged].board;
        this.paint();
        this.flash('MERGED', '#5fd38d');
    }

    /** One frame of the Designer's shift: the block moved, a guide snapped, MISALIGNED, or the layout merged. */
    actLayout(input) {
        const { layout, out } = DesignerLayout.frame(this.layout, input);
        if (!out) return;
        this.layout = layout;
        if (out === 'miss') this.flash('MISALIGNED', '#ff6b6b');
        if (out !== 'done') return this.paintRow();
        this.merged++;
        if (this.merged >= Career.TICKETS) return this.finish(true);
        this.layout = this.layouts[this.merged];
        this.paint();
        this.flash('MERGED', '#5fd38d');
    }

    /** Build the overlay: the dimmer, the panel and every line a screen can show. `paint` fills them in. */
    render() {
        const scene = this.scene, cam = scene.cameras.main, W = cam.width, H = cam.height;
        const lift = this.state === 'lift';
        // the lift's list is a smaller panel: four floors are the desk's height, which fits a landscape phone
        const pw = lift ? 560 : 760, ph = lift ? 184 + 76 * this.floors.length : 490, px = (W - pw) / 2, py = (H - ph) / 2;
        const objs = this.objs;
        // the overlay is built afresh every time it opens, and the job cannot change while it is up
        const diagram = Career.jobOf(scene.shop.career).game === 'diagram';
        this.origin = { x: px, y: py };

        const overlay = scene.add.graphics();
        overlay.fillStyle(0x000000, 0.82); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);

        const panel = scene.add.graphics();
        panel.fillStyle(0x10161c, 1); panel.fillRect(px, py, pw, ph);
        panel.lineStyle(3, 0x5fd38d, 1); panel.strokeRect(px, py, pw, ph);
        panel.setScrollFactor(0); panel.setDepth(2001);
        panel.setInteractive(new Phaser.Geom.Rectangle(px, py, pw, ph), Phaser.Geom.Rectangle.Contains);
        objs.push(panel);

        const text = (y, size, bold, color, x) => {
            const o = scene.add.text(x === undefined ? W / 2 : px + x, py + y, '', {
                fontSize: size,
                fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono',
                align: 'center',
            });
            o.setOrigin(0.5, 0.5); o.setResolution(1);
            o.setScrollFactor(0); o.setDepth(2002); objs.push(o); return o;
        };

        // the desk: one strip a job, a click or tap on it takes the job (StationPicker's rows)
        this.jobRows = lift ? null : Career.JOBS.map((job, i) => {
            const y = 176 + 84 * i;
            const hit = scene.add.rectangle(W / 2, py + y, pw - 48, 72, 0xffffff, 0);
            hit.setScrollFactor(0); hit.setDepth(2002); objs.push(hit);
            hit.setInteractive({ useHandCursor: true });
            hit.on('pointerdown', () => { if (this.state === 'desk') this.take(i); });
            return { hit, name: text(y - 14, '24px', true), line: text(y + 16, '18px', false, '#9aa7b0') };
        });
        // the lift: one strip a floor, a click or tap on it goes there
        this.floorRows = !lift ? null : this.floors.map((floor, i) => {
            const y = 164 + 76 * i;
            const hit = scene.add.rectangle(W / 2, py + y, pw - 48, 64, 0xffffff, 0);
            hit.setScrollFactor(0); hit.setDepth(2002); objs.push(hit);
            hit.setInteractive({ useHandCursor: true });
            hit.on('pointerdown', () => { if (this.state === 'lift') this.go(i); });
            return { hit, name: text(y, '24px', true) };
        });
        this.noteText = text(414, '16px', false, '#9aa7b0');
        this.headText = text(44, '32px', true, '#5fd38d');
        this.nameText = text(100, '26px', true);
        // the ready screen
        this.termsText = text(176, '20px', false, '#dddddd');
        this.rulesText = text(222, '16px', false, '#9aa7b0');
        this.coffeeText = text(274, '18px', true, '#ffd700');
        // a shift: the row of arrows, the clock, BUILD FAILED / MERGED
        this.row = scene.add.graphics();
        this.row.setScrollFactor(0); this.row.setDepth(2002); objs.push(this.row);
        this.rowGeometry = { x: W / 2, y: py + 196 };
        this.clockText = diagram ? text(336, '30px', true, undefined, 172) : text(296, '30px', true);
        this.statusText = diagram ? text(382, '26px', true, undefined, 172) : text(356, '26px', true);
        // an architect's shift: the spec's and the board's labels over the row's Graphics, and a rectangle a
        // board cell that a click or tap acts on (the desk's rows' way)
        this.diagram = null;
        if (diagram) {
            const A = ArchitectDiagram, B = Career.BOARD;
            const most = (k) => Math.max(...A.SHAPES.map(s => s[k]));
            const many = (n, make) => Array.from({ length: n }, make);
            this.diagram = {
                spec: many(most('boxes'), () => text(0, '16px', false, '#9aa7b0')),
                boxes: many(most('boxes'), () => text(0, '18px', true)),
                tray: many(most('defects'), () => text(0, '18px', true, '#9aa7b0')),
                specTitle: text(144, '16px', false, '#9aa7b0', 172),
                trayTitle: text(351, '16px', false, '#9aa7b0', 416),
                cells: A.cells(A.COLS, A.ROWS).map(({ x, y }) => {
                    const hit = scene.add.rectangle(px + B.x + (x + 0.5) * B.w, py + B.y + (y + 0.5) * B.h, B.w, B.h, 0xffffff, 0);
                    hit.setScrollFactor(0); hit.setDepth(2002); objs.push(hit);
                    hit.setInteractive({ useHandCursor: true });
                    hit.on('pointerdown', () => this.tapCell(x, y));
                    return hit;
                }),
            };
            this.diagram.specTitle.setText('spec');
            this.diagram.trayTitle.setText('to place');
        }
        // the result
        this.payText = text(180, '34px', true, '#ffd700');
        this.bonusText = text(232, '22px', true, '#5fd38d');
        this.nextText = text(310, '22px', true);
        // each screen's hint is its own line
        this.hintText = text(ph - 26, '16px', false, '#999999');
        this.paint();
    }

    /** Fill the overlay in for the state it is in. */
    paint() {
        const scene = this.scene, shop = scene.shop, state = this.state;
        const put = (o, value, color) => {
            o.setText(value || '');
            o.setVisible(!!value);
            if (color) o.setFill(color);
        };
        const desk = state === 'desk', lift = state === 'lift', ready = state === 'ready', playing = state === 'playing', result = state === 'result';
        // at the desk, and in the lift upstairs, there may be no career yet: nothing there reads the record
        const job = playing ? this.job : Career.jobOf(shop.career), record = Career.recordOf(shop.career);
        const level = desk || lift ? null : playing ? this.level : Career.levelOf(record.merged, job.levels);
        const focus = ready ? shop.buff('focus') : 0;
        const layout = job.game === 'layout';

        put(this.headText, desk ? 'RECEPTION' : lift ? 'LIFT' : ready ? job.floor.toUpperCase()
            : playing ? `TICKET ${this.merged + 1}/${Career.TICKETS}` : this.outcome.head);
        put(this.nameText, desk ? 'which job would you like?' : lift ? 'which floor?' : ready ? level.title
            : playing ? this.names[this.merged] : `${this.outcome.merged}/${Career.TICKETS} merged`);
        const rows = Career.desk(shop.career).rows;
        (this.jobRows || []).forEach((o, i) => {
            const row = rows[i], picked = desk && i === this.pick;
            put(o.name, desk && (picked ? `[ ${row.name} ]` : row.name), picked ? '#ffd700' : '#ffffff');
            put(o.line, desk && row.line, row.current ? '#5fd38d' : '#9aa7b0');
            o.hit.setFillStyle(0xffffff, picked ? 0.08 : 0);
            o.hit.setVisible(desk);
        });
        (this.floorRows || []).forEach((o, i) => {
            const row = this.floors[i], picked = lift && i === this.pick;
            const name = row.name + (row.here ? ' · you are here' : '');
            put(o.name, lift && (picked ? `[ ${name} ]` : name), picked ? '#ffd700' : row.here ? '#9aa7b0' : '#ffffff');
            o.hit.setFillStyle(0xffffff, picked ? 0.08 : 0);
            o.hit.setVisible(lift);
        });
        put(this.noteText, desk && 'each job keeps its own tickets, shifts and pay');
        put(this.termsText, ready && Career.terms(level, focus, n => this.money(n)));
        const diagram = job.game === 'diagram';
        put(this.rulesText, ready && (diagram ? ArchitectDiagram.RULES : layout ? DesignerLayout.RULES : 'press the arrows in order. a wrong one fails the build and the ticket starts again'));
        put(this.coffeeText, ready && focus > 0 && `coffee: +${focus}s on the clock`);
        put(this.clockText, playing && `${(this.clockMs / 1000).toFixed(1)}s`);
        this.flashUntil = 0;
        this.statusText.setText('');
        this.statusText.setVisible(playing);
        put(this.payText, result && `+${this.money(this.outcome.pay)}`);
        put(this.bonusText, result && this.outcome.bonus > 0 && `clean shift +${this.money(this.outcome.bonus)}`);
        const next = result && Career.next(record.merged, job.levels);
        put(this.nextText, result && (this.outcome.promoted ? `PROMOTED: ${this.outcome.promoted}`
            : next ? `${next.left} more to ${next.title}` : ''), result && this.outcome.promoted ? '#ffd700' : '#9aa7b0');
        put(this.hintText, Hints.text(scene, desk ? '↑/↓ to choose    SPACE to take the job    ESC to leave'
            : lift ? '↑/↓ to choose    SPACE to go    ESC to leave'
            : ready ? 'SPACE to start    ESC to leave'
            : playing ? (diagram ? 'arrows to move    SPACE or click two boxes to link or cut    ESC to clock off' : layout ? 'arrows to move    SPACE to snap    ESC to clock off' : 'arrows to type    ESC to clock off')
            : 'SPACE for another shift    ESC to leave'));
        this.paintRow();
        if (playing) this.updateClock();
    }

    /** The row of arrows: typed ones green, the one wanted white in a box, the rest grey. Empty off shift. */
    paintRow() {
        const g = this.row;
        if (!g) return;
        g.clear();
        this.paintDiagram(g);
        if (this.state !== 'playing') return;
        if (this.layout) return this.paintLayout(g);
        if (this.board) return;
        const cell = Career.CELL, n = this.seq.length, left = this.rowGeometry.x - (n * cell) / 2, top = this.rowGeometry.y - cell / 2;
        this.seq.forEach((dir, i) => {
            const cx = left + i * cell + cell / 2, cy = top + cell / 2;
            g.fillStyle(i < this.at ? 0x5fd38d : i === this.at ? 0xffffff : 0x4a5560, 1);
            const [head, stem] = Career.arrow(dir, cx, cy);
            g.fillTriangle(...head);
            g.fillRect(...stem);
            if (i === this.at) {
                g.lineStyle(2, 0xffffff, 1);
                g.strokeRect(left + i * cell + 3, top + 3, cell - 6, cell - 6);
            }
        });
    }

    /**
     * An architect's ticket on `g`: the spec small and grey on the left, the
     * board on the right in the same cells (so a defect is a difference you can
     * see), the tray under it and the progress line. Hidden off shift.
     */
    paintDiagram(g) {
        const d = this.diagram;
        if (!d) return;
        const on = this.state === 'playing' && !!this.board;
        const labels = d.spec.concat(d.boxes, d.tray);
        for (const o of labels.concat([d.specTitle, d.trayTitle])) o.setVisible(false);
        d.cells.forEach(c => c.setVisible(on));
        if (!on) return;
        const t = this.tickets[this.merged], b = this.board, S = Career.SPEC, B = Career.BOARD;
        const sx = this.origin.x + S.x, sy = this.origin.y + S.y, bx = this.origin.x + B.x, by = this.origin.y + B.y;
        const sc = (c) => [sx + (c.x + 0.5) * S.w, sy + (c.y + 0.5) * S.h];
        const bc = (c) => [bx + (c.x + 0.5) * B.w, by + (c.y + 0.5) * B.h];
        const label = (o, value, [x, y], color) => { o.setText(value); o.setPosition(x, y); if (color) o.setFill(color); o.setVisible(true); };
        // 1. the spec: its links first, so the boxes cover their ends
        d.specTitle.setVisible(true);
        g.lineStyle(1, 0x2a333c, 1);
        g.strokeRect(sx, sy, b.cols * S.w, b.rows * S.h);
        const planOf = (kind) => t.plan.find(p => p.kind === kind);
        g.lineStyle(2, 0x9aa7b0, 1);
        for (const key of t.spec.links) {
            const [p, q] = ArchitectDiagram.ends(key).map(planOf);
            g.lineBetween(...sc(p), ...sc(q));
        }
        t.plan.forEach((p, i) => {
            const [cx, cy] = sc(p);
            g.fillStyle(0x10161c, 1); g.fillRect(cx - S.bw / 2, cy - S.bh / 2, S.bw, S.bh);
            g.lineStyle(2, 0x9aa7b0, 1); g.strokeRect(cx - S.bw / 2, cy - S.bh / 2, S.bw, S.bh);
            label(d.spec[i], p.kind, [cx, cy]);
        });
        // 2. the board: the grid, the links, the boxes (the held one gold), then the cursor
        g.lineStyle(1, 0x2a333c, 1);
        for (const c of ArchitectDiagram.cells(b.cols, b.rows)) g.strokeRect(bx + c.x * B.w, by + c.y * B.h, B.w, B.h);
        const boxOf = (kind) => b.boxes.find(o => o.kind === kind);
        g.lineStyle(4, 0x5fd38d, 1);
        for (const key of b.links) {
            const [p, q] = ArchitectDiagram.ends(key).map(boxOf);
            if (p && q) g.lineBetween(...bc(p), ...bc(q));
        }
        b.boxes.forEach((o, i) => {
            const [cx, cy] = bc(o), held = o.kind === b.held;
            g.fillStyle(0x1c2630, 1); g.fillRect(cx - B.bw / 2, cy - B.bh / 2, B.bw, B.bh);
            g.lineStyle(held ? 3 : 2, held ? 0xffd700 : 0x9aa7b0, 1); g.strokeRect(cx - B.bw / 2, cy - B.bh / 2, B.bw, B.bh);
            label(d.boxes[i], o.kind, [cx, cy], held ? '#ffd700' : '#ffffff');
        });
        g.lineStyle(3, 0xffffff, 1);
        g.strokeRect(bx + b.cursor.x * B.w + 2, by + b.cursor.y * B.h + 2, B.w - 4, B.h - 4);
        // 3. the tray: what is still to place, beside its title
        d.trayTitle.setVisible(b.tray.length > 0);
        b.tray.forEach((kind, i) => {
            const x = bx + B.w * (1 + i) + 6, y = this.origin.y + 335;
            g.lineStyle(2, 0x4a5560, 1); g.strokeRect(x, y, 76, 32);
            label(d.tray[i], kind, [x + 38, y + 16]);
        });
        // 4. how far it has got
        this.noteText.setText(ArchitectDiagram.progress(t.spec, b));
        this.noteText.setVisible(true);
    }

    /** The Designer's grid: guides snapped green, the lit one in white, the rest grey, and the block on top. */
    paintLayout(g) {
        const L = this.layout, cell = DesignerLayout.CELL;
        const left = this.rowGeometry.x - (L.cols * cell) / 2, top = this.rowGeometry.y - (L.rows * cell) / 2;
        const at = (c, inset) => [left + c.x * cell + inset, top + c.y * cell + inset, cell - 2 * inset, cell - 2 * inset];
        g.lineStyle(2, 0x2a333c, 1);    // 2 px: a 1 px line is lost where the overlay is drawn smaller, on a phone
        for (const c of DesignerLayout.cells(L.cols, L.rows)) g.strokeRect(...at(c, 0));
        for (const m of DesignerLayout.marks(L)) {
            if (m.mark === 'done') {
                g.fillStyle(0x5fd38d, 1); g.fillRect(...at(m, 4));
            } else if (m.mark === 'later') {
                g.lineStyle(2, 0x4a5560, 1); g.strokeRect(...at(m, 4));
            } else if (m.mark === 'next') {
                g.lineStyle(3, 0xffffff, 1); g.strokeRect(...at(m, 4));
            } else {
                // the dark ring keeps the block apart from a green guide, where it sits after every snap
                g.fillStyle(0x10161c, 1); g.fillRect(...at(m, 8));
                g.fillStyle(0xffd700, 1); g.fillRect(...at(m, 12));
            }
        }
    }
}

/**
 * The ladder: the title held from `at` lifetime tickets merged, the length of
 * its rows, what a merged ticket pays and what a clean shift adds. Pay per key
 * press rises with every step, with and without the bonus, so a promotion is
 * never a pay cut (career.test.js holds it to that, and pins the two ends of
 * the balance table in docs/shop-and-economy.md).
 */
Career.LEVELS = [
    { title: 'Intern',             at: 0,   len: 3, pay: 10,  bonus: 30 },
    { title: 'Junior Engineer',    at: 10,  len: 4, pay: 20,  bonus: 50 },
    { title: 'Engineer',           at: 25,  len: 5, pay: 35,  bonus: 75 },
    { title: 'Senior Engineer',    at: 50,  len: 6, pay: 55,  bonus: 100 },
    { title: 'Staff Engineer',     at: 90,  len: 7, pay: 80,  bonus: 125 },
    { title: 'Principal Engineer', at: 150, len: 8, pay: 110, bonus: 200 },
];

/**
 * The jobs the desk offers, in its order (issue #459): the name, the floor the
 * lift goes up to, the job's own ladder and, when it has one, its own `game`
 * ('layout': the Designer's, 'diagram': the Architect's; none is the arrow row).
 * Every ladder has the engineer's thresholds and `len`, because `len` sets the
 * clock in every game (and the diagram's size, ArchitectDiagram.SHAPES); a clean shift pays
 * the same in every job (5 x pay + bonus), so no job out-earns another played
 * well; what differs is the split: the Designer is paid mostly for the clean
 * shift, the Architect mostly by the ticket. In each ladder pay, pay a press
 * and a clean shift's pay a press rise at every step (career.test.js).
 *
 * `game` says what a shift plays: none is the row of arrows; 'layout' is the
 * Designer's grid (src/DesignerLayout.js), a layout costing the presses of a
 * row, so the clock and the pay hold; 'diagram' is the Architect's board
 * (src/ArchitectDiagram.js), a ticket costing the same.
 */
Career.JOBS = [
    { id: 'engineer', name: 'Software Engineer', floor: 'engineering', levels: Career.LEVELS },
    { id: 'designer', name: 'Designer', floor: 'design', game: 'layout', levels: [
        { title: 'Design Intern',       at: 0,   len: 3, pay: 8,   bonus: 40 },
        { title: 'Junior Designer',     at: 10,  len: 4, pay: 16,  bonus: 70 },
        { title: 'Designer',            at: 25,  len: 5, pay: 30,  bonus: 100 },
        { title: 'Senior Designer',     at: 50,  len: 6, pay: 45,  bonus: 150 },
        { title: 'Lead Designer',       at: 90,  len: 7, pay: 65,  bonus: 200 },
        { title: 'Art Director',        at: 150, len: 8, pay: 90,  bonus: 300 },
    ] },
    { id: 'architect', name: 'Software Architect', floor: 'architecture', game: 'diagram', levels: [
        { title: 'Trainee Architect',   at: 0,   len: 3, pay: 12,  bonus: 20 },
        { title: 'Junior Architect',    at: 10,  len: 4, pay: 24,  bonus: 30 },
        { title: 'Architect',           at: 25,  len: 5, pay: 40,  bonus: 50 },
        { title: 'Senior Architect',    at: 50,  len: 6, pay: 62,  bonus: 65 },
        { title: 'Principal Architect', at: 90,  len: 7, pay: 90,  bonus: 75 },
        { title: 'Chief Architect',     at: 150, len: 8, pay: 125, bonus: 125 },
    ] },
];

/** Tickets in a shift. */
Career.TICKETS = 5;
/** The clock: this long for every arrow in the shift... */
Career.ARROW_MS = 1000;
/** ...and never less than this. */
Career.MIN_CLOCK_MS = 20000;
/** How long BUILD FAILED / MERGED stays up. */
Career.FLASH_MS = 600;
/** The side of one arrow's cell in the row, canvas px (8 arrows = 448 of the panel's 760). */
Career.CELL = 56;
/** An architect's shift, panel px (the panel is 760 x 490): the spec's and the board's origin, cell and box. */
Career.SPEC = { x: 36, y: 160, w: 68, h: 44, bw: 60, bh: 30 };
Career.BOARD = { x: 372, y: 132, w: 88, h: 64, bw: 76, bh: 44 };

Career.DIRS = ['up', 'down', 'left', 'right'];
Career.OPPOSITE = { up: 'down', down: 'up', left: 'right', right: 'left' };
/** A direction is its arrow key or its WASD key: the names of `keys` as the constructor adds them. */
Career.KEYS = { up: ['up', 'w'], down: ['down', 's'], left: ['left', 'a'], right: ['right', 'd'] };

/** What the tickets are called. Lower case, ASCII, 40 characters at most; nobody's name. */
Career.TICKET_NAMES = [
    'fix: the login button does nothing',
    'chore: bump left-pad',
    'revert: "fix: the login button"',
    'fix: off by one in the pager',
    'feat: dark mode, again',
    'fix: typo in the readme',
    'chore: delete the commented-out code',
    'fix: it works on my machine now',
    'test: skip the flaky one',
    'refactor: rename utils to helpers',
    'fix: timezones',
    'feat: add a loading spinner',
    'chore: update the lockfile',
    'fix: null check the null check',
    'docs: explain what this even does',
    'perf: cache it and hope',
    'fix: the cache',
    'style: tabs to spaces',
    'ci: retry until green',
    'feat: a button that says ok',
];

/** The JOBS row with this id; the first (the engineer) for anything else. */
Career.job = (id) => Career.JOBS.find(job => job.id === id) || Career.JOBS[0];

/** The job a saved career holds (the engineer with none). */
Career.jobOf = (career) => Career.job(career && career.job);

/** The held job's record, {merged, shifts, earned}, or null when never hired. */
Career.recordOf = (career) => (career ? career.jobs[career.job] : null);

/** A new career with the held job's record replaced by `record`. */
Career.booked = (career, record) => ({ job: career.job, jobs: Object.assign({}, career.jobs, { [career.job]: record }) });

/** The `levels` row (a job's ladder; the engineer's by default) for `merged` lifetime tickets: the last one whose `at` it has reached. */
Career.levelOf = (merged, levels = Career.LEVELS) => {
    const n = Number(merged) || 0;
    return levels.reduce((best, level) => (level.at <= n ? level : best), levels[0]);
};

/** The next promotion on `levels` as { title, left } (tickets still to merge), or null at the top. */
Career.next = (merged, levels = Career.LEVELS) => {
    const up = levels[levels.indexOf(Career.levelOf(merged, levels)) + 1];
    return up ? { title: up.title, left: up.at - (Number(merged) || 0) } : null;
};

/** A shift's clock in ms for rows of `len`: one ARROW_MS an arrow, never under MIN_CLOCK_MS, plus `focus` seconds. */
Career.clockMs = (len, focus) => Math.max(Career.MIN_CLOCK_MS, Career.TICKETS * len * Career.ARROW_MS) + 1000 * (focus || 0);

/** The ready screen's line of terms for a level, with `focus` seconds on the clock; `fmt` words the yen. */
Career.terms = (level, focus, fmt) =>
    `${Career.TICKETS} tickets · ${Math.round(Career.clockMs(level.len, focus) / 1000)}s · ${fmt(level.pay)} a ticket · +${fmt(level.bonus)} for a clean shift`;

/** A row of `len` directions from `rand` (0..1): never three the same in a row. */
Career.sequence = (len, rand) => {
    const seq = [];
    while (seq.length < len) {
        const n = seq.length;
        const pool = n >= 2 && seq[n - 1] === seq[n - 2] ? Career.DIRS.filter(d => d !== seq[n - 1]) : Career.DIRS;
        seq.push(pool[Math.min(pool.length - 1, Math.floor(rand() * pool.length))]);
    }
    return seq;
};

/** A shift's ticket names from `rand`: TICKETS of TICKET_NAMES, no two the same. */
Career.names = (rand) => {
    const left = Career.TICKET_NAMES.slice(), out = [];
    while (out.length < Career.TICKETS) {
        out.push(left.splice(Math.min(left.length - 1, Math.floor(rand() * left.length)), 1)[0]);
    }
    return out;
};

/**
 * Read every key once: { dirs, held, confirm, esc }. `dirs` is the directions
 * with a key that went down since the last read, `held` the ones with a key
 * down that did not, `confirm` SPACE or ENTER just down, `esc` ESC just down.
 * JustDown stays raised until it is read (#220), so every key is read on every
 * call and nothing short-circuits: W and ↑ pressed together are one `up` now
 * and nothing on the next read.
 */
Career.read = (keys, justDown = Phaser.Input.Keyboard.JustDown) => {
    const dirs = [], held = [];
    for (const dir of Career.DIRS) {
        const pair = Career.KEYS[dir].map(name => keys[name]);
        const went = pair.map(key => justDown(key));
        if (went.some(Boolean)) dirs.push(dir);
        else if (pair.some(key => key.isDown)) held.push(dir);
    }
    const space = justDown(keys.space), enter = justDown(keys.enter);
    return { dirs, held, confirm: space || enter, esc: justDown(keys.esc) };
};

/**
 * Judge one frame's presses against `seq` at index `at`: null (nothing),
 * 'step', 'merged' (the step that finishes the row) or 'miss'. `dirs` went
 * down this frame, `held` were down already (omit it and nothing is forgiven).
 *
 *   1. no direction: nothing.
 *   2. more than two, or two opposite ones: a miss. Slapping every key is not
 *      an answer; a perpendicular pair is what the d-pad sends for a touch on
 *      a diagonal.
 *   3. the one wanted is among them: a step.
 *   4. the arrow just typed is still held and every direction is across it:
 *      nothing. That is a thumb rolling off the arrow it pressed into the
 *      next diagonal, or sliding round the pad's rim; the d-pad sends a
 *      keydown for it and it was never a press.
 *   5. anything else: a miss.
 */
Career.press = (seq, at, dirs, held) => {
    if (!dirs || !dirs.length) return null;
    if (dirs.length > 2 || (dirs.length === 2 && Career.OPPOSITE[dirs[0]] === dirs[1])) return 'miss';
    if (dirs.includes(seq[at])) return at + 1 >= seq.length ? 'merged' : 'step';
    const last = at > 0 ? seq[at - 1] : null;
    const across = (dir) => dir !== last && dir !== Career.OPPOSITE[last];
    if (last && held && held.includes(last) && dirs.every(across)) return null;
    return 'miss';
};

/** "12 tickets merged". */
Career.count = (merged) => `${merged} ${merged === 1 ? 'ticket' : 'tickets'} merged`;

/** A record in one line, on `levels`: the title, the tickets, what is left to the next one. */
Career.status = (record, levels = Career.LEVELS) => {
    const level = Career.levelOf(record.merged, levels), next = Career.next(record.merged, levels);
    return `${level.title} · ${Career.count(record.merged)} · ` +
        (next ? `${next.left} more to ${next.title}` : 'nowhere left to go but meetings');
};

/**
 * The reception desk takes job `id`: { fresh, career, line }, never changing
 * the `career` it is given (the saved one, null when never hired).
 *   never taken     fresh, `career` with a new record for it, held; the hire line.
 *   another job     not fresh, `career` with the same records and it held; its status.
 *   the job held    not fresh, no `career` (nothing to save); its status.
 */
Career.signOn = (career, id) => {
    const job = Career.job(id), jobs = career ? career.jobs : {}, record = jobs[job.id];
    if (!record) {
        return {
            fresh: true, career: { job: job.id, jobs: Object.assign({}, jobs, { [job.id]: { merged: 0, shifts: 0, earned: 0 } }) },
            line: `You fill in a form. Staff pass: ${job.levels[0].title}. Take the lift up and sit at a computer.`,
        };
    }
    const line = Career.status(record, job.levels);
    return career.job === job.id ? { fresh: false, line } : { fresh: false, career: { job: job.id, jobs: Object.assign({}, jobs) }, line };
};

/**
 * The desk's choice: { rows, pick }. One row a job, { id, name, line, current }:
 * the title and the tickets for a job with a record (and "your job" on the one
 * held), what it starts as for one never taken. `pick` is the held job's row.
 */
Career.desk = (career) => {
    const rows = Career.JOBS.map(job => {
        const record = career && career.jobs[job.id], current = !!career && career.job === job.id;
        const line = record ? `${Career.levelOf(record.merged, job.levels).title} · ${Career.count(record.merged)}` + (current ? ' · your job' : '')
            : `new · starts as ${job.levels[0].title}`;
        return { id: job.id, name: job.name, line, current };
    });
    return { rows, pick: Math.max(0, rows.findIndex(row => row.current)) };
};

/** A floor as the lift lists it: "1F  Lobby", "2F  Office". A lobby is floor 1 of its tower (RoomManager.floorOf). */
Career.floorName = (floor) => floor + 'F  ' + (floor === 1 ? 'Lobby' : 'Office');

/**
 * What a lift says, given the saved `career` (the pass, null without one) and
 * `floors`, RoomManager.liftFloors of the room it is called in: { line } to
 * toast instead (no pass on the ground floor; a tower of one floor), or
 * { rows, pick }: the floors with a `name` each, and the first row that is
 * not the floor you are on. Upstairs the lift answers without a pass.
 */
Career.lift = (career, floors) => {
    const here = (floors || []).find(f => f.here);
    if (!career && (!here || here.floor === 1)) return { line: 'the lift wants a pass. the reception desk hands them out' };
    if (!floors || floors.length < 2) return { line: 'the lift has nowhere else to go' };
    const rows = floors.map(f => Object.assign({}, f, { name: Career.floorName(f.floor) }));
    return { rows, pick: Math.max(0, rows.findIndex(row => !row.here)) };
};

/**
 * What an office computer says when bumped, given the saved `career` (the
 * pass, null without one) and whether the player is `seated` (on the desk's
 * chair: in an office no other seat is beside a desk): { line } to toast
 * instead (no pass; standing), or { open: true }, the shift's ready screen.
 */
Career.computer = (career, seated) => {
    if (!career) return { line: 'the computer wants a staff pass. the reception desk downstairs hands them out' };
    if (!seated) return { line: 'the screen faces the chair. sit down to log on' };
    return { open: true };
};

/** The desk's row after one frame's directions: down alone one on, up alone one back, round; anything else stays. */
Career.choose = (pick, dirs, n = Career.JOBS.length) => {
    const down = dirs.includes('down'), up = dirs.includes('up');
    if (down === up) return pick;
    return (pick + (down ? 1 : -1) + n) % n;
};

/**
 * Close a shift played at `level` with `merged` tickets: { record, pay, bonus,
 * promoted }. `record` is a new object with the shift added, `pay` the tickets'
 * money, `bonus` the level's when the shift was `clean`, `promoted` the new
 * title on `levels` when the tickets crossed a threshold (else null).
 */
Career.settle = (record, level, merged, clean, levels = Career.LEVELS) => {
    const pay = merged * level.pay, bonus = clean ? level.bonus : 0;
    const after = { merged: record.merged + merged, shifts: record.shifts + 1, earned: record.earned + pay + bonus };
    const title = Career.levelOf(after.merged, levels).title;
    return { record: after, pay, bonus, promoted: title !== Career.levelOf(record.merged, levels).title ? title : null };
};

/**
 * Who is hiring: [{ room, name }] for every room with a `lobby`, sorted by
 * room. `name` is the town the tower stands in, as the HUD shows it.
 */
Career.where = (config) => Object.keys((config && config.rooms) || {})
    .filter(room => config.rooms[room].lobby)
    .sort()
    .map(room => {
        const host = config.rooms[room].lobby.host, town = config.rooms[host];
        const name = (town && town.name) || host;
        return { room, name: typeof hudName === 'function' ? hudName(name) : name };
    });

/** One arrow at (cx, cy) as [triangle, rect]: the head's six coordinates and the stem's x, y, w, h. */
Career.arrow = (dir, cx, cy) => {
    const h = 16, s = 6, l = 14;    // the head's half-width (and length), the stem's half-width and length
    if (dir === 'up') return [[cx, cy - h, cx - h, cy, cx + h, cy], [cx - s, cy, 2 * s, l]];
    if (dir === 'down') return [[cx, cy + h, cx - h, cy, cx + h, cy], [cx - s, cy - l, 2 * s, l]];
    if (dir === 'left') return [[cx - h, cy, cx, cy - h, cx, cy + h], [cx, cy - s, l, 2 * s]];
    return [[cx + h, cy, cx, cy - h, cx, cy + h], [cx - l, cy - s, l, 2 * s]];
};

if (typeof window !== 'undefined') window.Career = Career;
