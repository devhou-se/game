// node regress.js [<text> ...]   (or PORT=<port> node regress.js against servers already running)
//
// With no PORT it starts this checkout's Chrome and a server for gamev2/ through serve.js, runs, and stops what it
// started, also when it fails.
// With texts it runs only the checks whose name contains one of them, and what those need to have run first
// (only.js): for the checks of the area you are working on. Before landing, the whole suite, no texts.
// The browser regression suite the merge queue runs before every landing. Exit 0 only when every
// check passes; one `FAIL <name> <evidence>` line per failure; the last line is `N/N checks passed`.
// Any console error or page error, on any page, is a failure (the `no-errors` check).
// A run that has not finished after 80s and 5s more for each check that has finished (a stalled browser) fails
// what was in flight and exits 1, and so does a check that takes more than 25s; the checks left on that check's page are then not run. On a slow
// machine REGRESS_TIME_SCALE=<n> multiplies those limits and the stall guards (limits.js); it changes no
// assertion. The waits inside a check are bounded on the wall clock and the game's own (waits.js), and the
// game runs in slow motion when its frames are long (slowMotion() in browser.js), so they need no scale.
//
// Rules this file keeps (keep them when you add a check):
//  - expectations come from the game's own data in the page (config, Trips, roomManager, Occlusion),
//    never from a cell, a date or an NPC name written here;
//  - a check gets to its place through the game's own API (roomManager.switchRoomInstant) and does
//    the last steps with real keys / real touches, held until the game has seen them, and let go until
//    it has seen that too (hold(), tap());
//  - no fixed long waits: wait on game state; never a fixed gap between two presses or taps;
//  - a check that cannot find what it needs FAILS with what it looked for; it never passes empty.
const path = require('path');
const { limits, runMs } = require('./limits');
const menu = require('./menu');
const { only } = require('./only');

// a stalled browser must not hang the queue: the whole run and each check have a limit (REGRESS_TIME_SCALE stretches both)
let LIMITS;
try { LIMITS = limits(process.env); } catch (e) {
    console.log(`FAIL harness ${e.message}`);
    console.log('0/1 checks passed');
    process.exit(1);
}
const { scale: SCALE, deadlineMs: DEADLINE_MS, shareMs: SHARE_MS, checkMs: CHECK_MS } = LIMITS;
const secs = (ms) => `${+(ms / 1000).toFixed(1)}s`;

// no PORT: start this checkout's Chrome and the game server, run this file again with the PORT, stop what was started
if (!process.env.PORT) {
    require('./serve').rerunWithServers(__filename).catch((e) => {
        console.log(`FAIL harness ${String(e && e.message || e).replace(/\s+/g, ' ').slice(0, 600)}`);
        console.log('0/1 checks passed');
        process.exit(1);
    });
    return;
}

const { open, ready, hold, frames, until, thaw, timer, JOURNEY_DONE } = require('./browser');

const SHOTS = process.env.SHOTS || path.join(require('os').tmpdir(), 'gamev2-regress-shots');
const QUIET = '?notitle=1&nointro=1';
const results = [];          // { name, ok, evidence }
const allErrors = [];        // [where, message]
const T0 = Date.now();
const running = new Set();   // names of the checks in flight
const ONLY = only(process.argv.slice(2));
let onPage = null;           // the profile in flight: { first: its first check, the one that boots its page }

// ------------------------------------------------------------------ in-page helpers (window.__t)

/* eslint-disable no-undef */
function install() {
    const s = window.game.scene.keys.GameScene, rm = s.roomManager;
    const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    const T = window.__t = {
        s, rm, DIRS,
        room: () => rm.rooms[rm.currentRoom],
        npcs: () => rm.rooms[rm.currentRoom].npcs,
        at: (x, y) => s.player.gridX === x && s.player.gridY === y,
        pos: () => ({ room: rm.currentRoom, district: rm.currentDistrict(), x: s.player.gridX, y: s.player.gridY }),
        idle: () => !s.player.isMoving && !rm.isTransitioning && !(s.trainTravel && s.trainTravel.riding),
        // no key the game reads is down (as the game last read them): a touch button has let go of its key
        keysUp: () => { const i = s.inputHandler, c = i.cursors; return [c.up, c.down, c.left, c.right, i.wKey, i.aKey, i.sKey, i.dKey, i.escKey, i.enterKey, i.spaceKey, i.shiftKey].every(k => !k.isDown); },
        // what the game's own collision says about a cell of the current room (characters aside)
        free: (x, y) => rm.checkBoundary(x, y) && !rm.isBlocked(x, y) &&
            !rm.objectSprites.some(o => o.gridX === x && o.gridY === y),
        portal: (x, y) => T.room().transporters.some(t => t.gridX === x && t.gridY === y) ||
            (((s.config.stations || {})[rm.currentRoom] || {}).board || []).some(([bx, by]) => bx === x && by === y),
        // nobody on the cell, nobody near enough to wander onto it
        quiet: (x, y, r = 4) => !T.npcs().some(n => {
            const t = n.getTargetPosition();
            return Math.max(Math.abs(n.gridX - x), Math.abs(n.gridY - y)) <= r ||
                Math.max(Math.abs(t.x - x), Math.abs(t.y - y)) <= r;
        }),
        open: (x, y) => T.free(x, y) && !T.portal(x, y),
        size: () => ({ w: Math.round(T.room().worldWidth / s.GRID_SIZE), h: Math.round(T.room().worldHeight / s.GRID_SIZE) }),
        place: (room, x, y) => { rm.switchRoomInstant(room, x, y); return T.pos(); },
        // back to where this page booted (the world outside), so a check never starts from wherever
        // the one before it happened to stop — or to fail
        home: () => T.place(T.start.room, T.start.x, T.start.y),
        // frames, since the last clear, on which a room transition / a camera fade was running
        seen: { transition: 0, fade: 0 },
        unsee: () => { T.seen.transition = 0; T.seen.fade = 0; },
        // game frames from a movement key going down to the first overlay being up (arm() before the key);
        // counted in frames, so a slow machine does not change the answer
        frames: 0, lag: null,
        // frames, since it was last emptied, on which the shift's status line said each thing (BUILD FAILED /
        // MERGED). It is up for Career.FLASH_MS, less than a slow machine takes to let a key go: a check reads
        // what a press flashed from here, never from the line itself after the press (#410)
        flashed: {},
        arm: () => { T.lag = { key: null, open: null }; },
        lagFrames: () => (T.lag && T.lag.key !== null && T.lag.open !== null ? T.lag.open - T.lag.key : null),
        roomName: (key) => hudName((s.config.rooms[key] && s.config.rooms[key].name) || key),   // as the HUD bar writes it
        hud: () => ({ room: s.hudText.text, date: s.hudDateText.text, money: s.hudMoneyText.text,
            oneRow: s.hudDateText.y === s.hudText.y, shown: s.hudText.visible && s.hudDateText.visible && s.menuButton.visible }),
        // would the bar's one row have room for `name` before the date and wallet it shows now (layoutHUD's fits),
        // and is that date a date (not a lead-in day's countdown, which puts a short form first whatever the room)
        hudRoom: (name) => {
            const t = s.add.text(0, 0, `${name} | `, s.hudText.style.toJSON()), w = t.width, pad = UI.HUD_PADDING, iso = gameDate();
            t.destroy();
            return { fits: pad + w + s.hudDateText.width + s.hudMoneyText.width + pad + s.menuButton.width + pad <= s.hudWidth,
                dated: [formatGameDate(iso), shortGameDate(iso), shortGameDate(iso, false)].includes(s.hudDateText.text) };
        },
        overlays: () => {
            const o = [];
            if (s.titleScreen.isVisible()) o.push('title');
            if (s.dialogueManager.isVisible()) o.push('dialogue');
            if (s.menuManager.isVisible()) o.push('menu');
            if (s.shop.isVisible()) o.push('shop');
            if (s.datePicker.isVisible()) o.push('datePicker');
            if (s.stationPicker.isVisible()) o.push('stationPicker');
            if (s.characterCreator.isVisible()) o.push('creator');
            if (s.characterSelect.isVisible()) o.push('characterSelect');
            if (s.intro.isVisible()) o.push('intro');
            if (s.mapVisible) o.push('map');
            if (s.creditsVisible) o.push('credits');
            if (s.achievementsVisible) o.push('achievements');
            if (s.fishing.isActive()) o.push('fishing');
            if (s.drinkingGame.isActive()) o.push('drinkingGame');
            if (s.career.isActive()) o.push('career');
            return o;
        },
        // test hygiene between checks, not a thing under test: take down whatever a failed check left up
        reset: () => {
            if (s.dialogueManager.isVisible()) s.dialogueManager.close();
            if (s.menuManager.isVisible()) s.menuManager.hide();
            if (s.shop.isVisible()) s.shop.hide();
            if (s.datePicker.isVisible()) s.datePicker.hide();
            if (s.stationPicker.isVisible()) s.stationPicker.hide();
            if (s.characterCreator.isVisible()) s.characterCreator.hide();
            if (s.intro.isVisible()) s.intro.hide();
            if (s.mapCloseCallback) s.mapCloseCallback();
            if (s.achievementsCloseCallback) s.achievementsCloseCallback();
            if (s.career.isActive()) s.career.leave();
        },
        // is the player drawn inside the browser window (canvas px -> CSS px)?
        onScreen: () => {
            const cam = s.cameras.main, v = cam.worldView, p = s.player.sprite;
            const r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
            const cx = r.left + (cam.x + (p.x - v.x) * cam.zoom) * k, cy = r.top + (cam.y + (p.y - v.y) * cam.zoom) * k;
            return { cx: Math.round(cx), cy: Math.round(cy), inView: p.x >= v.x && p.x <= v.right && p.y >= v.y && p.y <= v.bottom,
                inWindow: cx >= 0 && cx <= window.innerWidth && cy >= 0 && cy <= window.innerHeight,
                visible: p.visible && p.alpha === 1, win: [window.innerWidth, window.innerHeight] };
        },
        // the streetcar of line `i` of this room (AmbientTrams.lines), the cells under it (its `rows`), and its rider (issue #245)
        car: (i) => {
            const l = s.ambientTrams.lines[i], p = s.player;
            if (!l || !l.plan || !l.image) return null;
            const img = l.image, v = s.cameras.main.worldView;
            const f = AmbientTrams.footprint(l.line.row, img.x, s.GRID_SIZE, img.width, img.height, l.line.rows);
            return { stopped: AmbientTrams.at(l.plan, l.t).stopped, dir: l.plan.dir, mirrored: img.flipX, x0: f.x0, x1: f.x1, y0: f.y0, y1: f.y1,
                inView: img.visible && v.contains(img.x + img.width / 2, img.y + img.height / 2),
                riding: s.tramRide.riding && s.tramRide.car === l, carried: s.tramRide.carried,
                player: { x: p.gridX, y: p.gridY, shown: p.sprite.visible, facing: [p.facingX, p.facingY] },
                toast: s.shop.toastText() };
        },
        // furniture to get onto (issue #227): a solid seat cell `want(seat, dx, dy)` picks, in an ordinary room, with
        // open floor straight before it - and, with `wall`, something behind it that is neither floor nor seat, so
        // a key held down ends on it. Puts the player on that floor: { room, x, y, dx, dy, from } or null
        seatSpot: (want, wall) => {
            const doors = Object.values(rm.rooms).flatMap(r => r.transporters || []);
            for (const key of Object.keys(s.config.rooms)) {
                const room = rm.rooms[key], door = doors.find(t => t.targetRoom === key);
                if (!room || !door || rm.resolve(key, 0, 0).room !== key) continue;
                // the room's seats from its map alone, to enter only a room that has one of the kind
                const cells = Seats.index(room, { sizeOf: (k) => rm.sizeOf(k),
                    isBlocked: (x, y) => room.layers.some(l => l.collision && l.tiles && l.tiles[x + ',' + y]) });
                if (![...cells.values()].some(c => c.solid && DIRS.some(([dx, dy]) => want(c, dx, dy)))) continue;
                T.place(key, door.targetX, door.targetY);
                const { w, h } = T.size();
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const seat = rm.seatAt(x, y);
                    if (!seat || !seat.solid || !T.quiet(x, y, 1)) continue;
                    for (const [dx, dy] of DIRS) {
                        const fx = x - dx, fy = y - dy;
                        if (!want(seat, dx, dy) || !T.open(fx, fy) || !T.quiet(fx, fy, 1)) continue;
                        if (wall && (T.free(x + dx, y + dy) || rm.seatAt(x + dx, y + dy))) continue;
                        T.place(key, fx, fy);
                        return { room: key, x, y, dx, dy, from: { x: fx, y: fy } };
                    }
                }
            }
            return null;
        },
        // a desk to work at (#454): in the office of the first hiring tower, entered on its lift stop, the first
        // `career` computer with a solid seat (its chair) below it and an open, quiet cell beside that chair, so
        // sitting and logging on are two presses. Puts the player on that cell: { room, desk, chair, from: { x, y,
        // dx, dy } } (dx, dy the way to the chair) or null
        workstation: () => {
            const lobby = Career.where(s.config)[0];
            const office = lobby && RoomManager.liftFloors(rm.rooms, s.config.rooms, lobby.room).find(f => f.floor > 1);
            if (!office) return null;
            T.place(office.room, office.x, office.y);
            const { w, h } = T.size();
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const hit = rm.interactionAt(x, y, 'career'), seat = rm.seatAt(x, y + 1);
                if (!hit || hit.kind !== 'computer' || !seat || !seat.solid) continue;
                for (const dx of [-1, 1]) {
                    if (!T.open(x + dx, y + 1) || !T.quiet(x + dx, y + 1, 1)) continue;
                    T.place(office.room, x + dx, y + 1);
                    return { room: office.room, desk: { x, y }, chair: { x, y: y + 1 }, from: { x: x + dx, y: y + 1, dx: -dx, dy: 0 } };
                }
            }
            return null;
        },
        // how the player is drawn where they stand: the seat cell under them, its art, the covers shown
        seated: () => {
            const p = s.player, seat = rm.seatAt(p.gridX, p.gridY);
            const rec = seat && rm.tileRecords.find(r => r.key === seat.key && r.gridX === seat.x && r.gridY === seat.y);
            return { pos: T.pos(), lift: p.lift, facing: [p.facingX, p.facingY], depth: p.sprite.depth, feet: rm.yDepth((p.gridY + 1) * 10 + 5),
                seat: seat && { kind: seat.kind, key: seat.key, row: seat.row, dy: seat.pose.dy || 0, face: Seating.FACE[seat.pose.face] || null,
                    cover: seat.pose.cover || null, x: seat.x * s.GRID_SIZE, y: seat.y * s.GRID_SIZE },
                art: rec ? { depth: rec.depth, fade: rec.fade === undefined ? null : rec.fade, alpha: rec.sprite ? rec.sprite.alpha : null } : null,
                covers: s.seating.covers.filter(c => c.visible).map(c => ({ key: c.texture.key, depth: c.depth, x: c.x, y: c.y, alpha: c.alpha })),
                screen: T.onScreen(), overlays: T.overlays() };
        },
        // a direction the player can take one step in right now: { dx, dy } or null
        wayOut: () => {
            const p = s.player;
            for (const r of [3, 2, 1, 0]) {   // away from everyone if possible; never onto somebody
                for (const [dx, dy] of DIRS) {
                    if (T.open(p.gridX + dx, p.gridY + dy) && T.quiet(p.gridX + dx, p.gridY + dy, r)) return { dx, dy };
                }
            }
            return null;
        },
    };
    T.start = T.pos();
    s.events.on('postupdate', () => {
        if (rm.isTransitioning) T.seen.transition++;
        const cams = s.cameras.cameras.slice();
        if (s.uiScale && s.uiScale.camera && !cams.includes(s.uiScale.camera)) cams.push(s.uiScale.camera);
        if (cams.some(c => c.fadeEffect && c.fadeEffect.isRunning)) T.seen.fade++;
        T.frames++;
        const job = s.career;
        if (job && job.state === 'playing' && job.statusText.visible && job.statusText.text) T.flashed[job.statusText.text] = (T.flashed[job.statusText.text] || 0) + 1;
        if (T.lag) {
            const i = s.inputHandler, c = i.cursors;
            if (T.lag.key === null && [c.up, c.down, c.left, c.right, i.wKey, i.aKey, i.sKey, i.dKey].some(k => k.isDown)) T.lag.key = T.frames;
            if (T.lag.open === null && T.overlays().length) T.lag.open = T.frames;
        }
    });
    // count the fading room switches (and whether a camera fade really started)
    rm.__sw = 0; rm.__fade = 0;
    const real = rm.switchRoom.bind(rm);
    rm.switchRoom = (...a) => {
        const out = real(...a);
        rm.__sw++;
        const ui = s.uiScale, cam = ui && ui.active && ui.camera ? ui.camera : s.cameras.main;
        if (cam.fadeEffect && cam.fadeEffect.isRunning) rm.__fade++;
        return out;
    };
    return true;
}
/* eslint-enable no-undef */

// ------------------------------------------------------------------ node-side helpers

const KEYS = { '1,0': ['ArrowRight', 'd'], '-1,0': ['ArrowLeft', 'a'], '0,1': ['ArrowDown', 's'], '0,-1': ['ArrowUp', 'w'] };
let keyTurn = 0;
const keyFor = (dx, dy) => KEYS[`${dx},${dy}`][keyTurn++ % 2];   // arrows and WASD take turns

const need = (cond, evidence) => { if (!cond) throw new Error(typeof evidence === 'string' ? evidence : JSON.stringify(evidence)); };
// until() (waits.js) is true the moment `expr` is, false once `ms` have passed on the wall clock and the game's
const idle = async (page, ms = 5000) => { if (!(await until(page, '__t.idle()', ms))) throw new Error(`not idle after ${ms}ms`); };

async function boot(page, url) {
    await page.goto(url);
    await booted(page);
}

/** After a page load (boot's, or one the game made itself): the world is up, the loader gone, __t installed. */
async function booted(page) {
    await ready(page);
    // the loading screen covers the page (and the touch controls) until it has faded and gone
    await page.waitForFunction('!document.getElementById("loader")', null, { timeout: LIMITS.stallMs });
    await page.evaluate(install);
}

/** Exactly one step with a real key: the key goes up as soon as the game has started the move. */
async function step(page, dx, dy) {
    await idle(page);
    const from = await page.evaluate('__t.pos()');
    await hold(page, keyFor(dx, dy), '__t.s.player.isMoving || __t.rm.isTransitioning', 1500);
    await idle(page);
    return from;
}

/** A real key press on an overlay: held until `expr` is true. Returns whether it became true. */
async function press(page, key, expr, ms = 1500) {
    await hold(page, key, expr, ms);
    return page.evaluate(expr);
}

// the player is on cell `c` or on the way to it: a key let go here stops there (the next row of chairs is a seat
// too, and a held key would walk on along it)
const T_ONTO = (c) => `(p => p.isMoving ? p.startGridX + p.targetDeltaX === ${c.x} && p.startGridY + p.targetDeltaY === ${c.y} : __t.at(${c.x}, ${c.y}))(__t.s.player)`;

/** Sit at a desk and log on (#454), with real keys: __t.workstation(), one key onto its chair, ↑ to the ready screen. The workstation, or throws. */
async function logOn(page) {
    const ws = await page.evaluate('__t.workstation()');
    need(ws, 'no office computer with a chair below it and a free cell beside the chair');
    await idle(page);
    await press(page, keyFor(ws.from.dx, ws.from.dy), T_ONTO(ws.chair));
    await idle(page);
    need(await page.evaluate(`__t.at(${ws.chair.x}, ${ws.chair.y})`), { notOnTheChair: await page.evaluate('__t.pos()'), ws });
    need(await press(page, keyFor(0, -1), '__t.s.career.state === "ready"'), { computerDidNotOpenTheShift: await page.evaluate('({ pos: __t.pos(), toast: __t.s.shop.toastText(), state: __t.s.career.state })'), ws });
    return ws;
}

/**
 * logOn on the touch pad (#454): a held touch on the d-pad arrow towards the chair until the player is on it,
 * then ▲ until the ready screen. `at(dir)` is where an arrow is drawn, in CSS px. The workstation, or throws.
 */
async function touchLogOn(page, cdp, at) {
    const ws = await page.evaluate('__t.workstation()');
    need(ws, 'no office computer with a chair below it and a free cell beside the chair');
    await idle(page);
    const touch = async (dir, expr) => {
        await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at(dir)] });
        let ok = false;
        try { ok = await until(page, expr, 2000, { freeze: true }); } finally {
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
            await thaw(page).catch(() => {});
        }
        return ok && await until(page, '!Object.values(__t.s.touchControls.state).some(Boolean) && __t.keysUp()', 5000);
    };
    await touch(ws.from.dx > 0 ? 'right' : 'left', T_ONTO(ws.chair));
    await idle(page);
    need(await page.evaluate(`__t.at(${ws.chair.x}, ${ws.chair.y})`), { dpadNotOnTheChair: await page.evaluate('__t.pos()'), ws });
    need(await touch('up', '__t.s.career.state === "ready"'), { dpadComputerDidNotOpenTheShift: await page.evaluate('({ pos: __t.pos(), toast: __t.s.shop.toastText(), state: __t.s.career.state })'), ws });
    return ws;
}

/** A real tap on a touch button: over when the game has seen its key go up again. Returns whether `expr` became true. */
async function tap(page, at, expr, ms = 1500) {
    await page.touchscreen.tap(at.x, at.y);
    const ok = await until(page, expr, ms);
    // the button holds its key 90ms and lets go on a timer: wait for that, not for a fixed time
    need(await until(page, '__t.keysUp()', 5000), 'a touch control never let go of its key');
    await frames(page);
    return ok;
}

// the frames every page counted (waits.js' window.__waits, which starts again when a page boots): the run's mean frame time
const frameTimes = new Map();
const countFrames = (page, w) => {
    const v = frameTimes.get(page) || { done: { frames: 0, ms: 0 }, last: { frames: 0, ms: 0 } };
    if (w.frames < v.last.frames) v.done = { frames: v.done.frames + v.last.frames, ms: v.done.ms + v.last.ms };
    v.last = w;
    frameTimes.set(page, v);
};
const frameTime = () => {
    let frames = 0, ms = 0;
    for (const { done, last } of frameTimes.values()) { frames += done.frames + last.frames; ms += done.ms + last.ms; }
    if (frames) console.log(`frame time: ${Math.round(ms / frames)}ms over ${frames} frames (17ms is full speed)`);
};

/**
 * Checks that share a page, one after another: a console or page error during a check fails that check, and
 * whatever it left up is taken down before the next one. A check that timed out may still be driving the
 * page, so the checks after it on that page are not run.
 */
const cleaner = (page, errors) => {
    let gone = null;
    return (name, fn) => asked(name, async () => {
        if (gone) {
            results.push({ name, ok: false, evidence: `not run: ${gone} timed out on this page` });
            console.log(`FAIL ${name} not run: ${gone} timed out on this page`);
            return;
        }
        const before = errors.length;
        const timedOut = await run(name, async () => {
            await fn();
            need(errors.length === before, { errors: errors.slice(before) });
        });
        if (timedOut) { gone = name; return; }
        const w = await page.evaluate('window.__waits && { frames: __waits.frames, ms: performance.now() - __waits.since }').catch(() => null);
        if (w && w.frames) countFrames(page, w);
        // never let one check's leftovers into the next
        await page.evaluate('window.__t && (__t.reset(), true)').catch(() => {});
        await idle(page).catch(() => {});
    });
};

/**
 * `go()` if the check is one this run was asked for (every check, with no texts). The first check on a page is the
 * one that boots it, so it is run first when a later check on its page is the one asked for.
 */
async function asked(name, go) {
    if (ONLY.all) return go();
    const p = onPage;
    if (p && !p.first) p.first = { name, go, ran: false };
    if (!ONLY.wants(name)) return undefined;
    if (p && p.first.name !== name && !p.first.ran) { p.first.ran = true; await p.first.go(); }
    if (p && p.first.name === name) p.first.ran = true;
    return go();
}

/** One check on its own; returns whether it ran out of time (and may still be running). */
const check = (name, fn) => asked(name, () => run(name, fn));

async function run(name, fn) {
    const t = Date.now();
    let limit, timedOut = false;
    running.add(name);
    try {
        await Promise.race([
            fn(),
            new Promise((_, rej) => { limit = setTimeout(() => { timedOut = true; rej(new Error(`timed out after ${secs(CHECK_MS)}`)); }, CHECK_MS); }),
        ]);
        results.push({ name, ok: true });
        console.log(`ok   ${name} (${Date.now() - t}ms)`);
    } catch (e) {
        const evidence = String(e && e.message || e).replace(/\s+/g, ' ').slice(0, 600);
        results.push({ name, ok: false, evidence });
        console.log(`FAIL ${name} ${evidence}`);
    } finally { clearTimeout(limit); running.delete(name); }
    return timedOut;
}

/** One browser context (a profile); its console / page errors are collected under `label`. */
async function profile(label, opts, body) {
    let ctx;
    onPage = { first: null };
    try {
        ctx = await open(opts);
        await body(ctx);
    } catch (e) {
        results.push({ name: `${label}-profile`, ok: false, evidence: String(e && e.message || e).slice(0, 400) });
        console.log(`FAIL ${label}-profile ${String(e && e.message || e).replace(/\s+/g, ' ').slice(0, 400)}`);
    } finally {
        onPage = null;
        if (ctx) {
            for (const m of ctx.errors) allErrors.push([label, m]);
            try { await ctx.close(); } catch (e) { /* the browser is shared: nothing else to do */ }
        }
    }
}

// ------------------------------------------------------------------ a Devhouse (issues #69, #552)

/**
 * In by the street door of the Devhouse whose ground floor is room `key` (the room whose marker carries the
 * street door), with one real step: the room, the fade, the HUD name. Returns the house, for devhouseStair.
 */
async function devhouseEnter(page, key) {
    const house = await page.evaluate((key) => {
        const { s, rm } = __t, rooms = s.config.rooms;
        // its floors share its host
        const floors = (k) => Object.values(rooms).filter(r => r.devhouse && r.devhouse.host === rooms[k].devhouse.host).length;
        if (!rooms[key] || !rooms[key].devhouse || !rooms[key].devhouse.door || !rm.rooms[key]) return null;
        const { host, door } = rooms[key].devhouse;
        const at = rm.resolve(host, door[0], door[1]), n = rm.resolve(host, door[0], door[1] + 1);
        const t = rm.rooms[at.room].transporters.find(t => t.gridX === at.x && t.gridY === at.y);
        __t.place(n.room, n.x, n.y);
        rm.__sw = 0; rm.__fade = 0;
        return { key, floors: floors(key), outside: n.room, n: { x: n.x, y: n.y }, dx: at.x - n.x, dy: at.y - n.y, open: __t.open(n.x, n.y), quiet: __t.quiet(n.x, n.y, 1),
            door: t && { room: t.targetRoom, x: t.targetX, y: t.targetY }, name: __t.roomName(key), brief: hudBrief(__t.roomName(key)) };
    }, key);
    need(house, { noDevhouseGroundFloor: key, why: 'a config room with a `devhouse` marker that carries the street door' });
    need(house.open && house.quiet && house.door && house.door.room === house.key, { noStreetDoorToWalkInto: house });
    await idle(page);
    await page.evaluate('__t.unsee()');
    await step(page, house.dx, house.dy);
    const st = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, fade: __t.rm.__fade, seen: Object.assign({}, __t.seen), screen: __t.onScreen(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY), portal: __t.portal(__t.s.player.gridX, __t.s.player.gridY) })');
    need(st.pos.room === house.key && st.pos.x === house.door.x && st.pos.y === house.door.y, { notInside: st.pos, house });
    need(st.sw === 1 && st.fade === 1 && st.seen.fade > 0 && st.seen.transition > 0, { noFadeThroughDoor: st });
    // the floor is on the bar: the whole name where there is room, its short form ("Devhouse 1F") on a phone
    need(st.hud.shown && st.hud.room.includes(house.brief) && /(\dF|B\d)$/.test(house.brief), { hud: st.hud.room, expected: house.brief });
    need(st.free && !st.portal && st.screen.inView && st.screen.visible, { inside: st });
    return house;
}

/**
 * Osaka's Family Mart (issue #374), the second konbini chain: in by its street door, the till bumped open on the
 * konbini list, the list closed and out over the mat. `way` is how the player moves: `step(dx, dy)` one cell,
 * `bump(dx, dy, expr)` into a fixture until `expr` is true, `close()` the list (ESC, or B on a phone).
 */
async function familyMart(page, way, shot) {
    const store = await page.evaluate(() => {
        const { rm } = __t, n = rm.resolve('Osaka', 12, 33), at = rm.resolve('Osaka', 12, 32);
        const t = rm.rooms[at.room] && rm.rooms[at.room].transporters.find(t => t.gridX === at.x && t.gridY === at.y);
        __t.place(n.room, n.x, n.y);
        rm.__sw = 0; rm.__fade = 0;
        return { n, dx: at.x - n.x, dy: at.y - n.y, open: __t.open(n.x, n.y), door: t && { room: t.targetRoom, x: t.targetX, y: t.targetY },
            name: __t.roomName('KonbiniOsaka_12_32'), brief: hudBrief(__t.roomName('KonbiniOsaka_12_32')) };
    });
    need(store.open && store.door && store.door.room === 'KonbiniOsaka_12_32', { noFamilyMartDoorAtOsaka12_32: store });
    await idle(page);
    await way.step(store.dx, store.dy);
    const inside = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), screen: __t.onScreen() })');
    need(inside.pos.room === 'KonbiniOsaka_12_32' && inside.pos.x === store.door.x && inside.pos.y === store.door.y, { notInside: inside.pos, store });
    need(inside.hud.room.includes('Family Mart') && store.brief === 'Family Mart', { hud: inside.hud.room, store });
    need(inside.screen.inView && inside.screen.visible, { inside });
    // the till: beside the counter, bumped into
    const fx = await page.evaluate(() => {
        const { rm } = __t, { w, h } = __t.size();
        for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
            const hit = rm.interactionAt(x, y, 'shop');
            if (!hit || hit.kind !== 'counter' || __t.free(x, y)) continue;
            for (const [dx, dy] of __t.DIRS) {
                const n = { x: x - dx, y: y - dy };
                if (__t.open(n.x, n.y) && __t.quiet(n.x, n.y, 0)) return __t.place(__t.rm.currentRoom, n.x, n.y) && { x, y, n, dx, dy };
            }
        }
        return null;
    });
    need(fx, 'no counter with a free cell beside it in KonbiniOsaka_12_32');
    await idle(page);
    await page.evaluate('__t.arm()');
    const opened = await way.bump(fx.dx, fx.dy, '__t.s.shop.visible');
    const shop = await page.evaluate('({ kind: __t.s.shop.kind, rows: __t.s.shop.rowCount(), pos: __t.pos() })');
    need(opened && shop.kind === 'counter' && shop.rows > 0, { tillDidNotOpen: shop, fx });
    await page.screenshot({ path: path.join(SHOTS, shot) });
    need(await way.close(), 'the till\'s list did not close');
    // out: from the cell the door lands on, down onto the mat
    await page.evaluate(d => __t.place(__t.rm.currentRoom, d.x, d.y), store.door);
    await idle(page);
    await way.step(0, 1);
    const out = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY) })');
    need(out.pos.room === store.n.room && out.pos.x === store.n.x && out.pos.y === store.n.y && out.free, { didNotComeOut: out, store });
    need(out.overlays.length === 0, { overlays: out.overlays });
}

/**
 * Up the ground floor's stair with the key HELD DOWN. A room change does not let go of a held key: after the
 * fade the same step is taken again from the cell you arrive on, so a stair whose far end is beside the way back
 * would take you up, straight back down, and so on for as long as you hold it. hold() cannot show that - it lets
 * go the moment its condition is true - so this is the one place a key stays down for a fixed time: three
 * flights' worth, the room read all the while.
 */
async function devhouseStair(page, house) {
    need(house, 'needs devhouse-enter');
    const stair = await page.evaluate((house) => {
        const { s, rm } = __t, rooms = s.config.rooms;
        if (rm.currentRoom !== house.key) __t.place(house.key, house.door.x, house.door.y);
        // the way up: the ground floor's exit into a higher floor of the house (Kita's also has a way down), and the
        // cell it is stepped onto from, as the game says (no step through a wall on the line, #558) - north or south
        // of it where it can be walked into from more sides than one, else the one side left (Kita's, heading east)
        const floor = rooms[house.key].devhouse.floor;
        const up = __t.room().transporters.find(t => rooms[t.targetRoom] && rooms[t.targetRoom].devhouse && rooms[t.targetRoom].devhouse.floor > floor);
        if (!up) return null;
        const sides = __t.DIRS.map(([dx, dy]) => ({ x: up.gridX - dx, y: up.gridY - dy, dx, dy }))
            .filter(n => __t.open(n.x, n.y) && s.checkCollision(s.player, up.gridX, up.gridY, n.x, n.y));
        const from = sides.length === 1 ? sides : sides.filter(n => n.dx === 0);
        if (from.length === 1) __t.place(house.key, from[0].x, from[0].y);
        rm.__sw = 0;
        return { up: { x: up.gridX, y: up.gridY }, to: { room: up.targetRoom, x: up.targetX, y: up.targetY }, from, brief: hudBrief(__t.roomName(up.targetRoom)), pos: __t.pos() };
    }, house);
    need(stair && stair.from.length === 1, { noStairWithOneWayOntoIt: stair, house });
    const [from] = stair.from;
    await idle(page);
    const key = KEYS[`${from.dx},${from.dy}`][0], rooms = [];
    await page.keyboard.down(key);
    try {
        for (const t = await timer(page); !(await t.over(3000));) {
            rooms.push(await page.evaluate('__t.rm.currentRoom'));
            await page.waitForTimeout(100);
        }
    } finally { await page.keyboard.up(key); }
    await frames(page);
    await idle(page);
    const st = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, screen: __t.onScreen(), portal: __t.portal(__t.s.player.gridX, __t.s.player.gridY) })');
    // one flight, taken once: the ground floor, then the floor above, and never back
    const runs = rooms.filter((r, i) => r !== rooms[i - 1]);
    need(runs.length === 2 && runs[0] === house.key && runs[1] === stair.to.room && st.sw === 1, { bouncedOnTheStair: runs, switches: st.sw, key, stair });
    // at the head of the stair, or walked on from it the way the key is held where the floor goes on (Kita 2F's
    // catwalk, #558): the same step from the arrival cell is taken again, and must not be an exit
    const on = st.pos.x - stair.to.x === from.dx * Math.abs(st.pos.x - stair.to.x) && st.pos.y - stair.to.y === from.dy * Math.abs(st.pos.y - stair.to.y);
    need(st.pos.room === stair.to.room && on && !st.portal, { notAtTheHeadOfTheStair: st.pos, stair });
    need(st.hud.room.includes(stair.brief) && stair.brief !== house.brief && st.screen.inView && st.screen.visible, { upstairs: st, expected: stair.brief });
    await page.evaluate('__t.home()');
    await idle(page);
}

/**
 * The three landmarks the landmark-interiors checks walk into (issue #502), each { key, host, doors, out }, and
 * the cells to bump the foyer's box office, the concourse's shut gates and its kiosk from, with the lines the
 * first two say. Every room, door and cell is read from the config in the page.
 */
async function landmarkPlan(page) {
    const plan = await page.evaluate(() => {
        const c = __t.s.config, pal = c.tilePalette;
        const cells = (key) => { const m = c.spriteMetadata[key]; return [Math.round(32 / m.anchorX / 64), Math.round(32 / m.anchorY / 64)]; };
        const sprite = (room, key) => {
            const l = room.layers.find((x) => x.name === 'Collidables');
            // the page's maps name their tiles; config.json's are palette indices
            return Object.entries(l.tiles).filter(([, i]) => (typeof i === 'number' ? pal[i] : i) === key).map(([xy]) => xy.split(',').map(Number));
        };
        // the room whose marker's doors are under `key`'s footprint in `host`
        const behind = (marker, host, key) => {
            const [[ox, oy]] = sprite(c.rooms[host], key), [w, h] = cells(key);
            const found = Object.entries(c.rooms).find(([, r]) => r[marker] && r[marker].host === host && r[marker].doors &&
                r[marker].doors.every(([x, y]) => x >= ox && x < ox + w && y >= oy && y < oy + h));
            return found && { key: found[0], host, doors: found[1][marker].doors, out: found[1].transporters[0] };
        };
        // the cell you bump `key` from: below its footprint's foot
        const front = (room, key) => { const [[x, y]] = sprite(c.rooms[room], key); return [x, y + cells(key)[1]]; };
        const say = (room, key) => (Interactions.match(key, c.rooms[room]) || {}).say;
        const pyramid = behind('lobby', 'SanFranbourne', 'sfb-pyramid_0_0'), spire = behind('shop', 'SanFranbourne', 'sfb-spire_0_0');
        const hall = behind('shop', 'Asahikawa', 'asahikawa-station-front_0_0');
        if (!pyramid || !spire || !hall) return { missing: { pyramid: !!pyramid, spire: !!spire, hall: !!hall } };
        return { pyramid, spire, hall,
            box: front(spire.key, 'foyer-in-wall-boxoffice_0_0'), boxSays: say(spire.key, 'foyer-in-wall-boxoffice_0_0'),
            gate: front(hall.key, 'station-gate-shut_0_0'), gateSays: say(hall.key, 'station-gate-shut_0_0'),
            kiosk: front(hall.key, 'station-kiosk_0_0') };
    });
    need(!plan.missing && plan.boxSays && plan.gateSays, { plan });
    return plan;
}

/** In by each of a landmark's doors with a real key, from the pavement below it, then out by the mat onto the cell below the first door. */
async function landmarkDoors(page, where) {
    const local = () => page.evaluate(() => {
        const at = __t.rm.localize(__t.s.player.gridX, __t.s.player.gridY);
        return { room: at.room, x: at.x, y: at.y };
    });
    for (const [dx, dy] of where.doors) {
        await page.evaluate(([h, x, y]) => __t.place(h, x, y), [where.host, dx, dy + 1]);
        await idle(page);
        await step(page, 0, -1);
        need(await until(page, `__t.idle() && __t.pos().room === ${JSON.stringify(where.key)}`, 3000), { notInside: where.key, door: [dx, dy], at: await local() });
        const inside = await page.evaluate('__t.pos()');
        need(inside.x === where.out.gridX && inside.y === where.out.gridY - 1, { arrivedAt: inside, mat: where.out });
        await page.screenshot({ path: path.join(SHOTS, `regress_landmark_${where.key}.png`) });
    }
    await step(page, 0, 1);
    need(await until(page, `__t.idle() && __t.pos().room !== ${JSON.stringify(where.key)}`, 3000), { stillInside: where.key });
    const out = await local();
    need(out.room === where.host && out.x === where.doors[0][0] && out.y === where.doors[0][1] + 1, { outAt: out, door: where.doors[0] });
}

/** Bumped from [x, y] in `room`, what is above it says `says`. */
async function landmarkBump(page, room, [x, y], says) {
    await page.evaluate(([r, cx, cy]) => __t.place(r, cx, cy), [room, x, y]);
    await idle(page);
    await hold(page, keyFor(0, -1), `__t.s.shop.toastText() === ${JSON.stringify(says)}`, 1500);
    need(await page.evaluate(`__t.s.shop.toastText() === ${JSON.stringify(says)}`), { room, bumpedFrom: [x, y], toast: await page.evaluate('__t.s.shop.toastText()') });
    await page.screenshot({ path: path.join(SHOTS, `regress_landmark_${room}_bump.png`) });
    await idle(page);
}

/**
 * A wall on the line between two rows (#558): a real key held into it for a while leaves you where you were - in
 * Kanazawa's hall against the Japanese room's wall, in Fukuoka's corridor against the lower bedroom's, with its bed
 * behind it (you are not put on the bed through the wall) - and the doorway beside each is walked through.
 */
async function devhouseWall(page) {
    for (const [room, x, y, door] of [['DevhouseKanazawa1F', 6, 8, 10], ['DevhouseFukuoka1F', 9, 7, 10]]) {
        const at = await page.evaluate(([room, x, y]) => {
            __t.place(room, x, y);
            return { pos: __t.pos(), edge: __t.rm.blockedEdges.has(`${x},${y}`), below: __t.open(x, y + 1) || !!__t.rm.seatAt(x, y + 1) };
        }, [room, x, y]);
        need(at.pos.room === room && at.edge && at.below, { noBandToPushOn: at, room, x, y });
        await idle(page);
        await page.keyboard.down('ArrowDown');
        try { await page.waitForTimeout(600); } finally { await page.keyboard.up('ArrowDown'); }
        await frames(page);
        await idle(page);
        const held = await page.evaluate('__t.seated()');
        need(held.pos.room === room && held.pos.x === x && held.pos.y === y && !held.seat && held.overlays.length === 0, { walkedThroughTheWall: held, room });
        await page.screenshot({ path: path.join(SHOTS, `regress_devhouse_wall_${room.toLowerCase()}.png`) });
        // ...and through the doorway beside it
        await page.evaluate(([room, x, y]) => __t.place(room, x, y), [room, door, y]);
        await step(page, 0, 1);
        const through = await page.evaluate('__t.pos()');
        need(through.room === room && through.x === door && through.y === y + 1, { notThroughTheDoorway: through, room, door });
    }
    await page.evaluate('__t.home()');
    await idle(page);
}

// ------------------------------------------------------------------ a streetcar (issue #245)

/**
 * A ride on a town's streetcar: on by walking into it at its stop, carried to the next halt, off on the side asked
 * for, and on again. `input` is the real direction keys or the real d-pad, { down(dx, dy), up() }, and `hint` what a
 * key hint calls them there. The car's timetable is a pure function of its line's clock, so the check moves that
 * clock instead of waiting out a dwell and a run. `menu` (with a keyboard): the menu opened over a held direction.
 * `room`: that room's first shuttle, else the first the config declares.
 */
async function streetcar(page, input, { hint, menu, shot, room }) {
    // the first shuttle the config declares, where the game put it (a district's line, in the city it is stitched into)
    const line = await page.evaluate((only) => {
        const { s, rm } = __t, rooms = s.config.rooms;
        for (const key of Object.keys(rooms)) {
            if (only && key !== only) continue;
            const def = (rooms[key].tramways || []).find(d => d.shuttle);
            if (!def) continue;
            const from = rm.resolve(key, def.from, def.row);
            __t.place(from.room, from.x, from.y);
            const i = s.ambientTrams.lines.findIndex(l => l.line.shuttle && l.line.row === from.y && l.line.from === from.x);
            const at = __t.car(i);
            if (!at) continue;
            // a free, quiet cell beside the car: the pavement north of it, else south
            const beside = (y, dy) => { for (let x = at.x0; x <= at.x1; x++) if (__t.open(x, y) && __t.quiet(x, y, 1)) return { x, y, dy }; return null; };
            const way = beside(at.y0 - 1, 1) || beside(at.y1 + 1, -1);
            if (!way) continue;
            __t.place(from.room, way.x, way.y);
            s.ambientTrams.cross(i);    // from the top: standing at its first stop, as when the room loads
            return { key, i, way, row: from.y, name: s.ambientTrams.lines[i].line.name, stops: (def.stops || []).map(x => rm.resolve(key, x, def.row).x), car: __t.car(i) };
        }
        return null;
    }, room || null);
    need(line && line.car, 'no shuttle tramway (config rooms.<Room>.tramways) whose car has a free cell beside its first stop');
    const car = () => page.evaluate(i => __t.car(i), line.i);
    const clock = (t) => page.evaluate(([i, t]) => { __t.s.ambientTrams.lines[i].t = t; }, [line.i, t]);
    const within = (c) => c.player.y === line.row && c.player.x >= c.x0 && c.player.x <= c.x1;
    // it stands at a stop of its line, on the rails' row, heading the way its art does, and the camera has come to it
    await until(page, `__t.car(${line.i}).inView`, 2000);
    line.car = await car();
    need(line.car.stopped && !line.car.mirrored && line.car.y1 === line.row && line.stops.some(x => x >= line.car.x0 && x <= line.car.x1) && line.car.inView, { carNotStandingAtItsStop: line });

    // walking into it is getting on; the key that walked in, still down, gets nobody off
    await idle(page);
    await input.down(0, line.way.dy);
    const boarded = await until(page, '__t.s.tramRide.riding', 3000);
    await frames(page);
    const on = await car();
    if (shot) await page.screenshot({ path: path.join(SHOTS, shot) });
    await input.up();
    need(boarded && on.riding && on.carried && !on.player.shown && within(on) && on.stopped, { notOnBoard: on, line });
    need(on.toast && on.toast.includes(line.name) && on.toast.includes(hint) && (hint === '↑/↓' || !/[↑↓]/.test(on.toast)), { boardingHint: on.toast, hint });
    need(await until(page, '!__t.s.tramRide.carried', 1500), 'the rider was still carried after the key went up');

    const legs = await page.evaluate((i) => {
        const l = __t.s.ambientTrams.lines[i], legs = l.plan.legs, k = legs.findIndex(g => l.t >= g.t0 && l.t < g.t1);
        const run = legs[k + 1], halt = legs[k + 2];
        return run && halt && run.x0 !== run.x1 && halt.x0 === halt.x1 ? { run: run.t0, halt: halt.t0 } : null;
    }, line.i);
    need(legs, { noRunToANextHalt: await car() });
    const off = -line.way.dy;       // back off on the side boarded from
    if (menu) {
        // a direction pressed while the car runs gets nobody off, and the menu opened over it does not take it for a press
        await clock(legs.run);
        need(await until(page, `!__t.car(${line.i}).stopped`, 1500), 'the car did not leave its stop');
        await input.down(0, off);
        await frames(page);
        need(await press(page, 'Escape', '__t.s.menuManager.isVisible()'), 'ESC did not open the menu on the car');
        await clock(legs.run);      // the run is not let end under the menu
        await frames(page);
        const m = await page.evaluate(i => ({ selected: __t.s.menuManager.selectedIndex, overlays: __t.overlays(), car: __t.car(i) }), line.i);
        need(m.selected === 0 && m.overlays.join() === 'menu' && m.car.riding && !m.car.stopped, { heldKeyMovedTheMenu: m });
        need(await press(page, 'Escape', '!__t.s.menuManager.isVisible()'), 'ESC did not close the menu on the car');
        await input.up();
        need((await car()).riding, 'a direction held while the car ran put the rider off');
    }

    // the next halt: the rider and the camera went with the car, and the hint says how to get off
    await clock(legs.halt - 300);
    need(await until(page, `__t.car(${line.i}).stopped`, 3000), 'the car did not come to its next halt');
    await until(page, `__t.car(${line.i}).inView && __t.car(${line.i}).toast`, 2000);
    const there = await car();
    need(there.riding && !there.player.shown && within(there) && (there.x0 - on.x0) * there.dir > 0 && there.inView, { didNotRideToTheNextHalt: there, from: on });
    need(there.toast && there.toast.includes(hint) && (hint === '↑/↓' || !/[↑↓]/.test(there.toast)), { haltHint: there.toast, hint });

    // off on the side asked for: beside the car, back to it - and with the key still down, away from it, not on again
    const edge = off < 0 ? there.y0 - 1 : there.y1 + 1;
    await input.down(0, off);
    const out = await until(page, '!__t.s.tramRide.riding', 3000);
    const stood = await car();
    await frames(page);
    await frames(page);
    const away = await car();
    await input.up();
    await idle(page);
    const beyond = (c) => (c.player.y - edge) * off >= 0 && c.player.x >= c.x0 && c.player.x <= c.x1;
    need(out && !stood.riding && stood.player.shown && beyond(stood) && stood.player.facing.join() === `0,${off}`, { notPutOffBesideTheCar: stood, edge, off });
    need(!away.riding && away.player.shown && beyond(away), { backOnBoardWithTheKeyHeld: away, edge, off });
    const screen = await page.evaluate('__t.onScreen()');
    need(screen.visible && screen.inView, { playerNotBackOnScreen: screen });

    // and walking back into the standing car is getting on again
    await clock(legs.halt);
    await input.down(0, -off);
    const again = await until(page, '__t.s.tramRide.riding', 4000);
    await input.up();
    const back = await car();
    need(again && back.riding && !back.player.shown && within(back), { didNotBoardAgain: back });

    // nobody rides a car out of its room
    await page.evaluate('__t.home()');
    await idle(page);
    const home = await page.evaluate('({ riding: __t.s.tramRide.riding, screen: __t.onScreen() })');
    need(!home.riding && home.screen.visible && home.screen.inView, { stillRidingAtHome: home });
}

// ------------------------------------------------------------------ a street of towers beyond a seam (issue #94)

/**
 * The district of a stitched city with the most towers that open into lobbies (Shinjuku), walked onto from the
 * district beside it (Shinjuku's avenue, from Shiba Park's cells of the crossroads in front of the palace since
 * #506; the cells are found from the data): over the seam with no fade, along the street to the nearest tower door, into the lobby and
 * out again onto the pavement. Every cell is the game's own: the seam is where a hidden transporter of the
 * district to a sibling stands, a door is a transporter of the district into a room whose `lobby.host` it is, the
 * way out is the lobby's mat.
 * `input` is { down(dx, dy), up() }: real keys, or touches on the d-pad.
 */
async function avenue(page, input, shot) {
    const walk = await page.evaluate(() => {
        const { s, rm } = __t, rooms = s.config.rooms;
        const towers = (key) => new Set(rm.rooms[key].transporters.map(t => t.targetRoom).filter(k => rooms[k] && rooms[k].lobby && rooms[k].lobby.host === key)).size;
        const districts = Object.values(rm.cities).flatMap(city => city.members.map(m => ({ city, D: m.key, towers: towers(m.key) })));
        const { city, D, towers: n } = districts.sort((a, b) => b.towers - a.towers)[0] || {};
        if (!n) return null;
        // a seam of the district is a transporter of its own to a sibling: the cell it is on is the district's edge.
        // Up to three cells outside it, in a straight line of open cells that are another district's when stitched
        for (const t of rm.rooms[D].transporters) {
            const sib = rm.memberOf[t.targetRoom];
            if (!sib || sib.city !== city || t.targetRoom === D) continue;
            const c = rm.resolve(D, t.gridX, t.gridY);
            __t.place(D, t.gridX, t.gridY);                  // collision is the current room's: be in the city
            if (!__t.free(c.x, c.y)) continue;
            for (const [dx, dy] of __t.DIRS) {
                const outside = (k) => { const l = rm.localize(c.x - dx * k, c.y - dy * k); return l && l.room !== D && __t.open(c.x - dx * k, c.y - dy * k) ? l : null; };
                for (let steps = 3; steps >= 1; steps--) {
                    const from = outside(steps);
                    if (!from || ![1, 2, 3].slice(0, steps).every(outside) || !__t.quiet(c.x - dx * steps, c.y - dy * steps, 6)) continue;
                    const placed = __t.place(from.room, from.x, from.y);
                    return { city: city.key, A: from.room, D, towers: n, others: districts.slice(1).map(d => d.towers), from: { x: from.x, y: from.y }, dx, dy, steps,
                        placed, hud: __t.hud(), nameA: __t.roomName(from.room), nameD: __t.roomName(D) };
                }
            }
        }
        return { D, towers: n };
    });
    need(walk && walk.steps, { noSeamToWalkOntoTheStreetOfTowersBy: walk });
    // a street of them: the district has more towers than any other district of a stitched city
    need(walk.others.every(n => n < walk.towers), { towers: walk.towers, others: walk.others, district: walk.D });
    need(walk.placed.room === walk.city && walk.placed.district === walk.A && walk.hud.room.includes(walk.nameA), { placed: walk.placed, hud: walk.hud.room, walk });
    const released = async () => {
        need(await until(page, '__t.keysUp()', 5000), 'a key or the d-pad stayed down after it was let go');
        await frames(page);
    };

    // over the seam, the key held: no fade, the bar names the district of towers
    await idle(page);
    await page.evaluate('__t.rm.__sw = 0, __t.rm.__fade = 0, __t.unsee()');
    await input.down(walk.dx, walk.dy);
    const crossed = await until(page, `__t.rm.currentDistrict() === ${JSON.stringify(walk.D)}`, 400 * walk.steps + 2500);
    await input.up();
    await released();
    await idle(page);
    const on = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, fade: __t.rm.__fade, seen: Object.assign({}, __t.seen), screen: __t.onScreen() })');
    need(crossed && on.pos.room === walk.city && on.pos.district === walk.D, { didNotCross: on.pos, walk });
    need(on.sw === 0 && on.fade === 0 && on.seen.transition === 0 && on.seen.fade === 0, { fadedOntoTheAvenue: on });
    need(on.hud.room.includes(walk.nameD) && !on.hud.room.includes(walk.nameA) && on.screen.inView && on.screen.visible, { hud: on.hud.room, expected: walk.nameD, screen: on.screen });

    // along the street to the nearest tower door, one step at a time: the way is found again after every step,
    // over the district's open cells, so a step too many on a slow machine is walked back
    const next = () => page.evaluate((D) => {
        const { s, rm } = __t, p = s.player, rooms = s.config.rooms;
        const doors = rm.rooms[D].transporters.filter(t => rooms[t.targetRoom] && rooms[t.targetRoom].lobby && rooms[t.targetRoom].lobby.host === D)
            .map(t => ({ t, c: rm.resolve(D, t.gridX, t.gridY) }));
        const before = (x, y) => {      // the door this cell is in front of, and the step into it
            for (const [dx, dy] of __t.DIRS) {
                const d = doors.find(q => q.c.x === x + dx && q.c.y === y + dy);
                if (!d) continue;
                const mat = rooms[d.t.targetRoom].transporters.find(m => m.targetRoom === D);
                return { dx, dy, lobby: d.t.targetRoom, name: __t.roomName(d.t.targetRoom), brief: hudBrief(__t.roomName(d.t.targetRoom)), in: { x: d.t.targetX, y: d.t.targetY },
                    mat: mat && { x: mat.gridX, y: mat.gridY }, out: mat && rm.resolve(D, mat.targetX, mat.targetY) };
            }
            return null;
        };
        const key = (x, y) => x + ',' + y, came = new Map([[key(p.gridX, p.gridY), null]]), queue = [[p.gridX, p.gridY]];
        while (queue.length) {
            const [x, y] = queue.shift(), door = before(x, y);
            if (door) {
                let at = [x, y], first = null;
                for (let prev = came.get(key(x, y)); prev; prev = came.get(key(at[0], at[1]))) { first = [at[0] - prev[0], at[1] - prev[1]]; at = prev; }
                return { front: { x, y }, door, step: first };
            }
            for (const [dx, dy] of __t.DIRS) {
                const nx = x + dx, ny = y + dy;
                if (came.has(key(nx, ny)) || !__t.open(nx, ny) || !__t.quiet(nx, ny, 1) || rm.localize(nx, ny).room !== D) continue;
                came.set(key(nx, ny), [x, y]);
                queue.push([nx, ny]);
            }
        }
        return null;
    }, walk.D);
    const go = async (dx, dy) => {
        await idle(page);
        await input.down(dx, dy);
        const going = await until(page, '__t.s.player.isMoving || __t.rm.isTransitioning', 2000);
        await input.up();
        await released();
        await idle(page);
        return going;
    };
    let way = await next(), walked = 0;
    need(way, { noTowerDoorCanBeWalkedTo: await page.evaluate('__t.pos()'), walk });
    for (; way && way.step; way = await next()) {
        need(walked++ < 80, { neverReachedADoor: await page.evaluate('__t.pos()'), way });
        need(await go(way.step[0], way.step[1]), { didNotStep: await page.evaluate('__t.pos()'), way });
    }
    const front = await page.evaluate('({ pos: __t.pos(), sw: __t.rm.__sw, fade: __t.rm.__fade, hud: __t.hud(), screen: __t.onScreen() })');
    need(way && way.door.mat && front.pos.x === way.front.x && front.pos.y === way.front.y && front.pos.district === walk.D, { notInFrontOfADoor: front.pos, way });
    need(walked > 0 && front.sw === 0 && front.fade === 0 && front.hud.room.includes(walk.nameD) && front.screen.inView && front.screen.visible, { onTheStreet: front, walked });
    await page.screenshot({ path: path.join(SHOTS, shot) });

    // up into the door: a fade, the lobby of that tower, on the cell its door leads to
    const door = way.door;
    need(await go(door.dx, door.dy), { didNotStepIntoTheDoor: await page.evaluate('__t.pos()'), door });
    const inside = await page.evaluate(`({ pos: __t.pos(), sw: __t.rm.__sw, fade: __t.rm.__fade, hud: __t.hud(), whole: __t.hudRoom(${JSON.stringify(door.name)}), screen: __t.onScreen(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY), tiles: __t.rm.liveTiles.size })`);
    need(inside.pos.room === door.lobby && inside.pos.x === door.in.x && inside.pos.y === door.in.y, { notInTheLobby: inside.pos, door });
    need(inside.sw === 1 && inside.fade === 1, { noFadeIntoTheLobby: inside });
    // the bar names the lobby: whole, or in brief where there is no room for that (the caller says which)
    need((inside.hud.room.includes(door.name) || inside.hud.room.includes(door.brief)) && inside.free && inside.screen.inView && inside.screen.visible && inside.tiles > 0, { inside, expected: [door.name, door.brief] });

    // and out by the mat: back on the pavement in front of the tower
    const dx = door.mat.x - inside.pos.x, dy = door.mat.y - inside.pos.y;
    need(Math.abs(dx) + Math.abs(dy) === 1, { matNotBesideTheWayIn: door, inside: inside.pos });
    need(await go(dx, dy), { didNotStepOntoTheMat: await page.evaluate('__t.pos()'), door });
    const out = await page.evaluate('({ pos: __t.pos(), sw: __t.rm.__sw, fade: __t.rm.__fade, hud: __t.hud(), screen: __t.onScreen(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY) })');
    need(out.pos.room === walk.city && out.pos.district === walk.D && out.pos.x === door.out.x && out.pos.y === door.out.y, { notBackOnThePavement: out.pos, door });
    need(out.sw === 2 && out.fade === 2 && out.free && out.screen.inView && out.screen.visible && out.hud.room.includes(walk.nameD), { out });

    await page.evaluate('__t.home()');
    await idle(page);
    return { walk, door, walked, bar: inside.hud, whole: inside.whole };
}

// ------------------------------------------------------------------ the lift up a tower (issue #242)

/**
 * The first observation deck in config (a room with a `deck` marker) and the way into it: the player is put on the
 * street cell in front of a leaf of its door. Everything a lift check expects comes from here: the door, where it
 * leads, the sill that leads back down, the ride.
 */
async function liftFoot(page) {
    return page.evaluate(() => {
        const { s, rm } = __t, rooms = s.config.rooms;
        for (const key of Object.keys(rooms)) {
            const deck = rooms[key].deck;
            if (!deck || !rm.rooms[key]) continue;
            for (const [x, y] of deck.doors) {
                const at = rm.resolve(deck.host, x, y), n = rm.resolve(deck.host, x, y + 1);
                const t = rm.rooms[at.room].transporters.find(t => t.gridX === at.x && t.gridY === at.y && t.targetRoom === key);
                if (!t) continue;
                // the cell of the sill that leads back to the cell in front of this leaf
                const sill = rm.rooms[key].transporters.find(d => rm.resolve(d.targetRoom, d.targetX, d.targetY).room === n.room && d.targetX === x && d.targetY === y + 1);
                __t.place(n.room, n.x, n.y);
                if (!__t.open(n.x, n.y) || !__t.quiet(n.x, n.y, 1)) continue;
                return { key, host: n.room, n: { x: n.x, y: n.y }, dx: at.x - n.x, dy: at.y - n.y, to: { x: t.targetX, y: t.targetY },
                    sill: sill && { x: sill.gridX, y: sill.gridY }, up: RoomManager.liftFor(rooms, n.room, key), down: RoomManager.liftFor(rooms, key, n.room),
                    ride: ViewRide.liftRide(rooms[key]), skipAfter: ViewRide.SKIP_AFTER, name: __t.roomName(key), street: __t.roomName(n.room) };
            }
        }
        return null;
    });
}

/**
 * Something to ride that is boarded by bumping it (the `ride` group of the bump table: the gondola at the foot of
 * Osaka's wheel), and a cell to bump it from: the player is put there. { room, x, y, dx, dy, ride, ... } or null.
 */
async function rideSpot(page) {
    return page.evaluate(() => {
        const { s, rm } = __t, rooms = s.config.rooms;
        for (const key of Object.keys(rooms)) {
            if (!rm.rooms[key]) continue;
            const rides = Interactions.all(rm.rooms[key], rooms[key], { sizeOf: (k) => rm.sizeOf(k), venues: Shop.VENUES }).filter(i => i.group === 'ride');
            for (const i of rides) {
                for (let x = i.x; x < i.x + i.w; x++) {
                    for (let y = i.y; y < i.y + i.h; y++) {
                        for (const [dx, dy] of __t.DIRS) {
                            const fx = x - dx, fy = y - dy;         // from here a step (dx, dy) is into it
                            if (fx >= i.x && fx < i.x + i.w && fy >= i.y && fy < i.y + i.h) continue;
                            const at = rm.resolve(key, fx, fy);
                            __t.place(at.room, at.x, at.y);
                            if (!__t.open(at.x, at.y) || !__t.quiet(at.x, at.y, 1) || !rm.interactionAt(at.x + dx, at.y + dy, 'ride')) continue;
                            return { room: at.room, x: at.x, y: at.y, dx, dy, kind: i.kind, ride: ViewRide.RIDES[i.kind], skipAfter: ViewRide.SKIP_AFTER, name: __t.roomName(rm.currentDistrict()) };   // the HUD names the district: Osaka is played as KansaiCity (#255)
                        }
                    }
                }
            }
        }
        return null;
    });
}

/**
 * A train boarded as a player would (issue #435 shares this with the phone's ride): onto a board cell from the
 * platform with one real step, DOWN on the departures board if there is more than one way to go. Returns
 * { board, dest } with the board open on `dest`, for the caller to press ENTER.
 */
async function trainBoard(page) {
    const board = await page.evaluate(() => {
        const { s, rm } = __t, stations = s.config.stations || {};
        const keys = Object.keys(stations).sort((a, b) => (stations[a].order ?? 99) - (stations[b].order ?? 99));
        for (const key of keys) {
            const st = stations[key];
            __t.place(key, st.arrive[0], st.arrive[1]);
            for (const [bx, by] of st.board) {
                for (const [dx, dy] of __t.DIRS) {
                    const n = { x: bx - dx, y: by - dy };
                    if (!__t.open(n.x, n.y) || !__t.free(bx, by) || !__t.quiet(n.x, n.y, 1) || !__t.quiet(bx, by, 1)) continue;
                    __t.place(key, n.x, n.y);
                    return { from: key, cell: { x: bx, y: by }, n, dx, dy, stations: keys.length, name: __t.roomName(key), hud: __t.hud() };
                }
            }
        }
        return null;
    });
    need(board, 'no station has a board cell that can be stepped onto from the platform');
    need(board.hud.room.includes(board.name), { hud: board.hud.room, station: board.name });
    await step(page, board.dx, board.dy);
    need(await until(page, '__t.s.stationPicker.isVisible()', 1500), { boardDidNotOpen: await page.evaluate('__t.pos()'), board });
    const b0 = await page.evaluate('({ rows: __t.s.stationPicker.rows, selected: __t.s.stationPicker.selected })');
    const choices = b0.rows.filter(r => !r.here);
    need(choices.length === board.stations - 1 && !b0.rows[b0.selected].here, { board: b0, stations: board.stations });
    // move down the board with a real key, then board whatever is selected
    if (choices.length > 1) {
        need(await press(page, 'ArrowDown', `__t.s.stationPicker.selected !== ${b0.selected}`), 'DOWN did not move the departures board');
    }
    const dest = await page.evaluate('(p => p.rows[p.selected])(__t.s.stationPicker)');
    need(dest && !dest.here && dest.key !== board.from, { dest });
    return { board, dest };
}

/** The end of a ride: off by the door boarded by on the destination platform, nothing of the ride left, input unlocked. */
async function trainArrived(page, board, dest) {
    need(await until(page, '!__t.s.trainTravel.riding && !__t.rm.isTransitioning', 12000), { rideNeverEnded: await page.evaluate('({ pos: __t.pos(), riding: __t.s.trainTravel.riding })') });
    const st = await page.evaluate(([key, from, x]) => {
        const { s, rm } = __t, to = s.config.stations[key], p = s.player;
        return { pos: __t.pos(), hud: __t.hud(), row: to.trainCell[1], door: TrainTravel.exitDoor(s.config.stations[from], to, x), overlays: __t.overlays(), screen: __t.onScreen(),
            free: __t.free(p.gridX, p.gridY), name: __t.roomName(key), cutscene: (s.trainTravel._cutTweens || []).length, picture: !!s.trainTravel.picture,
            curtain: s.children.list.filter(o => o.depth >= 2999 && o.depth <= 3000 && o.visible && o.alpha > 0).length,
            train: !!(s.trainTravel.sprite && s.trainTravel.sprite.visible), lastRide: s.trainTravel.lastRide, way: __t.wayOut() };
    }, [dest.key, board.from, board.cell.x]);
    // off by the door he boarded by: that door's column at the destination (stations differ in size, #206)
    const doors = await page.evaluate(([a, b]) => [a, b].map(k => __t.s.config.stations[k].board.map(c => c[0])), [board.from, dest.key]);
    need(st.door === doors[1][doors[0].indexOf(board.cell.x)], { exitDoor: st.door, doors, boarded: board.cell.x });
    need(st.pos.room === dest.key && st.pos.y === st.row && st.pos.x === st.door && st.free, { notOnTheDestinationPlatform: st.pos, dest: dest.key, row: st.row, door: st.door });
    need(st.overlays.length === 0 && st.cutscene === 0 && st.curtain === 0 && st.train && !st.picture, { cutsceneLeftBehind: st });
    need(st.screen.visible && st.screen.inView, { player: st.screen });
    need(st.hud.room.includes(st.name), { hud: st.hud.room, expected: st.name });
    need(st.lastRide && st.lastRide.from === board.from && st.lastRide.to === dest.key, { lastRide: st.lastRide });
    // input is unlocked: one real step
    need(st.way, { nowhereToStepAt: st.pos });
    await step(page, st.way.dx, st.way.dy);
    const moved = await page.evaluate('__t.pos()');
    need(moved.x === st.pos.x + st.way.dx && moved.y === st.pos.y + st.way.dy && moved.room === dest.key, { inputStillLocked: moved, from: st.pos, way: st.way });
}

/**
 * Records, every frame from now on, how the riding picture of `owner` (the scene's 'trainTravel' or 'airTravel')
 * is drawn while it is all there (issue #435): its container's scale and place on the canvas through the overlay
 * camera, its k and the picture's scale, and how far the sway has moved the picture and the rider. Hooked before
 * boarding: a train's picture is up for under two seconds. cutsceneSamples() reads them and unhooks.
 */
function sampleCutscene(page, owner) {
    return page.evaluate((owner) => {
        const s = __t.s, out = [];
        const fn = () => {
            const p = s[owner].picture, ui = s.uiScale;
            if (!p || p.c.alpha !== 1) return;
            out.push({ sx: p.c.scaleX * ui.zoom, sy: p.c.scaleY * ui.zoom, x: ui.offsetX + p.c.x * ui.zoom, y: ui.offsetY + p.c.y * ui.zoom,
                k: p.k, scale: p.picture.scaleX, swayPicture: p.picture.y - p.top, swayRider: p.rider.y - p.seatY });
        };
        s.events.on('render', fn);
        window.__cutscene = { out, off: () => s.events.off('render', fn) };
        return true;
    }, owner);
}

function cutsceneSamples(page) {
    return page.evaluate(() => { const c = window.__cutscene; c.off(); window.__cutscene = null; return c.out; });
}

/** The picture was drawn 1:1 and steady in every sample, at the phone's k, swaying the picture and the rider together by whole px. */
function steadyCutscene(samples, sway) {
    need(samples.length >= 10, { tooFewFrames: samples.length });
    const most = Math.round(sway.px * samples[0].k), near = (a, b, e) => Math.abs(a - b) <= e;
    for (const m of samples) {
        need(near(m.sx, 1, 1e-6) && near(m.sy, 1, 1e-6) && near(m.x, 0, 0.01) && near(m.y, 0, 0.01), { squeezedOrMoved: m });
        need(m.k === 2 && m.scale === 2 * m.k, { notAt2k: m });
        need(m.swayPicture === m.swayRider && Number.isInteger(m.swayPicture) && m.swayPicture >= 0 && m.swayPicture <= most, { sway: m, most });
    }
    return new Set(samples.map(m => m.swayPicture)).size;
}

/** What the ride has on screen right now, in CSS px of the browser window (null when no picture is up). */
function liftPicture(page) {
    return page.evaluate(() => {
        const { s } = __t, v = s.viewRide, p = v.picture, ui = s.uiScale;
        if (!p) return null;
        const r = window.game.canvas.getBoundingClientRect(), css = r.width / window.game.canvas.width;
        // an overlay object's box as drawn: through the overlay camera's zoom, into the slice of canvas in view, onto the page
        const box = (o) => {
            const b = o.getBounds();
            return { x0: r.left + (ui.viewX + ui.offsetX + b.x * ui.zoom) * css, y0: r.top + (ui.offsetY + b.y * ui.zoom) * css,
                x1: r.left + (ui.viewX + ui.offsetX + b.right * ui.zoom) * css, y1: r.top + (ui.offsetY + b.bottom * ui.zoom) * css };
        };
        // the size a Text's glyphs are shown at: its font, by however much its box is magnified
        const font = (o) => parseFloat(o.style.fontSize) * (box(o).y1 - box(o).y0) / o.height;
        const frame = box(p.frame), kx = (frame.x1 - frame.x0) / p.frame.width, ky = (frame.y1 - frame.y0) / p.frame.height, w = v._ride.window;
        const controls = [...document.querySelectorAll('#touch-controls .tc-padzone, #touch-controls .tc-a, #touch-controls .tc-b, #touch-controls .tc-sprint')]
            .map(el => el.getBoundingClientRect()).filter(q => q.width > 0).map(q => ({ x0: q.left, y0: q.top, x1: q.right, y1: q.bottom }));
        return { frame, window: { x0: frame.x0 + w.x * kx, y0: frame.y0 + w.y * ky, x1: frame.x0 + (w.x + w.w) * kx, y1: frame.y0 + (w.y + w.h) * ky },
            counter: box(p.counter), counterPx: font(p.counter), reading: p.counter.text, hint: box(p.hint), hintPx: font(p.hint), hintText: p.hint.text,
            isHint: Hints.isHint(p.hint.text), k: p.k, elapsed: v._elapsed, win: [window.innerWidth, window.innerHeight], canvas: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom },
            floor: [UIScale.MIN_HINT, UIScale.MIN_TEXT], controls, overlays: __t.overlays(), transitioning: __t.rm.isTransitioning };
    });
}

/** What a ride leaves behind once it is over: nothing of the picture, and the player where it put them. */
function liftAfter(page) {
    return page.evaluate(() => {
        const { s } = __t, v = s.viewRide, p = s.player, dn = s.dayNight, g = dn.grade;
        const street = DayNight.GRADES[dn.period()] || null;
        return { pos: __t.pos(), hud: __t.hud(), screen: __t.onScreen(), free: __t.free(p.gridX, p.gridY), overlays: __t.overlays(), riding: v.riding, skipped: v.skipped,
            picture: !!v.picture, cutscene: (v._cutTweens || []).length + (v._cutExtras || []).length, elapsed: v._elapsed,
            curtain: s.children.list.filter(o => o.depth >= 2999 && o.depth <= 3005 && o.visible).length,
            // the deck's light is the sky's: graded as the street is at this hour
            period: dn.period(), graded: g.visible, grade: g.visible ? { color: g.fillColor, alpha: g.fillAlpha } : null, street: street && { color: street.color, alpha: street.alpha },
            glows: dn.glows.length, lights: !!(street && street.lights), way: __t.wayOut() };
    });
}

/**
 * The lift on a phone: in by the door with one real step, the picture measured as soon as it is all there, then a
 * real tap on the picture to skip it, and out on the deck. Returns { lift, pic, st } for the caller to judge.
 */
async function liftOnPhone(page, shot) {
    const lift = await liftFoot(page);
    need(lift && lift.up === 'up', { noLiftToWalkInto: lift });
    await idle(page);
    await hold(page, keyFor(lift.dx, lift.dy), '__t.s.viewRide.riding', 1500);
    need(await until(page, `__t.s.viewRide.picture && __t.s.viewRide.picture.hint.alpha === 1 && __t.s.viewRide._elapsed >= ${lift.skipAfter}`, 6000), { noPicture: await page.evaluate('({ riding: __t.s.viewRide.riding, pos: __t.pos() })'), lift });
    const pic = await liftPicture(page);
    need(pic && pic.transitioning && pic.overlays.length === 0, { duringTheRide: pic });
    await page.screenshot({ path: path.join(SHOTS, shot) });
    // a tap anywhere on the picture is a skip
    const still = await page.evaluate('__t.s.viewRide.riding && !!__t.s.viewRide.picture && !__t.s.viewRide.skipped');
    need(still, 'the ride was over before it could be tapped');
    await page.touchscreen.tap(Math.round((pic.window.x0 + pic.window.x1) / 2), Math.round((pic.window.y0 + pic.window.y1) / 2));
    need(await until(page, '__t.s.viewRide.skipped', 1500), 'a tap on the picture did not skip the ride');
    need(await until(page, '!__t.s.viewRide.riding && !__t.rm.isTransitioning', 4000), 'the skipped ride never ended');
    const st = await liftAfter(page);
    need(st.pos.room === lift.key && st.pos.x === lift.to.x && st.pos.y === lift.to.y && st.free, { notOnTheDeck: st.pos, lift });
    need(!st.picture && st.cutscene === 0 && st.curtain === 0 && st.overlays.length === 0, { rideLeftBehind: st });
    need(st.screen.visible && st.screen.inView && st.screen.inWindow && st.hud.shown, { player: st.screen, hud: st.hud });
    await page.evaluate('__t.home()');
    await idle(page);
    return { lift, pic, st };
}

// ------------------------------------------------------------------ the returning desktop player

async function desktop(shared) {
    await profile('desktop', {}, async ({ page, url, errors }) => {
        const cleanly = cleaner(page, errors);

        // 1 ---------------------------------------------------------------- boot, returning player
        await cleanly('boot-returning', async () => {
            await boot(page, url(QUIET));
            await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y)', 2000);
            const st = await page.evaluate(() => {
                const { s, rm } = __t, p = s.player;
                const start = Trips.startFor(s.config, gameDate(), { played: Trips.baseOf(s.config.player.sprite) });
                const at = rm.resolve(start.room, start.x, start.y);
                const cities = Object.keys(s.config.cities || {});
                return {
                    pos: __t.pos(), hud: __t.hud(), free: __t.free(p.gridX, p.gridY), screen: __t.onScreen(),
                    overlays: __t.overlays(), date: gameDate(), dateText: formatGameDate(gameDate()),
                    name: __t.roomName(rm.currentDistrict()), startsAt: at,
                    cities, stitched: cities.filter(c => rm.rooms[c] && rm.rooms[c].stitched),
                    inCity: !!(s.config.cities && Object.values(s.config.cities).some(c => c.rooms.some(r => r.room === start.room))),
                    isCity: !!rm.rooms[rm.currentRoom].city, tiles: rm.liveTiles.size,
                    canvas: !!window.game.canvas && window.game.canvas.width > 0,
                    isContentDay: [...contentChangeDates(s.config)].includes(gameDate()) || !!Trips.during(Trips.forDate(Trips.of(s.config), gameDate()), gameDate()),
                    trips: Trips.of(s.config), today: (() => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); })(),
                };
            });
            shared.trips = st.trips;
            need(st.canvas && st.tiles > 0, { noScene: st });
            need(st.cities.length > 0 && st.stitched.length === st.cities.length, { citiesNotStitched: st.cities, stitched: st.stitched });
            need(st.inCity === st.isCity, { startDistrictInCity: st.inCity, currentRoomIsCity: st.isCity, pos: st.pos });
            need(st.free, { playerOnBlockedCell: st.pos });
            need(st.pos.room === st.startsAt.room && st.pos.x === st.startsAt.x && st.pos.y === st.startsAt.y, { pos: st.pos, tripStart: st.startsAt });
            need(st.screen.inView && st.screen.inWindow && st.screen.visible, { playerNotOnScreen: st.screen });
            need(st.overlays.length === 0, { overlaysUp: st.overlays });
            need(st.hud.shown && st.hud.room.includes(st.name), { hudRoom: st.hud.room, expected: st.name });
            need(st.hud.date.includes(st.dateText), { hudDate: st.hud.date, expected: st.dateText });
            need(st.hud.money.trim().length > 2, { hudWallet: st.hud.money });
            need(st.isContentDay, { defaultDateHasNoContent: st.date });
            await page.screenshot({ path: path.join(SHOTS, 'regress_boot.png') });
        });

        // 3 ---------------------------------------------------------------- walk, and a wall
        await cleanly('walk-and-wall', async () => {
            // a straight run of 4+ open cells that ends at a plain collider, away from everyone
            const run = await page.evaluate(() => {
                const { s, rm } = __t, { w, h } = __t.size(), p = s.player;
                let best = null;
                for (let y = 0; y < h; y++) {
                    for (let x = 0; x < w - 6; x++) {
                        let n = 0;
                        while (n < 6 && __t.open(x + n, y)) n++;
                        if (n < 4 || n > 5) continue;
                        const wx = x + n;
                        if (__t.free(wx, y) || __t.portal(wx, y) || rm.interactionAt(wx, y)) continue;   // a wall, not a door or a shop
                        if (!rm.isBlocked(wx, y)) continue;
                        let clear = true;
                        for (let i = 0; i <= n; i++) if (!__t.quiet(x + i, y, 5)) clear = false;
                        if (!clear) continue;
                        const d = Math.abs(x - p.gridX) + Math.abs(y - p.gridY);
                        if (!best || d < best.d) best = { x, y, n, wx, d };
                    }
                }
                return best;
            });
            need(run, 'no straight run of 4 open cells ending at a wall in ' + JSON.stringify(await page.evaluate('__t.pos()')));
            await page.evaluate(([x, y]) => __t.place(__t.rm.currentRoom, x, y), [run.x, run.y]);
            await idle(page);
            const end = run.wx - 1;
            await hold(page, 'ArrowRight', `__t.at(${end}, ${run.y}) && !__t.s.player.isMoving`, 400 * run.n + 2500);
            const walked = await page.evaluate('__t.pos()');
            need(walked.x === end && walked.y === run.y && end - run.x >= 3, { walkedTo: walked, from: run });
            // keep pushing at the wall with the other key set: the player stays, nothing opens
            await hold(page, 'd', 'false', 450);
            await idle(page);
            const after = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays(), sw: __t.rm.__sw })');
            need(after.pos.x === end && after.pos.y === run.y, { wallDidNotStop: after.pos, wall: run });
            need(after.overlays.length === 0 && after.sw === 0, { afterWall: after });
        });

        // 4 ---------------------------------------------------------------- a district seam, stitched
        await cleanly('seam-stitched', async () => {
            const seam = await page.evaluate(() => {
                const { s, rm } = __t;
                // open in the district's OWN map (what ?stitch=0 plays): floor, no collider, in bounds, not a door
                const districtOpen = (key, x, y) => {
                    const r = rm.rooms[key]; let floor = false, blocked = false;
                    for (const L of r.layers) {
                        if (!((x + ',' + y) in (L.tiles || {}))) continue;
                        if (L.collision) blocked = true; else if (L.name === 'Floor') floor = true;
                    }
                    return floor && !blocked && rm.checkBoundary(x, y, key) &&
                        !r.transporters.some(t => t.gridX === x && t.gridY === y);
                };
                // the city this page booted in first (there is more than one stitched city, #68), then any other
                const home = rm.memberOf[__t.start.district] && rm.memberOf[__t.start.district].city;
                for (const city of Object.values(rm.cities).sort((a, b) => (b === home) - (a === home))) {
                    for (const m of city.members) {
                        const A = m.key;
                        for (const t of rm.rooms[A].transporters) {
                            const B = t.targetRoom, sib = rm.memberOf[B];
                            if (!sib || sib.city !== city || B === A) continue;
                            for (const [dx, dy] of __t.DIRS) {
                                const n = { x: t.gridX - dx, y: t.gridY - dy };
                                if (!districtOpen(A, n.x, n.y) || !districtOpen(B, t.targetX, t.targetY)) continue;
                                const c = rm.resolve(A, n.x, n.y);
                                __t.place(A, n.x, n.y);          // collision is the current room's: be in the city
                                if (rm.localize(c.x, c.y).room !== A || !__t.open(c.x, c.y) || !__t.quiet(c.x, c.y, 6)) continue;
                                let steps = 0;
                                for (let k = 1; k <= 4 && !steps; k++) {
                                    const x = c.x + dx * k, y = c.y + dy * k;
                                    if (!__t.open(x, y)) break;
                                    if (rm.localize(x, y).room === B) steps = k;
                                }
                                if (steps) return { city: city.key, A, B, n, dx, dy, steps, target: { x: t.targetX, y: t.targetY }, from: __t.pos(), hud: __t.hud() };
                            }
                        }
                    }
                }
                return null;
            });
            need(seam, 'no seam transporter between two districts of a stitched city can be walked across');
            shared.seam = seam;
            need(seam.from.room === seam.city && seam.from.district === seam.A, { placed: seam.from, seam });
            need(seam.hud.room.includes(await page.evaluate(a => __t.roomName(a), seam.A)), { hudBefore: seam.hud.room, district: seam.A });
            await idle(page);
            await page.evaluate('__t.rm.__sw = 0, __t.rm.__fade = 0, window.__sawTransition = false, __t.unsee()');
            await hold(page, keyFor(seam.dx, seam.dy),
                `(window.__sawTransition = window.__sawTransition || __t.rm.isTransitioning, __t.rm.currentDistrict() === ${JSON.stringify(seam.B)})`,
                400 * seam.steps + 2500);
            await idle(page);
            const st = await page.evaluate(() => {
                const { s, rm } = __t, p = s.player, cam = s.cameras.main;
                const live = new Set();
                for (const rec of rm.liveTiles) if (rec.sprite && rec.sprite.visible && rec.sprite.alpha > 0 && rec.sprite.displayList) live.add(rec.gridX + ',' + rec.gridY);
                const missing = [];
                for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) if (!live.has((p.gridX + dx) + ',' + (p.gridY + dy))) missing.push([p.gridX + dx, p.gridY + dy]);
                return { pos: __t.pos(), hud: __t.hud(), sw: rm.__sw, fade: rm.__fade, saw: window.__sawTransition, seen: Object.assign({}, __t.seen),
                    fading: !!(cam.fadeEffect && cam.fadeEffect.isRunning), missing, screen: __t.onScreen() };
            });
            const nameB = await page.evaluate(b => __t.roomName(b), seam.B);
            need(st.pos.district === seam.B && st.pos.room === seam.city, { didNotCross: st.pos, seam });
            need(st.sw === 0 && st.fade === 0 && !st.saw && !st.fading, { fadedInStitchedCity: st });
            need(st.seen.transition === 0 && st.seen.fade === 0, { transitionOrFadeFramesWhileCrossing: st.seen, seam });
            need(st.hud.room.includes(nameB) && !st.hud.room.includes(seam.hud.room.split(' | ').slice(-2)[0] + ' |'), { hudAfter: st.hud.room, expected: nameB, before: seam.hud.room });
            need(st.missing.length === 0, { cellsWithNoTileSprite: st.missing.slice(0, 8), around: st.pos });
            need(st.screen.inView && st.screen.visible, { screen: st.screen });
        });

        // 4a --------------------------------------------------------------- the street of high-rises (issue #94)
        // off the avenue in front of the palace (Shiba Park's cells of the crossroads since #506) onto Shinjuku's
        // avenue (#505), to a tower, into its lobby and out again
        await cleanly('shinjuku-avenue', async () => {
            let key = null;
            const keys = { down: (dx, dy) => { key = keyFor(dx, dy); return page.keyboard.down(key); }, up: () => page.keyboard.up(key) };
            try {
                const st = await avenue(page, keys, 'regress_shinjuku.png');
                need(st.bar.room.includes(st.door.name), { lobbyNotNamedOnTheBar: st.bar.room, expected: st.door.name });
            } finally { if (key) await page.keyboard.up(key); }
        });

        // 5 ---------------------------------------------------------------- a konbini, by its door
        let shopDoor = null;
        await cleanly('konbini-enter', async () => {
            const door = await page.evaluate(() => {
                const { s, rm } = __t;
                for (const t of __t.room().transporters) {
                    const cfg = s.config.rooms[t.targetRoom];
                    if (!cfg || !cfg.interior || !rm.rooms[t.targetRoom]) continue;
                    // a konbini: an interior whose fixtures open the konbini's shop lists
                    const kinds = Interactions.all(rm.rooms[t.targetRoom], cfg, { venues: Shop.VENUES, group: 'shop' }).map(i => i.kind);
                    if (!kinds.includes('counter') || !kinds.some(k => k === 'drinks' || k === 'snacks')) continue;
                    for (const [dx, dy] of __t.DIRS) {
                        const n = { x: t.gridX - dx, y: t.gridY - dy };
                        if (!__t.open(n.x, n.y) || !__t.quiet(n.x, n.y, 4) || !__t.quiet(t.gridX, t.gridY, 4)) continue;
                        return { outside: rm.currentRoom, door: { x: t.gridX, y: t.gridY }, n, dx, dy,
                            room: t.targetRoom, target: { x: t.targetX, y: t.targetY }, name: __t.roomName(t.targetRoom) };
                    }
                }
                return null;
            });
            need(door, 'no konbini door with a free cell in front of it in ' + JSON.stringify(await page.evaluate('__t.pos()')));
            await page.evaluate(d => { __t.place(d.outside, d.n.x, d.n.y); __t.rm.__sw = 0; __t.rm.__fade = 0; }, door);
            await idle(page);
            await page.evaluate('__t.unsee()');
            await step(page, door.dx, door.dy);
            const st = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, fade: __t.rm.__fade, seen: Object.assign({}, __t.seen), screen: __t.onScreen(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY) })');
            need(st.pos.room === door.room && st.pos.x === door.target.x && st.pos.y === door.target.y, { notInside: st.pos, door });
            need(st.sw === 1 && st.fade === 1 && st.seen.fade > 0 && st.seen.transition > 0, { noFadeThroughDoor: st });
            need(st.hud.room.includes(door.name), { hud: st.hud.room, expected: door.name });
            need(st.free && st.screen.inView && st.screen.visible, { inside: st });
            shopDoor = door;
        });

        await cleanly('konbini-shop', async () => {
            need(shopDoor, 'needs konbini-enter');
            const fx = await page.evaluate(() => {
                const { s, rm } = __t, { w, h } = __t.size();
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const hit = rm.interactionAt(x, y, 'shop');
                    if (!hit || __t.free(x, y)) continue;
                    for (const [dx, dy] of __t.DIRS) {
                        const n = { x: x - dx, y: y - dy };
                        if (__t.open(n.x, n.y) && __t.quiet(n.x, n.y, 0)) return { x, y, n, dx, dy, kind: hit.kind };
                    }
                }
                return null;
            });
            need(fx, 'no shop fixture with a free cell beside it in ' + shopDoor.room);
            await page.evaluate(f => __t.place(__t.rm.currentRoom, f.n.x, f.n.y), fx);
            await idle(page);
            await page.evaluate('__t.arm()');
            const opened = await press(page, keyFor(fx.dx, fx.dy), '__t.s.shop.visible');
            const shop = await page.evaluate('({ kind: __t.s.shop.kind, rows: __t.s.shop.rowCount(), pos: __t.pos(), overlays: __t.overlays(), lag: __t.lagFrames() })');
            need(opened && shop.kind === fx.kind && shop.rows > 0, { shopDidNotOpen: shop, fixture: fx });
            // the clerk is a staff NPC in the counter's nook (#540), and a bump on the counter is their line too
            const clerk = await page.evaluate(() => {
                const staff = __t.npcs().filter(n => n.staff);
                const n = staff[0];
                return { count: staff.length, name: n && n.name, tends: n && !!n.tends, label: n && !!n.nameLabel, toast: __t.s.shop.toastText(),
                    counter: !!(n && n.tends && __t.rm.interactionAt(n.tends.x, n.tends.y, 'shop')) };
            });
            need(clerk.count === 1 && clerk.name === 'Clerk' && clerk.tends && clerk.counter && !clerk.label, { noClerkInTheNook: clerk });
            need(fx.kind !== 'counter' || /^".+"$/.test(clerk.toast || ''), { counterSaidNothing: clerk, fixture: fx });
            // the bump itself opens the list, not a second or two of leaning on the counter
            need(shop.lag !== null && shop.lag <= 2, { shopOpenedFramesAfterTheBump: shop.lag });
            need(shop.pos.x === fx.n.x && shop.pos.y === fx.n.y, { movedIntoFixture: shop.pos, fixture: fx });
            // a second real key moves the cursor down the list (when there is more than one row)
            if (shop.rows > 1) {
                const moved = await press(page, 'ArrowDown', '__t.s.shop.selected === 1');
                need(moved, { listCursorDidNotMove: await page.evaluate('__t.s.shop.selected') });
            }
            await page.screenshot({ path: path.join(SHOTS, 'regress_konbini.png') });
            const closed = await press(page, 'Escape', '!__t.s.shop.isVisible()');
            // the ESC that closed the list must not open the menu on the next frames
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            const after = await page.evaluate('({ overlays: __t.overlays(), pos: __t.pos() })');
            need(closed && after.overlays.length === 0, { afterEsc: after });
        });

        // 5a --------------------------------------------------------------- a shop clerk (issue #466)
        // into Asahikawa's bakery, walked with the keys to beside its clerk: a bump on them, or on the counter, is
        // their line in the toast as the list opens (#540)
        await cleanly('shop-clerk', async () => {
            const plan = await page.evaluate(() => {
                const { s } = __t;
                const key = Object.keys(s.config.rooms).find(k => s.config.rooms[k].shop && s.config.rooms[k].name === 'Bakery · Asahikawa');
                if (!key) return null;
                const mat = s.config.rooms[key].transporters[0];
                __t.place(key, mat.gridX, mat.gridY - 1);
                const staff = __t.npcs().filter(n => n.staff);
                if (staff.length !== 1) return { key, staff: staff.length };
                const n = staff[0], till = __t.rm.interactionAt(n.gridX, n.gridY + 1, 'shop');
                // the shortest walk, a step at a time on open floor, to each of two cells
                const walk = (from, to) => {
                    const prev = new Map([[`${from.x},${from.y}`, null]]), todo = [from];
                    while (todo.length) {
                        const c = todo.shift();
                        if (c.x === to.x && c.y === to.y) break;
                        for (const [dx, dy] of __t.DIRS) {
                            const nx = c.x + dx, ny = c.y + dy, id = `${nx},${ny}`;
                            if (prev.has(id) || !__t.open(nx, ny) || (nx === n.gridX && ny === n.gridY)) continue;
                            prev.set(id, { c, dx, dy }); todo.push({ x: nx, y: ny });
                        }
                    }
                    const steps = [];
                    for (let id = `${to.x},${to.y}`; prev.get(id); ) { const p = prev.get(id); steps.unshift([p.dx, p.dy]); id = `${p.c.x},${p.c.y}`; }
                    return prev.has(`${to.x},${to.y}`) ? steps : null;
                };
                const side = { x: n.gridX - 1, y: n.gridY }, front = { x: n.gridX, y: n.gridY + 2 };
                return { key, staff: 1, clerk: { name: n.name, x: n.gridX, y: n.gridY, still: !!n.stationary }, lines: n.dialogue,
                    till: till && till.kind, side, front, there: walk(__t.pos(), side), back: walk(side, front) };
            });
            need(plan && plan.staff === 1, { noClerkInTheBakery: plan });
            need(plan.clerk.still && plan.till === 'bakery', { clerkNotAtTheTill: plan });
            need(plan.there && plan.back, { noWalkToTheClerkOrTheCounter: plan });
            await idle(page);
            for (const [dx, dy] of plan.there) await step(page, dx, dy);
            need(await page.evaluate(c => __t.at(c.x, c.y), plan.side), { notBesideTheClerk: await page.evaluate('__t.pos()'), plan });
            // the clerk tends the counter (#540): a bump on them is their line in the toast and the list, no dialogue
            await page.evaluate('__t.arm()');
            const said = (i) => JSON.stringify(`"${plan.lines[i]}"`);
            const opened = await press(page, keyFor(1, 0), `__t.s.shop.visible && __t.s.shop.toastText() === ${said(0)}`);
            const d = await page.evaluate(() => ({ kind: __t.s.shop.kind, dialogue: __t.s.dialogueManager.isVisible(),
                toast: __t.s.shop.toastText(), lag: __t.lagFrames(), pos: __t.pos(), overlays: __t.overlays() }));
            need(opened && d.kind === 'bakery' && !d.dialogue, { clerkDidNotServe: d, plan });
            need(d.lag !== null && d.lag <= 2, { listOpenedFramesAfterTheBump: d.lag });
            await page.screenshot({ path: path.join(SHOTS, 'regress_shop_clerk.png') });
            need(await press(page, 'Escape', '!__t.s.shop.isVisible()'), 'ESC did not close the bakery list');
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            // round to the front of the counter: a bump on it is the clerk's next line and the list again
            for (const [dx, dy] of plan.back) await step(page, dx, dy);
            need(await page.evaluate(c => __t.at(c.x, c.y), plan.front), { notInFrontOfTheCounter: await page.evaluate('__t.pos()'), plan });
            await page.evaluate('__t.arm()');
            const again = await press(page, keyFor(0, -1), `__t.s.shop.visible && __t.s.shop.toastText() === ${said(1)}`);
            need(again && !(await page.evaluate('__t.s.dialogueManager.isVisible()')), { counterDidNotServe: await page.evaluate('({ toast: __t.s.shop.toastText(), kind: __t.s.shop.kind })'), plan });
            need(await press(page, 'Escape', '!__t.s.shop.isVisible()'), 'ESC did not close the bakery list');
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            need((await page.evaluate('__t.overlays()')).length === 0, { afterEsc: await page.evaluate('__t.overlays()') });
            const still = await page.evaluate(c => __t.npcs().some(n => n.staff && n.gridX === c.x && n.gridY === c.y && !n.isMoving), plan.clerk);
            need(still, { clerkMoved: await page.evaluate('__t.npcs().map(n => [n.name, n.gridX, n.gridY])') });
        });

        await cleanly('konbini-exit', async () => {
            need(shopDoor, 'needs konbini-enter');
            const exit = await page.evaluate((door) => {
                const { rm } = __t;
                if (rm.currentRoom !== door.room) __t.place(door.room, door.target.x, door.target.y);
                for (const t of __t.room().transporters) {
                    for (const [dx, dy] of __t.DIRS) {
                        const n = { x: t.gridX - dx, y: t.gridY - dy };
                        if (!__t.open(n.x, n.y) || !__t.quiet(n.x, n.y, 0)) continue;
                        const to = rm.resolve(t.targetRoom, t.targetX, t.targetY);
                        return { n, dx, dy, to, district: t.targetRoom };
                    }
                }
                return null;
            }, shopDoor);
            need(exit, 'no exit transporter with a free cell beside it in ' + shopDoor.room);
            await page.evaluate(e => { __t.place(__t.rm.currentRoom, e.n.x, e.n.y); __t.rm.__sw = 0; }, exit);
            await step(page, exit.dx, exit.dy);
            const st = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, free: __t.free(__t.s.player.gridX, __t.s.player.gridY), portal: __t.portal(__t.s.player.gridX, __t.s.player.gridY), screen: __t.onScreen() })');
            need(st.pos.room === shopDoor.outside && st.pos.x === exit.to.x && st.pos.y === exit.to.y && st.sw === 1, { didNotComeOut: st.pos, exit });
            const gap = Math.max(Math.abs(st.pos.x - shopDoor.door.x), Math.abs(st.pos.y - shopDoor.door.y));
            need(gap >= 1 && gap <= 2, { cameOutAwayFromTheDoor: st.pos, door: shopDoor.door });
            need(st.free && !st.portal && st.screen.inView && st.screen.visible, { outside: st });
            need(st.hud.room.includes(await page.evaluate(d => __t.roomName(d), st.pos.district)), { hud: st.hud.room, district: st.pos.district });
        });

        // 4b --------------------------------------------------------------- the bicycle: on from Items, ridden, off indoors (issue #438)
        await cleanly('bicycle-ride', async () => {
            need(shopDoor, 'needs konbini-enter');
            const bike = '({ riding: __t.s.shop.riding, mounted: __t.s.bicycle.mounted, lift: __t.s.player.lift, overlays: __t.overlays(),'
                + ' image: __t.s.bicycle.image && { shown: __t.s.bicycle.image.visible, key: __t.s.bicycle.image.texture.key, flipX: __t.s.bicycle.image.flipX,'
                + ' dx: __t.s.bicycle.image.x - __t.s.player.sprite.x }, saved: JSON.parse(localStorage.getItem("gamev2_shop")).riding || null, pos: __t.pos() })';
            const outside = await page.evaluate(() => {
                const { s } = __t;
                s.shop.items.bicycle = 1;
                s.shop.effects = {};
                s.shop.riding = null;
                s.shop.save();
                return __t.pos();
            });
            await idle(page);
            await page.evaluate('__t.s.shop.showInventory()');
            const row = await page.evaluate('__t.s.shop.stock.findIndex(i => i.id === "bicycle")');
            need(row >= 0, 'no Bicycle row in Items');
            for (let i = 0; i < row; i++) need(await press(page, 'ArrowDown', `__t.s.shop.selected === ${i + 1}`), { itemsCursorStuck: i });
            need(await press(page, 'Enter', '__t.s.shop.riding === "bicycle"'), 'ENTER on the Bicycle row did not get on it');
            await idle(page);
            let st = await page.evaluate(bike);
            need(st.overlays.length === 0 && st.saved === 'bicycle', { onFromItems: st });
            const LIFT = await page.evaluate('Bicycle.LIFT');
            need(st.mounted && st.image && st.image.shown && st.lift === LIFT, { notOnTheBicycle: st });

            // one step on it: 50% faster, the bicycle under the rider for that direction
            const way = await page.evaluate(() => {
                const p = __t.s.player;
                for (const [dx, dy] of [[1, 0], [-1, 0], ...__t.DIRS]) if (__t.open(p.gridX + dx, p.gridY + dy) && __t.quiet(p.gridX + dx, p.gridY + dy, 0)) return { dx, dy };
                return null;
            });
            need(way, { nowhereToRide: st.pos });
            await idle(page);
            await page.evaluate('window.__rideSpeed = null');
            await hold(page, keyFor(way.dx, way.dy), '(__t.s.player.isMoving && (window.__rideSpeed = __t.s.player.speedMultiplier)) || __t.rm.isTransitioning', 1500);
            await idle(page);
            st = await page.evaluate(bike);
            const speed = await page.evaluate('window.__rideSpeed');
            const view = await page.evaluate(d => Bicycle.view(__t.s.shop.itemById('bicycle').ride, d), await page.evaluate('__t.s.player.currentDirection'));
            need(speed === 1.5, { stepSpeed: speed });
            need(st.pos.x === outside.x + way.dx && st.pos.y === outside.y + way.dy, { didNotRide: st.pos, from: outside, way });
            need(st.mounted && st.image.shown && st.image.key === view.key && st.image.flipX === view.flipX && st.image.dx === view.dx, { view: st.image, expected: view });
            await page.screenshot({ path: path.join(SHOTS, 'regress_bicycle.png') });

            // indoors it waits: off it, nothing drawn, still chosen; out again, on it again
            const back = st.pos;
            await page.evaluate(d => __t.place(d.room, d.target.x, d.target.y), shopDoor);
            // idle() is true at once (nothing moves); getting off and on is Bicycle.update(), once a frame (#560)
            await idle(page);
            await frames(page);
            st = await page.evaluate(bike);
            need(!st.mounted && !(st.image && st.image.shown) && st.lift === 0 && st.riding === 'bicycle', { indoors: st });
            await page.evaluate(p => __t.place(p.room, p.x, p.y), back);
            await idle(page);
            await frames(page);
            st = await page.evaluate(bike);
            need(st.mounted && st.image.shown && st.lift === LIFT, { outAgain: st });

            // Items and ENTER again: off it
            await page.evaluate('__t.s.shop.showInventory()');
            for (let i = 0; i < row; i++) need(await press(page, 'ArrowDown', `__t.s.shop.selected === ${i + 1}`), { itemsCursorStuck: i });
            need(await press(page, 'Enter', '__t.s.shop.riding === null'), 'ENTER on the Bicycle row did not get off it');
            await idle(page);
            st = await page.evaluate(bike);
            need(!st.mounted && !st.image.shown && st.lift === 0 && st.saved === null && st.overlays.length === 0, { off: st });
            // no later check starts on a bicycle
            await page.evaluate('delete __t.s.shop.items.bicycle; __t.s.shop.save()');
        });

        // 5a --------------------------------------------------------------- Osaka's Family Mart, the second chain (issue #374)
        await cleanly('family-mart', async () => {
            await familyMart(page, {
                step: (dx, dy) => step(page, dx, dy),
                bump: (dx, dy, expr) => press(page, keyFor(dx, dy), expr),
                close: () => press(page, 'Escape', '!__t.s.shop.isVisible()'),
            }, 'regress_family_mart.png');
        });

        // 5b --------------------------------------------------------------- a Devhouse, by its street door and its stairs
        let house = null;
        await cleanly('devhouse-enter', async () => {
            house = await devhouseEnter(page, 'DevhouseTokyo1F');
            await page.screenshot({ path: path.join(SHOTS, 'regress_devhouse.png') });
        });

        await cleanly('devhouse-stair-held', async () => devhouseStair(page, house));

        // devhouse 2's four (#552): in by each street door, and up the first flight with the key held where there is one
        await cleanly('devhouse-new', async () => {
            for (const city of ['Shiogama', 'Kita', 'Kanazawa', 'Fukuoka']) {
                const there = await devhouseEnter(page, `Devhouse${city}1F`);
                await page.screenshot({ path: path.join(SHOTS, `regress_devhouse_${city.toLowerCase()}.png`) });
                if (there.floors > 1) await devhouseStair(page, there);
                else await page.evaluate('__t.home()');
                await idle(page);
            }
        });

        // a wall on the line between two rows (#558): held into, it holds; the doorway beside it is walked through
        await cleanly('devhouse-wall', async () => devhouseWall(page));

        // 5c --------------------------------------------------------------- the reception desk's choice of three jobs (#459)
        await cleanly('career-desk', async () => {
            // the job is saved: start unhired whatever ran before, and leave the save as it was found
            const kept = await page.evaluate(() => {
                const { s } = __t, kept = { career: s.shop.career, money: s.shop.money };
                s.shop.career = null; s.shop.save();
                return kept;
            });
            try {
                const job = await page.evaluate(() => {
                    const { s, rm } = __t, lobby = Career.where(s.config)[0];
                    if (!lobby) return null;
                    const mat = s.config.rooms[lobby.room].transporters[0];
                    __t.place(lobby.room, mat.gridX, mat.gridY - 1);
                    const { w, h } = __t.size(), spot = {};
                    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                        if (!__t.open(x, y) || !__t.quiet(x, y, 0)) continue;
                        for (const [dx, dy] of __t.DIRS) {
                            const hit = rm.interactionAt(x + dx, y + dy, 'career');
                            if (hit && !__t.free(x + dx, y + dy) && !spot[hit.kind]) spot[hit.kind] = { x, y, dx, dy };
                        }
                    }
                    return { room: lobby.room, desk: spot.desk, lift: spot.lift, names: Career.JOBS.map(j => j.name),
                        designer: Career.signOn(null, 'designer').line, engineer: Career.signOn(null, 'engineer').line };
                });
                need(job && job.desk && job.lift, { noDeskOrLiftToBump: job });
                const bump = async (at, expr) => {
                    await page.evaluate(c => __t.place(__t.rm.currentRoom, c.x, c.y), at);
                    await idle(page);
                    return press(page, keyFor(at.dx, at.dy), expr);
                };
                const shown = () => page.evaluate(() => {
                    const c = __t.s.career, cam = __t.s.cameras.main, texts = c.objs.filter(o => o.type === 'Text' && o.visible);
                    return { state: c.state, pick: c.pick, overlays: __t.overlays(), toast: __t.s.shop.toastText(), career: __t.s.shop.career,
                        saved: JSON.parse(localStorage.getItem('gamev2_shop')).career || null, menu: __t.s.menuManager.isVisible(),
                        texts: texts.map(o => o.text), hint: c.hintText ? c.hintText.text : null,
                        inPanel: texts.every(o => { const b = o.getBounds(); return b.x >= (cam.width - 760) / 2 && b.right <= (cam.width + 760) / 2 && b.y >= (cam.height - 490) / 2 && b.bottom <= (cam.height + 490) / 2; }) };
                });
                // a bump opens the choice: the three jobs and the hint in the panel, nothing saved
                need(await bump(job.desk, '__t.s.career.state === "desk"'), 'a bump on the desk did not open the choice');
                const desk = await shown();
                need(desk.overlays.join() === 'career' && desk.inPanel && desk.texts.includes('RECEPTION') && desk.texts.includes(`[ ${job.names[0]} ]`)
                    && job.names.slice(1).every(n => desk.texts.includes(n)) && /SPACE to take the job/.test(desk.hint) && desk.saved === null && desk.career === null, { deskChoice: desk });
                // the receptionist tends the desk (#540): a bump on it is their line too, in the toast
                need(/^".+"$/.test(desk.toast || ''), { noLineFromTheReceptionist: desk });
                await page.screenshot({ path: path.join(SHOTS, 'regress_career_desk.png') });
                // ↓ and ENTER: the Designer
                need(await press(page, 'ArrowDown', '__t.s.career.pick === 1'), 'ArrowDown did not move the pick');
                need(await press(page, 'Enter', `!__t.s.career.isActive() && __t.s.shop.toastText() === ${JSON.stringify(job.designer)}`), { designerNotHired: await shown() });
                const designer = await shown();
                need(designer.overlays.length === 0 && designer.saved && designer.saved.job === 'designer' && designer.saved.jobs.designer.merged === 0, { designerNotSaved: designer });
                // again: the cursor is on the Designer; ↑ and SPACE take the Engineer, and both records are kept
                need(await bump(job.desk, '__t.s.career.state === "desk"'), 'the second bump on the desk did not open the choice');
                need((await shown()).pick === 1, { pickNotOnTheJobHeld: await shown() });
                need(await press(page, 'ArrowUp', '__t.s.career.pick === 0'), 'ArrowUp did not move the pick');
                need(await press(page, ' ', `!__t.s.career.isActive() && __t.s.shop.toastText() === ${JSON.stringify(job.engineer)}`), { engineerNotHired: await shown() });
                const both = await shown();
                need(both.saved.job === 'engineer' && Object.keys(both.saved.jobs).sort().join() === 'designer,engineer', { bothNotSaved: both });
                // and a bump on the receptionist, from beside them, is the same choice (#540)
                const side = await page.evaluate(() => {
                    const r = __t.npcs().find(n => n.staff && n.tends);
                    for (const [dx, dy] of (r ? [[1, 0], [-1, 0]] : [])) {
                        const c = { x: r.gridX - dx, y: r.gridY - dy, dx, dy };
                        if (__t.open(c.x, c.y) && __t.quiet(c.x, c.y, 0)) return c;
                    }
                    return null;
                });
                need(side, 'nowhere beside the receptionist to bump them from');
                need(await bump(side, '__t.s.career.state === "desk"'), 'a bump on the receptionist did not open the choice');
                const asked = await shown();
                need(asked.overlays.join() === 'career' && /^".+"$/.test(asked.toast || '') && !(await page.evaluate('__t.s.dialogueManager.isVisible()')), { receptionistChoice: asked });
                await page.screenshot({ path: path.join(SHOTS, 'regress_career_receptionist.png') });
                need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not close the choice');
                // again, ESC: closed, nothing changed, and that ESC does not open the menu
                need(await bump(job.desk, '__t.s.career.state === "desk"'), 'the third bump on the desk did not open the choice');
                need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not leave the desk');
                await frames(page);
                const left = await shown();
                need(left.overlays.length === 0 && !left.menu && JSON.stringify(left.saved) === JSON.stringify(both.saved), { afterEsc: left, before: both.saved });
                // the lift asks which floor (#452), and ESC leaves it
                need(await bump(job.lift, '__t.s.career.state === "lift"'), 'the lift did not ask which floor');
                need((await shown()).texts.includes('LIFT'), { liftNotAsking: await shown() });
                need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not leave the lift');
            } finally {
                await page.evaluate((k) => {
                    const { s } = __t;
                    if (s.career.isActive()) s.career.leave();
                    s.shop.career = k.career; s.shop.money = k.money; s.shop.save(); s.updateHUD();
                    __t.home();
                }, kept).catch(() => {});
            }
        });

        // 5c --------------------------------------------------------------- a job in a tower: the desk, the lift, a shift
        await cleanly('career-shift', async () => {
            // the job is saved: start unhired whatever ran before, and leave the save as it was found
            const kept = await page.evaluate(() => {
                const { s } = __t, kept = { career: s.shop.career, money: s.shop.money, min: Career.MIN_CLOCK_MS, arrow: Career.ARROW_MS };
                s.shop.career = null; s.shop.save();
                return kept;
            });
            try {
                // the first tower that is hiring, and a free cell to bump its desk and a lift from
                const job = await page.evaluate((scale) => {
                    // the shift's clock is a time limit: REGRESS_TIME_SCALE stretches it with the other two (README)
                    Career.MIN_CLOCK_MS *= scale; Career.ARROW_MS *= scale;
                    const { s, rm } = __t, lobby = Career.where(s.config)[0];
                    if (!lobby) return null;
                    const mat = s.config.rooms[lobby.room].transporters[0];
                    __t.place(lobby.room, mat.gridX, mat.gridY - 1);
                    const { w, h } = __t.size(), spot = {};
                    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                        if (!__t.open(x, y) || !__t.quiet(x, y, 0)) continue;
                        for (const [dx, dy] of __t.DIRS) {
                            const hit = rm.interactionAt(x + dx, y + dy, 'career');
                            if (hit && !__t.free(x + dx, y + dy) && !spot[hit.kind]) spot[hit.kind] = { x, y, dx, dy };
                        }
                    }
                    const level = Career.LEVELS[0];
                    return { room: lobby.room, pos: __t.pos(), desk: spot.desk, lift: spot.lift, tickets: Career.TICKETS,
                        clean: Career.TICKETS * level.pay + level.bonus, hired: Career.signOn(null).line, len: level.len,
                        clock: Career.clockMs(level.len, s.shop.buff('focus')) };
                }, SCALE);
                need(job && job.pos.room === job.room && job.desk && job.lift, { noDeskOrLiftToBump: job });
                const bump = async (at, expr) => {
                    await page.evaluate(c => __t.place(__t.rm.currentRoom, c.x, c.y), at);
                    await idle(page);
                    const ok = await press(page, keyFor(at.dx, at.dy), expr);
                    return { ok, ...(await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays(), toast: __t.s.shop.toastText(), career: __t.s.shop.career, state: __t.s.career.state })')) };
                };
                // upstairs before the desk, sat at a computer: it wants the pass, and nothing opens (#454)
                const ws = await page.evaluate('__t.workstation()');
                need(ws, 'no office computer with a chair below it and a free cell beside the chair');
                await idle(page);
                await press(page, keyFor(ws.from.dx, ws.from.dy), T_ONTO(ws.chair));
                await idle(page);
                need(await page.evaluate(`__t.at(${ws.chair.x}, ${ws.chair.y})`), { notOnTheChair: await page.evaluate('__t.pos()'), ws });
                need(await press(page, keyFor(0, -1), '/computer wants a staff pass/.test(__t.s.shop.toastText() || "")'), { computerWithoutThePass: await page.evaluate('__t.s.shop.toastText()') });
                const nopass = await page.evaluate('({ overlays: __t.overlays(), toast: __t.s.shop.toastText(), state: __t.s.career.state })');
                need(/desk/.test(nopass.toast) && nopass.overlays.length === 0 && nopass.state === 'idle', { computerWithoutThePass: nopass });
                await page.evaluate(p => __t.place(p.room, p.x, p.y), job.pos);
                await idle(page);
                // the lift before the desk: it wants the pass, and nothing opens
                const shut = await bump(job.lift, '/pass/.test(__t.s.shop.toastText() || "")');
                need(shut.ok && /desk/.test(shut.toast) && shut.overlays.length === 0 && shut.career === null, { liftWithoutThePass: shut });
                // the desk asks which job (#459); SPACE takes the first, the Software Engineer, and hires
                const asked = await bump(job.desk, '__t.s.career.state === "desk"');
                need(asked.ok && asked.overlays.join() === 'career' && asked.career === null, { deskDidNotAsk: asked });
                need(await press(page, ' ', `!__t.s.career.isActive() && __t.s.shop.toastText() === ${JSON.stringify(job.hired)}`), { deskDidNotHire: await page.evaluate('__t.s.shop.toastText()'), want: job.hired });
                const hired = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays(), career: __t.s.shop.career })');
                need(hired.overlays.length === 0 && hired.career && hired.career.jobs.engineer.merged === 0, { deskDidNotHire: hired, want: job.hired });
                need(hired.pos.x === job.desk.x && hired.pos.y === job.desk.y, { walkedIntoTheDesk: hired.pos, desk: job.desk });
                need(await page.evaluate('JSON.parse(localStorage.getItem("gamev2_shop")).career.jobs.engineer.merged === 0'), 'the pass was not saved');
                // the lift with the pass asks which floor (#452): the list on its smaller panel, top floor first, the
                // cursor on the office, and the key still held is not a press in it
                const listed = () => page.evaluate(() => {
                    const c = __t.s.career, cam = __t.s.cameras.main, texts = c.objs.filter(o => o.type === 'Text' && o.visible);
                    const pw = 560, ph = 184 + 76 * c.floors.length;
                    return { state: c.state, pick: c.pick, floors: c.floors.map(f => ({ room: f.room, x: f.x, y: f.y, here: f.here })),
                        texts: texts.map(o => o.text), hint: c.hintText ? c.hintText.text : null, pos: __t.pos(), overlays: __t.overlays(),
                        inPanel: texts.every(o => { const b = o.getBounds(); return b.x >= (cam.width - pw) / 2 && b.right <= (cam.width + pw) / 2 && b.y >= (cam.height - ph) / 2 && b.bottom <= (cam.height + ph) / 2; }) };
                });
                const up = await bump(job.lift, '__t.s.career.state === "lift"');
                need(up.ok && up.overlays.join() === 'career' && up.pos.x === job.lift.x && up.pos.y === job.lift.y, { liftDidNotAsk: up });
                const list = await listed();
                need(list.inPanel && list.pick === 0 && list.floors.length === 2 && list.floors[1].here && ['LIFT', 'which floor?', '[ 2F  Office ]', '1F  Lobby · you are here'].every(t => list.texts.includes(t))
                    && list.hint === '↑/↓ to choose    SPACE to go    ESC to leave', { floorList: list });
                await page.screenshot({ path: path.join(SHOTS, 'regress_career_lift.png') });
                need(await press(page, 'ArrowDown', '__t.s.career.pick === 1'), 'ArrowDown did not move the pick');
                need(await press(page, 'ArrowUp', '__t.s.career.pick === 0'), 'ArrowUp did not move the pick');
                need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not leave the lift');
                await frames(page);
                const stayed = await listed();
                need(stayed.overlays.length === 0 && stayed.pos.room === job.room && stayed.pos.x === job.lift.x && stayed.pos.y === job.lift.y, { escMovedSomebody: stayed });
                // again, ENTER: the door fade to the office floor, on its lift stop
                const office = list.floors[0];
                need((await bump(job.lift, '__t.s.career.state === "lift"')).ok, 'the second bump on the lift did not ask');
                need(await press(page, 'Enter', '!__t.s.career.isActive()'), 'ENTER did not take the lift');
                need(await until(page, `__t.idle() && __t.pos().room === ${JSON.stringify(office.room)}`, 5000), { notOnTheOffice: await listed() });
                const arrived = await listed();
                need(arrived.pos.x === office.x && arrived.pos.y === office.y && arrived.overlays.length === 0, { notOnTheStop: arrived, office });
                // there, ↑ held from below a lift door walks into it: the list, the cursor on the lobby; ESC with ↑ still
                // down leaves it, and the held key does not open it again
                const door = await page.evaluate(() => { const t = __t.room().transporters[0]; return { x: t.gridX, y: t.gridY }; });
                await page.evaluate(c => __t.place(__t.rm.currentRoom, c.x, c.y + 1), door);
                await idle(page);
                await page.keyboard.down('ArrowUp');
                try {
                    need(await until(page, '__t.s.career.state === "lift"', 3000), { walkedInDidNotAsk: await listed() });
                    const inside = await listed();
                    need(inside.pick === 1 && inside.pos.x === door.x && inside.pos.y === door.y && inside.texts.includes('[ 1F  Lobby ]') && inside.texts.includes('2F  Office · you are here'), { officeList: inside });
                    need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not leave the lift upstairs');
                    await page.waitForTimeout(600);
                    await frames(page);
                    const held = await listed();
                    need(held.overlays.length === 0 && held.pos.room === office.room && held.pos.x === door.x && held.pos.y === door.y, { heldKeyReopened: held });
                } finally {
                    await page.keyboard.up('ArrowUp');
                    await frames(page);
                }
                // no shift starts at a lift: the office computer does (#454). Bumped from behind its screen, it says to sit
                const behind = await page.evaluate(() => {
                    const { w, h } = __t.size();
                    for (let y = 1; y < h; y++) for (let x = 0; x < w; x++) {
                        const hit = __t.rm.interactionAt(x, y, 'career');
                        if (hit && hit.kind === 'computer' && __t.open(x, y - 1) && __t.quiet(x, y - 1, 1)) { __t.place(__t.rm.currentRoom, x, y - 1); return { x, y: y - 1 }; }
                    }
                    return null;
                });
                need(behind, 'no office computer with a free cell behind it');
                await idle(page);
                need(await press(page, 'ArrowDown', '/sit down/.test(__t.s.shop.toastText() || "")'), { standingBumpDidNotSaySit: await page.evaluate('({ pos: __t.pos(), toast: __t.s.shop.toastText() })') });
                const standing = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays() })');
                need(standing.overlays.length === 0 && standing.pos.x === behind.x && standing.pos.y === behind.y, { standingBump: standing, behind });
                await page.screenshot({ path: path.join(SHOTS, 'regress_career_standing.png') });
                // sat at a desk, ↑ on its computer: the ready screen
                const seat = await logOn(page);
                const shown = () => page.evaluate(() => {
                    const c = __t.s.career;
                    return { state: c.state, at: c.at, merged: c.merged, seq: c.seq.slice(), status: c.statusText.text, hint: c.hintText.text, clock: c.clockMs,
                        texts: c.objs.filter(o => o.type === 'Text' && o.visible).map(o => o.text), money: __t.s.shop.money,
                        inPanel: c.objs.filter(o => o.type === 'Text' && o.visible).every(o => { const b = o.getBounds(), cam = __t.s.cameras.main; return b.x >= (cam.width - 760) / 2 && b.right <= (cam.width + 760) / 2; }) };
                });
                const ready = await shown();
                need(ready.inPanel && ready.texts.includes('ENGINEERING') && /SPACE to start/.test(ready.hint), { readyScreen: ready });
                await page.screenshot({ path: path.join(SHOTS, 'regress_career_ready.png') });
                need(await press(page, ' ', '__t.s.career.state === "playing"'), 'SPACE did not start the shift');
                const first = await shown();
                need(first.at === 0 && first.merged === 0 && first.seq.length === job.len && first.status === '' && first.inPanel && first.clock === job.clock, { shiftStarted: first, clock: job.clock });
                // type what the row asks for with real keys, arrows and WASD in turn; one wrong key in the middle
                const VEC = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }, BACK = { up: 'down', down: 'up', left: 'right', right: 'left' };
                const type = async (dir, expr) => press(page, keyFor(...VEC[dir]), expr);
                let missed = false;
                for (let n = 0; n < job.tickets; n++) {
                    const row = (await shown()).seq;
                    for (let i = 0; i < row.length; i++) {
                        if (n === 2 && i === 1 && !missed) {
                            missed = true;
                            // BUILD FAILED is up for 600 ms and the key takes longer than that to let go on a slow machine: the frames it was shown on
                            await page.evaluate('__t.flashed = {}');
                            need(await type(BACK[row[i]], '__t.s.career.at === 0 && __t.flashed["BUILD FAILED"] > 0'), { wrongKeyDidNotFailTheBuild: await shown(), flashed: await page.evaluate('__t.flashed') });
                            const failed = await shown();
                            need(failed.state === 'playing' && failed.at === 0 && failed.merged === n && failed.seq.join() === row.join() && failed.money === first.money, { afterAMiss: failed, row });
                            await page.screenshot({ path: path.join(SHOTS, 'regress_career_miss.png') });
                            i = -1;
                            continue;
                        }
                        const last = i === row.length - 1;
                        const done = last ? `__t.s.career.merged === ${n + 1} || __t.s.career.state === "result"` : `__t.s.career.at === ${i + 1}`;
                        need(await type(row[i], done), { arrowNotTaken: row[i], at: i, ticket: n, now: await shown() });
                    }
                }
                const end = await shown();
                need(end.state === 'result' && end.inPanel && end.texts.includes('SHIFT COMPLETE') && end.texts.includes(`${job.tickets}/${job.tickets} merged`), { result: end });
                need(end.money === first.money + job.clean, { paid: end.money - first.money, want: job.clean });
                const saved = await page.evaluate('JSON.parse(localStorage.getItem("gamev2_shop"))');
                const record = saved.career && saved.career.jobs.engineer;
                need(record && record.merged === job.tickets && record.shifts === 1 && record.earned === job.clean && saved.money === end.money, { saved: saved.career, money: saved.money });
                await page.screenshot({ path: path.join(SHOTS, 'regress_career_result.png') });
                // ESC leaves: nobody moved, nothing is left up, and that ESC does not open the menu
                need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not leave the result');
                await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
                const after = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays(), left: __t.s.career.objs.length })');
                need(missed && after.overlays.length === 0 && after.left === 0 && after.pos.x === seat.chair.x && after.pos.y === seat.chair.y && after.pos.room === seat.room, { afterLeaving: after, chair: seat.chair });
                // off the chair and into the lift, ENTER: the lobby, on its stop
                await page.evaluate(c => __t.place(__t.rm.currentRoom, c.x, c.y + 1), door);
                await idle(page);
                need(await press(page, 'ArrowUp', '__t.s.career.state === "lift"'), 'stepping into the lift again did not ask');
                need(await press(page, 'Enter', '!__t.s.career.isActive()'), 'ENTER did not take the lift down');
                need(await until(page, `__t.idle() && __t.pos().room === ${JSON.stringify(job.room)}`, 5000), { notBackInTheLobby: await listed() });
                const down = await listed();
                need(down.pos.x === list.floors[1].x && down.pos.y === list.floors[1].y, { notOnTheLobbyStop: down, lobby: list.floors[1] });
            } finally {
                await page.evaluate((k) => {
                    Career.MIN_CLOCK_MS = k.min; Career.ARROW_MS = k.arrow;
                    const { s } = __t;
                    if (s.career.isActive()) s.career.leave();
                    s.shop.career = k.career; s.shop.money = k.money; s.shop.save(); s.updateHUD();
                    __t.home();
                }, kept).catch(() => {});
            }
        });

        // 5c' -------------------------------------------------------------- the Designer's shift: a layout a ticket, snapped with real keys (#460)
        await cleanly('career-designer', async () => {
            const kept = await page.evaluate(() => {
                const { s } = __t, kept = { career: s.shop.career, money: s.shop.money, min: Career.MIN_CLOCK_MS, arrow: Career.ARROW_MS };
                return kept;
            });
            try {
                // the Designer's pass, in the first tower that is hiring, at a desk upstairs (#454)
                const job = await page.evaluate((scale) => {
                    Career.MIN_CLOCK_MS *= scale; Career.ARROW_MS *= scale;
                    const { s } = __t, lobby = Career.where(s.config)[0];
                    if (!lobby) return null;
                    s.shop.career = Career.signOn(null, 'designer').career; s.shop.save();
                    const level = Career.job('designer').levels[0];
                    return { room: lobby.room, tickets: Career.TICKETS, clean: Career.TICKETS * level.pay + level.bonus, title: level.title,
                        rules: DesignerLayout.RULES, len: level.len };
                }, SCALE);
                need(job, { noTowerHiring: job });
                // sat at a desk, ↑ on its computer: the Designer's ready screen
                await logOn(page);
                const shown = () => page.evaluate(() => {
                    const c = __t.s.career, L = c.layout, cam = __t.s.cameras.main, texts = c.objs.filter(o => o.type === 'Text' && o.visible);
                    return { state: c.state, merged: c.merged, hint: c.hintText.text, money: __t.s.shop.money, clock: c.clockMs,
                        layout: L && { x: L.x, y: L.y, done: L.done, start: L.start, targets: L.targets, name: L.name }, solve: L ? DesignerLayout.solve(L) : [],
                        texts: texts.map(o => o.text), inPanel: texts.every(o => { const b = o.getBounds(); return b.x >= (cam.width - 760) / 2 && b.right <= (cam.width + 760) / 2; }) };
                });
                const ready = await shown();
                need(ready.inPanel && ['DESIGN', job.title, job.rules].every(t => ready.texts.includes(t)) && /SPACE to start/.test(ready.hint), { designerReady: ready });
                await page.screenshot({ path: path.join(SHOTS, 'regress_designer_ready.png') });
                need(await press(page, ' ', '__t.s.career.state === "playing"'), 'SPACE did not start the Designer\'s shift');
                const first = await shown();
                need(first.layout && first.layout.done === 0 && first.merged === 0 && /SPACE to snap/.test(first.hint) && first.inPanel, { designerStarted: first });
                // each ticket from DesignerLayout.solve, with real keys: arrows and WASD in turn, SPACE and ENTER in turn
                const VEC = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
                let snaps = 0, missed = false, pictured = false;
                for (let n = 0; n < job.tickets; n++) {
                    let now = await shown(), inputs = now.solve, x = now.layout.x, y = now.layout.y, done = 0;
                    need(inputs.length === job.len, { notARowsPresses: now.layout, inputs });
                    for (let i = 0; i < inputs.length; i++) {
                        const input = inputs[i];
                        if (input === 'snap') {
                            const last = i === inputs.length - 1;
                            const expr = last ? `__t.s.career.merged === ${n + 1} || __t.s.career.state === "result"` : `__t.s.career.layout.done === ${done + 1}`;
                            need(await press(page, snaps++ % 2 ? 'Enter' : ' ', expr), { snapNotTaken: i, ticket: n, now: await shown() });
                            done++;
                        } else {
                            x += VEC[input][0]; y += VEC[input][1];
                            need(await press(page, keyFor(...VEC[input]), `__t.s.career.layout.x === ${x} && __t.s.career.layout.y === ${y}`), { stepNotTaken: input, at: i, ticket: n, now: await shown() });
                        }
                        if (n === 0 && i === 0 && !pictured) {
                            pictured = true;
                            await page.screenshot({ path: path.join(SHOTS, 'regress_designer_shift.png') });
                        }
                        if (n === 2 && i === 0 && !missed) {
                            missed = true;
                            // a snap off the lit guide: MISALIGNED is up for 600 ms, so it is read from the frames it was shown on
                            const before = await shown();
                            need(before.layout.done === 0 && (before.layout.x !== before.layout.targets[0].x || before.layout.y !== before.layout.targets[0].y), { notOffTheGuide: before.layout });
                            await page.evaluate('__t.flashed = {}');
                            need(await press(page, snaps++ % 2 ? 'Enter' : ' ', '__t.flashed["MISALIGNED"] > 0'), { wrongSnapNotMisaligned: await shown(), flashed: await page.evaluate('__t.flashed') });
                            const failed = await shown();
                            need(failed.state === 'playing' && failed.layout.x === failed.layout.start.x && failed.layout.y === failed.layout.start.y && failed.layout.done === 0
                                && failed.layout.name === before.layout.name && failed.merged === n && failed.money === first.money, { afterAWrongSnap: failed });
                            await page.screenshot({ path: path.join(SHOTS, 'regress_designer_miss.png') });
                            inputs = failed.solve; x = failed.layout.x; y = failed.layout.y; done = 0; i = -1;
                        }
                    }
                }
                const end = await shown();
                need(end.state === 'result' && end.inPanel && end.texts.includes('SHIFT COMPLETE') && end.texts.includes(`${job.tickets}/${job.tickets} merged`), { designerResult: end });
                need(end.money === first.money + job.clean, { paid: end.money - first.money, want: job.clean });
                const saved = await page.evaluate('JSON.parse(localStorage.getItem("gamev2_shop"))');
                const record = saved.career && saved.career.jobs.designer;
                need(missed && record && record.merged === job.tickets && record.shifts === 1 && record.earned === job.clean, { saved: saved.career });
                await page.screenshot({ path: path.join(SHOTS, 'regress_designer_result.png') });
                need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not leave the Designer\'s result');
                await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
                const after = await page.evaluate('({ overlays: __t.overlays(), left: __t.s.career.objs.length, layout: __t.s.career.layout })');
                need(after.overlays.length === 0 && after.left === 0 && after.layout === null, { afterLeaving: after });
            } finally {
                await page.evaluate((k) => {
                    Career.MIN_CLOCK_MS = k.min; Career.ARROW_MS = k.arrow;
                    const { s } = __t;
                    if (s.career.isActive()) s.career.leave();
                    s.shop.career = k.career; s.shop.money = k.money; s.shop.save(); s.updateHUD();
                    __t.home();
                }, kept).catch(() => {});
            }
        });

        // 5d --------------------------------------------------------------- the station with the clocks: in, the clocks, out (#246)
        await cleanly('station-concourse', async () => {
            // the room that says which building's doors are its own (`flinders`: tools/generate_flinders.py)
            const way = await page.evaluate(() => {
                const { s, rm } = __t;
                const room = Object.keys(s.config.rooms).find(k => s.config.rooms[k].flinders);
                if (!room || !rm.rooms[room]) return null;
                const { host, doors } = s.config.rooms[room].flinders, [x, y] = doors[0];
                const door = (rm.rooms[host] ? rm.rooms[host].transporters : []).find(t => t.gridX === x && t.gridY === y && t.targetRoom === room);
                return door ? { room, host, door: { x, y }, target: { x: door.targetX, y: door.targetY }, name: __t.roomName(room) } : null;
            });
            need(way, 'no room with a `flinders` marker whose first door is a transporter of its host');
            // from two cells down the street, north twice with real keys: up to the door, then through it
            await page.evaluate(w => { __t.place(w.host, w.door.x, w.door.y + 2); __t.rm.__sw = 0; __t.rm.__fade = 0; }, way);
            await idle(page);
            need(await page.evaluate(w => __t.open(w.door.x, w.door.y + 2) && __t.open(w.door.x, w.door.y + 1) && __t.free(w.door.x, w.door.y), way), { streetNotFree: way });
            await page.evaluate('__t.unsee()');
            await step(page, 0, -1);
            const front = await page.evaluate('({ pos: __t.pos(), sw: __t.rm.__sw })');
            need(front.pos.room === way.host && front.pos.x === way.door.x && front.pos.y === way.door.y + 1 && front.sw === 0, { notInFrontOfTheDoor: front });
            await step(page, 0, -1);
            const st = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, fade: __t.rm.__fade, seen: Object.assign({}, __t.seen), screen: __t.onScreen(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY) })');
            need(st.pos.room === way.room && st.pos.x === way.target.x && st.pos.y === way.target.y, { notInside: st.pos, way });
            need(st.sw === 1 && st.fade === 1 && st.seen.fade > 0 && st.seen.transition > 0, { noFadeThroughDoor: st });
            need(st.hud.room.includes(way.name), { hud: st.hud.room, expected: way.name });
            need(st.free && st.screen.inView && st.screen.visible, { inside: st });
            await page.screenshot({ path: path.join(SHOTS, 'regress_station_concourse.png') });
            // the clocks on the gate line are a clock: a bump from the concourse opens Time Travel, ESC closes it
            const clock = await page.evaluate(() => {
                const { rm } = __t, { w, h } = __t.size();
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const hit = rm.interactionAt(x, y, 'clock');
                    if (hit && !__t.free(x, y) && __t.open(x, y + 1)) return { x, y, kind: hit.kind };
                }
                return null;
            });
            need(clock, 'no clock with a free cell south of it in ' + way.room);
            await page.evaluate(c => __t.place(__t.rm.currentRoom, c.x, c.y + 1), clock);
            await idle(page);
            const date = await page.evaluate('gameDate()');
            need(await press(page, keyFor(0, -1), '__t.s.datePicker.isVisible()'), { clocksDidNotOpenTimeTravel: await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays() })'), clock });
            need(await press(page, 'Escape', '!__t.s.datePicker.isVisible()'), 'ESC did not close the picker');
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            const after = await page.evaluate('({ overlays: __t.overlays(), pos: __t.pos(), game: gameDate() })');
            need(after.overlays.length === 0 && after.game === date && after.pos.x === clock.x && after.pos.y === clock.y + 1, { afterPicker: after, clock });
            // south off the mat you arrived above: back on the street, in front of the door you went in by
            await page.evaluate(w => { __t.place(w.room, w.target.x, w.target.y); __t.rm.__sw = 0; }, way);
            await step(page, 0, 1);
            const out = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, free: __t.free(__t.s.player.gridX, __t.s.player.gridY), portal: __t.portal(__t.s.player.gridX, __t.s.player.gridY), screen: __t.onScreen() })');
            need(out.pos.room === way.host && out.pos.x === way.door.x && out.pos.y === way.door.y + 1 && out.sw === 1, { didNotComeOut: out.pos, way });
            need(out.free && !out.portal && out.screen.inView && out.screen.visible, { outside: out });
            need(out.hud.room.includes(await page.evaluate(d => __t.roomName(d), out.pos.district)), { hud: out.hud.room, district: out.pos.district });
            await page.evaluate('__t.home()');
        });

        // 5e --------------------------------------------------------------- the Software Architect's shift: a diagram to fix (#491)
        await cleanly('career-architect', async () => {
            // the job is saved: an architect's pass whatever ran before, and leave the save as it was found
            const kept = await page.evaluate(() => {
                const { s } = __t, kept = { career: s.shop.career, money: s.shop.money, min: Career.MIN_CLOCK_MS, arrow: Career.ARROW_MS };
                s.shop.career = Career.signOn(null, 'architect').career; s.shop.save();
                return kept;
            });
            try {
                const job = await page.evaluate((scale) => {
                    // the clock is a time limit: REGRESS_TIME_SCALE stretches it, as in career-shift
                    Career.MIN_CLOCK_MS *= scale; Career.ARROW_MS *= scale;
                    const { s } = __t, lobby = Career.where(s.config)[0];
                    if (!lobby) return null;
                    const level = Career.job('architect').levels[0];
                    return { room: lobby.room, title: level.title, tickets: Career.TICKETS, clean: Career.TICKETS * level.pay + level.bonus, rules: ArchitectDiagram.RULES };
                }, SCALE);
                need(job, { noTowerHiring: job });
                // sat at a desk, ↑ on its computer: the architect's ready screen
                await logOn(page);
                const shown = () => page.evaluate(() => {
                    const c = __t.s.career, cam = __t.s.cameras.main, texts = c.objs.filter(o => o.type === 'Text' && o.visible);
                    return { state: c.state, merged: c.merged, board: c.board, hint: c.hintText.text, texts: texts.map(o => o.text), money: __t.s.shop.money,
                        menu: __t.s.menuManager.isVisible(), overlays: __t.overlays(), left: c.objs.length,
                        bonus: c.bonusText.visible, saved: (JSON.parse(localStorage.getItem('gamev2_shop')).career || { jobs: {} }).jobs.architect || null,
                        inPanel: texts.every(o => { const b = o.getBounds(); return b.x >= (cam.width - 760) / 2 && b.right <= (cam.width + 760) / 2 && b.y >= (cam.height - 490) / 2 && b.bottom <= (cam.height + 490) / 2; }) };
                });
                const ready = await shown();
                need(ready.inPanel && ready.texts.includes('ARCHITECTURE') && ready.texts.includes(job.title) && ready.texts.includes(job.rules), { readyScreen: ready });
                await page.screenshot({ path: path.join(SHOTS, 'regress_architect_ready.png') });
                need(await press(page, ' ', '__t.s.career.state === "playing"'), 'SPACE did not start the shift');
                const first = await shown();
                need(first.board && /SPACE or click two boxes/.test(first.hint) && first.inPanel, { shiftStarted: first });
                // every ticket by ArchitectDiagram.solve with real keys, each press waited on the board it makes;
                // the first act of the second ticket is a real mouse click on the cell instead
                const VEC = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
                let acts = 0, clicked = false;
                for (let n = 0; n < job.tickets; n++) {
                    const plan = await page.evaluate(() => {
                        const c = __t.s.career, A = ArchitectDiagram;
                        let b = c.board;
                        return A.solve(c.tickets[c.merged].spec, b).map(input => {
                            b = input === 'act' ? A.act(b) : A.move(b, input);
                            return { input, cell: b.cursor, after: JSON.stringify(b) };
                        });
                    });
                    need(plan && plan.length, { noSolution: await shown() });
                    for (let i = 0; i < plan.length; i++) {
                        const { input, cell, after } = plan[i], last = i === plan.length - 1;
                        const done = last ? `__t.s.career.merged === ${n + 1} || __t.s.career.state === "result"` : `JSON.stringify(__t.s.career.board) === ${JSON.stringify(after)}`;
                        if (input === 'act' && n === 1 && !clicked) {
                            clicked = true;
                            const at = await page.evaluate((c) => {
                                const s = __t.s, hit = s.career.diagram.cells[c.y * ArchitectDiagram.COLS + c.x], p = s.uiScale.project(hit.x, hit.y);
                                const r = s.game.canvas.getBoundingClientRect();
                                return { x: r.left + p.x * r.width / s.game.canvas.width, y: r.top + p.y * r.height / s.game.canvas.height };
                            }, cell);
                            await page.mouse.click(at.x, at.y);
                            need(await until(page, done, 1500), { clickDidNotAct: cell, at, now: await shown() });
                            await page.screenshot({ path: path.join(SHOTS, 'regress_architect_shift.png') });
                            continue;
                        }
                        const key = input === 'act' ? [' ', 'Enter'][acts++ % 2] : keyFor(...VEC[input]);
                        need(await press(page, key, done), { pressNotTaken: input, key, at: i, ticket: n, now: await shown() });
                    }
                }
                need(clicked, 'the second ticket had no act to click');
                const end = await shown();
                need(end.state === 'result' && end.inPanel && end.texts.includes('SHIFT COMPLETE') && end.texts.includes(`${job.tickets}/${job.tickets} merged`) && end.bonus, { result: end });
                need(end.money === first.money + job.clean, { paid: end.money - first.money, want: job.clean });
                need(end.saved && end.saved.merged === job.tickets && end.saved.shifts === 1 && end.saved.earned === job.clean, { saved: end.saved });
                await page.screenshot({ path: path.join(SHOTS, 'regress_architect_result.png') });
                // another shift, left to run out: nothing merged, nothing paid, no bonus, one more shift saved
                need(await press(page, ' ', '__t.s.career.state === "ready"'), 'SPACE did not go back to the ready screen');
                await page.evaluate('Career.MIN_CLOCK_MS = 1500; Career.ARROW_MS = 100;');
                need(await press(page, ' ', '__t.s.career.state === "playing"'), 'SPACE did not start the second shift');
                need(await until(page, '__t.s.career.state === "result"', 5000), { clockDidNotRunOut: await shown() });
                const out = await shown();
                need(out.texts.includes('TIME\'S UP') && out.texts.includes(`0/${job.tickets} merged`) && out.texts.includes('+¥0') && !out.bonus && out.money === end.money
                    && out.saved && out.saved.shifts === 2 && out.saved.merged === job.tickets, { timeUp: out });
                // ESC leaves: nothing left up, and that ESC does not open the menu
                need(await press(page, 'Escape', '!__t.s.career.isActive()'), 'ESC did not leave the result');
                await frames(page);
                const after = await shown();
                need(after.overlays.length === 0 && after.left === 0 && !after.menu, { afterLeaving: after });
            } finally {
                await page.evaluate((k) => {
                    Career.MIN_CLOCK_MS = k.min; Career.ARROW_MS = k.arrow;
                    const { s } = __t;
                    if (s.career.isActive()) s.career.leave();
                    s.shop.career = k.career; s.shop.money = k.money; s.shop.save(); s.updateHUD();
                    __t.home();
                }, kept).catch(() => {});
            }
        });

        // 12 --------------------------------------------------------------- scenery that hides the player fades
        await cleanly('occlusion-fade', async () => {
            const spot = await page.evaluate(() => {
                __t.home();
                const { s, rm } = __t, GS = s.GRID_SIZE, occ = s.occlusion, p = s.player;
                // what Occlusion itself would find for somebody standing on a cell
                const memo = new Map();
                const hits = (x, y) => {
                    const k = x + ',' + y;
                    if (!memo.has(k)) {
                        const py = y * GS + GS / 2;
                        memo.set(k, occ.look({ sprite: { x: x * GS + GS / 2, y: py, depth: rm.yDepth(((py + GS / 2) / GS) * 10 + 5) } }).hits);
                    }
                    return memo.get(k);
                };
                const recs = rm.tileRecords.filter(r => r.layer.z >= 2 && r.height > GS)
                    .sort((a, b) => (Math.abs(a.gridX - p.gridX) + Math.abs(a.gridY - p.gridY)) - (Math.abs(b.gridX - p.gridX) + Math.abs(b.gridY - p.gridY)));
                let looked = 0;
                for (const rec of recs) {
                    const x0 = Math.floor(rec.left / GS), x1 = Math.floor((rec.left + rec.width - 1) / GS);
                    const y0 = Math.floor(rec.top / GS), y1 = Math.floor((rec.top + rec.height - 1) / GS);
                    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
                        if (!__t.open(x, y) || !__t.quiet(x, y, 6)) continue;
                        looked++;
                        const h = hits(x, y);
                        if (!h.length) continue;
                        for (const [dx, dy] of __t.DIRS) {
                            const o = { x: x - dx, y: y - dy };
                            if (!__t.open(o.x, o.y) || hits(o.x, o.y).length) continue;
                            return { hid: { x, y }, out: o, dx, dy, art: h[0].key, pieces: h.length, looked };
                        }
                    }
                }
                return { looked, none: true, standing: recs.length };
            });
            need(spot && !spot.none, { noCellBehindScenery: spot, room: await page.evaluate('__t.pos()') });
            // placing reloads the room's tile records: ask Occlusion again for the pieces that will hide the cell
            const pieces = await page.evaluate((o) => {
                const { s, rm } = __t, GS = s.GRID_SIZE, py = o.hid.y * GS + GS / 2;
                __t.place(rm.currentRoom, o.out.x, o.out.y);
                window.__occ = s.occlusion.look({ sprite: { x: o.hid.x * GS + GS / 2, y: py, depth: rm.yDepth(((py + GS / 2) / GS) * 10 + 5) } }).hits;
                return window.__occ.length;
            }, spot);
            need(pieces === spot.pieces, { piecesChangedAfterPlacing: pieces, spot });
            await idle(page);
            const ALPHA = await page.evaluate('Occlusion.ALPHA');
            need(ALPHA > 0 && ALPHA < 1, { occlusionAlphaIsNotAFade: ALPHA });
            const solid = await until(page, 'window.__occ.every(r => r.fade === undefined && (!r.sprite || r.sprite.alpha === 1))', 2000);
            need(solid, { artNotSolidBeforeSteppingBehind: spot });
            await step(page, spot.dx, spot.dy);
            const faded = await until(page, `__t.at(${spot.hid.x}, ${spot.hid.y}) && window.__occ.every(r => r.fade !== undefined && r.fade <= Occlusion.ALPHA + 0.001 && (!r.sprite || Math.abs(r.sprite.alpha - r.fade) < 0.001)) && window.__occ.some(r => r.sprite)`, 2500);
            const mid = await page.evaluate('({ pos: __t.pos(), fades: window.__occ.slice(0, 6).map(r => [r.key, r.fade, r.sprite ? r.sprite.alpha : null]), player: __t.onScreen() })');
            need(faded, { didNotFade: mid, spot, want: ALPHA });
            need(mid.player.visible && mid.player.inView, { player: mid.player });
            await page.screenshot({ path: path.join(SHOTS, 'regress_occlusion.png') });
            await step(page, -spot.dx, -spot.dy);
            const back = await until(page, `__t.at(${spot.out.x}, ${spot.out.y}) && window.__occ.every(r => r.fade === undefined && (!r.sprite || r.sprite.alpha === 1))`, 2500);
            need(back, { didNotRestore: await page.evaluate('({ pos: __t.pos(), fades: window.__occ.slice(0, 6).map(r => [r.key, r.fade, r.sprite ? r.sprite.alpha : null]) })'), spot });
        });

        // 7 ---------------------------------------------------------------- the ESC menu
        await cleanly('menu-entries', async () => {
            const before = await page.evaluate('__t.home()');
            await idle(page);
            need(await press(page, 'Escape', '__t.s.menuManager.isVisible()'), 'ESC did not open the menu');
            const labels = await page.evaluate('__t.s.menuManager.options.map(o => o.textObject.text)');
            need(labels.length >= 5 && await page.evaluate('__t.s.menuManager.selectedIndex === 0'), { labels });
            const lit = 'ix => { const m = __t.s.menuManager, c = m.options.map(o => o.textObject.style.color); return m.selectedIndex === ix && c.filter(x => x === c[ix]).length === 1 && m.options.every(o => o.textObject.visible); }';
            // one press, one row: the key is let go until the game has seen it up, then the cursor is read (menu.js, #252)
            const stepTo = async (key, ix) => { await menu.step(page, key); return page.evaluate(`(${lit})(${ix})`); };
            for (let i = 1; i < labels.length; i++) {
                const ok = await stepTo(i % 2 ? 'ArrowDown' : 's', i);
                need(ok, { couldNotReach: labels[i], selected: await page.evaluate('__t.s.menuManager.selectedIndex') });
            }
            need(await stepTo('ArrowDown', 0), 'down from the last entry did not wrap to the first');
            need(await stepTo('w', labels.length - 1), 'up from the first entry did not wrap to the last');
            // the Career row opens its card (issue #226), which says who is hiring to somebody with no job; ESC closes it
            const career = labels.indexOf('Career');
            need(career > 0, { noCareerRow: labels });
            for (let i = labels.length - 2; i >= career; i--) need(await stepTo('ArrowUp', i), { couldNotReach: labels[i], selected: await page.evaluate('__t.s.menuManager.selectedIndex') });
            need(await press(page, 'Enter', '__t.s.achievementsVisible'), 'ENTER on Career did not open the card');
            const card = await page.evaluate(() => {
                const { s } = __t, texts = s.children.list.filter(o => o.depth >= 2000 && o.visible && o.type === 'Text');
                const hiring = Array.from(new Set(Career.where(s.config).map(w => w.name)));
                return { menu: s.menuManager.isVisible(), overlays: __t.overlays(), texts: texts.map(o => o.text), hiring, hired: !!s.shop.career,
                    inWindow: texts.every(o => { const b = o.getBounds(); return b.x >= 0 && b.right <= s.cameras.main.width && b.y >= 0 && b.bottom <= s.cameras.main.height; }) };
            });
            need(!card.menu && card.overlays.join() === 'achievements' && card.texts.includes('CAREER') && card.inWindow, { careerCard: card });
            need(!card.hired && card.hiring.length > 0 && card.hiring.every(n => card.texts.includes(n)), { cardDoesNotSayWhoIsHiring: card });
            need(await press(page, 'Escape', '!__t.s.achievementsVisible'), 'ESC did not close the Career card');
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            const after = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays() })');
            need(after.overlays.length === 0 && after.pos.x === before.x && after.pos.y === before.y, { movedOrLeftOpen: after, before });
            // ...and ESC still opens and closes the menu
            need(await press(page, 'Escape', '__t.s.menuManager.isVisible()'), 'ESC did not open the menu again');
            await menu.frames(page);   // the same key again: it is a new press once the game has seen it up
            need(await press(page, 'Escape', '!__t.s.menuManager.isVisible()'), 'ESC did not close the menu');
            need((await page.evaluate('__t.overlays()')).length === 0, 'the menu was left open');
        });

        /** Open the menu and put the cursor on the entry called `label`, with real keys. */
        const menuTo = async (label) => {
            await menu.frames(page);   // the ESC that closed something just before is up, as the game sees it
            need(await press(page, 'Escape', '__t.s.menuManager.isVisible()'), 'ESC did not open the menu');
            const ix = await page.evaluate(l => __t.s.menuManager.options.findIndex(o => o.textObject.text === l), label);
            need(ix >= 0, `the menu has no "${label}" entry`);
            // the short way round, a press at a time; that one press moves one row is menu-entries' to say
            const went = await menu.moveTo(page, ix);
            need(went.at === ix, { couldNotMoveTheMenuCursorTo: ix, label, rows: went.rows });
        };

        await cleanly('menu-map', async () => {
            // The Map is Japan with a dot and a label per town (#211): no overworld picture, no NPC names.
            const mapNow = async () => {
                await page.evaluate('__t.home()');
                await idle(page);
                await menuTo('Map');
                need(await press(page, 'Enter', '__t.s.mapVisible'), 'ENTER on Map did not open the map');
                return page.evaluate(() => {
                    const { s, rm } = __t;
                    const shown = s.children.list.filter(o => o.depth >= 2000 && o.visible);
                    const texts = shown.filter(o => o.type === 'Text').map(o => o.text);
                    const images = shown.filter(o => o.type === 'Image').map(o => o.texture.key);
                    const japan = shown.find(o => o.type === 'Image' && o.texture.key === 'japan-map');
                    const box = japan && japan.getBounds();
                    const places = Places.list(s.config);
                    const played = Trips.baseOf(s.player.baseSpriteKey || s.config.player.sprite);
                    const labels = shown.filter(o => o.type === 'Text' && places.some(p => p.label === o.text)).map(o => o.getBounds());
                    const cast = Trips.membersByRoom(s.config, gameDate()).reduce((all, g) => all.concat(g.members.map(m => m.name)), []);
                    return { menu: s.menuManager.isVisible(), texts, images, dots: s.mapDots, date: gameDate(),
                        places: places.map(p => p.key), names: places.map(p => p.label),
                        here: Places.of(s.config, rm.currentDistrict()),
                        present: Array.from(Places.present(s.config, gameDate(), { played })).sort(),
                        inMap: !!box && s.mapDots.every(d => d.x > box.x && d.x < box.right && d.y > box.y && d.y < box.bottom) &&
                            labels.every(l => l.x >= box.x - 1 && l.right <= box.right + 1 && l.y >= box.y - 1 && l.bottom <= box.bottom + 1),
                        apart: labels.every((a, i) => labels.every((b, j) => i === j || !Phaser.Geom.Rectangle.Overlaps(a, b))),
                        labels: labels.length, named: cast.filter(n => texts.includes(n)) };
                });
            };
            const judge = (st) => {
                need(!st.menu && st.images.includes('japan-map') && !st.images.includes('world-map'), { mapNotDrawn: st.images, menu: st.menu });
                need(st.places.length >= 6 && st.dots.length === st.places.length && st.places.every(k => st.dots.some(d => d.key === k)), { aDotPerTown: st.dots, places: st.places });
                need(st.labels === st.names.length && st.names.every(n => st.texts.includes(n)) && st.dots.every(d => d.fits), { aLabelPerTown: st.texts.slice(0, 20), names: st.names });
                need(st.inMap && st.apart, { labelsOverlapOrLeaveTheMap: st.dots, inMap: st.inMap, apart: st.apart });
                need(st.dots.filter(d => d.present).map(d => d.key).sort().join() === st.present.join(), { presenceDots: st.dots, want: st.present, date: st.date });
                need(st.dots.filter(d => d.here).map(d => d.key).join() === (st.here || ''), { youAreHere: st.dots, want: st.here });
                need(st.named.length === 0 && !st.texts.includes('You'), { theMapNamesPeople: st.named, texts: st.texts.slice(0, 20) });
                need(st.texts.some(t => /friends in town/.test(t)) && st.texts.some(t => /^you are here: .*(ESC|B) to close$/.test(t)), { legend: st.texts });
            };
            const closes = async () => {
                need(await press(page, 'Escape', '!__t.s.mapVisible'), 'ESC did not close the map');
                await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
                const after = await page.evaluate('({ overlays: __t.overlays(), dots: __t.s.mapDots })');
                need(after.overlays.length === 0 && after.dots === null, { afterMap: after });
            };
            judge(await mapNow());
            await closes();
            // a day with people in another town (27 October 2025: three of them in Sendai): that town has the other dot
            await boot(page, url(`${QUIET}&date=2025-10-27`));
            const day = await mapNow();
            judge(day);
            need(day.here && day.present.includes('Sendai') && day.dots.find(d => d.key === 'Sendai').present && day.dots.some(d => !d.present), { presenceOnTheDay: day.dots, want: day.present });
            await page.screenshot({ path: path.join(SHOTS, 'regress_map.png') });
            await closes();
            await boot(page, url(QUIET));
        });

        await cleanly('menu-time-travel', async () => {
            const href = page.url();
            await page.evaluate('__t.home()');
            await idle(page);
            await menuTo('Time Travel');
            need(await press(page, 'Enter', '__t.s.datePicker.isVisible()'), 'ENTER on Time Travel did not open the picker');
            const d0 = await page.evaluate('({ sel: __t.s.datePicker.iso(__t.s.datePicker.sel), game: gameDate(), menu: __t.s.menuManager.isVisible(), cells: __t.s.datePicker.dayCells.length })');
            need(d0.sel === d0.game && !d0.menu && d0.cells >= 28, { pickerOpenedOn: d0 });
            const next = await page.evaluate(d => Trips.addDays(d, 1), d0.sel);
            need(await press(page, 'ArrowRight', `__t.s.datePicker.iso(__t.s.datePicker.sel) === ${JSON.stringify(next)}`),
                { rightDidNotMoveADay: await page.evaluate('__t.s.datePicker.iso(__t.s.datePicker.sel)'), want: next });
            const week = await page.evaluate(d => Trips.addDays(d, 7), next);
            need(await press(page, 's', `__t.s.datePicker.iso(__t.s.datePicker.sel) === ${JSON.stringify(week)}`),
                { downDidNotMoveAWeek: await page.evaluate('__t.s.datePicker.iso(__t.s.datePicker.sel)'), want: week });
            need(await press(page, 'Escape', '!__t.s.datePicker.isVisible()'), 'ESC did not close the picker');
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            const after = await page.evaluate('({ overlays: __t.overlays(), game: gameDate() })');
            need(after.overlays.length === 0 && after.game === d0.game && page.url() === href, { afterPicker: after, url: page.url() });
        });

        // 8 ---------------------------------------------------------------- the train
        await cleanly('train-ride', async () => {
            const { board, dest } = await trainBoard(page);
            await page.screenshot({ path: path.join(SHOTS, 'regress_departures.png') });
            need(await press(page, 'Enter', '__t.s.trainTravel.riding'), 'ENTER did not start the ride');
            const locked = await page.evaluate('({ picker: __t.s.stationPicker.isVisible(), transitioning: __t.rm.isTransitioning })');
            need(!locked.picker && locked.transitioning, { duringRide: locked });
            // a key pressed mid-ride does nothing
            await hold(page, 'ArrowDown', 'false', 200);
            await trainArrived(page, board, dest);
        });

        // 8b --------------------------------------------------------------- a streetcar (issue #245)
        await cleanly('tram-ride', async () => {
            let key = null;
            const keys = { down: (dx, dy) => { key = keyFor(dx, dy); return page.keyboard.down(key); }, up: () => page.keyboard.up(key) };
            try {
                await streetcar(page, keys, { hint: '↑/↓', menu: true, shot: 'regress_tram.png' });
            } finally { if (key) await page.keyboard.up(key); }
        });

        // 8c --------------------------------------------------------------- Sapporo's streetcar (issue #550)
        // a car taller than the rows it stands on (`rows`), whose stop is walled on the north: on and off from the platform
        await cleanly('tram-ride-sapporo', async () => {
            let key = null;
            const keys = { down: (dx, dy) => { key = keyFor(dx, dy); return page.keyboard.down(key); }, up: () => page.keyboard.up(key) };
            try {
                await streetcar(page, keys, { hint: '↑/↓', room: 'Sapporo', shot: 'regress_tram_sapporo.png' });
            } finally { if (key) await page.keyboard.up(key); }
        });

        // 6 ---------------------------------------------------------------- an NPC on a fixed content day
        await cleanly('npc-dialogue', async () => {
            // the first content day on which the player starts in a room with somebody who has 2+ lines
            const date = await page.evaluate(() => {
                const { s } = __t, played = Trips.baseOf(s.config.player.sprite);
                for (const d of [...contentChangeDates(s.config)].sort()) {
                    const start = Trips.startFor(s.config, d, { played });
                    const here = (s.config.rooms[start.room].npcs || []).map(n => resolveNpc(n, d))
                        .filter(n => n && Trips.isCast(n) && Trips.baseOf(n.sprite) !== played && (n.dialogue || []).length >= 2);
                    if (here.length) return d;
                }
                return null;
            });
            need(date, 'no content day in config has an NPC with two lines where the player starts');
            // where that day starts, not at the place an earlier check on this page left saved (#559): as a Time
            // Travel hop does. Else a page booted where today starts (Kanazawa) put the player back there (#580)
            await page.evaluate('SavedPlace.skipNext()');
            await boot(page, url(`${QUIET}&date=${date}`));
            need(await page.evaluate('gameDate()') === date, { gameDate: await page.evaluate('gameDate()'), want: date });
            const st = await page.evaluate(() => {
                const { s, rm } = __t, start = Trips.startFor(s.config, gameDate(), { played: Trips.baseOf(s.config.player.sprite) });
                return { pos: __t.pos(), startsAt: rm.resolve(start.room, start.x, start.y) };
            });
            need(st.pos.room === st.startsAt.room && st.pos.x === st.startsAt.x && st.pos.y === st.startsAt.y, { notWhereTheDayStarts: st, date });
            // Walk up to somebody and bump into them. A bump that opens nothing is excused only when
            // that NPC was seen moving (or gone from the cell) while the key was down: they wander.
            const talkTo = async () => {
                for (let attempt = 0; attempt < 4; attempt++) {
                    need(await until(page, '__t.idle() && __t.npcs().every(n => !n.isMoving)', 4000), 'not idle after 4000ms');
                    const plan = await page.evaluate(() => {
                        const { s, rm } = __t, p = s.player;
                        const list = __t.npcs().filter(n => !n.staff && !n.local && n.canInteract && (n.dialogue || []).length >= 2 && n.sprite.visible)
                            .sort((a, b) => (Math.abs(a.gridX - p.gridX) + Math.abs(a.gridY - p.gridY)) - (Math.abs(b.gridX - p.gridX) + Math.abs(b.gridY - p.gridY)));
                        for (const n of list) {
                            for (const [dx, dy] of __t.DIRS) {
                                const c = { x: n.gridX - dx, y: n.gridY - dy };
                                if (!__t.open(c.x, c.y) || __t.npcs().some(o => o.gridX === c.x && o.gridY === c.y)) continue;
                                if (!__t.at(c.x, c.y)) __t.place(rm.currentRoom, c.x, c.y);
                                window.__npc = n; window.__npcMoved = false; __t.arm();
                                return { name: n.name, lines: n.dialogue.length, c, dx, dy, npc: { x: n.gridX, y: n.gridY }, onDate: gameDate() };
                            }
                        }
                        return null;
                    });
                    need(plan, { nobodyToTalkTo: await page.evaluate('({ pos: __t.pos(), npcs: __t.npcs().map(n => [n.name, n.gridX, n.gridY, (n.dialogue || []).length]) })'), date });
                    const opened = await press(page, keyFor(plan.dx, plan.dy),
                        `(n => { const open = __t.s.dialogueManager.isVisible(); if (!open && (n.isMoving || n.gridX !== ${plan.npc.x} || n.gridY !== ${plan.npc.y})) window.__npcMoved = true; return open; })(window.__npc)`, 900);
                    if (opened) {
                        // the bump itself opens the dialogue, not a second of leaning on them
                        const lag = await page.evaluate('__t.lagFrames()');
                        need(lag !== null && lag <= 2, { dialogueOpenedFramesAfterTheBump: lag, plan });
                        return plan;
                    }
                    const why = await page.evaluate('({ npcMoved: window.__npcMoved, npc: [window.__npc.gridX, window.__npc.gridY, window.__npc.isMoving], pos: __t.pos() })');
                    need(why.npcMoved, { bumpedSomebodyStandingStillAndNothingOpened: why, plan });
                    await idle(page);   // they wandered off as we arrived: go again
                }
                return null;
            };
            const talk = await talkTo();
            need(talk, 'bumping an NPC never opened dialogue in 4 tries on ' + date);
            const dlg = () => page.evaluate(() => {
                const d = __t.s.dialogueManager;
                return { open: d.isVisible(), who: d.currentNPC && d.currentNPC.name, at: d.currentDialogueIndex + ':' + d.currentPage,
                    text: d.dialogueText.text, name: d.npcNameText.text, shown: d.dialogueText.visible && d.panel.visible, pos: __t.pos() };
            });
            const d0 = await dlg();
            need(d0.open && d0.who === talk.name && d0.shown && d0.text.trim().length > 0 && d0.name.includes(talk.name), { dialogue: d0, talk });
            need(d0.pos.x === talk.c.x && d0.pos.y === talk.c.y, { playerMoved: d0.pos, talk });
            await page.screenshot({ path: path.join(SHOTS, 'regress_dialogue.png') });
            // SPACE advances (the NPC has two lines or more, so it is still open), a movement key does nothing
            await press(page, 'Space', `!__t.s.dialogueManager.isVisible() || (__t.s.dialogueManager.currentDialogueIndex + ':' + __t.s.dialogueManager.currentPage) !== ${JSON.stringify(d0.at)}`);
            const d1 = await dlg();
            need(d1.open && d1.at !== d0.at && d1.text !== d0.text && d1.text.trim().length > 0, { spaceDidNotAdvance: d1, was: d0 });
            await hold(page, keyFor(-talk.dx, -talk.dy), 'false', 200);
            const d2 = await dlg();
            need(d2.open && d2.at === d1.at && d2.pos.x === talk.c.x && d2.pos.y === talk.c.y, { movedDuringDialogue: d2 });
            // ENTER advances too, to the end: the last line closes it
            let d = d2, presses = 0;
            while (d.open && presses < 60) {
                await press(page, 'Enter', `!__t.s.dialogueManager.isVisible() || (__t.s.dialogueManager.currentDialogueIndex + ':' + __t.s.dialogueManager.currentPage) !== ${JSON.stringify(d.at)}`);
                const n = await dlg();
                need(!n.open || n.at !== d.at, { enterDidNotAdvance: n });
                d = n; presses++;
            }
            need(!d.open && presses >= 1, { neverClosed: d, presses });
            // and ESC closes it from the first line, without opening the menu
            need(await talkTo(), 'could not talk to anybody a second time');
            need(await press(page, 'Escape', '!__t.s.dialogueManager.isVisible()'), 'ESC did not close the dialogue');
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            need((await page.evaluate('__t.overlays()')).length === 0, { afterEsc: await page.evaluate('__t.overlays()') });
        });

        // 8b --------------------------------------------------------------- the lift up the tower (issue #242)
        await cleanly('tower-lift', async () => {
            const lift = await liftFoot(page);
            need(lift, 'no room in config is an observation deck (a `deck` marker) with a door that can be walked into');
            need(lift.up === 'up' && lift.down === 'down' && lift.sill, { notALift: lift });
            need((await page.evaluate('__t.hud()')).room.includes(lift.street), { hud: await page.evaluate('__t.hud()'), expected: lift.street });
            await idle(page);
            // in with the key held down, and kept down for the whole ride: it is one ride, and what the key does at
            // the top is walk on across the deck, never back into the lift
            const key = KEYS[`${lift.dx},${lift.dy}`][0], seen = [];
            await page.keyboard.down(key);
            try {
                const read = '(v => ({ room: __t.rm.currentRoom, riding: v.riding, locked: __t.rm.isTransitioning, m: v.picture ? parseInt(v.picture.counter.text, 10) : null, overlays: __t.overlays().length }))(__t.s.viewRide)';
                for (const t = await timer(page); !(await t.over(14000));) {
                    const now = await page.evaluate(read);
                    seen.push(now);
                    if (seen.some(q => q.riding) && !now.riding && !now.locked) break;
                    await page.waitForTimeout(100);
                }
            } finally { await page.keyboard.up(key); }
            await idle(page);
            const rooms = seen.map(q => q.room).filter((r, i, all) => r !== all[i - 1]);
            const metres = seen.filter(q => q.m !== null).map(q => q.m);
            need(seen.some(q => q.riding) && seen.filter(q => q.riding).every(q => q.locked && q.overlays === 0), { neverRode: seen.slice(0, 5), lift });
            need(rooms.length === 2 && rooms[0] === lift.host && rooms[1] === lift.key, { notOneRideUp: rooms, lift });
            // the counter climbs, and never past the top
            need(metres.length >= 3 && metres.every((m, i) => m >= 0 && m <= lift.ride.top && (i === 0 || m >= metres[i - 1])) && metres[metres.length - 1] > metres[0], { counter: metres, top: lift.ride.top });
            const st = await liftAfter(page);
            // on the cell the lift lets you out on, or further on the way the key was held
            const on = (st.pos.x - lift.to.x) * lift.dx + (st.pos.y - lift.to.y) * lift.dy;
            need(st.pos.room === lift.key && on >= 0 && (lift.dx ? st.pos.y === lift.to.y : st.pos.x === lift.to.x) && st.free, { notOnTheDeck: st.pos, lift });
            need(!st.riding && !st.skipped && !st.picture && st.cutscene === 0 && st.curtain === 0 && st.overlays.length === 0, { rideLeftBehind: st });
            need(st.screen.visible && st.screen.inView && st.hud.shown && st.hud.room.includes(lift.name), { arrived: st, expected: lift.name });
            need(st.graded === !!st.street && (!st.street || (st.grade.color === st.street.color && st.grade.alpha === st.street.alpha)) && (st.glows > 0) === st.lights, { deckNotLitAsTheStreetIs: st });
            await page.screenshot({ path: path.join(SHOTS, 'regress_deck.png') });
            shared.lift = lift;
        });

        await cleanly('tower-lift-skip', async () => {
            const lift = shared.lift;
            need(lift, 'needs tower-lift');
            // down by the sill, from the cell the lift let you out on
            const from = await page.evaluate((l) => {
                const placed = __t.place(l.key, l.to.x, l.to.y);
                const t = __t.room().transporters.find(t => t.gridX === l.sill.x && t.gridY === l.sill.y);
                return { placed, open: __t.open(l.to.x, l.to.y), t: t && { room: t.targetRoom, x: t.targetX, y: t.targetY }, dx: l.sill.x - l.to.x, dy: l.sill.y - l.to.y };
            }, lift);
            need(from.open && from.t && Math.abs(from.dx) + Math.abs(from.dy) === 1, { noWayOntoTheSill: from, lift });
            await idle(page);
            await hold(page, keyFor(from.dx, from.dy), '__t.s.viewRide.riding', 1500);
            need(await page.evaluate('__t.s.viewRide.riding && __t.rm.isTransitioning'), { steppingOnTheSillIsNotARide: await page.evaluate('__t.pos()'), from });
            // SPACE pressed as the ride begins, and held: not a skip, however long it is held
            await page.keyboard.down('Space');
            const early = await page.evaluate('__t.s.viewRide._elapsed');
            const later = await until(page, `__t.s.viewRide._elapsed >= ${lift.skipAfter} || !__t.s.viewRide.riding`, 6000);
            const held = await page.evaluate('(v => ({ riding: v.riding, skipped: v.skipped, picture: !!v.picture, elapsed: v._elapsed, m: v.picture && parseInt(v.picture.counter.text, 10) }))(__t.s.viewRide)');
            await page.keyboard.up('Space');
            need(early < lift.skipAfter, { spaceWentDownTooLateToTell: early, skipAfter: lift.skipAfter });
            need(later && held.riding && !held.skipped && held.picture, { anEarlySpaceSkippedTheRide: held, early });
            // the way down starts at the top
            need(held.m > lift.ride.top / 2 && held.m <= lift.ride.top, { counterOnTheWayDown: held.m, top: lift.ride.top });
            await page.waitForTimeout(120);
            // pressed now, it ends the ride: long before the ride would have ended itself. An instant press,
            // down and up again with no hold: both can land between two frames, and it is a skip all the same (#253)
            await page.keyboard.press('Space');
            need(await until(page, '__t.s.viewRide.skipped', 1500), 'an instant SPACE did not skip the ride');
            need(await until(page, '!__t.s.viewRide.riding && !__t.rm.isTransitioning', 4000), 'the skipped ride never ended');
            const st = await liftAfter(page);
            need(st.elapsed < lift.ride.ms, { notSkipped: st.elapsed, ride: lift.ride.ms });
            const out = await page.evaluate((t) => __t.rm.resolve(t.room, t.x, t.y), from.t);
            need(st.pos.room === out.room && st.pos.x === out.x && st.pos.y === out.y && st.free, { notInFrontOfTheDoor: st.pos, out });
            need(!st.picture && st.cutscene === 0 && st.curtain === 0 && st.overlays.length === 0, { rideLeftBehind: st });
            need(st.screen.visible && st.screen.inView && st.hud.room.includes(lift.street), { arrived: st, expected: lift.street });
            // input is unlocked: one real step
            need(st.way, { nowhereToStepAt: st.pos });
            await step(page, st.way.dx, st.way.dy);
            const moved = await page.evaluate('__t.pos()');
            need(moved.x === st.pos.x + st.way.dx && moved.y === st.pos.y + st.way.dy && moved.room === st.pos.room, { inputStillLocked: moved, from: st.pos, way: st.way });
            await page.evaluate('__t.home()');
        });

        // 8c --------------------------------------------------------------- a turn on the wheel (issue #242)
        await cleanly('wheel-ride', async () => {
            const spot = await rideSpot(page);
            need(spot, 'nothing in the world answers a bump with a ride (the `ride` group) from a cell that is open and quiet');
            await idle(page);
            const read = '(v => ({ riding: v.riding, locked: __t.rm.isTransitioning, room: __t.rm.currentRoom, at: __t.at(' + spot.x + ', ' + spot.y + '), overlays: __t.overlays().length }))(__t.s.viewRide)';
            // the bump, with the key held down and kept down: through the ride, and after it
            const key = KEYS[`${spot.dx},${spot.dy}`][0];
            await page.keyboard.down(key);
            let st;
            try {
                need(await until(page, '__t.s.viewRide.riding', 1500), { bumpingItIsNotARide: await page.evaluate('__t.pos()'), spot });
                need(await until(page, `__t.s.viewRide.picture && __t.s.viewRide.picture.hint.alpha === 1 && __t.s.viewRide._elapsed >= ${spot.skipAfter}`, 6000), { noPicture: await page.evaluate(read), spot });
                // the picture: the gondola's own, no counter (that is the lift's); the view under its window going down as you go up
                const pic = () => page.evaluate(`(v => ({ ride: v._ride === ViewRide.RIDES.wheel, frame: v.picture.frame.texture.key, counter: v.picture.counter, layers: v.picture.layers.map(o => o.texture.key), y: v.picture.layers[1].y, elapsed: v._elapsed, h: ViewRide.height(v._ride, 'up', v._elapsed), room: __t.rm.currentRoom, locked: __t.rm.isTransitioning, overlays: __t.overlays().length }))(__t.s.viewRide)`);
                const a = await pic();
                need(a.ride && a.frame === spot.ride.frame && a.counter === null && a.layers[0] === `${spot.ride.view}-far` && a.layers[1] === `${spot.ride.view}-near`, { notTheGondola: a, spot });
                need(a.room === spot.room && a.locked && a.overlays === 0, { duringTheRide: a });
                need(await until(page, `!__t.s.viewRide.riding || __t.s.viewRide.picture.layers[1].y > ${a.y}`, 4000), { theViewDoesNotMove: a });
                const b = await pic();
                need(b.h > a.h && b.y > a.y && b.elapsed < spot.ride.ms / 2, { notClimbing: [a, b] });
                await page.screenshot({ path: path.join(SHOTS, 'regress_wheel.png') });
                // off early: SPACE, with the way you bumped it still held
                need(await press(page, 'Space', '__t.s.viewRide.skipped'), 'SPACE did not skip the ride');
                need(await until(page, '!__t.s.viewRide.riding && !__t.rm.isTransitioning', 4000), 'the skipped ride never ended');
                // ...and that key, still down, is the bump that boarded: it does not board again
                // (nor after a frame that takes 400 ms: the bump is kept by the key, not by the clock)
                const seen = [];
                for (const t = await timer(page); !(await t.over(1200));) {
                    seen.push(await page.evaluate(read));
                    if (seen.length === 2) await page.evaluate('(t => { while (performance.now() - t < 400); })(performance.now())');
                    await page.waitForTimeout(100);
                }
                need(seen.length >= 3 && seen.every(q => !q.riding && !q.locked && q.at && q.room === spot.room && q.overlays === 0), { aHeldKeyRodeAgain: seen.filter(q => q.riding || !q.at).slice(0, 3), spot });
                st = await liftAfter(page);
            } finally { await page.keyboard.up(key); }
            // back where you boarded, facing the gondola, nothing of the ride left up, the room never changed
            need(st.pos.room === spot.room && st.pos.x === spot.x && st.pos.y === spot.y && st.free, { notWhereYouBoarded: st.pos, spot });
            need(!st.riding && st.skipped && !st.picture && st.cutscene === 0 && st.curtain === 0 && st.overlays.length === 0 && st.elapsed < spot.ride.ms, { rideLeftBehind: st });
            need(st.screen.visible && st.screen.inView && st.hud.shown && st.hud.room.includes(spot.name), { afterTheRide: st, expected: spot.name });
            const facing = await page.evaluate('[__t.s.player.facingX, __t.s.player.facingY]');
            need(facing[0] === spot.dx && facing[1] === spot.dy, { notFacingTheGondola: facing, spot });
            // let go, and pressed again, it is another turn
            need(await until(page, '!__t.s.viewRide.bump', 2000), 'the bump was not over once the key was let go');
            await hold(page, keyFor(spot.dx, spot.dy), '__t.s.viewRide.riding', 1500);
            need(await page.evaluate('__t.s.viewRide.riding && __t.rm.isTransitioning'), { aFreshPressDidNotRide: await page.evaluate(read), spot });
            need(await until(page, `__t.s.viewRide.picture && __t.s.viewRide._elapsed >= ${spot.skipAfter}`, 6000), 'the second ride never came up');
            need(await press(page, 'Enter', '__t.s.viewRide.skipped'), 'ENTER did not skip the ride');
            need(await until(page, '!__t.s.viewRide.riding && !__t.rm.isTransitioning', 4000), 'the second ride never ended');
            const again = await liftAfter(page);
            need(again.pos.room === spot.room && again.pos.x === spot.x && again.pos.y === spot.y && !again.picture && again.cutscene === 0 && again.curtain === 0, { afterTheSecondRide: again, spot });
            // input is unlocked: one real step away
            need(again.way, { nowhereToStepAt: again.pos });
            await step(page, again.way.dx, again.way.dy);
            const moved = await page.evaluate('__t.pos()');
            need(moved.x === again.pos.x + again.way.dx && moved.y === again.pos.y + again.way.dy && moved.room === again.pos.room, { inputStillLocked: moved, from: again.pos, way: again.way });
            await page.evaluate('__t.home()');
        });

        // 4b --------------------------------------------------------------- the same seam with ?stitch=0
        await cleanly('seam-unstitched', async () => {
            const seam = shared.seam;
            need(seam, 'needs seam-stitched');
            await boot(page, url(`${QUIET}&stitch=0`));
            const st0 = await page.evaluate((m) => {
                const { rm } = __t;
                const cities = Object.keys(rm.cities).length;
                const placed = __t.place(m.A, m.n.x, m.n.y);
                const t = __t.room().transporters.find(t => t.gridX === m.n.x + m.dx && t.gridY === m.n.y + m.dy);
                return { cities, placed, open: __t.open(m.n.x, m.n.y), quiet: __t.quiet(m.n.x, m.n.y, 1), t, hud: __t.hud(), nameA: __t.roomName(m.A), nameB: __t.roomName(m.B) };
            }, seam);
            need(st0.cities === 0 && st0.placed.room === seam.A && st0.placed.district === seam.A, { stillStitched: st0 });
            need(st0.open && st0.t && st0.t.targetRoom === seam.B, { seamTransporterMissing: st0, seam });
            need(st0.hud.room.includes(st0.nameA), { hud: st0.hud.room, expected: st0.nameA });
            await idle(page);
            await step(page, seam.dx, seam.dy);
            const st = await page.evaluate('({ pos: __t.pos(), hud: __t.hud(), sw: __t.rm.__sw, fade: __t.rm.__fade, free: __t.free(__t.s.player.gridX, __t.s.player.gridY), screen: __t.onScreen(), tiles: __t.rm.liveTiles.size })');
            need(st.pos.room === seam.B && st.pos.x === seam.target.x && st.pos.y === seam.target.y, { didNotArrive: st.pos, seam });
            need(st.sw === 1 && st.fade === 1, { noFadeBetweenRooms: st });
            need(st.hud.room.includes(st0.nameB) && st.free && st.screen.inView && st.screen.visible && st.tiles > 0, { arrived: st, expected: st0.nameB });
        });

        // 13 --------------------------------------------------------------- furniture to sit on (issue #227)
        // (here, after the short profiles have finished, so the checks above keep their place beside them)
        await cleanly('seats', async () => {
            const near = (a, b) => Math.abs(a - b) < 1e-6;
            // into a bed from the floor beside its pillow, the key held down against the wall behind it
            const bed = await page.evaluate(() => __t.seatSpot((seat, dx, dy) => seat.kind === 'bed' && seat.row === 0 && !!seat.pose.cover && dy === 0, true));
            need(bed, 'no bed with open floor beside its pillow and a wall behind it');
            await idle(page);
            // placed a moment ago: let a frame draw the player there
            await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y) && Math.abs(__t.seated().depth - __t.seated().feet) < 1e-6', 2000);
            const floor = await page.evaluate('__t.seated()');
            need(!floor.seat && floor.lift === 0 && floor.covers.length === 0 && near(floor.depth, floor.feet), { notOnPlainFloorBesideTheBed: floor });
            await hold(page, keyFor(bed.dx, bed.dy), `__t.at(${bed.x}, ${bed.y}) && __t.idle() && __t.s.player.lift !== 0`, 2500);
            const inBed = await page.evaluate('__t.seated()');
            need(inBed.pos.room === bed.room && inBed.pos.x === bed.x && inBed.pos.y === bed.y && inBed.seat && inBed.seat.kind === 'bed', { notOnTheBed: inBed.pos, bed });
            // lying on the pillow, turned to the camera, drawn over the bed, and the bed's own blanket drawn over them: tucked in
            need(inBed.lift === inBed.seat.dy && inBed.lift > 0 && inBed.seat.face && inBed.facing.join() === inBed.seat.face.join() && inBed.facing.join() === '0,1', { pose: inBed });
            need(inBed.art && inBed.depth > inBed.art.depth && inBed.art.fade === null && (inBed.art.alpha === null || inBed.art.alpha === 1), { playerNotOverTheBed: inBed });
            need(inBed.covers.length === 1 && inBed.covers[0].key === inBed.seat.key && inBed.covers[0].depth > inBed.depth && inBed.covers[0].alpha === 1 &&
                inBed.covers[0].x === inBed.seat.x && inBed.covers[0].y === inBed.seat.y, { noBlanketOverThePlayer: inBed });
            need(inBed.screen.visible && inBed.screen.inView && inBed.overlays.length === 0, { inBed });
            await page.screenshot({ path: path.join(SHOTS, 'regress_seat_bed.png') });
            // and out again: on the floor as before
            await step(page, -bed.dx, -bed.dy);
            const out = await page.evaluate('__t.seated()');
            need(out.pos.x === bed.from.x && out.pos.y === bed.from.y && !out.seat && out.lift === 0 && out.covers.length === 0 && near(out.depth, out.feet) && near(out.depth, floor.depth), { stillInBed: out, bed });

            // onto a dining chair from its side: one step, sat up on it, turned to face the table
            const chair = await page.evaluate(() => __t.seatSpot((seat, dx, dy) => seat.kind === 'chair' && seat.pose.face === 'down' && !(dx === 0 && dy === 1)));
            need(chair, 'no chair facing down with open floor at its side or foot');
            await step(page, chair.dx, chair.dy);
            need(await until(page, '__t.idle() && __t.s.player.lift !== 0', 1500), { notLiftedOntoTheChair: await page.evaluate('__t.seated()'), chair });
            const sat = await page.evaluate('__t.seated()');
            need(sat.pos.x === chair.x && sat.pos.y === chair.y && sat.seat && sat.seat.kind === 'chair', { notOnTheChair: sat.pos, chair });
            need(sat.lift === sat.seat.dy && sat.lift < 0 && sat.facing.join() === '0,1', { pose: sat });
            need(sat.art && sat.depth > sat.art.depth && sat.covers.length === 0 && sat.screen.visible && sat.overlays.length === 0, { sat });
            await page.screenshot({ path: path.join(SHOTS, 'regress_seat_chair.png') });
            await step(page, -chair.dx, -chair.dy);
            const up = await page.evaluate('__t.seated()');
            need(up.pos.x === chair.from.x && up.pos.y === chair.from.y && !up.seat && up.lift === 0 && near(up.depth, up.feet), { stillOnTheChair: up, chair });
            await page.evaluate('__t.home()');
            await idle(page);
        });

        // 10c -------------------------------------------------------------- a bowl of ramen at the counter (issue #367)
        await cleanly('ramen', async () => {
            const kept = await page.evaluate(() => {
                const sh = __t.s.shop, k = { money: sh.money, energy: sh.energy, effects: Object.assign({}, sh.effects), used: Object.assign({}, sh.used) };
                sh.money = 5000; sh.energy = 0; sh.effects = {}; sh.save(); __t.s.updateHUD();
                return k;
            });
            try {
                // Susukino: up onto the middle stool of the first stall, then up again to the counter
                await page.evaluate('__t.place("Sapporo", 19, 45)');
                await idle(page);
                await step(page, 0, -1);
                need(await until(page, '__t.idle() && __t.s.player.lift !== 0', 1500), { notOnTheStool: await page.evaluate('__t.seated()') });
                const sat = await page.evaluate('__t.seated()');
                need(sat.pos.x === 19 && sat.pos.y === 44 && sat.seat && sat.seat.kind === 'stool' && sat.lift === sat.seat.dy && sat.lift < 0 &&
                    sat.facing.join() === '0,-1', { pose: sat });
                const opened = await press(page, 'ArrowUp', '__t.s.shop.visible');
                const list = await page.evaluate(() => {
                    const sh = __t.s.shop;
                    return { kind: sh.kind, first: sh.stock[0] && sh.stock[0].id, selected: sh.selected, eat: sh.useNowText && sh.useNowText.text,
                        buy: sh.buyText && sh.buyText.text, hint: sh.hintText && sh.hintText.text, pos: __t.pos() };
                });
                need(opened && list.kind === 'ramen' && list.first === 'miso-ramen' && list.selected === 0 && list.eat === '[ order & eat ]' &&
                    list.buy === '' && /order & eat/.test(list.hint) && list.pos.x === 19 && list.pos.y === 44, { list });
                await page.screenshot({ path: path.join(SHOTS, 'regress_ramen_list.png') });
                const ate = await press(page, 'Enter', '__t.s.shop.money === 5000 - 950');
                const after = await page.evaluate(() => {
                    const sh = __t.s.shop, saved = JSON.parse(localStorage.getItem('gamev2_shop'));
                    return { money: sh.money, energy: sh.energy, carried: sh.items['miso-ramen'] || 0, saved: saved.items['miso-ramen'] || 0,
                        food: sh.effects.food && sh.effects.food.id, toast: sh.toastText(), open: sh.visible, slurping: __t.s.slurp.active };
                });
                // a bowl closes the list and is slurped on the stool (#445)
                need(ate && after.energy === 100 && !after.carried && !after.saved && after.food === 'miso-ramen' && /^Miso Ramen: /.test(after.toast || '') &&
                    !after.open && after.slurping, { didNotEat: after });
                need(await until(page, '!__t.s.slurp.active', 8000), { stillSlurping: await page.evaluate('__t.s.slurp.ms') });
                await page.screenshot({ path: path.join(SHOTS, 'regress_ramen_stool.png') });

                // Asahikawa's ramen shop: from the floor up onto a stool, then up to the bar (#441)
                await page.evaluate('__t.place("ShopAsahikawa_5_13", 9, 9)');
                await idle(page);
                await step(page, 0, -1);
                need(await until(page, '__t.idle() && __t.s.player.lift !== 0', 1500), { notOnTheShopStool: await page.evaluate('__t.seated()') });
                const there = await page.evaluate('__t.seated()');
                need(there.pos.x === 9 && there.pos.y === 8 && there.seat && there.seat.kind === 'stool', { shopStool: there });
                const shopOpened = await press(page, 'ArrowUp', '__t.s.shop.visible');
                const shop = await page.evaluate('({ kind: __t.s.shop.kind, first: __t.s.shop.stock[0] && __t.s.shop.stock[0].id })');
                need(shopOpened && shop.kind === 'ramenya' && shop.first === 'shoyu-ramen', { shop });
                await page.screenshot({ path: path.join(SHOTS, 'regress_ramen_shop.png') });
                await press(page, 'Escape', '!__t.s.shop.isVisible()');
            } finally {
                await page.evaluate((k) => {
                    const sh = __t.s.shop;
                    Object.assign(sh, k); sh.save(); __t.s.updateHUD();
                    __t.home();
                }, kept);
                await idle(page);
            }
        });

        // 10c2 ------------------------------------------------ the last sealed landmarks, opened (issue #502)
        // San Franbourne's pyramid (a tower's lobby), its spire (the arts centre's foyer) and Asahikawa Station's
        // hall (a concourse where no train stops): in by each door with a real key, a bump on what answers, out by
        // the mat. A check each, so the three are not timed against one check's limit (#568).
        await cleanly('landmark-interiors-pyramid', async () => {
            const plan = await landmarkPlan(page);
            await landmarkDoors(page, plan.pyramid);
        });
        await cleanly('landmark-interiors-spire', async () => {
            const plan = await landmarkPlan(page);
            await landmarkDoors(page, plan.spire);
            // the foyer's box office says its line when bumped
            await landmarkBump(page, plan.spire.key, plan.box, plan.boxSays);
        });
        await cleanly('landmark-interiors-hall', async () => {
            const plan = await landmarkPlan(page);
            await landmarkDoors(page, plan.hall);
            // the concourse's shut gates say theirs
            await landmarkBump(page, plan.hall.key, plan.gate, plan.gateSays);
            // and its kiosk sells: a bump opens the list
            await page.evaluate(([r, cx, cy]) => __t.place(r, cx, cy), [plan.hall.key, ...plan.kiosk]);
            await idle(page);
            const opened = await press(page, 'ArrowUp', '__t.s.shop.visible');
            need(opened, { kioskDidNotOpen: plan.kiosk, overlays: await page.evaluate('__t.overlays()') });
            await page.screenshot({ path: path.join(SHOTS, 'regress_landmark_kiosk.png') });
            await press(page, 'Escape', '!__t.s.shop.isVisible()');
            await page.evaluate('__t.home()');
            await idle(page);
        });

        // 10c2 ------------------------------------------------------------- the bowl slurped at a ramen bar's stool (issue #445)
        await cleanly('ramen-slurp', async () => {
            const kept = await page.evaluate(() => {
                const sh = __t.s.shop, k = { money: sh.money, energy: sh.energy, effects: Object.assign({}, sh.effects), used: Object.assign({}, sh.used) };
                sh.money = 5000; sh.energy = 0; sh.effects = {}; sh.save(); __t.s.updateHUD();
                return k;
            });
            try {
                await page.evaluate('__t.place("ShopAsahikawa_5_13", 9, 9)');
                await idle(page);
                await step(page, 0, -1);
                need(await until(page, '__t.idle() && __t.s.player.lift !== 0', 1500), { notOnTheStool: await page.evaluate('__t.seated()') });
                const sat = await page.evaluate('__t.seated()');
                need(sat.pos.x === 9 && sat.pos.y === 8 && sat.seat && sat.seat.kind === 'stool' && sat.lift === sat.seat.dy, { stool: sat });
                need(await press(page, 'ArrowUp', '__t.s.shop.visible'), 'the bar did not open its list');
                // every frame of the sequence, as the game drew it
                await page.evaluate(() => {
                    const s = __t.s, rec = __t.slurpSeen = { lift: 0, bowls: [], bowlUnder: true, bowlAbove: true, noodlesUnder: true, fxOver: true, moved: false };
                    const start = { x: s.player.gridX, y: s.player.gridY };
                    __t.slurpWatch = () => {
                        const sl = s.slurp, p = s.player;
                        if (!sl.active || !sl.images) return;
                        const { bowl, noodles, fx } = sl.images;
                        rec.lift = Math.min(rec.lift, p.lift);
                        if (bowl.visible) {
                            if (rec.bowls[rec.bowls.length - 1] !== bowl.texture.key) rec.bowls.push(bowl.texture.key);
                            rec.bowlUnder = rec.bowlUnder && bowl.depth < p.sprite.depth;
                            rec.bowlAbove = rec.bowlAbove && bowl.y > 7 * s.GRID_SIZE && bowl.y < 8 * s.GRID_SIZE;
                        }
                        if (noodles.visible) rec.noodlesUnder = rec.noodlesUnder && noodles.depth < p.sprite.depth && noodles.depth > bowl.depth;
                        if (fx.visible) rec.fxOver = rec.fxOver && fx.depth > p.sprite.depth;
                        rec.moved = rec.moved || p.isMoving || p.gridX !== start.x || p.gridY !== start.y;
                    };
                    s.events.on('postupdate', __t.slurpWatch);
                });
                const ordered = await press(page, 'Enter', '__t.s.slurp.active');
                const during = await page.evaluate('({ open: __t.s.shop.visible, overlays: __t.overlays(), money: __t.s.shop.money })');
                need(ordered && !during.open && during.overlays.length === 0 && during.money === 5000 - 900, { notSlurping: during });
                // a direction key held does nothing while the bowl is eaten
                await hold(page, 'ArrowDown', '__t.s.player.isMoving || !__t.s.slurp.active', 400);
                need(await until(page, '__t.s.slurp.ms > 1100', 3000), 'the sequence did not get to the slurps');
                await page.screenshot({ path: path.join(SHOTS, 'regress_ramen_slurp.png') });
                need(await until(page, '!__t.s.slurp.active', 8000), { stillSlurping: await page.evaluate('__t.s.slurp.ms') });
                await frames(page);
                const done = await page.evaluate(() => {
                    const s = __t.s, sh = s.shop, im = s.slurp.images;
                    s.events.off('postupdate', __t.slurpWatch);
                    return { seen: __t.slurpSeen, shown: Object.values(im).filter(i => i.visible).length, seated: __t.seated(),
                        eat: s.roomManager.seatAt(9, 8).pose.eat, dip: Math.max(...Slurp.STEPS.map(st => st.dip || 0)), energy: sh.energy, food: sh.effects.food && sh.effects.food.id, used: sh.used['shoyu-ramen'] };
                });
                const seen = done.seen;
                need(!seen.moved, { movedWhileEating: seen });
                need(seen.bowls[0] === 'slurp-bowl-0' && seen.bowls[seen.bowls.length - 1] === 'slurp-bowl-3' && seen.bowlUnder && seen.bowlAbove &&
                    seen.noodlesUnder && seen.fxOver, { drawn: seen });
                need(seen.lift === done.seated.seat.dy + done.eat.lean - done.dip, { leanedTo: seen.lift, dy: done.seated.seat.dy, eat: done.eat });
                need(done.shown === 0 && done.seated.lift === done.seated.seat.dy && done.seated.pos.x === 9 && done.seated.pos.y === 8, { after: done });
                need(done.energy === 100 && done.food === 'shoyu-ramen' && done.used === (kept.used['shoyu-ramen'] || 0) + 1, { ate: done });
                // and one step south leaves the stool
                await step(page, 0, 1);
                const off = await page.evaluate('__t.seated()');
                need(off.pos.x === 9 && off.pos.y === 9 && !off.seat && off.lift === 0, { stillOnTheStool: off });
            } finally {
                await page.evaluate((k) => {
                    const sh = __t.s.shop;
                    if (__t.slurpWatch) __t.s.events.off('postupdate', __t.slurpWatch);
                    Object.assign(sh, k); sh.save(); __t.s.updateHUD();
                    __t.home();
                }, kept);
                await idle(page);
            }
        });

        // 10d -------------------------------------------------------------- a burger at a table in MOS Burger, Osaka (issue #377)
        await cleanly('mos', async () => {
            const kept = await page.evaluate(() => {
                const sh = __t.s.shop, k = { money: sh.money, energy: sh.energy, effects: Object.assign({}, sh.effects), used: Object.assign({}, sh.used) };
                sh.money = 5000; sh.energy = 0; sh.effects = {}; sh.save(); __t.s.updateHUD();
                return k;
            });
            try {
                // the boardwalk below the door, then two steps north and in
                await page.evaluate('__t.place("Osaka", 46, 18)');
                await idle(page);
                await page.screenshot({ path: path.join(SHOTS, 'regress_mos_front.png') });
                await step(page, 0, -1);
                await step(page, 0, -1);
                need(await until(page, '__t.idle() && __t.pos().room === "MosOsaka1"', 3000), { notInside: await page.evaluate('__t.pos()') });
                const inside = await page.evaluate('__t.pos()');
                need(inside.x === 9 && inside.y === 9, { arrivedAt: inside });
                // from the floor east of a table, a step west sits on its chair, facing the table
                await page.evaluate('__t.place("MosOsaka1", 9, 6)');
                await idle(page);
                await step(page, -1, 0);
                need(await until(page, '__t.idle() && __t.s.player.lift !== 0', 1500), { notOnTheChair: await page.evaluate('__t.seated()') });
                const sat = await page.evaluate('__t.seated()');
                need(sat.pos.x === 8 && sat.pos.y === 6 && sat.seat && sat.seat.kind === 'chair' && sat.lift === sat.seat.dy && sat.lift < 0 &&
                    sat.facing.join() === '-1,0', { pose: sat });
                await page.screenshot({ path: path.join(SHOTS, 'regress_mos_seat.png') });
                // towards the table: the list opens with you still seated
                const opened = await press(page, 'ArrowLeft', '__t.s.shop.visible');
                const list = await page.evaluate(() => {
                    const sh = __t.s.shop;
                    return { kind: sh.kind, first: sh.stock[0] && sh.stock[0].id, ids: sh.stock.map(i => i.id), selected: sh.selected,
                        eat: sh.useNowText && sh.useNowText.text, buy: sh.buyText && sh.buyText.text, pos: __t.pos(), lift: __t.s.player.lift };
                });
                need(opened && list.kind === 'mos' && list.first === 'mos-burger' && list.selected === 0 && list.eat === '[ order & eat ]' &&
                    list.buy === '' && list.pos.x === 8 && list.pos.y === 6 && list.lift < 0 &&
                    list.ids.join() === 'mos-burger,teriyaki-burger,rice-burger,green-tea,canned-coffee', { list });
                await page.screenshot({ path: path.join(SHOTS, 'regress_mos_list.png') });
                const ate = await press(page, 'Enter', '__t.s.shop.money === 5000 - 480');
                const after = await page.evaluate(() => {
                    const sh = __t.s.shop, saved = JSON.parse(localStorage.getItem('gamev2_shop'));
                    return { money: sh.money, energy: sh.energy, carried: sh.items['mos-burger'] || 0, saved: saved.items['mos-burger'] || 0,
                        food: sh.effects.food && sh.effects.food.id, toast: sh.toastText(), open: sh.visible };
                });
                // (the meter drains while the check runs)
                need(ate && after.energy > 79 && after.energy <= 80 && !after.carried && !after.saved && after.food === 'mos-burger' &&
                    /^MOS Burger: /.test(after.toast || '') && after.open, { didNotEat: after });
                await press(page, 'Escape', '!__t.s.shop.isVisible()');
            } finally {
                await page.evaluate((k) => {
                    const sh = __t.s.shop;
                    Object.assign(sh, k); sh.save(); __t.s.updateHUD();
                    __t.home();
                }, kept);
                await idle(page);
            }
        });

        // 10b -------------------------------------------------------------- debug mode (issue #555)
        // ?debug opens the panel; what is typed in it edits the save and never reaches the game; a room teleports;
        // a saved noclip acts only in the mode
        await cleanly('debug-mode', async () => {
            // the wallet and the items are put back after, for the checks that follow
            const shop = await page.evaluate(() => { localStorage.setItem('gamev2_debug_settings', JSON.stringify({ noclip: true })); return localStorage.getItem('gamev2_shop'); });
            try {
                await boot(page, url(`${QUIET}&debug`));
                const field = (name) => `#debug-panel [name="${name}"]`;
                const at0 = await page.evaluate(() => ({ pos: __t.pos(), panel: !!document.getElementById('debug-panel'), on: __t.s.debugManager.on('noclip'),
                    where: (document.querySelector('[data-debug="where"]') || {}).textContent || '' }));
                need(at0.panel && at0.on, { noPanelOrNoclip: at0 });
                await until(page, `document.querySelector('[data-debug="where"]').textContent.includes('${at0.pos.x},${at0.pos.y}')`, 2000);
                const where = await page.evaluate('document.querySelector(\'[data-debug="where"]\').textContent');
                need(where.includes(at0.pos.room) && where.includes(`${at0.pos.x},${at0.pos.y}`), { where, pos: at0.pos });

                // the wallet, typed and committed with ENTER: the digits and the ENTER do nothing in the game
                await page.click(field('money'), { clickCount: 3 });
                await page.keyboard.type('12345');
                await page.keyboard.press('Enter');
                need(await until(page, '__t.s.shop.money === 12345', 2000), { wallet: await page.evaluate('__t.s.shop.money') });
                // the room filter takes WASD letters ("sapporo": s, a) and the player stays put
                await page.click(field('room-filter'));
                await page.keyboard.type('sapporo');
                await page.keyboard.press('Enter');
                await frames(page);
                const typed = await page.evaluate(() => ({ pos: __t.pos(), hud: __t.hud(), overlays: __t.overlays(), focus: document.activeElement && document.activeElement.name || null,
                    saved: JSON.parse(localStorage.getItem('gamev2_shop')).money, options: Array.from(document.querySelectorAll('#debug-panel [name="room"] option')).map(o => o.value) }));
                need(typed.hud.money.includes('¥12,345') && typed.saved === 12345, { hudWallet: typed.hud.money, saved: typed.saved });
                need(typed.pos.x === at0.pos.x && typed.pos.y === at0.pos.y && typed.overlays.length === 0 && !typed.focus, { keysReachedTheGame: typed, from: at0.pos });
                need(typed.options.includes('Sapporo') && typed.options.length < 20, { filtered: typed.options });
                // and a real key walks again at once
                const way = await page.evaluate('__t.wayOut()');
                need(way, { nowhereToStep: typed.pos });
                await step(page, way.dx, way.dy);
                const stepped = await page.evaluate('__t.pos()');
                need(stepped.x === at0.pos.x + way.dx && stepped.y === at0.pos.y + way.dy, { didNotStepAfterThePanel: stepped, from: at0.pos, way });

                // an item count
                const drink = await page.evaluate(() => __t.s.shop.catalogue.find(i => Shop.categoryOf(i) === 'drink' && !Shop.eatsIn(i)).id);
                await page.click(field('item:' + drink), { clickCount: 3 });
                await page.keyboard.type('3');
                await page.keyboard.press('Enter');
                need(await until(page, `__t.s.shop.items[${JSON.stringify(drink)}] === 3`, 2000), { items: await page.evaluate('__t.s.shop.items'), drink });

                // the cell beside the player under the mouse
                const beside = await page.evaluate(() => {
                    const { s } = __t, cam = s.cameras.main, GS = s.GRID_SIZE, r = s.game.canvas.getBoundingClientRect();
                    const k = r.width / s.game.canvas.width, x = s.player.gridX + 1, y = s.player.gridY;
                    return { x, y, cx: r.left + ((x + 0.5) * GS - cam.worldView.x) * cam.zoom * k + cam.x * k,
                        cy: r.top + ((y + 0.5) * GS - cam.worldView.y) * cam.zoom * k + cam.y * k };
                });
                await page.mouse.move(beside.cx, beside.cy);
                need(await until(page, `document.querySelector('[data-debug="cell"]').textContent.startsWith('cell ${beside.x},${beside.y}')`, 2000),
                    { cell: await page.evaluate('document.querySelector(\'[data-debug="cell"]\').textContent'), want: beside });

                // a teleport to another town's district
                await page.selectOption(field('room'), 'Sapporo');
                await page.click(field('go'));
                need(await until(page, '__t.rm.currentDistrict() === "Sapporo" && !__t.rm.isTransitioning', 5000), { notInSapporo: await page.evaluate('({ pos: __t.pos(), status: document.querySelector(\'[data-debug="status"]\').textContent })') });
                const there = await page.evaluate(() => ({ pos: __t.pos(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY), hud: __t.hud() }));
                need(there.free && there.hud.room.length > 0, { teleportedOntoABlockedCell: there });
                await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y)', 2000);
                await page.screenshot({ path: path.join(SHOTS, 'debug-mode.png') });

                // the same save without ?debug: no panel, and the saved noclip does nothing
                await boot(page, url(QUIET));
                const off = await page.evaluate(() => ({ panel: !!document.getElementById('debug-panel'), on: __t.s.debugManager.on('noclip'),
                    saved: JSON.parse(localStorage.getItem('gamev2_debug_settings')).noclip }));
                need(!off.panel && !off.on && off.saved === true, { withoutDebug: off });
            } finally {
                await page.evaluate((saved) => {
                    localStorage.removeItem('gamev2_debug_settings');
                    if (saved === null) localStorage.removeItem('gamev2_shop'); else localStorage.setItem('gamev2_shop', saved);
                }, shop).catch(() => {});
                await boot(page, url(QUIET));
            }
        });

        // 11 --------------------------------------------------------------- night
        await cleanly('night', async () => {
            await boot(page, url(`${QUIET}&tod=night`));
            await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y)', 2000);
            const st = await page.evaluate(() => {
                const { s, rm } = __t, dn = s.dayNight, g = dn.grade, p = s.player;
                const day = DayNight.GRADES.day, night = DayNight.GRADES.night;
                return { period: dn.period(), graded: g.visible, alpha: g.fillAlpha, color: g.fillColor, night, day: day || null,
                    interior: !!(s.config.rooms[rm.currentRoom] || {}).interior, glows: dn.glows.length, lights: !!night.lights,
                    screen: __t.onScreen(), depth: [p.sprite.depth, g.depth], hud: __t.hud(), free: __t.free(p.gridX, p.gridY), pos: __t.pos(), way: __t.wayOut() };
            });
            need(st.period === 'night' && !st.interior && st.graded && st.color === st.night.color && st.alpha === st.night.alpha, { notNight: st });
            need(!st.lights || st.glows > 0, { noLampGlows: st.glows });
            need(st.screen.visible && st.screen.inView && st.screen.inWindow && st.free && st.hud.shown, { player: st.screen, pos: st.pos });
            await page.screenshot({ path: path.join(SHOTS, 'regress_night.png') });
            // and the night world still plays: one real step
            need(st.way, { nowhereToStep: st.pos });
            await step(page, st.way.dx, st.way.dy);
            const moved = await page.evaluate('__t.pos()');
            need(moved.x === st.pos.x + st.way.dx && moved.y === st.pos.y + st.way.dy, { didNotStep: moved, from: st.pos });
        });

        // 11b -------------------------------------------------------------- night, up the tower (issue #242)
        await cleanly('tower-deck-night', async () => {
            const lift = shared.lift;
            need(lift, 'needs tower-lift');
            // the deck is an interior, and all window: at night it is as dark as the street and its lights are on
            const deck = (l) => {
                __t.place(l.key, l.to.x, l.to.y);
                const { s } = __t, dn = s.dayNight, g = dn.grade, cfg = s.config.rooms[l.key];
                return { period: dn.period(), interior: !!cfg.interior, graded: g.visible, color: g.fillColor, alpha: g.fillAlpha, glows: dn.glows.length,
                    night: DayNight.GRADES.night, screen: __t.onScreen(), pos: __t.pos() };
            };
            const st = await page.evaluate(deck, lift);
            need(st.period === 'night' && st.interior && st.graded && st.color === st.night.color && st.alpha === st.night.alpha, { deckNotDarkAtNight: st });
            need(st.night.lights && st.glows > 0, { noLightsOnTheDeck: st.glows });
            await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y)', 2000);
            await page.screenshot({ path: path.join(SHOTS, 'regress_deck_night.png') });
            // and by day neither (the hour pinned the way ?tod= pins it)
            const day = await page.evaluate((l) => {
                const dn = __t.s.dayNight;
                dn.forced = 'day';
                dn.apply();
                return { period: dn.period(), graded: dn.grade.visible, glows: dn.glows.length };
            }, lift);
            need(day.period === 'day' && !day.graded && day.glows === 0, { deckGradedByDay: day });
            await page.evaluate('__t.home()');
        });

        // townsfolk talk through the toast, and keep to their routine (#540); last, as they boot on a day of their own
        await cleanly('townsperson-toast', async () => townspersonToast(page, url, false));
        await cleanly('npc-routine', async () => npcRoutine(page));
    });
}

// ------------------------------------------------------------------ townsfolk (issue #540)

/**
 * Beside a townsperson who stands (a `stand` routine), a press toward them (a real key, or with `touch` a tap on the
 * d-pad) says their first line in the toast and opens nothing; let go and pressed again, the second. Nobody who is
 * not the cast wears a name label; a cast NPC does.
 */
async function townspersonToast(page, url, touch) {
    await boot(page, url(`${QUIET}&date=2025-11-10${touch ? '&touch=1' : ''}`));
    const plan = await page.evaluate(() => {
        const { s, rm } = __t;
        for (const [key, def] of Object.entries(s.config.rooms)) {
            for (const raw of def.npcs || []) {
                if (!raw.local || !raw.routine || raw.routine.kind !== 'stand') continue;
                const home = rm.resolve(key, raw.gridX, raw.gridY);
                if (rm.currentRoom !== home.room) __t.place(home.room, home.x, home.y);
                const n = __t.npcs().find(m => m.name === raw.name && m.homeRoom === key);
                if (!n) continue;     // stepped out for a cast member of its look today
                for (const [dx, dy] of __t.DIRS) {
                    const c = { x: n.gridX - dx, y: n.gridY - dy };
                    if (!__t.open(c.x, c.y) || __t.npcs().some(o => o !== n && Math.max(Math.abs(o.gridX - c.x), Math.abs(o.gridY - c.y)) <= 2)) continue;
                    __t.place(rm.currentRoom, c.x, c.y);
                    return { name: n.name, room: key, dx, dy, lines: n.dialogue.slice(), at: { x: n.gridX, y: n.gridY } };
                }
            }
        }
        return null;
    });
    need(plan, 'no townsperson who stands has a free cell beside them on 2025-11-10');
    await idle(page);
    const said = (i) => JSON.stringify(`"${plan.lines[i]}"`);
    const toward = async (expr) => {
        if (!touch) return press(page, keyFor(plan.dx, plan.dy), expr);
        const GLYPH = { '1,0': '▶', '-1,0': '◀', '0,1': '▼', '0,-1': '▲' }[`${plan.dx},${plan.dy}`];
        const at = await page.evaluate((g) => {
            const b = [...document.querySelectorAll('#touch-controls .tc-pad')].find(q => q.textContent === g), r = b.getBoundingClientRect();
            return { x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2) };
        }, GLYPH);
        return tap(page, at, expr);
    };
    const shown = () => page.evaluate(() => {
        const t = __t.s.shop._toast, b = t && t.active ? t.getBounds() : null, cam = __t.s.cameras.main;
        const r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
        return { toast: __t.s.shop.toastText(), overlays: __t.overlays(), pos: __t.pos(),
            inWindow: !!b && r.left + b.x * k >= 0 && r.left + b.right * k <= window.innerWidth && r.top + b.y * k >= 0 && r.top + b.bottom * k <= window.innerHeight };
    });
    need(await toward(`__t.s.shop.toastText() === ${said(0)}`), { noFirstLine: await shown(), plan });
    const first = await shown();
    need(first.overlays.length === 0 && first.inWindow, { firstLine: first, plan });
    await page.screenshot({ path: path.join(SHOTS, `regress_townsperson${touch ? '_phone' : ''}.png`) });
    need(await toward(`__t.s.shop.toastText() === ${said(1 % plan.lines.length)}`), { noSecondLine: await shown(), plan });
    need((await shown()).overlays.length === 0, { anOverlayOpened: await shown() });
    const labels = await page.evaluate(() => {
        const all = Object.values(__t.rm.rooms).flatMap(r => r.npcs || []);
        return { extras: all.filter(n => (n.local || n.staff) && n.nameLabel).map(n => n.name),
            cast: all.filter(n => !n.local && !n.staff).length, castLabelled: all.filter(n => !n.local && !n.staff && n.nameLabel).length };
    });
    need(labels.extras.length === 0 && labels.cast === labels.castLabelled, { labels });
}

/**
 * Tokyo's Runner walks the moat pavement (a `walk` routine): only ever seen on its line, it reaches the far end and
 * comes back; the Snapper beside it stands still, its back turned, looking at the cherry trees.
 */
async function npcRoutine(page) {
    const plan = await page.evaluate(() => {
        const { s, rm } = __t, def = (name) => s.config.rooms.Tokyo.npcs.find(n => n.name === name);
        const runner = def('Runner'), snapper = def('Snapper');
        if (!runner || !snapper) return null;
        const from = rm.resolve('Tokyo', runner.gridX, runner.gridY), to = rm.resolve('Tokyo', ...runner.routine.to);
        __t.place(from.room, from.x, from.y - 2);
        const n = __t.npcs().find(m => m.name === 'Runner'), p = __t.npcs().find(m => m.name === 'Snapper');
        window.__route = [];
        return n && p && { from, to, snapper: { x: p.gridX, y: p.gridY } };
    });
    need(plan, 'Tokyo\'s Runner or Snapper is not in the world');
    const seen = (end) => `(n => { window.__route.push([n.gridX, n.gridY]); return n.gridX === ${end.x} && n.gridY === ${end.y} && !n.isMoving; })(__t.npcs().find(m => m.name === 'Runner'))`;
    need(await until(page, seen(plan.to), 20000), { neverReachedTheFarEnd: await page.evaluate('window.__route.slice(-5)'), plan });
    need(await until(page, seen(plan.from), 20000), { neverCameBack: await page.evaluate('window.__route.slice(-5)'), plan });
    const st = await page.evaluate(() => {
        const p = __t.npcs().find(m => m.name === 'Snapper');
        return { route: window.__route, snapper: { x: p.gridX, y: p.gridY, moving: p.isMoving, texture: p.sprite.texture.key } };
    });
    const [lo, hi] = [Math.min(plan.from.x, plan.to.x), Math.max(plan.from.x, plan.to.x)];
    need(st.route.every(([x, y]) => y === plan.from.y && x >= lo && x <= hi), { offTheLine: st.route.filter(([x, y]) => y !== plan.from.y || x < lo || x > hi).slice(0, 5) });
    need(st.snapper.x === plan.snapper.x && st.snapper.y === plan.snapper.y && !st.snapper.moving && /_back/.test(st.snapper.texture), { snapper: st.snapper, plan });
    await page.screenshot({ path: path.join(SHOTS, 'regress_npc_routine.png') });
}

// ------------------------------------------------------------------ the first-time player

async function firstTime() {
    await profile('first-time', { fresh: true }, async ({ page, url, errors }) => {
        await check('first-time-title-creator-intro', async () => {
            await boot(page, url(''));
            need(await until(page, '__t.s.titleScreen.isVisible()', 3000), { noTitleScreen: await page.evaluate('__t.overlays()') });
            const t0 = await page.evaluate('({ overlays: __t.overlays(), pos: __t.pos(), stored: Object.keys(localStorage).filter(k => /seen/.test(k)), cast: __t.s.titleScreen.cast().length })');
            need(t0.overlays.join() === 'title' && t0.cast > 0, { title: t0 });
            await page.screenshot({ path: path.join(SHOTS, 'regress_title.png') });
            // a movement key does not start the game or move the player under the title
            await hold(page, 'ArrowDown', 'false', 200);
            const t1 = await page.evaluate('({ overlays: __t.overlays(), pos: __t.pos() })');
            need(t1.overlays.join() === 'title' && t1.pos.x === t0.pos.x && t1.pos.y === t0.pos.y, { titleLeaked: t1 });

            need(await press(page, 'Space', '!__t.s.titleScreen.isVisible()'), 'SPACE did not start the game from the title');
            need(await until(page, '__t.s.characterCreator.isVisible()', 2000), { noCreator: await page.evaluate('__t.overlays()') });
            const c0 = await page.evaluate('({ overlays: __t.overlays(), row: __t.s.characterCreator.selectedRow, rows: __t.s.characterCreator.rowDefs.length, look: JSON.stringify([__t.s.characterCreator.data.parts, __t.s.characterCreator.data.colors]), sprite: __t.s.player.baseSpriteKey })');
            need(c0.overlays.join() === 'creator' && c0.rows >= 3, { creator: c0 });
            // up/down pick a row, left/right change the look
            need(await press(page, 'ArrowDown', `__t.s.characterCreator.selectedRow !== ${c0.row}`), 'DOWN did not move the creator row');
            await press(page, 'ArrowRight', `JSON.stringify([__t.s.characterCreator.data.parts, __t.s.characterCreator.data.colors]) !== ${JSON.stringify(c0.look)}`);
            const look = await page.evaluate('JSON.stringify([__t.s.characterCreator.data.parts, __t.s.characterCreator.data.colors])');
            need(look !== c0.look, { rightDidNotChangeTheLook: look });
            await page.screenshot({ path: path.join(SHOTS, 'regress_creator.png') });
            need(await press(page, 'Enter', '!__t.s.characterCreator.isVisible()'), 'ENTER did not confirm the character');
            need(await until(page, '__t.s.intro.isVisible()', 2000), { noIntro: await page.evaluate('__t.overlays()') });
            const made = await page.evaluate('({ sprite: __t.s.player.baseSpriteKey, saved: !!localStorage.getItem("gamev2_character"), overlays: __t.overlays(), pages: __t.s.intro.pages.length, page: __t.s.intro.page })');
            need(made.saved && made.sprite !== c0.sprite && made.overlays.join() === 'intro' && made.pages >= 2 && made.page === 0, { afterCreator: made, was: c0.sprite });
            // turn every page with a real key (SPACE and ENTER take turns); the last one closes it
            for (let i = 0; i < made.pages; i++) {
                const last = i === made.pages - 1;
                if (i === 1) await page.screenshot({ path: path.join(SHOTS, 'regress_intro.png') });
                const texts = await page.evaluate('__t.s.intro.objs.filter(o => o.type === "Text" && o.visible && o.text.trim()).length');
                need(texts > 0, { emptyIntroPage: i });
                const ok = await press(page, i % 2 ? 'Enter' : 'Space', last ? '!__t.s.intro.isVisible()' : `__t.s.intro.page === ${i + 1}`);
                need(ok, { introStuckOnPage: i, state: await page.evaluate('({ page: __t.s.intro.page, overlays: __t.overlays() })') });
            }
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
            const w = await page.evaluate('({ overlays: __t.overlays(), pos: __t.pos(), seen: localStorage.getItem(Intro.SEEN_KEY), hud: __t.hud(), screen: __t.onScreen(), way: __t.wayOut(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY) })');
            need(w.overlays.length === 0 && w.seen === '1', { notInTheWorld: w });
            need(w.pos.x === t0.pos.x && w.pos.y === t0.pos.y && w.pos.room === t0.pos.room, { movedUnderTheOverlays: w.pos, started: t0.pos });
            need(w.hud.shown && w.screen.visible && w.screen.inView && w.free, { world: w });
            need(w.way, { nowhereToStep: w.pos });
            await step(page, w.way.dx, w.way.dy);
            const moved = await page.evaluate('__t.pos()');
            need(moved.x === w.pos.x + w.way.dx && moved.y === w.pos.y + w.way.dy, { cannotWalkAfterIntro: moved, from: w.pos });
            // and the next visit goes straight to the world after the title
            await boot(page, url(''));
            need(await until(page, '__t.s.titleScreen.isVisible()', 3000), 'no title screen on the second visit');
            // an instant press, down and up again with no hold (#253)
            await page.keyboard.press('Enter');
            need(await until(page, '!__t.s.titleScreen.isVisible()', 1500), 'an instant ENTER did not start the game from the title');
            await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
            const again = await page.evaluate('({ overlays: __t.overlays(), sprite: __t.s.player.baseSpriteKey })');
            need(again.overlays.length === 0 && again.sprite === made.sprite, { secondVisit: again, made: made.sprite });
            need(errors.length === 0, { errors });
        });
    });
}

// ------------------------------------------------------------------ trips, with the clock stubbed

function tripDates(trips) {
    // the latest trip: a day inside it, and a day in its lead-in (it opens `lead` days early, default 14)
    const trip = trips.slice().sort((a, b) => (a.start < b.start ? -1 : 1)).pop();
    const add = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
    const span = Math.round((new Date(trip.end) - new Date(trip.start)) / 864e5);
    const lead = trip.lead != null ? trip.lead : 14;
    return { trip, during: add(trip.start, Math.min(2, span)), before: add(trip.start, -Math.min(8, lead)) };
}

async function trips(shared) {
    if (!shared.trips || !shared.trips.length) {
        for (const name of ['trip-in-progress', 'trip-lead-in']) await check(name, async () => need(false, 'config has no trips (or boot-returning never read them)'));
        return;
    }
    const { trip, during, before } = tripDates(shared.trips);

    // a fresh profile past the prologue (#564): the first player of a trip day lands beside the cast
    await profile('trip-during', { now: `${during}T12:00:00`, fresh: true, storage: JOURNEY_DONE }, async ({ page, url, errors }) => {
        await check('trip-in-progress', async () => {
            await boot(page, url(QUIET));
            const st = await page.evaluate((id) => {
                const { s, rm } = __t, trips = Trips.of(s.config), date = gameDate(), p = s.player;
                const t = Trips.forDate(trips, date), stay = Trips.stayFor(t, date) || t.home;
                const played = Trips.baseOf(p.baseSpriteKey);
                const groups = Trips.membersByRoom(s.config, date, { played });
                const here = groups.find(g => g.room === rm.currentDistrict());
                const live = __t.npcs().filter(n => !n.staff && !n.local && t.members.includes(Trips.baseOf(n.baseSpriteKey)));
                const gap = live.map(n => Math.max(Math.abs(n.gridX - p.gridX), Math.abs(n.gridY - p.gridY)));
                return { date, bare: formatGameDate(date), trip: t.id, name: t.name, during: Trips.during(t, date), base: stay.room, pos: __t.pos(), hud: __t.hud(),
                    newPlayer: s.newPlayer, overlays: __t.overlays(), members: t.members.length,
                    groups: groups.map(g => [g.room, g.members.length]), here: here ? here.members.map(m => m.name).sort() : null,
                    live: live.map(n => n.name).sort(), nearest: Math.min(...gap), near: Trips.NEAR,
                    free: __t.free(p.gridX, p.gridY), onNpc: live.some(n => n.gridX === p.gridX && n.gridY === p.gridY), want: id };
            }, trip.id);
            need(st.date === during && st.trip === trip.id && st.during, { clockNotStubbedOrWrongTrip: st, during });
            need(st.newPlayer && st.overlays.includes('creator'), { notANewPlayer: st.overlays, newPlayer: st.newPlayer });
            need(st.pos.district === st.base, { startedIn: st.pos, base: st.base });
            need(st.here && st.here.length >= 1 && st.groups.every(g => g[1] <= st.here.length), { notWithTheLargestGroup: st.groups, pos: st.pos });
            need(st.live.length === st.here.length && st.here.every(n => st.live.includes(n)), { castInTheRoom: st.live, shouldBe: st.here });
            need(st.nearest >= 1 && st.nearest <= st.near && st.free && !st.onNpc, { notBesideTheCast: st.nearest, near: st.near, pos: st.pos });
            // a trip's own day shows the bare date: the HUD never names the trip (issue #163)
            need(st.hud.date === st.bare && !st.hud.date.includes(st.name), { hudDate: st.hud.date, shouldBeExactly: st.bare, mustNotName: st.name });
            // leave the creator with a real ESC: the world is there behind it
            need(await press(page, 'Escape', '!__t.s.characterCreator.isVisible()'), 'ESC did not close the creator');
            await page.screenshot({ path: path.join(SHOTS, 'regress_trip.png') });
            need(errors.length === 0, { errors });
        });
    });

    await profile('trip-before', { now: `${before}T12:00:00` }, async ({ page, url, errors }) => {
        await check('trip-lead-in', async () => {
            // The countdown belongs to the GAME date. With only the clock on a lead-in day a visitor is
            // still shown a day of the trip before (until somebody posts from the road), so the day is
            // asked for by name as well; the clock-only load must at least boot into a playable world.
            await boot(page, url(QUIET));
            const plain = await page.evaluate('({ date: gameDate(), pos: __t.pos(), free: __t.free(__t.s.player.gridX, __t.s.player.gridY), hud: __t.hud(), overlays: __t.overlays(), npcs: __t.npcs().length })');
            need(plain.free && plain.hud.shown && plain.overlays.length === 0 && plain.hud.date.includes(await page.evaluate('formatGameDate(gameDate())')), { clockOnlyBoot: plain });
            if (plain.date !== before) await boot(page, url(`${QUIET}&date=${before}`));
            const st = await page.evaluate(() => {
                const { s, rm } = __t, trips = Trips.of(s.config), date = gameDate(), p = s.player;
                const lead = Trips.leadIn(trips, date);
                if (!lead) return { date, lead: null };
                const t = lead.trip, base = (lead.stay || t.home).room;
                const groups = Trips.membersByRoom(s.config, date, { played: Trips.baseOf(p.baseSpriteKey) });
                const inBase = rm.npcsIn(base).filter(({ npc }) => !npc.local && t.members.includes(Trips.baseOf(npc.baseSpriteKey))).map(({ npc }) => npc.name);
                const today = new Date();
                return { date, today: today.getFullYear() + '-' + String(today.getMonth() + 1).padStart(2, '0') + '-' + String(today.getDate()).padStart(2, '0'),
                    lead: { trip: t.id, name: t.name, days: lead.days }, base, groups: groups.map(g => [g.room, g.members.length]),
                    labels: [Trips.inDays(lead.days), `in ${lead.days}d`], inBase, members: t.members.length,
                    pos: __t.pos(), hud: __t.hud(), overlays: __t.overlays(), free: __t.free(p.gridX, p.gridY) };
            });
            need(st.lead && st.date === before && st.today === before, { notALeadInDay: st, before });
            need(st.lead.trip === trip.id && st.lead.days >= 1, { lead: st.lead });
            need(st.hud.date.includes(st.lead.name) && st.labels.some(l => st.hud.date.includes(`${st.lead.name} ${l} | `)) && !st.hud.date.includes('·'), { hudDoesNotCountDown: st.hud.date, want: st.labels });
            const expected = st.groups.filter(g => g[0] === st.base).reduce((n, g) => n + g[1], 0);
            need(st.inBase.length === expected && st.inBase.length < st.members, { castAtTheBaseBeforeTheTrip: st.inBase, data: st.groups });
            // nobody has posted from the road: the player waits at the base the trip will arrive at
            if (!st.groups.length) need(st.pos.district === st.base, { nobodyAnywhereButStartedIn: st.pos, base: st.base });
            need(st.overlays.length === 0 && st.free, { world: st });
            await page.screenshot({ path: path.join(SHOTS, 'regress_leadin.png') });
            need(errors.length === 0, { errors });
        });
    });
}

// ------------------------------------------------------------------ the saved place (#559)

async function savedPlace() {
    await profile('saved-place', {}, async ({ page, url, errors }) => {
        await check('saved-place', async () => {
            await boot(page, url(QUIET));
            // nothing is saved until the player steps off where the game put them
            need(await page.evaluate('localStorage.getItem(SavedPlace.KEY) === null'), 'a place was saved before the first step');
            for (let i = 0; i < 2; i++) {
                const way = await page.evaluate('(() => { const p = __t.s.player; return __t.DIRS.find(([dx, dy]) => __t.open(p.gridX + dx, p.gridY + dy) && __t.quiet(p.gridX + dx, p.gridY + dy, 1)) || null; })()');
                need(way, { nowhereToStep: await page.evaluate('__t.pos()') });
                await step(page, way[0], way[1]);
            }
            const walked = await page.evaluate('({ pos: __t.pos(), saved: JSON.parse(localStorage.getItem(SavedPlace.KEY)), local: __t.rm.localize(__t.s.player.gridX, __t.s.player.gridY) })');
            need(walked.saved && walked.saved.v === 1 && walked.saved.room === walked.local.room && walked.saved.x === walked.local.x && walked.saved.y === walked.local.y, walked);
            // a reload: the same cell
            await boot(page, url(QUIET));
            const back = await page.evaluate('({ pos: __t.pos(), boot: __t.s.bootStart })');
            need(back.pos.room === walked.pos.room && back.pos.x === walked.pos.x && back.pos.y === walked.pos.y && back.boot === null, { reloadedTo: back, walkedTo: walked.pos });
            // a Time Travel hop (what the date picker calls): beside the cast of the day, not the saved place
            await Promise.all([page.waitForNavigation(), page.evaluate('setGameDate(gameDate())').catch(() => {})]);
            await booted(page);
            const hop = await page.evaluate('({ pos: __t.pos(), atStart: __t.s.playerIsAt(__t.s.startPosition()), boot: !!__t.s.bootStart })');
            need(hop.atStart && hop.boot, { hopLandedAt: hop, saved: walked.pos });
            need(errors.length === 0, { errors });
        });
    });
}

// ------------------------------------------------------------------ progression: the prologue and the rail pass (#542, #564)

const SEEN_ONLY = { gamev2_creator_seen: '1', gamev2_intro_seen: '1' };
// a journey just landed (prologue done, nothing on the pass), with `extra` fields
const landedJourney = (extra) => JSON.stringify(Object.assign({ v: 1, prologue: 'done', settled: 1, picked: [], granted: [], asked: {}, tasks: {},
    met: {}, read: {}, locals: {} }, extra || {}));

/** A day of each trip, from the config in the page: { d2, d3 } (the first trip's and the last's own days with posts). */
async function tripDays(page) {
    return page.evaluate(() => {
        const s = __t.s, trips = Trips.of(s.config), dates = [...contentChangeDates(s.config)].sort();
        const day = (t) => Trips.daysOf(trips, t, dates).find(d => Trips.during(t, d)) || Trips.addDays(t.start, 2);
        return { d2: day(trips[0]), d3: day(trips[trips.length - 1]), base3: Journey.base(s.config, day(trips[trips.length - 1])) };
    });
}

/** Onto a board cell of station `key` with one real step: the departures board open. */
async function boardOf(page, key) {
    const at = await page.evaluate((key) => {
        const st = __t.s.config.stations[key];
        __t.place(key, st.arrive[0], st.arrive[1]);
        for (const [bx, by] of st.board) {
            for (const [dx, dy] of __t.DIRS) {
                const n = { x: bx - dx, y: by - dy };
                if (!__t.open(n.x, n.y) || !__t.free(bx, by) || !__t.quiet(n.x, n.y, 1) || !__t.quiet(bx, by, 1)) continue;
                __t.place(key, n.x, n.y);
                return { dx, dy };
            }
        }
        return null;
    }, key);
    need(at, `no board cell at ${key} that can be stepped onto`);
    await step(page, at.dx, at.dy);
    need(await until(page, '__t.s.stationPicker.isVisible()', 1500), { boardDidNotOpen: await page.evaluate('__t.pos()'), key });
}

/** The open board's cursor onto the row of station `key`, with real keys. */
async function rowTo(page, key) {
    for (let i = 0; i < 12; i++) {
        const sel = await page.evaluate('(p => ({ at: p.selected, key: p.rows[p.selected].key }))(__t.s.stationPicker)');
        if (sel.key === key) return;
        need(await press(page, 'ArrowDown', `__t.s.stationPicker.selected !== ${sel.at}`), 'DOWN did not move the board');
    }
    need(false, `the row of ${key} was never reached`);
}

/** Where row `key` of the open board is drawn, in CSS px (the overlay camera zooms about its origin, UIScale). */
const rowOnScreen = (page, key) => page.evaluate((key) => {
    const s = __t.s, p = s.stationPicker, ui = s.uiScale && s.uiScale.camera && s.uiScale.camera.visible ? s.uiScale.camera : s.cameras.main;
    const i = p.rows.findIndex(r => r.key === key) - p.top, hit = p.slots[i] && p.slots[i].hit;
    if (!hit) return null;
    const r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
    const ox = ui.originX * ui.width, oy = ui.originY * ui.height;
    return { x: Math.round(r.left + (ui.x + ox + (hit.x - ox) * ui.zoom) * k), y: Math.round(r.top + (ui.y + oy + (hit.y - oy) * ui.zoom) * k) };
}, key);

async function progression() {
    // a new player, on a day of each trip: at home, the prologue's cast, Checklist for Time Travel, the flight not yet
    await profile('prologue', { fresh: true, storage: SEEN_ONLY }, async ({ page, url, errors }) => {
        await check('prologue-start', async () => {
            await boot(page, url(QUIET));
            const days = await tripDays(page);
            for (const day of [days.d2, days.d3]) {
                await boot(page, url(`${QUIET}&date=${day}`));
                const st = await page.evaluate(() => {
                    const s = __t.s, p = Journey.prologue(s.config), here = __t.npcs();
                    const step = p.steps.find(st => st.room === p.room);
                    const flight = Journey.lockedOn(s.config, s.journey.save, gameDate(), Object.keys(AirTravel.registry(s.config)), s.journey.stars());
                    return { pos: __t.pos(), start: { room: p.room, x: p.x, y: p.y }, inPrologue: s.journey.inPrologue(), date: gameDate(),
                        giver: step && here.find(n => n.step === step.id && n.gridX === step.x && n.gridY === step.y) ? step.member : null,
                        cast: here.filter(n => !n.step && !n.staff && !n.local).map(n => n.name),
                        rows: s.menuManager.options.map(o => o.textObject.text), to: p.flight.to, locked: flight[p.flight.to] || null };
                });
                need(st.inPrologue && st.date === day && st.pos.room === st.start.room && st.pos.x === st.start.x && st.pos.y === st.start.y, { notAtTheStart: st });
                need(st.giver && st.cast.length === 0, { castAtHome: st });
                need(!st.rows.includes('Time Travel') && st.rows.includes('Checklist') && st.rows.includes('Skip Prologue') && st.rows.length === 13, { menu: st.rows });
                need(st.locked && st.locked.tag === 'not yet' && /^not yet: /.test(st.locked.hint), { flight: st.locked });
            }
            await page.screenshot({ path: path.join(SHOTS, 'regress_prologue_start.png') });
            need(errors.length === 0, { errors });
        });
    });

    // the offline prologue's menu has a row more (Skip Prologue): on a small landscape phone every row is on screen and readable
    await profile('prologue-phone', { fresh: true, storage: SEEN_ONLY, touch: true, mobile: true, width: 667, height: 375 }, async ({ page, url, errors }) => {
        await check('prologue-menu-phone', async () => {
            await boot(page, url(`${QUIET}&touch=1`));
            const button = await page.evaluate(() => {
                const s = __t.s, b = s.menuButton, ui = s.uiScale, r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
                const z = ui.hudZoom, cam = ui.hudCamera || s.cameras.main;
                return { x: Math.round(r.left + (cam.x + (b.x - b.width / 2) * z) * k), y: Math.round(r.top + b.y * z * k) };
            });
            need(await tap(page, button, '__t.s.menuManager.isVisible()'), { menuDidNotOpen: button });
            const m = await page.evaluate(() => {
                const s = __t.s, ui = s.uiScale && s.uiScale.camera && s.uiScale.camera.visible ? s.uiScale.camera : s.cameras.main;
                const r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
                const ox = ui.originX * ui.width, oy = ui.originY * ui.height;
                const px = (x, y) => ({ x: r.left + (ui.x + ox + (x - ox) * ui.zoom) * k, y: r.top + (ui.y + oy + (y - oy) * ui.zoom) * k });
                return { rows: s.menuManager.options.map(o => {
                    const b = o.textObject.getBounds(), a = px(b.x, b.y), z = px(b.right, b.bottom);
                    return { text: o.textObject.text, x0: a.x, y0: a.y, x1: z.x, y1: z.y, h: z.y - a.y };
                }), w: window.innerWidth, h: window.innerHeight };
            });
            need(m.rows.length === 13 && m.rows.some(r => r.text === 'Skip Prologue'), { rows: m.rows.map(r => r.text) });
            need(m.rows.every(r => r.x0 >= 0 && r.y0 >= 0 && r.x1 <= m.w && r.y1 <= m.h), { offScreen: m.rows.filter(r => r.x0 < 0 || r.y0 < 0 || r.x1 > m.w || r.y1 > m.h), w: m.w, h: m.h });
            need(m.rows.every(r => r.h >= 9), { tooSmallToRead: m.rows.map(r => [r.text, Math.round(r.h)]) });
            await page.screenshot({ path: path.join(SHOTS, 'regress_prologue_menu_phone.png') });
            need(errors.length === 0, { errors });
        });
    });

    // the last step: three steps done, the player by the gate's giver; talk, the gate, the flight, the landing
    const ready3 = { v: 1, settled: 1, picked: [], granted: [], met: {}, read: {}, locals: {} };
    await profile('prologue-landing', { fresh: true, storage: SEEN_ONLY }, async ({ page, url, errors }) => {
        await check('prologue-landing', async () => {
            await boot(page, url(QUIET));
            const days = await tripDays(page);
            const seed = await page.evaluate((base) => {
                const p = Journey.prologue(__t.s.config), last = p.steps.find(st => st.needs.steps), rest = p.steps.filter(st => st !== last);
                const save = Object.assign({}, base, { asked: {}, tasks: {} });
                for (const st of rest) { save.asked[st.id] = 1; save.tasks[st.id] = 1; }
                localStorage.setItem('gamev2_journey', JSON.stringify(save));
                return { last: last.id };
            }, ready3);
            await boot(page, url(`${QUIET}&date=${days.d2}`));
            const giver = await page.evaluate((id) => {
                const s = __t.s, p = Journey.prologue(s.config), st = p.steps.find(x => x.id === id);
                __t.place(st.room, p.flight && s.config.airports[p.flight.from].arrive[0], s.config.airports[p.flight.from].arrive[1]);
                const n = __t.npcs().find(c => c.step === id);
                for (const [dx, dy] of __t.DIRS) if (n && __t.open(n.gridX - dx, n.gridY - dy)) { __t.place(st.room, n.gridX - dx, n.gridY - dy); return { dx, dy, room: st.room }; }
                return null;
            }, seed.last);
            need(giver, 'nowhere to stand beside the gate\'s giver');
            need(await press(page, keyFor(giver.dx, giver.dy), '__t.s.dialogueManager.isVisible()'), 'a bump did not talk to the gate\'s giver');
            for (let i = 0; i < 8 && await page.evaluate('__t.s.dialogueManager.isVisible()'); i++) {
                await press(page, 'Space', `!__t.s.dialogueManager.isVisible() || __t.s.dialogueManager.currentDialogueIndex > ${i}`);
            }
            need(await until(page, `!!__t.s.journey.save.tasks[${JSON.stringify(seed.last)}]`, 3000), { stepNotDone: await page.evaluate('__t.s.journey.save') });
            // the gate: walk up to it and bump it; the flight's row is open now
            const gate = await page.evaluate(() => {
                const { s, rm } = __t, { w, h } = __t.size();
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    if (!rm.interactionAt(x, y, 'flights')) continue;
                    for (const [dx, dy] of __t.DIRS) if (__t.open(x - dx, y - dy) && __t.quiet(x - dx, y - dy, 0)) { __t.place(rm.currentRoom, x - dx, y - dy); return { dx, dy }; }
                }
                return null;
            });
            need(gate, 'no gate to walk up to');
            need(await press(page, keyFor(gate.dx, gate.dy), '__t.s.stationPicker.isVisible()'), 'a bump on the gate did not open the flights');
            const board = await page.evaluate('(p => ({ rows: p.rows.map(r => [r.key, !!r.locked]), selected: p.rows[p.selected].key, to: Journey.prologue(__t.s.config).flight.to }))(__t.s.stationPicker)');
            need(board.selected === board.to && board.rows.every(([k, l]) => k !== board.to || !l), { flightStillLocked: board });
            need(await press(page, 'Enter', '__t.s.airTravel.flying'), 'ENTER did not board the flight');
            // in the air: the prologue is over (marked under the curtain) and the friends have the seats beside the player
            need(await until(page, '!!__t.s.airTravel.picture', 5000), 'no cabin');
            const aloft = await page.evaluate('({ riders: (__t.s.airTravel.picture.riders || []).length, steps: Journey.prologue(__t.s.config).steps.length, done: JSON.parse(localStorage.getItem("gamev2_journey")).prologue })');
            need(aloft.done === 'done' && aloft.riders === aloft.steps + 1, { aloft });
            need(await until(page, '!__t.s.airTravel.flying && __t.s.intro.isVisible()', 20000), { noArrivalPage: await page.evaluate('({ flying: __t.s.airTravel.flying, overlays: __t.overlays() })') });
            const st = await page.evaluate(() => {
                const s = __t.s, p = Journey.prologue(s.config);
                const groups = Trips.membersByRoom(s.config, gameDate(), { played: Trips.baseOf(s.player.baseSpriteKey) });
                const prologueCast = Object.values(__t.rm.rooms).some(r => r.npcs.some(n => n.step));
                const dated = groups.length ? __t.rm.rooms[__t.rm.resolve(groups[0].room, 0, 0).room].npcs.filter(n => !n.staff && !n.local).length : -1;
                return { pos: __t.pos(), to: p.flight.to, title: s.intro.pages[0].title, landed: p.intro.landed, pages: s.intro.pages.length,
                    rows: s.menuManager.options.map(o => o.textObject.text), inPrologue: s.journey.inPrologue(), prologueCast, dated, groups: groups.length };
            });
            need(st.pos.room === st.to && !st.inPrologue && st.pages === 1 && st.title === st.landed, { arrival: st });
            need(st.rows.includes('Time Travel') && !st.rows.includes('Checklist') && st.rows.length === 12, { menu: st.rows });
            need(!st.prologueCast && (st.groups === 0 || st.dated > 0), { castAfterLanding: st });
            await page.screenshot({ path: path.join(SHOTS, 'regress_prologue_landed.png') });
            need(await press(page, 'Space', '!__t.s.intro.isVisible()'), 'SPACE did not close the arrival page');
            need(errors.length === 0, { errors });
        });
    });

    // with an empty pass on a devhouse 3 day: Sapporo's row is open, another region's is not
    await profile('pass', { fresh: true, storage: { ...SEEN_ONLY, gamev2_journey: landedJourney() } }, async ({ page, url, errors }) => {
        await check('pass-hokkaido', async () => {
            await boot(page, url(QUIET));
            const days = await tripDays(page);
            await boot(page, url(`${QUIET}&date=${days.d3}`));
            const gates = await page.evaluate((base) => {
                const s = __t.s, stations = Object.keys(s.config.stations);
                const own = stations.find(k => Journey.regionOf(s.config, k) === base);
                const hub = stations.find(k => Journey.regionOf(s.config, k) === s.config.journey.hub);
                const other = stations.find(k => !Journey.open(s.config, s.journey.save, gameDate()).has(Journey.regionOf(s.config, k)));
                return { own, hub, other, open: [...s.journey.open()] };
            }, days.base3);
            need(gates.own && gates.hub && gates.other && gates.open.includes(days.base3), { gates, base: days.base3 });
            await boardOf(page, gates.hub);
            const rows = await page.evaluate('__t.s.stationPicker.rows.map(r => [r.key, r.locked ? r.locked.tag : null])');
            need(rows.find(r => r[0] === gates.own)[1] === null && rows.find(r => r[0] === gates.other)[1] === 'not on pass', { rows, gates });
            await rowTo(page, gates.other);
            need(await press(page, 'Enter', '!!__t.s.stationPicker.note'), 'ENTER on a locked row said nothing');
            const said = await page.evaluate('({ note: __t.s.stationPicker.note, riding: __t.s.trainTravel.riding, open: __t.s.stationPicker.isVisible() })');
            need(/^next region at \d+ stars, you have 0$/.test(said.note) && !said.riding && said.open, { lockedRow: said });
            await rowTo(page, gates.own);
            need(await press(page, 'Enter', '__t.s.trainTravel.riding'), 'ENTER did not ride to the base of the day');
            need(await until(page, `!__t.s.trainTravel.riding && __t.pos().room === ${JSON.stringify(gates.own)}`, 15000), { didNotArrive: await page.evaluate('__t.pos()') });
            need(errors.length === 0, { errors });
        });

        // five stars: one slot, picked on a locked row (the question, then the same again), ridden, and kept on a reload
        await check('pass-pick', async () => {
            await page.evaluate(() => {
                const s = __t.s, members = s.config.journey.prologue.steps.map(st => st.member), met = {};
                for (const m of members) met[m] = 1;
                localStorage.setItem('gamev2_journey', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('gamev2_journey')), { picked: [], met })));
                const shop = JSON.parse(localStorage.getItem('gamev2_shop') || '{}');
                shop.career = { job: Career.JOBS[0].id, jobs: { [Career.JOBS[0].id]: { merged: 1, shifts: 1, earned: 0 } } };
                localStorage.setItem('gamev2_shop', JSON.stringify(shop));
            });
            const days = await tripDays(page);
            await boot(page, url(`${QUIET}&date=${days.d2}`));
            const st = await page.evaluate(() => {
                const s = __t.s, stations = Object.keys(s.config.stations), locked = stations.filter(k => !Journey.roomOpen(s.config, s.journey.save, gameDate(), k));
                return { stars: s.journey.stars(), free: Journey.free(s.config, s.journey.save, s.journey.stars()), hub: stations.find(k => Journey.regionOf(s.config, k) === s.config.journey.hub), locked };
            });
            need(st.free === 1 && st.locked.length >= 2, { pass: st });
            await boardOf(page, st.hub);
            const pick = st.locked[0], second = st.locked[1];
            await rowTo(page, pick);
            need(await press(page, 'Enter', `__t.s.stationPicker.asking === ${JSON.stringify(pick)}`), 'ENTER on a locked row with a slot free did not ask');
            const asked = await page.evaluate('({ note: __t.s.stationPicker.note, riding: __t.s.trainTravel.riding })');
            need(/^add .+ to your pass\?/.test(asked.note) && !asked.riding, { question: asked });
            await page.screenshot({ path: path.join(SHOTS, 'regress_pass_ask.png') });
            need(await press(page, 'Enter', '__t.s.trainTravel.riding'), 'the same again did not add the region and board');
            const region = await page.evaluate((k) => Journey.regionOf(__t.s.config, k), pick);
            need(await page.evaluate((r) => JSON.parse(localStorage.getItem('gamev2_journey')).picked.includes(r), region), { notSaved: region });
            need(await until(page, `!__t.s.trainTravel.riding && __t.pos().room === ${JSON.stringify(pick)}`, 15000), { didNotArrive: await page.evaluate('__t.pos()') });
            await boot(page, url(`${QUIET}&date=${days.d2}`));
            const back = await page.evaluate((k) => ({ open: Journey.roomOpen(__t.s.config, __t.s.journey.save, gameDate(), k), free: Journey.free(__t.s.config, __t.s.journey.save, __t.s.journey.stars()) }), pick);
            need(back.open && back.free === 0, { afterReload: back });
            // no slot left: the next locked row says what is missing and nothing rides
            await boardOf(page, st.hub);
            await rowTo(page, second);
            need(await press(page, 'Enter', '!!__t.s.stationPicker.note'), 'ENTER on a locked row with no slot said nothing');
            const none = await page.evaluate('({ note: __t.s.stationPicker.note, riding: __t.s.trainTravel.riding })');
            need(/^next region at \d+ stars, you have \d+$/.test(none.note) && !none.riding, { noSlot: none });
            need(await press(page, 'Escape', '!__t.s.stationPicker.isVisible()'), 'ESC did not step back');
            need(errors.length === 0, { errors });
        });

        // a returning player (#542 h): a journey from before the switch, with no mark, and cells walked in another region
        await check('pass-grant', async () => {
            const days = await tripDays(page);
            const other = await page.evaluate(() => {
                const s = __t.s, k = Object.keys(s.config.stations).find(k => Journey.regionOf(s.config, k) !== s.config.journey.hub &&
                    Journey.regionOf(s.config, k) !== Journey.base(s.config, gameDate()));
                const town = s.config.stations[k].town;
                localStorage.setItem('gamev2_journey', JSON.stringify({ v: 1, met: { julia: 1 } }));
                localStorage.setItem('gamev2_painted_tiles', JSON.stringify({ [town]: ['1,1'] }));
                return { station: k, region: Journey.regionOf(s.config, k) };
            });
            await boot(page, url(`${QUIET}&date=${days.d2}`));
            const st = await page.evaluate(() => JSON.parse(localStorage.getItem('gamev2_journey')));
            need(st.settled === 1 && st.granted.includes(other.region) && st.prologue === 'done' && st.met.julia === 1, { settled: st, other });
            const hub = await page.evaluate(() => Object.keys(__t.s.config.stations).find(k => Journey.regionOf(__t.s.config, k) === __t.s.config.journey.hub));
            await boardOf(page, hub);
            need(await page.evaluate((k) => !__t.s.stationPicker.rows.find(r => r.key === k).locked, other.station), { grantedRowLocked: other });
            need(await press(page, 'Escape', '!__t.s.stationPicker.isVisible()'), 'ESC did not step back');
            await boot(page, url(`${QUIET}&date=${days.d2}`));
            need(await page.evaluate((r) => __t.s.journey.open().has(r), other.region), 'a reload lost the grant');
            need(errors.length === 0, { errors });
        });

        // the Achievements list just after landing (#574): one entry a ladder, what can be done first, a locked
        // region's rows after those, the complete last; opened from the menu with real keys
        await check('pass-achievements', async () => {
            await page.evaluate((journey) => {
                const j = JSON.parse(journey), met = {};
                for (const st of __t.s.config.journey.prologue.steps) met[st.member] = 1;
                localStorage.setItem('gamev2_journey', JSON.stringify(Object.assign(j, { met })));
                localStorage.removeItem('gamev2_painted_tiles');
            }, landedJourney());
            const days = await tripDays(page);
            await boot(page, url(`${QUIET}&date=${days.d2}`));
            await menu.frames(page);
            need(await press(page, 'Escape', '__t.s.menuManager.isVisible()'), 'ESC did not open the menu');
            const ix = await page.evaluate(() => __t.s.menuManager.options.findIndex(o => o.textObject.text === 'Achievements'));
            need(ix >= 0, 'the menu has no Achievements entry');
            const went = await menu.moveTo(page, ix);
            need(went.at === ix, { couldNotMoveTheMenuCursorTo: ix, rows: went.rows });
            need(await press(page, 'Enter', '__t.s.achievementsVisible'), 'ENTER on Achievements did not open the list');
            const st = await page.evaluate(() => {
                const s = __t.s, W = s.cameras.main.width, H = s.cameras.main.height;
                const texts = s.children.list.filter(o => o.type === 'Text' && o.depth >= 2002 && o.visible && o.text);
                const out = texts.map(o => o.getBounds()).filter(b => b.left < 0 || b.right > W || b.top < 0 || b.bottom > H);
                return { entries: s.achievementsRows().entries, hellos: s.config.journey.prologue.steps.map(st => `Hello, ${Trips.displayName(st.member)}`),
                    hub: Journey.name(s.config, s.config.journey.hub), out: out.length };
            });
            const names = st.entries.map(e => e.name), at = (f) => st.entries.findIndex(f), last = (f) => st.entries.map(f).lastIndexOf(true);
            need(names.filter(n => /^Reader /.test(n)).length === 1, { readerEntries: names });
            const tokyo = names.indexOf(`Explorer: ${st.hub} I`), firstLocked = at(e => e.locked), firstDone = at(e => e.complete);
            need(tokyo >= 0 && (firstLocked < 0 || tokyo < firstLocked), { hubExplorerNotBeforeTheLocked: names });
            need(firstLocked >= 0 && last(e => e.locked) < firstDone, { lockedNotBeforeTheComplete: st.entries });
            need(st.hellos.every(h => st.entries.some(e => e.name === h && e.complete)), { hellos: st.hellos, entries: st.entries });
            need(st.out === 0, { textsOutsideTheWindow: st.out });
            await page.screenshot({ path: path.join(SHOTS, 'regress_pass_achievements.png') });
            need(await press(page, 'Escape', '!__t.s.achievementsVisible'), 'ESC did not close the list');
            need(errors.length === 0, { errors });
        });
    });

    // a pick by touch on a landscape phone: a tap on the row asks, a second tap on it adds the region and boards
    await profile('pass-touch', { fresh: true, touch: true, mobile: true, width: 844, height: 390, storage: { ...SEEN_ONLY, gamev2_journey: landedJourney({ met: { a: 1 } }) } }, async ({ page, url, errors }) => {
        await check('pass-pick-touch', async () => {
            await boot(page, url(`${QUIET}&touch=1`));
            const days = await tripDays(page);
            await page.evaluate(() => {
                const met = {};
                for (const m of __t.s.config.members) met[m] = 1;
                localStorage.setItem('gamev2_journey', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('gamev2_journey')), { met })));
            });
            await boot(page, url(`${QUIET}&touch=1&date=${days.d2}`));
            const st = await page.evaluate(() => {
                const s = __t.s, stations = Object.keys(s.config.stations);
                return { free: Journey.free(s.config, s.journey.save, s.journey.stars()), hub: stations.find(k => Journey.regionOf(s.config, k) === s.config.journey.hub),
                    locked: stations.filter(k => !Journey.roomOpen(s.config, s.journey.save, gameDate(), k)) };
            });
            need(st.free >= 1 && st.locked.length, { pass: st });
            await boardOf(page, st.hub);
            const row = await rowOnScreen(page, st.locked[0]);
            need(row, { rowNotShown: st.locked[0] });
            need(await tap(page, row, `__t.s.stationPicker.asking === ${JSON.stringify(st.locked[0])}`), { firstTapDidNotAsk: await page.evaluate('__t.s.stationPicker.note') });
            await page.screenshot({ path: path.join(SHOTS, 'regress_pass_touch_ask.png') });
            need(await tap(page, row, '__t.s.trainTravel.riding'), { secondTapDidNotBoard: await page.evaluate('__t.s.stationPicker.note') });
            need(await until(page, `!__t.s.trainTravel.riding && __t.pos().room === ${JSON.stringify(st.locked[0])}`, 15000), { didNotArrive: await page.evaluate('__t.pos()') });
            need(errors.length === 0, { errors });
        });
    });
}

// ------------------------------------------------------------------ phones

// ------------------------------------------------------------------ music (#579)

// in the page: the music's state, the playlist and the tracks' rules, from the game's own Music tables
const M_STATE = '__t.s.music.state()';
const M_SONG = `(st => Music.PLAYLIST.includes(st.track) && st.voices.some(v => v.key === st.track && v.playing && v.fade === 1 && v.volume > 0))(${M_STATE})`;

/** The peak of what the sound manager sends out over a moment (an AnalyserNode on its master volume). */
const loudness = (page) => page.evaluate(async () => {
    const sm = __t.s.sound, c = sm.context;
    if (!__t.analyser) { __t.analyser = c.createAnalyser(); sm.masterVolumeNode.connect(__t.analyser); }
    const a = __t.analyser, d = new Float32Array(a.fftSize);
    let peak = 0;
    for (let i = 0; i < 6; i++) {
        await new Promise(r => setTimeout(r, 50));
        a.getFloatTimeDomainData(d);
        for (const v of d) peak = Math.max(peak, Math.abs(v));
    }
    return peak;
});

/** A slider row's segments in CSS px, through the camera the overlays are drawn with (prologue-menu-phone's mapping). */
const SLIDER_BOXES = `(() => {
    const s = __t.s, ui = s.uiScale && s.uiScale.camera && s.uiScale.camera.visible ? s.uiScale.camera : s.cameras.main;
    const r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
    const ox = ui.originX * ui.width, oy = ui.originY * ui.height;
    const px = (x, y) => ({ x: r.left + (ui.x + ox + (x - ox) * ui.zoom) * k, y: r.top + (ui.y + oy + (y - oy) * ui.zoom) * k });
    const box = (o) => { const b = o.getBounds(), a = px(b.x, b.y), z = px(b.right, b.bottom); return { x0: a.x, y0: a.y, x1: z.x, y1: z.y }; };
    return { w: window.innerWidth, h: window.innerHeight, rows: s.menuManager.options.filter(o => o.slider).map(o => ({
        text: o.textObject.text, slider: o.slider, index: o.index, label: box(o.textObject), segments: o.segments.map(box) })) };
})()`;

async function music() {
    const reqs = [];
    await profile('music', { music: true }, async ({ page, url, errors }) => {
        page.on('request', (r) => { if (/\.mp3(\?|$)/.test(r.url())) reqs.push(r.url().replace(/^.*\//, '').replace(/\?.*$/, '')); });
        const cleanly = cleaner(page, errors);

        // before a key nothing plays and nothing is fetched; after one a playlist song plays, a konbini plays its
        // own song and outside the song resumes, a drink's track plays while its effect lasts
        await cleanly('music-play', async () => {
            await boot(page, url(QUIET));
            const before = await page.evaluate(`({ st: ${M_STATE}, locked: __t.s.sound.locked })`);
            need(before.locked && before.st.voices.length === 0 && reqs.length === 0, { beforeAKey: before, reqs });
            await hold(page, 'Shift', '!__t.s.sound.locked');
            need(await until(page, M_SONG, 8000), { noSong: await page.evaluate(M_STATE) });
            need(await loudness(page) > 0.001, 'no signal from the sound manager while a song plays');
            const song = (await page.evaluate(M_STATE)).track;
            const home = await page.evaluate('__t.pos()');

            // into a konbini (a room the game's own Music.ROOMS gives a track)
            const shop = await page.evaluate(() => {
                const rule = Music.ROOMS[0], key = Object.keys(__t.rm.rooms).find(k => rule.match.test(k));
                if (!key) return null;
                const t = __t.s.config.rooms[key].transporters[0] || { gridX: 1, gridY: 1 };
                __t.place(key, t.gridX, t.gridY);
                const { w, h } = __t.size();
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (__t.free(x, y) && !__t.portal(x, y)) { __t.place(key, x, y); return { key, track: rule.track }; }
                return null;
            });
            need(shop, 'no room for Music.ROOMS[0] with a free cell');
            need(await until(page, `${M_STATE}.track === ${JSON.stringify(shop.track)}`, 5000), { konbini: shop, st: await page.evaluate(M_STATE) });
            need(await until(page, `${M_STATE}.voices.length === 1 && __t.s.music.song.seek > 0`, 5000), { songNotFreedUnderTheKonbini: await page.evaluate(M_STATE) });
            const paused = await page.evaluate('__t.s.music.song.seek');
            await page.evaluate(({ room, x, y }) => __t.place(room, x, y), home);
            need(await until(page, `${M_STATE}.track === ${JSON.stringify(song)}`, 5000), { backOutside: await page.evaluate(M_STATE) });
            const resumed = await page.evaluate(`${M_STATE}.voices.find(v => v.key === ${JSON.stringify(song)}).seek`);
            need(resumed >= paused - 0.05 && resumed < paused + 2, { paused, resumed });

            // a drink: the track of its item while its effect lasts, then the song again from where it was
            for (const id of ['zone-energy', 'highball']) {
                const want = await page.evaluate((id) => { const s = __t.s; s.shop.items[id] = (s.shop.items[id] || 0) + 1; s.shop.use(id); return s.shop.itemById(id).music; }, id);
                need(want, `${id} has no music`);
                need(await until(page, `${M_STATE}.track === ${JSON.stringify(want)} && ${M_STATE}.voices.some(v => v.key === ${JSON.stringify(want)} && v.playing)`, 5000), { drink: id, st: await page.evaluate(M_STATE) });
                need(await until(page, `${M_STATE}.voices.length === 1`, 5000), { drinkTrackNotAlone: await page.evaluate(M_STATE) });
                const was = await page.evaluate('__t.s.music.song.seek');
                await page.evaluate(() => { const fx = __t.s.shop.effects.drink; fx.until = __t.s.shop.now() - 1; });
                need(await until(page, M_SONG, 8000), { notBackFrom: id, st: await page.evaluate(M_STATE) });
                const now = await page.evaluate(`${M_STATE}.voices.find(v => v.key === ${JSON.stringify(song)}).seek`);
                need(now >= was - 0.05 && now < was + 4, { resumedAt: now, pausedAt: was });
            }
            const counts = reqs.reduce((m, f) => ((m[f] = (m[f] || 0) + 1), m), {});
            need(Object.values(counts).every(n => n === 1), { fetchedMoreThanOnce: counts });
            need(counts[song + '.mp3'] === 1 && counts['song-3.mp3'] === 1 && counts['discotek.mp3'] === 1 && counts['drunk.mp3'] === 1, { requests: counts });
        });

        // the menu with real keys: on Music, left lowers the level by one, ENTER takes it to 0 and back
        await cleanly('music-menu', async () => {
            need(await until(page, M_SONG, 8000), { noSongForTheMenu: await page.evaluate(M_STATE) });
            need(await press(page, 'Escape', '__t.s.menuManager.isVisible()'), 'ESC did not open the menu');
            const row = await page.evaluate("__t.s.menuManager.options.findIndex(o => o.slider === 'music')");
            need(row >= 0, 'no Music row');
            need((await menu.moveTo(page, row)).at === row, 'the cursor did not reach the Music row');
            const level = await page.evaluate("__t.s.audioSettings.level('music')");
            need(await press(page, 'ArrowLeft', `__t.s.audioSettings.level('music') === ${level - 1}`), 'left did not lower the music');
            const after = await page.evaluate(`({ saved: JSON.parse(localStorage.getItem('gamev2_audio')), st: ${M_STATE}, lit: __t.s.menuManager.options[${row}].segments.filter(g => g.fillColor !== MenuManager.SEGMENT.unlit).length })`);
            need(after.saved.music === level - 1 && after.lit === level - 1, { afterLeft: after });
            need(await until(page, `${M_STATE}.voices.every(v => Math.abs(v.volume - v.fade * AudioSettings.gain(${level - 1})) < 1e-6)`, 2000), { volumeDidNotFollow: await page.evaluate(M_STATE) });
            need(await press(page, 'd', `__t.s.audioSettings.level('music') === ${level}`), 'D did not raise the music');
            const bars = await page.evaluate(SLIDER_BOXES);
            const inside = (b) => b.x0 >= 0 && b.y0 >= 0 && b.x1 <= bars.w && b.y1 <= bars.h;
            need(bars.rows.length === 2 && bars.rows.every(r => inside(r.label) && r.segments.length === 10 && r.segments.every(inside)), { bars });
            await page.screenshot({ path: path.join(SHOTS, 'regress_music_menu.png') });
            need(await press(page, 'Enter', "__t.s.audioSettings.level('music') === 0"), 'ENTER did not mute the music');
            need(await until(page, `${M_STATE}.voices.length === 0`, 2000), { stillPlaying: await page.evaluate(M_STATE) });
            need(await loudness(page) < 1e-4, 'a signal with the music at 0');
            need(await page.evaluate('__t.s.menuManager.isVisible()'), 'the menu closed on a slider row');
            need(await press(page, 'Enter', `__t.s.audioSettings.level('music') === ${level}`), 'ENTER did not bring the music back');
            need(await until(page, M_SONG, 8000), { noSongAfterUnmute: await page.evaluate(M_STATE) });
            await press(page, 'Escape', '!__t.s.menuManager.isVisible()');
        });
    });

    // on a phone a tap on a segment sets that level
    await profile('music-phone', { music: true, touch: true, mobile: true, width: 844, height: 390 }, async ({ page, url, errors }) => {
        await check('music-phone-tap', async () => {
            await boot(page, url(`${QUIET}&touch=1`));
            const button = await page.evaluate(() => {
                const s = __t.s, b = s.menuButton, ui = s.uiScale, r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
                const z = ui.hudZoom, cam = ui.hudCamera || s.cameras.main;
                return { x: Math.round(r.left + (cam.x + (b.x - b.width / 2) * z) * k), y: Math.round(r.top + b.y * z * k) };
            });
            need(await tap(page, button, '__t.s.menuManager.isVisible()'), { menuDidNotOpen: button });
            need(await until(page, M_SONG, 8000), { aTapDidNotStartTheMusic: await page.evaluate(M_STATE) });
            const bars = await page.evaluate(SLIDER_BOXES);
            const row = bars.rows.find(r => r.slider === 'music');
            need(row, { noMusicRow: bars });
            const inside = (b) => b.x0 >= 0 && b.y0 >= 0 && b.x1 <= bars.w && b.y1 <= bars.h;
            need(row.segments.every(inside), { offScreen: row.segments });
            const seg = row.segments[2], at = { x: Math.round((seg.x0 + seg.x1) / 2), y: Math.round((seg.y0 + seg.y1) / 2) };
            need(await tap(page, at, "__t.s.audioSettings.level('music') === 3"), { tapDidNotSetTheLevel: at, level: await page.evaluate("__t.s.audioSettings.level('music')") });
            need(await page.evaluate('__t.s.menuManager.isVisible()'), 'the tap closed the menu');
            need(await until(page, `${M_STATE}.voices.every(v => Math.abs(v.volume - v.fade * AudioSettings.gain(3)) < 1e-6)`, 2000), { volumeDidNotFollow: await page.evaluate(M_STATE) });
            await page.screenshot({ path: path.join(SHOTS, 'regress_music_menu_phone.png') });
            need(errors.length === 0, { errors });
        });
    });
}

async function phones() {
    await profile('phone-landscape', { touch: true, mobile: true, width: 844, height: 390 }, async ({ page, context, url, errors }) => {
        const cleanly = cleaner(page, errors);
        await cleanly('phone-landscape-touch', async () => {
            await boot(page, url(`${QUIET}&touch=1`));
            await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y)', 2000);
            const st = await page.evaluate(() => {
                const { s } = __t, r = window.game.canvas.getBoundingClientRect();
                const pad = document.querySelector('#touch-controls .tc-padzone'), pr = pad && pad.getBoundingClientRect();
                const arrows = pad ? [...pad.querySelectorAll('.tc-pad')].map(b => { const q = b.getBoundingClientRect(); return { label: b.textContent, x: q.left + q.width / 2, y: q.top + q.height / 2 }; }) : [];
                const a = document.querySelector('#touch-controls .tc-a'), ar = a && a.getBoundingClientRect();
                const box = (sel) => { const el = document.querySelector('#touch-controls ' + sel), q = el && el.getBoundingClientRect(); return q && [q.left, q.top, q.right, q.bottom]; };
                return { win: [window.innerWidth, window.innerHeight], doc: document.documentElement.scrollWidth,
                    canvas: [r.left, r.top, r.right, r.bottom].map(v => Math.round(v * 10) / 10),
                    controls: s.touchControls.enabled, pad: pr && [pr.left, pr.top, pr.right, pr.bottom], a: ar && [ar.left, ar.top, ar.right, ar.bottom], arrows,
                    b: box('.tc-b'), sprint: box('.tc-sprint'),
                    hud: __t.hud(), bar: s.hudBarHeight, row: UI.HUD_HEIGHT, zoom: [s.cameras.main.zoom, s.uiScale.hudZoom], screen: __t.onScreen(), pos: __t.pos(),
                    menuRight: (s.menuButton.x) * s.uiScale.hudZoom, wallet: (s.hudMoneyText.x + s.hudMoneyText.width), menuLeft: s.menuButton.x - s.menuButton.width,
                    view: s.cameras.main.width };
            });
            need(st.win[0] === 844 && st.win[1] === 390 && st.doc <= 844, { layoutViewportWidened: st.win, doc: st.doc });
            need(st.canvas[0] >= -0.5 && st.canvas[1] >= -0.5 && st.canvas[2] <= st.win[0] + 0.5 && st.canvas[3] <= st.win[1] + 0.5 && st.canvas[3] - st.canvas[1] >= st.win[1] - 1, { canvasDoesNotFit: st.canvas, win: st.win });
            need(st.controls && st.pad && st.a && st.arrows.length === 4, { noTouchControls: st });
            const inWin = (b) => b[0] >= 0 && b[1] >= 0 && b[2] <= st.win[0] && b[3] <= st.win[1];
            need(inWin(st.pad) && inWin(st.a), { controlsOffScreen: [st.pad, st.a], win: st.win });
            // sprint is the button that is held: the big pill on the bottom row, level with the d-pad's foot, below
            // and left of A; B is the small one above A (issue #225)
            need(st.b && st.sprint && inWin(st.b) && inWin(st.sprint), { buttonsOffScreen: [st.b, st.sprint], win: st.win });
            const wide = (q) => q[2] - q[0], high = (q) => q[3] - q[1];
            need(Math.abs(st.sprint[3] - st.pad[3]) < 0.5 && st.sprint[1] > st.a[3] && st.sprint[0] < st.a[0], { sprintNotOnTheBottomRow: st.sprint, a: st.a, pad: st.pad });
            need(st.b[3] < st.a[1] && st.b[0] > st.a[0] && st.b[2] < st.a[2], { bNotAboveA: st.b, a: st.a });
            need(wide(st.sprint) > wide(st.a) && high(st.sprint) > high(st.b) && wide(st.b) < wide(st.a) && wide(st.b) >= 40, { sizes: { sprint: st.sprint, a: st.a, b: st.b } });
            need(st.hud.oneRow && st.bar === st.row && st.hud.shown, { hudNotOneRow: st.hud, bar: st.bar, row: st.row });
            need(st.wallet <= st.menuLeft, { walletUnderMenuButton: [st.wallet, st.menuLeft] });
            need(st.screen.visible && st.screen.inView && st.screen.inWindow, { playerOffScreen: st.screen });
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone.png') });

            // a real, held touch on the d-pad arrow that points somewhere the player can go
            const way = await page.evaluate('__t.wayOut()');
            need(way, { nowhereToStep: st.pos });
            const glyph = { '1,0': '▶', '-1,0': '◀', '0,1': '▼', '0,-1': '▲' }[`${way.dx},${way.dy}`];
            const arrow = st.arrows.find(a => a.label === glyph);
            need(arrow, { noArrow: glyph, arrows: st.arrows });
            const cdp = await context.newCDPSession(page);
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: Math.round(arrow.x), y: Math.round(arrow.y) }] });
            const going = await until(page, '__t.s.player.isMoving', 2000);
            const held = await page.evaluate('({ state: Object.assign({}, __t.s.touchControls.state), pressed: [...document.querySelectorAll("#touch-controls .tc-pressed")].map(b => b.textContent) })');
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
            await idle(page);
            const moved = await page.evaluate('({ pos: __t.pos(), state: Object.assign({}, __t.s.touchControls.state), overlays: __t.overlays(), controls: __t.s.touchControls.enabled })');
            const steps = (moved.pos.x - st.pos.x) * way.dx + (moved.pos.y - st.pos.y) * way.dy;
            need(going && held.pressed.join() === glyph, { dpadDidNotTakeTheTouch: held, glyph });
            need(steps >= 1 && steps <= 2 && (way.dx ? moved.pos.y === st.pos.y : moved.pos.x === st.pos.x), { dpadDidNotMoveThePlayer: moved.pos, from: st.pos, way });
            need(!Object.values(moved.state).some(Boolean) && moved.overlays.length === 0 && moved.controls, { afterTouch: moved });
            // a held touch on the sprint pill is SHIFT held, and nothing else
            const run = { x: Math.round((st.sprint[0] + st.sprint[2]) / 2), y: Math.round((st.sprint[1] + st.sprint[3]) / 2) };
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [run] });
            const shift = await until(page, '__t.s.inputHandler.shiftKey.isDown', 1500);
            const running = await page.evaluate('({ state: Object.assign({}, __t.s.touchControls.state), pressed: [...document.querySelectorAll("#touch-controls .tc-pressed")].map(b => b.textContent), overlays: __t.overlays() })');
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
            const let_go = await until(page, '!__t.s.inputHandler.shiftKey.isDown && !__t.s.touchControls.state.sprint', 1500);
            need(shift && running.state.sprint && running.pressed.join() === '»' && running.overlays.length === 0, { sprintDidNotTakeTheTouch: running, shift });
            need(let_go, 'the sprint pill stayed held after the touch ended');
            // the A / B buttons are real touches too: B opens the menu and closes it again
            const b = await page.evaluate('(r => ({ x: r.left + r.width / 2, y: r.top + r.height / 2 }))(document.querySelector("#touch-controls .tc-b").getBoundingClientRect())');
            need(await tap(page, b, '__t.s.menuManager.isVisible()'), 'a tap on B did not open the menu');
            need(await tap(page, b, '!__t.s.menuManager.isVisible()'), 'a second tap on B did not close the menu');

            // the desk on the touch pad (#459): the d-pad bumps it and moves the pick, A takes the job, B leaves
            const keptCareer = await page.evaluate(() => {
                const { s, rm } = __t, lobby = Career.where(s.config)[0], kept = s.shop.career;
                if (!lobby) return { kept, desk: null };
                const mat = s.config.rooms[lobby.room].transporters[0];
                __t.place(lobby.room, mat.gridX, mat.gridY - 1);
                s.shop.career = null;
                const { w, h } = __t.size();
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    if (!__t.open(x, y) || !__t.quiet(x, y, 0)) continue;
                    for (const [dx, dy] of __t.DIRS) {
                        const hit = rm.interactionAt(x + dx, y + dy, 'career');
                        if (hit && hit.kind === 'desk' && !__t.free(x + dx, y + dy)) return __t.place(lobby.room, x, y) && { kept, desk: { x, y, dx, dy }, line: Career.signOn(null, 'designer').line };
                    }
                }
                return { kept, desk: null };
            });
            const desk = keptCareer.desk;
            need(desk, 'no desk with a free cell in front of it in the first tower lobby');
            await idle(page);
            {
                const NAME = { '1,0': 'right', '-1,0': 'left', '0,1': 'down', '0,-1': 'up' }, GLYPH = { right: '▶', left: '◀', down: '▼', up: '▲' };
                const at = (dir) => { const a = st.arrows.find(q => q.label === GLYPH[dir]); return { x: Math.round(a.x), y: Math.round(a.y) }; };
                const deskShown = () => page.evaluate('(c => ({ state: c.state, pick: c.pick, hint: c.hintText ? c.hintText.text : null, overlays: __t.overlays(), menu: __t.s.menuManager.isVisible(), career: __t.s.shop.career, toast: __t.s.shop.toastText() }))(__t.s.career)');
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at(NAME[`${desk.dx},${desk.dy}`])] });
                const asked = await until(page, '__t.s.career.state === "desk"', 2000);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                need(asked && await until(page, '__t.keysUp()', 5000), { dpadBumpDidNotOpenTheDesk: await deskShown() });
                need((await deskShown()).hint === 'd-pad to choose    A to take the job    B to leave', { deskHint: await deskShown() });
                await frames(page);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at('down')] });
                const moved = await until(page, '__t.s.career.pick === 1', 1500);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                need(moved && await until(page, '__t.keysUp()', 5000), { downDidNotMoveThePick: await deskShown() });
                await frames(page);
                await page.screenshot({ path: path.join(SHOTS, 'regress_phone_career_desk.png') });
                const tapA = { x: Math.round((st.a[0] + st.a[2]) / 2), y: Math.round((st.a[1] + st.a[3]) / 2) };
                need(await tap(page, tapA, `!__t.s.career.isActive() && __t.s.shop.toastText() === ${JSON.stringify(keptCareer.line)}`), { aDidNotHire: await deskShown() });
                need((await deskShown()).career.job === 'designer', { notTheDesigner: await deskShown() });
                // again, and B leaves: the menu stays shut
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at(NAME[`${desk.dx},${desk.dy}`])] });
                const again = await until(page, '__t.s.career.state === "desk"', 2000);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                need(again && await until(page, '__t.keysUp()', 5000), { secondDpadBumpDidNotOpenTheDesk: await deskShown() });
                need(await tap(page, b, '!__t.s.career.isActive()'), 'a tap on B did not leave the desk');
                const shut = await deskShown();
                need(shut.overlays.length === 0 && !shut.menu, { afterB: shut });
                await page.evaluate((k) => { __t.s.shop.career = k; __t.s.shop.save(); }, keptCareer.kept);
            }

            // a shift at work on the touch pad (issue #226): the d-pad bumps the lift, sits at a desk and bumps its computer
            // (#454), and types; A starts, B clocks off and leaves
            const job = await page.evaluate(() => {
                const { s, rm } = __t, lobby = Career.where(s.config)[0];
                if (!lobby) return null;
                const mat = s.config.rooms[lobby.room].transporters[0];
                __t.place(lobby.room, mat.gridX, mat.gridY - 1);
                s.shop.career = Career.signOn(null).career;    // the staff pass
                const { w, h } = __t.size();
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    if (!__t.open(x, y) || !__t.quiet(x, y, 0)) continue;
                    for (const [dx, dy] of __t.DIRS) {
                        const hit = rm.interactionAt(x + dx, y + dy, 'career');
                        if (hit && hit.kind === 'lift' && !__t.free(x + dx, y + dy)) return __t.place(lobby.room, x, y) && { x, y, dx, dy, money: s.shop.money, pay: Career.LEVELS[0].pay };
                    }
                }
                return null;
            });
            need(job, 'no lift with a free cell in front of it in the first tower lobby');
            await idle(page);
            const NAME = { '1,0': 'right', '-1,0': 'left', '0,1': 'down', '0,-1': 'up' }, GLYPH = { right: '▶', left: '◀', down: '▼', up: '▲' };
            const VEC = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
            const at = (dir) => { const a = st.arrows.find(q => q.label === GLYPH[dir]); return { x: Math.round(a.x), y: Math.round(a.y) }; };
            const lifted = () => until(page, '!Object.values(__t.s.touchControls.state).some(Boolean)', 1500);
            const work = () => page.evaluate('(c => ({ state: c.state, at: c.at, merged: c.merged, seq: c.seq.slice(), status: c.statusText ? c.statusText.text : null, hint: c.hintText ? c.hintText.text : null, failed: __t.flashed["BUILD FAILED"] || 0 }))(__t.s.career)');
            // the d-pad bump asks which floor (#452): B leaves, and a tap on the office's row takes the lift there
            const dpadBump = async () => {
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at(NAME[`${job.dx},${job.dy}`])] });
                const asked = await until(page, '__t.s.career.state === "lift"', 2000);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                return asked && await lifted() && await until(page, '__t.keysUp()', 5000);
            };
            need(await dpadBump(), { dpadBumpDidNotAsk: await work(), overlays: await page.evaluate('__t.overlays()') });
            need((await work()).hint === 'd-pad to choose    A to go    B to leave', { liftHint: await work() });
            await frames(page);
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_career_lift.png') });
            need(await tap(page, b, '!__t.s.career.isActive()'), 'a tap on B did not leave the lift');
            const still = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays(), menu: __t.s.menuManager.isVisible() })');
            need(still.overlays.length === 0 && !still.menu && still.pos.x === job.x && still.pos.y === job.y, { afterBInTheLift: still, job });
            need(await dpadBump(), 'the second d-pad bump did not ask');
            await frames(page);
            // where the office's row is drawn, in CSS px: the overlay camera zooms about its origin (UIScale)
            const officeRow = await page.evaluate(() => {
                const s = __t.s, c = s.career, ui = s.uiScale && s.uiScale.camera && s.uiScale.camera.visible ? s.uiScale.camera : s.cameras.main;
                const hit = c.floorRows[0].hit, r = window.game.canvas.getBoundingClientRect(), k = r.width / window.game.canvas.width;
                const ox = ui.originX * ui.width, oy = ui.originY * ui.height;
                return { x: Math.round(r.left + (ui.x + ox + (hit.x - ox) * ui.zoom) * k), y: Math.round(r.top + (ui.y + oy + (hit.y - oy) * ui.zoom) * k),
                    office: { room: c.floors[0].room, x: c.floors[0].x, y: c.floors[0].y } };
            });
            need(await tap(page, officeRow, '!__t.s.career.isActive()'), { aTapOnTheRowDidNotTakeTheLift: officeRow });
            need(await until(page, `__t.idle() && __t.pos().room === ${JSON.stringify(officeRow.office.room)}`, 5000), { notOnTheOfficeFloor: await page.evaluate('__t.pos()'), officeRow });
            const upstairs = await page.evaluate('__t.pos()');
            need(upstairs.x === officeRow.office.x && upstairs.y === officeRow.office.y, { notOnTheOfficeStop: upstairs, officeRow });
            // no shift starts at a lift: the office computer opens it (#454), the d-pad onto a chair and ▲
            const seat = await touchLogOn(page, cdp, at);
            await frames(page);
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_career_ready.png') });
            need(/^A to start {4}B to leave$/.test((await work()).hint), { readyHint: await work() });
            const tapA = { x: Math.round((st.a[0] + st.a[2]) / 2), y: Math.round((st.a[1] + st.a[3]) / 2) };
            need(await tap(page, tapA, '__t.s.career.state === "playing"'), 'a tap on A did not start the shift');
            await page.evaluate('__t.flashed = {}');
            const row = await work();
            need(row.at === 0 && row.hint === 'd-pad to type    B to clock off', { playingHint: row });
            // every arrow of the first ticket is a touch on the d-pad. The first one rolls off its arrow into the
            // diagonal beside it before it lifts (away from the arrow wanted next): that is not a press, and no miss
            const centre = { x: (st.pad[0] + st.pad[2]) / 2, y: (st.pad[1] + st.pad[3]) / 2 };
            for (let i = 0; i < row.seq.length; i++) {
                const dir = row.seq[i], last = i === row.seq.length - 1;
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at(dir)] });
                const took = await until(page, last ? '__t.s.career.merged === 1' : `__t.s.career.at === ${i + 1}`, 1500);
                need(took, { dpadArrowNotTyped: dir, at: i, now: await work() });
                if (i === 0) {
                    const side = ['up', 'down', 'left', 'right'].find(d => VEC[d][0] * VEC[dir][0] + VEC[d][1] * VEC[dir][1] === 0 && d !== row.seq[1]);
                    const reach = Math.hypot(at(dir).x - centre.x, at(dir).y - centre.y) * Math.SQRT1_2;
                    const corner = { x: Math.round(centre.x + (VEC[dir][0] + VEC[side][0]) * reach), y: Math.round(centre.y + (VEC[dir][1] + VEC[side][1]) * reach) };
                    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [corner] });
                    const both = await until(page, `__t.s.touchControls.state.${dir} && __t.s.touchControls.state.${side}`, 1500);
                    await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
                    const rolled = await work();
                    need(both && rolled.at === 1 && rolled.merged === 0 && rolled.status !== 'BUILD FAILED' && rolled.failed === 0, { rollingOffTheArrowWasAPress: rolled, dir, side, both });
                }
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                need(await lifted(), 'the d-pad stayed held after the touch ended');
            }
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_career.png') });
            // B clocks off with the one ticket paid, and B again leaves; the menu does not open on it
            need(await tap(page, b, '__t.s.career.state === "result"'), 'a tap on B did not clock off');
            const off = await page.evaluate('({ money: __t.s.shop.money, hint: __t.s.career.hintText.text, texts: __t.s.career.objs.filter(o => o.type === "Text" && o.visible).map(o => o.text) })');
            need(off.money === job.money + job.pay && off.texts.includes('CLOCKED OFF') && off.hint === 'A for another shift    B to leave', { clockedOff: off, job });
            need(await tap(page, b, '!__t.s.career.isActive()'), 'a second tap on B did not leave the shift');
            // tap() has seen B's key go up and two frames run: a menu that B wrongly opened would be up by now
            const out = await page.evaluate('({ pos: __t.pos(), overlays: __t.overlays(), controls: __t.s.touchControls.enabled })');
            need(out.overlays.length === 0 && out.pos.room === seat.room && out.pos.x === seat.chair.x && out.pos.y === seat.chair.y && out.controls, { afterTheShift: out, chair: seat.chair });
            need(errors.length === 0, { errors });
        });

        // the Designer's shift on the touch pad (#460): the d-pad sits at a desk and bumps its computer (#454) and moves the block, a thumb rolled
        // into a diagonal moves nothing more, A starts and snaps, B clocks off and leaves
        await cleanly('phone-landscape-designer', async () => {
            const pad = await page.evaluate(() => {
                const box = (sel) => { const q = document.querySelector('#touch-controls ' + sel).getBoundingClientRect(); return { x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) }; };
                const zone = document.querySelector('#touch-controls .tc-padzone').getBoundingClientRect();
                return { arrows: [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].map(b => { const q = b.getBoundingClientRect(); return { label: b.textContent, x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) }; }),
                    a: box('.tc-a'), b: box('.tc-b'), centre: { x: (zone.left + zone.right) / 2, y: (zone.top + zone.bottom) / 2 } };
            });
            const kept = await page.evaluate('({ career: __t.s.shop.career, money: __t.s.shop.money })');
            const cdp = await context.newCDPSession(page);
            try {
                const job = await page.evaluate(() => {
                    const { s } = __t;
                    s.shop.career = Career.signOn(null, 'designer').career;
                    return { money: s.shop.money, pay: Career.job('designer').levels[0].pay };
                });
                const GLYPH = { right: '▶', left: '◀', down: '▼', up: '▲' };
                const VEC = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
                const at = (dir) => { const a = pad.arrows.find(q => q.label === GLYPH[dir]); return { x: a.x, y: a.y }; };
                const lifted = () => until(page, '!Object.values(__t.s.touchControls.state).some(Boolean) && __t.keysUp()', 1500);
                const work = () => page.evaluate('(c => ({ state: c.state, merged: c.merged, hint: c.hintText ? c.hintText.text : null, layout: c.layout && { x: c.layout.x, y: c.layout.y, done: c.layout.done }, solve: c.layout ? DesignerLayout.solve(c.layout) : [], misaligned: __t.flashed["MISALIGNED"] || 0 }))(__t.s.career)');
                // the d-pad onto a desk's chair and ▲ on its computer (#454): the Designer's ready screen
                await touchLogOn(page, cdp, at);
                need(await tap(page, pad.a, '__t.s.career.state === "playing"'), 'a tap on A did not start the Designer\'s shift');
                await page.evaluate('__t.flashed = {}');
                const start = await work();
                need(start.layout && start.hint === 'd-pad to move    A to snap    B to clock off', { designerPlayingHint: start });
                let x = start.layout.x, y = start.layout.y, done = 0;
                for (let i = 0; i < start.solve.length; i++) {
                    const input = start.solve[i], last = i === start.solve.length - 1;
                    if (input === 'snap') {
                        need(await tap(page, pad.a, last ? '__t.s.career.merged === 1' : `__t.s.career.layout.done === ${done + 1}`), { aDidNotSnap: await work() });
                        done++;
                        continue;
                    }
                    x += VEC[input][0]; y += VEC[input][1];
                    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at(input)] });
                    need(await until(page, `__t.s.career.layout.x === ${x} && __t.s.career.layout.y === ${y}`, 1500), { dpadDidNotMoveTheBlock: input, at: i, now: await work() });
                    if (i === 0) {
                        // the thumb rolls into the diagonal on the side that does not help: not a step
                        const side = await page.evaluate((dir) => ['up', 'down', 'left', 'right'].find(d => d !== dir && DesignerLayout.OPPOSITE[d] !== dir && !DesignerLayout.helps(__t.s.career.layout, d)), input);
                        const reach = Math.hypot(at(input).x - pad.centre.x, at(input).y - pad.centre.y) * Math.SQRT1_2;
                        const corner = { x: Math.round(pad.centre.x + (VEC[input][0] + VEC[side][0]) * reach), y: Math.round(pad.centre.y + (VEC[input][1] + VEC[side][1]) * reach) };
                        await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [corner] });
                        const both = await until(page, `__t.s.touchControls.state.${input} && __t.s.touchControls.state.${side}`, 1500);
                        await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
                        const rolled = await work();
                        need(both && rolled.layout.x === x && rolled.layout.y === y && rolled.misaligned === 0, { rollingOffTheArrowMovedTheBlock: rolled, input, side, both });
                        await page.screenshot({ path: path.join(SHOTS, 'regress_phone_designer.png') });
                    }
                    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                    need(await lifted(), 'the d-pad stayed held after the touch ended');
                    await frames(page);
                }
                // B clocks off with the one ticket paid, and B again leaves; the menu does not open on it
                need(await tap(page, pad.b, '__t.s.career.state === "result"'), 'a tap on B did not clock off the Designer\'s shift');
                const off = await page.evaluate('({ money: __t.s.shop.money, texts: __t.s.career.objs.filter(o => o.type === "Text" && o.visible).map(o => o.text) })');
                need(off.money === job.money + job.pay && off.texts.includes('CLOCKED OFF') && off.texts.includes('1/5 merged'), { designerClockedOff: off, job });
                need(await tap(page, pad.b, '!__t.s.career.isActive()'), 'a second tap on B did not leave the Designer\'s shift');
                const out = await page.evaluate('({ overlays: __t.overlays(), menu: __t.s.menuManager.isVisible() })');
                need(out.overlays.length === 0 && !out.menu, { afterTheDesignersShift: out });
            } finally {
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }).catch(() => {});
                await page.evaluate((k) => {
                    const { s } = __t;
                    if (s.career.isActive()) s.career.leave();
                    s.shop.career = k.career; s.shop.money = k.money; s.shop.save(); s.updateHUD();
                }, kept).catch(() => {});
            }
            need(errors.length === 0, { errors });
        });

        // the other Devhouse on the phone: the bar has no room for the whole name there, and says the floor
        await cleanly('phone-landscape-devhouse', async () => {
            const house = await devhouseEnter(page, 'DevhouseOsaka1F');
            const bar = await page.evaluate('__t.hud()');
            need(bar.oneRow && bar.room.startsWith(house.brief), { floorNotOnTheBar: bar, expected: house.brief });
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_devhouse.png') });
            await devhouseStair(page, house);
            need(errors.length === 0, { errors });
        });

        // the widest Devhouse floor on the phone (#552): Shiogama 1F is 14 cells across, its floor on the bar
        await cleanly('phone-landscape-devhouse-wide', async () => {
            const house = await devhouseEnter(page, 'DevhouseShiogama1F');
            const bar = await page.evaluate('__t.hud()');
            need(bar.oneRow && bar.room.startsWith(house.brief), { floorNotOnTheBar: bar, expected: house.brief });
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_devhouse_wide.png') });
            await page.evaluate('__t.home()');
            need(errors.length === 0, { errors });
        });

        // the Family Mart on the phone (issue #374): in, the till, out, all on the d-pad, its list closed with B
        await cleanly('phone-landscape-family-mart', async () => {
            const arrows = await page.evaluate(() => [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].map(b => { const q = b.getBoundingClientRect(); return { label: b.textContent, x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) }; }));
            const b = await page.evaluate('(r => ({ x: r.left + r.width / 2, y: r.top + r.height / 2 }))(document.querySelector("#touch-controls .tc-b").getBoundingClientRect())');
            const GLYPH = { '1,0': '▶', '-1,0': '◀', '0,1': '▼', '0,-1': '▲' };
            const cdp = await context.newCDPSession(page);
            const touch = async (dx, dy, expr) => {
                const a = arrows.find(q => q.label === GLYPH[`${dx},${dy}`]);
                need(a, { noArrow: GLYPH[`${dx},${dy}`], arrows });
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: a.x, y: a.y }] });
                const ok = await until(page, expr, 2000);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                need(await until(page, '!Object.values(__t.s.touchControls.state).some(Boolean) && __t.keysUp()', 1500), 'the d-pad stayed held after the touch ended');
                await frames(page);
                return ok;
            };
            try {
                await familyMart(page, {
                    step: async (dx, dy) => { await idle(page); await touch(dx, dy, '__t.s.player.isMoving || __t.rm.isTransitioning'); await idle(page); },
                    bump: (dx, dy, expr) => touch(dx, dy, expr),
                    close: () => tap(page, b, '!__t.s.shop.isVisible()'),
                }, 'regress_phone_family_mart.png');
            } finally { await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }).catch(() => {}); }
            need(errors.length === 0, { errors });
        });

        // the Software Architect's shift on the touch pad (#491): taps on the board, then the d-pad and A; B clocks off
        await cleanly('phone-landscape-architect', async () => {
            const st = await page.evaluate(() => {
                const mid = (q) => ({ x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) });
                return { arrows: [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].map(b => Object.assign({ label: b.textContent }, mid(b.getBoundingClientRect()))),
                    pad: (q => [q.left, q.top, q.right, q.bottom])(document.querySelector('#touch-controls .tc-padzone').getBoundingClientRect()),
                    a: mid(document.querySelector('#touch-controls .tc-a').getBoundingClientRect()), b: mid(document.querySelector('#touch-controls .tc-b').getBoundingClientRect()) };
            });
            const GLYPH = { right: '▶', left: '◀', down: '▼', up: '▲' };
            const VEC = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
            const arrow = (dir) => { const a = st.arrows.find(q => q.label === GLYPH[dir]); need(a, { noArrow: dir, st }); return { x: a.x, y: a.y }; };
            const cdp = await context.newCDPSession(page);
            const lifted = () => until(page, '!Object.values(__t.s.touchControls.state).some(Boolean) && __t.keysUp()', 1500);
            const kept = await page.evaluate((scale) => {
                const { s } = __t, kept = { career: s.shop.career, money: s.shop.money, min: Career.MIN_CLOCK_MS, arrow: Career.ARROW_MS };
                s.shop.career = Career.signOn(null, 'architect').career; s.shop.save();
                Career.MIN_CLOCK_MS *= scale; Career.ARROW_MS *= scale;
                return kept;
            }, SCALE);
            try {
                const job = await page.evaluate(() => {
                    const { s } = __t;
                    return { money: s.shop.money, pay: Career.job('architect').levels[0].pay };
                });
                const work = () => page.evaluate('(c => ({ state: c.state, merged: c.merged, board: c.board, hint: c.hintText ? c.hintText.text : null, money: __t.s.shop.money, overlays: __t.overlays(), menu: __t.s.menuManager.isVisible(), texts: c.objs.filter(o => o.type === "Text" && o.visible).map(o => o.text) }))(__t.s.career)');
                // the d-pad onto a desk's chair and ▲ on its computer (#454): the architect's ready screen
                await touchLogOn(page, cdp, arrow);
                need(await tap(page, st.a, '__t.s.career.state === "playing"'), 'a tap on A did not start the shift');
                const start = await work();
                need(start.hint === 'd-pad to move    A or tap two boxes to link or cut    B to clock off', { playingHint: start });
                // the inputs solve plays, with the board each one leaves and, for an act, the cell's centre in CSS px
                const solve = () => page.evaluate(() => {
                    const s = __t.s, c = s.career, A = ArchitectDiagram, r = s.game.canvas.getBoundingClientRect();
                    let b = c.board;
                    return A.solve(c.tickets[c.merged].spec, b).map(input => {
                        b = input === 'act' ? A.act(b) : A.move(b, input);
                        const hit = c.diagram.cells[b.cursor.y * A.COLS + b.cursor.x], p = s.uiScale.project(hit.x, hit.y);
                        return { input, after: JSON.stringify(b), cursor: b.cursor,
                            at: { x: Math.round(r.left + p.x * r.width / s.game.canvas.width), y: Math.round(r.top + p.y * r.height / s.game.canvas.height) } };
                    });
                });
                const boardIs = (after) => `JSON.stringify(__t.s.career.board) === ${JSON.stringify(after)}`;
                // ticket 1: a tap on each cell solve acts on
                const taps = (await solve()).filter(q => q.input === 'act');
                for (let i = 0; i < taps.length; i++) {
                    const last = i === taps.length - 1;
                    need(await tap(page, taps[i].at, last ? '__t.s.career.merged === 1' : boardIs(taps[i].after)), { tapNotTaken: taps[i], at: i, now: await work() });
                }
                // ticket 2 on the pad: each step a held touch on its arrow, A for an act. The first touch rolls into the
                // diagonal beside it before it lifts: that is not a step
                const plan = await solve();
                const centre = { x: (st.pad[0] + st.pad[2]) / 2, y: (st.pad[1] + st.pad[3]) / 2 };
                let rolled = false;
                for (let i = 0; i < plan.length; i++) {
                    const { input, after } = plan[i], last = i === plan.length - 1;
                    const done = last ? '__t.s.career.merged === 2' : boardIs(after);
                    if (input === 'act') {
                        need(await tap(page, st.a, done), { aNotTaken: i, now: await work() });
                        continue;
                    }
                    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [arrow(input)] });
                    need(await until(page, done, 1500), { dpadStepNotTaken: input, at: i, now: await work() });
                    if (!rolled) {
                        rolled = true;
                        const c = plan[i].cursor, inside = (d) => { const x = c.x + VEC[d][0], y = c.y + VEC[d][1]; return x >= 0 && y >= 0 && x < 4 && y < 3; };
                        const across = ['up', 'down', 'left', 'right'].filter(d => VEC[d][0] * VEC[input][0] + VEC[d][1] * VEC[input][1] === 0);
                        const side = across.find(inside) || across[0];
                        const reach = Math.hypot(arrow(input).x - centre.x, arrow(input).y - centre.y) * Math.SQRT1_2;
                        const corner = { x: Math.round(centre.x + (VEC[input][0] + VEC[side][0]) * reach), y: Math.round(centre.y + (VEC[input][1] + VEC[side][1]) * reach) };
                        await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [corner] });
                        const both = await until(page, `__t.s.touchControls.state.${input} && __t.s.touchControls.state.${side}`, 1500);
                        await frames(page, 3);
                        const now = await work();
                        need(both && JSON.stringify(now.board) === after, { rollingRoundThePadMovedTheCursor: now.board.cursor, want: plan[i].cursor, input, side, both });
                    }
                    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                    need(await lifted(), 'the d-pad stayed held after the touch ended');
                    await frames(page);
                }
                need(rolled, 'the second ticket had no step on the pad');
                await page.screenshot({ path: path.join(SHOTS, 'regress_phone_architect.png') });
                // B clocks off with the two tickets paid, and B again leaves; the menu does not open on it
                need(await tap(page, st.b, '__t.s.career.state === "result"'), 'a tap on B did not clock off');
                const off = await work();
                need(off.money === job.money + 2 * job.pay && off.texts.includes('CLOCKED OFF') && off.texts.includes(`2/${5} merged`), { clockedOff: off, job });
                need(await tap(page, st.b, '!__t.s.career.isActive()'), 'a second tap on B did not leave the shift');
                const out = await work();
                need(out.overlays.length === 0 && !out.menu, { afterTheShift: out });
            } finally {
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }).catch(() => {});
                await page.evaluate((k) => {
                    Career.MIN_CLOCK_MS = k.min; Career.ARROW_MS = k.arrow;
                    const { s } = __t;
                    if (s.career.isActive()) s.career.leave();
                    s.shop.career = k.career; s.shop.money = k.money; s.shop.save(); s.updateHUD();
                    __t.home();
                }, kept).catch(() => {});
            }
            need(errors.length === 0, { errors });
        });

        // a streetcar on the phone: on and off with the d-pad, and its hints say "d-pad" (issue #245)
        await check('phone-landscape-tram', async () => {
            const arrows = await page.evaluate(() => [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].map(b => { const q = b.getBoundingClientRect(); return { label: b.textContent, x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) }; }));
            const GLYPH = { '1,0': '▶', '-1,0': '◀', '0,1': '▼', '0,-1': '▲' };
            need(Object.values(GLYPH).every(g => arrows.some(a => a.label === g)), { noDpad: arrows });
            const cdp = await context.newCDPSession(page);
            const pad = {
                down: (dx, dy) => { const a = arrows.find(q => q.label === GLYPH[`${dx},${dy}`]); return cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: a.x, y: a.y }] }); },
                up: () => cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }),
            };
            try {
                await streetcar(page, pad, { hint: 'd-pad', shot: 'regress_phone_tram.png' });
            } finally { await pad.up().catch(() => {}); }
            need(errors.length === 0, { errors });
        });

        // sitting down is a step like any other, so the d-pad does it: onto a sofa seen from the front (issue #227)
        await check('phone-landscape-seat', async () => {
            await page.evaluate('__t.reset()');   // whatever a failed check above left up
            const sofa = await page.evaluate(() => __t.seatSpot((seat) => seat.kind === 'sofa' && seat.pose.face === 'down', true));
            need(sofa, 'no sofa facing down with open floor before it and something solid behind it');
            await idle(page);
            const arrow = await page.evaluate((glyph) => {
                const b = [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].find(q => q.textContent === glyph), q = b && b.getBoundingClientRect();
                return q && { x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) };
            }, { '1,0': '▶', '-1,0': '◀', '0,1': '▼', '0,-1': '▲' }[`${sofa.dx},${sofa.dy}`]);
            need(arrow, { noArrowFor: sofa });
            const cdp = await context.newCDPSession(page);
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [arrow] });
            const there = await until(page, `__t.at(${sofa.x}, ${sofa.y}) && __t.idle() && __t.s.player.lift !== 0`, 2500);
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
            const sat = await page.evaluate('Object.assign(__t.seated(), { state: Object.assign({}, __t.s.touchControls.state), controls: __t.s.touchControls.enabled })');
            need(there && sat.seat && sat.seat.kind === 'sofa' && sat.lift === sat.seat.dy && sat.lift < 0 && sat.facing.join() === '0,1', { dpadDidNotSitThePlayerDown: sat, sofa });
            need(sat.art && sat.depth > sat.art.depth && sat.screen.visible && sat.screen.inView && sat.screen.inWindow && sat.overlays.length === 0 && sat.controls, { sat });
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_seat.png') });
            need(await until(page, '!Object.values(__t.s.touchControls.state).some(Boolean)', 1500), 'the d-pad stayed held after the touch ended');
            need(errors.length === 0, { errors });
        });

        // MOS Burger on the d-pad (issue #377): ◀ sits you on a chair, ◀ again opens the list at the table, a tap on A eats
        await cleanly('phone-landscape-mos', async () => {
            const kept = await page.evaluate(() => {
                const sh = __t.s.shop, k = { money: sh.money, energy: sh.energy, effects: Object.assign({}, sh.effects), used: Object.assign({}, sh.used) };
                sh.money = 5000; sh.energy = 0; sh.effects = {}; sh.save(); __t.s.updateHUD();
                return k;
            });
            try {
                await page.evaluate('__t.place("MosOsaka1", 9, 6)');
                await idle(page);
                const st = await page.evaluate(() => {
                    const left = [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].find(q => q.textContent === '◀'), l = left && left.getBoundingClientRect();
                    const a = document.querySelector('#touch-controls .tc-a'), ar = a && a.getBoundingClientRect();
                    return { left: l && { x: Math.round(l.left + l.width / 2), y: Math.round(l.top + l.height / 2) },
                        a: ar && { x: Math.round(ar.left + ar.width / 2), y: Math.round(ar.top + ar.height / 2) } };
                });
                need(st.left && st.a, { noControls: st });
                const cdp = await context.newCDPSession(page);
                const lifted = () => until(page, '!Object.values(__t.s.touchControls.state).some(Boolean)', 1500);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [st.left] });
                const there = await until(page, '__t.at(8, 6) && __t.idle() && __t.s.player.lift !== 0', 2500);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                const sat = await page.evaluate('__t.seated()');
                need(there && await lifted() && sat.seat && sat.seat.kind === 'chair' && sat.facing.join() === '-1,0' && sat.screen.visible && sat.screen.inWindow,
                    { dpadDidNotSitThePlayerDown: sat });
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [st.left] });
                const opened = await until(page, '__t.s.shop.visible', 2000);
                await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
                need(opened && await lifted(), { dpadDidNotOpenTheList: await page.evaluate('__t.overlays()') });
                const list = await page.evaluate(() => {
                    const { s } = __t, sh = s.shop, cam = s.cameras.main;
                    const texts = sh.objs.filter(o => o.type === 'Text' && o.visible && o.text);
                    return { kind: sh.kind, first: sh.stock[0] && sh.stock[0].id, pos: __t.pos(), lift: s.player.lift, screen: __t.onScreen(),
                        inWindow: texts.length > 0 && texts.every(o => { const b = o.getBounds(); return b.x >= 0 && b.right <= cam.width && b.y >= 0 && b.bottom <= cam.height; }) };
                });
                need(list.kind === 'mos' && list.first === 'mos-burger' && list.pos.x === 8 && list.pos.y === 6 && list.lift < 0 && list.inWindow &&
                    list.screen.visible && list.screen.inWindow, { list });
                need(await tap(page, st.a, '__t.s.shop.money === 5000 - 480'), { aDidNotEat: await page.evaluate('({ money: __t.s.shop.money, items: __t.s.shop.items })') });
                const after = await page.evaluate('({ food: __t.s.shop.effects.food && __t.s.shop.effects.food.id, carried: __t.s.shop.items["mos-burger"] || 0, open: __t.s.shop.visible })');
                need(after.food === 'mos-burger' && !after.carried && after.open, { after });
                await page.screenshot({ path: path.join(SHOTS, 'regress_phone_mos.png') });
            } finally {
                await page.evaluate((k) => {
                    const sh = __t.s.shop;
                    if (sh.isVisible()) sh.hide();
                    Object.assign(sh, k); sh.save(); __t.s.updateHUD();
                    __t.home();
                }, kept);
                await idle(page);
            }
        });

        // a room taller than the phone's view stops at its door (issue #481): no void under the karaoke bar's mat, its
        // counter and the wall's lower row in view on arrival, the whole wall from its top row of floor; a house likewise
        await cleanly('phone-landscape-room-foot', async () => {
            const look = () => page.evaluate(() => {
                const { s } = __t, v = s.cameras.main.worldView;
                return { top: v.y, bottom: v.bottom, bar: s.hudCover(), pos: __t.pos(), screen: __t.onScreen() };
            });
            const spot = await page.evaluate(() => {
                const { s, rm } = __t, room = rm.rooms.ShopSapporo_40_46;
                if (!room) return null;
                const mat = room.transporters[0];
                __t.place('ShopSapporo_40_46', mat.gridX, mat.gridY - 1);
                return { x: mat.gridX, y: mat.gridY - 1, rows: rm.contentRows('ShopSapporo_40_46'), G: s.GRID_SIZE };
            });
            need(spot && spot.rows, { noKaraokeBar: spot });
            await idle(page);
            await frames(page);
            const at = await look();
            need(Math.abs(at.bottom - spot.rows.y1) < 0.5 && at.top <= spot.rows.y0 + spot.G, { voidUnderTheMatOrWallOffTheTop: at, spot });
            need(at.screen.inView && at.screen.inWindow && at.screen.visible, { playerOffScreenAtTheDoor: at });
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_bar.png') });
            const up = await page.evaluate(() => {
                const b = [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].find(q => q.textContent === '▲'), q = b && b.getBoundingClientRect();
                return q && { x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) };
            });
            need(up, 'no ▲ on the d-pad');
            const cdp = await context.newCDPSession(page);
            // ▲ held up column 9 to the wall, which stops you on row 5 (held, not a press per cell: #417)
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [up] });
            const there = await until(page, `__t.at(${spot.x}, 5) && __t.idle()`, 5000);
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
            need(there, { dpadDidNotWalkUpToTheWall: await page.evaluate('__t.pos()') });
            need(await until(page, '!Object.values(__t.s.touchControls.state).some(Boolean)', 1500), 'the d-pad stayed held after the touch ended');
            // the camera trails the player: wait for the wall's top, not for a time
            const seen = await until(page, `__t.s.cameras.main.worldView.y <= ${spot.rows.y0}`, 3000);
            const wall = await look();
            need(seen && wall.top + wall.bar < spot.rows.y0 + spot.G && wall.screen.inView && wall.screen.visible, { wallNotAllInView: wall, spot });
            // a house: its outline ends at its genkan, and so does the view
            const house = await page.evaluate(() => {
                const { rm } = __t, room = rm.rooms.HouseAsahikawa_5_26;
                if (!room) return null;
                const mat = room.transporters[0];
                __t.place('HouseAsahikawa_5_26', mat.gridX, mat.gridY - 1);
                return rm.contentRows('HouseAsahikawa_5_26');
            });
            need(house, 'no HouseAsahikawa_5_26');
            await idle(page);
            await frames(page);
            const genkan = await look();
            need(Math.abs(genkan.bottom - house.y1) < 0.5 && genkan.screen.inView && genkan.screen.visible, { voidUnderTheGenkan: genkan, house });
            await page.evaluate('__t.home()');
            need(errors.length === 0, { errors });
        });

        // a back wall taller than the phone's view shows (issue #258): up to Canal City's wall on the d-pad, and the
        // camera looks up at all five rows of it
        await cleanly('phone-landscape-atrium-wall', async () => {
            const spot = await page.evaluate(() => {
                const { s, rm } = __t, G = s.GRID_SIZE;
                const room = Object.keys(s.config.rooms).find(k => s.config.rooms[k].mall);
                if (!room || !rm.rooms[room]) return null;
                const mat = rm.rooms[room].transporters[0];
                __t.place(room, mat.gridX, mat.gridY - 1);
                // the wall is what the camera looks up at there (roomManager.landmarks): two cells south of its foot,
                // with open floor up to it and the wall itself next
                const marks = rm.landmarks || [];
                if (!marks.length) return { room, marks: 0 };
                const top = Math.min(...marks.map(m => m.top)), feet = Math.max(...marks.map(m => m.feet)) / G;
                for (let x = 0; x < __t.size().w; x++) {
                    if ([0, 1, 2].every(d => __t.open(x, feet + d)) && !__t.free(x, feet - 1)) {
                        return __t.place(room, x, feet + 2) && { room, x, feet, top, G, foot: LandmarkView.FOOT, marks: marks.length };
                    }
                }
                return { room, marks: marks.length };
            });
            need(spot && spot.feet, { noOpenFloorInFrontOfAWallTheCameraLooksUpAt: spot });
            await idle(page);
            const up = await page.evaluate(() => {
                const b = [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].find(q => q.textContent === '▲'), q = b && b.getBoundingClientRect();
                return q && { x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) };
            });
            need(up, 'no ▲ on the d-pad');
            const cdp = await context.newCDPSession(page);
            // ▲ held up the two cells to the wall's foot, where the wall stops you. Not a press per cell: at 10 frames a
            // second the touch's end reaches the game a step late, and a press let go on the first step walks two (#417)
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [up] });
            const there = await until(page, `__t.at(${spot.x}, ${spot.feet}) && __t.idle()`, 5000);
            await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
            need(there, { dpadDidNotWalkUpToTheWall: await page.evaluate('__t.pos()'), to: spot.feet });
            need(await until(page, '!Object.values(__t.s.touchControls.state).some(Boolean)', 1500), 'the d-pad stayed held after the touch ended');
            await frames(page);
            need(await page.evaluate(`__t.at(${spot.x}, ${spot.feet})`), { leftTheWallFoot: await page.evaluate('__t.pos()'), at: [spot.x, spot.feet] });
            // the camera eases up (LandmarkView.EASE_MS): wait for the wall's top, not for a time
            const view = () => page.evaluate(() => {
                const { s } = __t, v = s.cameras.main.worldView, G = s.GRID_SIZE;
                return { top: v.y, bottom: v.bottom, bar: s.hudCover(), offset: s.cameras.main.followOffset.y, weight: s.landmarkView.weight,
                    under: (v.bottom - s.player.sprite.y) / G, pos: __t.pos(), screen: __t.onScreen() };
            });
            const seen = await until(page, `__t.s.cameras.main.worldView.y <= ${spot.top} + 1`, 4000);
            const st = await view();
            need(seen && st.offset > 0, { wallTopOffTheScreen: st, spot });
            // all of it: its top in the view with no more than part of its top row behind the bar, its foot and you above the fold
            need(st.top + st.bar < spot.top + spot.G && st.bottom >= (spot.feet + 1) * spot.G, { wallNotAllInView: st, spot });
            need(st.under >= spot.foot - 0.01 && st.screen.inView && st.screen.inWindow && st.screen.visible, { playerLostUnderTheWall: st });
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_atrium.png') });
            await page.evaluate('__t.home()');
            need(errors.length === 0, { errors });
        });

        // the street of high-rises on the phone (issue #94): onto the avenue from Shiba Park's cells of the crossroads
        // (#506), to a tower and into its lobby on the d-pad
        await cleanly('phone-landscape-avenue', async () => {
            const arrows = await page.evaluate(() => [...document.querySelectorAll('#touch-controls .tc-padzone .tc-pad')].map(b => { const q = b.getBoundingClientRect(); return { label: b.textContent, x: Math.round(q.left + q.width / 2), y: Math.round(q.top + q.height / 2) }; }));
            const GLYPH = { '1,0': '▶', '-1,0': '◀', '0,1': '▼', '0,-1': '▲' };
            need(Object.values(GLYPH).every(g => arrows.some(a => a.label === g)), { noDpad: arrows });
            const cdp = await context.newCDPSession(page);
            const pad = {
                down: (dx, dy) => { const a = arrows.find(q => q.label === GLYPH[`${dx},${dy}`]); return cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: a.x, y: a.y }] }); },
                up: () => cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }),
            };
            try {
                const st = await avenue(page, pad, 'regress_phone_shinjuku.png');
                // one row: the lobby's whole name where it fits beside the date and wallet, else which town's lobby.
                // Which it is turns on the date the page booted on, today's (#577): "Lobby | Shinjuku 9" fits
                // beside "Oct 2 2025" at 844x390 but not beside "Nov 11 2025"
                const expected = st.whole.fits && st.whole.dated ? st.door.name : st.door.brief;
                need(st.bar.oneRow && st.bar.room.startsWith(`${expected} | `) && st.door.brief !== st.door.name, { lobbyNotOnTheBar: st.bar, whole: st.whole, expected });
            } finally { await pad.up().catch(() => {}); }
            need(await until(page, '!Object.values(__t.s.touchControls.state).some(Boolean)', 1500), 'the d-pad stayed held after the touch ended');
            need(errors.length === 0, { errors });
        });

        // the lift up the tower on the phone (issue #242): the picture fits the screen, its hint and its counter can be read
        await check('phone-landscape-lift', async () => {
            const { pic } = await liftOnPhone(page, 'regress_phone_lift.png');
            const within = (b, o) => b.x0 >= o.x0 - 0.5 && b.y0 >= o.y0 - 0.5 && b.x1 <= o.x1 + 0.5 && b.y1 <= o.y1 + 0.5;
            const apart = (a, b) => a.x1 <= b.x0 || a.x0 >= b.x1 || a.y1 <= b.y0 || a.y0 >= b.y1;
            const win = { x0: 0, y0: 0, x1: pic.win[0], y1: pic.win[1] };
            need(within(pic.frame, win) && pic.k > 1, { frameNotInsideTheScreen: pic.frame, win: pic.win, k: pic.k });
            need(within(pic.counter, pic.frame) && pic.counter.y1 <= pic.window.y0 + 0.5 && pic.counterPx >= pic.floor[1] && /^\d+ m$/.test(pic.reading), { counter: pic.counter, px: pic.counterPx, reading: pic.reading, window: pic.window });
            // the hint: a touch hint, big enough, on the screen, under the picture and clear of the controls
            need(pic.isHint && !/SPACE/.test(pic.hintText) && pic.hintPx >= pic.floor[0], { hint: pic.hintText, px: pic.hintPx, floor: pic.floor[0] });
            need(within(pic.hint, win) && pic.hint.y0 >= pic.frame.y1 - 0.5 && pic.controls.length >= 2 && pic.controls.every(c => apart(pic.hint, c)), { hintBox: pic.hint, frame: pic.frame, controls: pic.controls });
            need(errors.length === 0, { errors });
        });

        // the train's picture on the phone (issue #435): drawn 1:1 at 2k, never squeezed to the view, rumbling by whole px
        await cleanly('phone-landscape-train', async () => {
            const { board, dest } = await trainBoard(page);
            await sampleCutscene(page, 'trainTravel');
            need(await press(page, 'Enter', '__t.s.trainTravel.riding'), 'ENTER did not start the ride');
            need(await until(page, '__t.s.trainTravel.picture && __t.s.trainTravel.picture.c.alpha === 1', 6000, { freeze: true }), 'the riding picture never came up');
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_train.png') });
            await thaw(page);
            await trainArrived(page, board, dest);
            const samples = await cutsceneSamples(page);
            const sway = await page.evaluate('TrainTravel.SWAY');
            need(steadyCutscene(samples, sway) >= 2, { theCarNeverRumbled: samples.slice(0, 20) });
            need(errors.length === 0, { errors });
        });

        // the plane's cabin on the phone (issue #435): the same blocks, so the same rules; then a real tap skips it
        await cleanly('phone-landscape-townsperson', async () => townspersonToast(page, url, true));

        await cleanly('phone-landscape-flight', async () => {
            const gate = await page.evaluate(() => {
                const { s, rm } = __t, all = AirTravel.registry(s.config);
                for (const key of Object.keys(all).sort()) {
                    const [ax, ay] = all[key].arrive;
                    __t.place(key, ax, ay);
                    for (const [dx, dy] of __t.DIRS) {
                        if (rm.interactionAt(ax + dx, ay + dy, 'flights')) return { from: key, to: AirTravel.destinations(s.config, key)[0], dx, dy, arrive: all };
                    }
                }
                return null;
            });
            need(gate && gate.to, 'no airport has its gate beside the cell you arrive on');
            await step(page, gate.dx, gate.dy);
            need(await until(page, '__t.s.stationPicker.isVisible() && __t.s.stationPicker.flights', 1500), { gateDidNotOpen: await page.evaluate('__t.pos()'), gate });
            const dest = await page.evaluate('(p => p.rows[p.selected])(__t.s.stationPicker)');
            need(dest && dest.key === gate.to, { dest, gate });
            await sampleCutscene(page, 'airTravel');
            need(await press(page, 'Enter', '__t.s.airTravel.flying'), 'ENTER did not take off');
            need(await until(page, '__t.s.airTravel.picture && __t.s.airTravel.picture.c.alpha === 1', 6000, { freeze: true }), 'the cabin never came up');
            await page.screenshot({ path: path.join(SHOTS, 'regress_phone_flight.png') });
            await thaw(page);
            need(await until(page, 'AirTravel.canSkip(__t.s.time.now - __t.s.airTravel._started) && window.__cutscene.out.length >= 10', 6000), 'the flight could not be skipped');
            const box = await page.evaluate(() => { const r = window.game.canvas.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
            await page.touchscreen.tap(box.x, box.y);
            need(await until(page, '!__t.s.airTravel.flying && !__t.rm.isTransitioning', 6000), { flightNeverEnded: await page.evaluate('({ pos: __t.pos(), flying: __t.s.airTravel.flying })') });
            const samples = await cutsceneSamples(page);
            steadyCutscene(samples, await page.evaluate('AirTravel.SWAY'));
            const st = await page.evaluate(() => {
                const { s } = __t, a = s.airTravel;
                return { pos: __t.pos(), skipped: a.skipped, picture: !!a.picture, overlays: __t.overlays(), cutscene: (a._cutTweens || []).length + (a._cutExtras || []).length,
                    curtain: s.children.list.filter(o => o.depth >= 2999 && o.depth <= 3005 && o.visible).length };
            });
            const arrive = gate.arrive[gate.to].arrive;
            need(st.skipped && st.pos.room === gate.to && st.pos.x === arrive[0] && st.pos.y === arrive[1], { notAtTheOtherGate: st, arrive });
            need(!st.picture && st.cutscene === 0 && st.curtain === 0 && st.overlays.length === 0, { flightLeftBehind: st });
            need(errors.length === 0, { errors });
        });
    });

    await profile('phone-portrait', { touch: true, mobile: true, width: 390, height: 844 }, async ({ page, url, errors }) => {
        await check('phone-portrait-boot', async () => {
            await boot(page, url(`${QUIET}&touch=1`));
            await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y)', 2000);
            const st = await page.evaluate(() => {
                const { s } = __t, r = window.game.canvas.getBoundingClientRect(), p = s.player;
                const pad = document.querySelector('#touch-controls .tc-padzone'), pr = pad && pad.getBoundingClientRect();
                return { win: [window.innerWidth, window.innerHeight], doc: document.documentElement.scrollWidth,
                    canvas: [r.left, r.top, r.right, r.bottom].map(Math.round), controls: s.touchControls.enabled,
                    pad: pr && [pr.left, pr.top, pr.right, pr.bottom].map(Math.round), screen: __t.onScreen(), hud: __t.hud(),
                    free: __t.free(p.gridX, p.gridY), pos: __t.pos(), overlays: __t.overlays(),
                    hudRight: (s.menuButton.x) * s.uiScale.hudZoom, view: s.cameras.main.width, tiles: __t.rm.liveTiles.size };
            });
            need(st.win[0] === 390 && st.win[1] === 844 && st.doc <= 390, { layoutViewportWidened: st.win, doc: st.doc });
            need(st.screen.visible && st.screen.inView && st.screen.inWindow, { playerOffScreen: st.screen, canvas: st.canvas });
            need(st.canvas[1] >= 0 && st.canvas[3] <= st.win[1] && st.canvas[0] <= 0 && st.canvas[2] >= st.win[0], { canvasDoesNotCoverTheWidth: st.canvas, win: st.win });
            need(st.controls && st.pad && st.pad[1] >= st.canvas[3] - 1 && st.pad[3] <= st.win[1] && st.pad[0] >= 0, { controlsNotUnderTheCanvas: st.pad, canvas: st.canvas });
            need(st.screen.cy < st.pad[1], { playerUnderTheControls: st.screen, pad: st.pad });
            need(st.hud.shown && st.free && st.overlays.length === 0 && st.tiles > 0, { world: st });
            await page.screenshot({ path: path.join(SHOTS, 'regress_portrait.png') });
            need(errors.length === 0, { errors });
        });

        // the lift where the screen is narrower than the picture (issue #242): its window and its counter are still on it
        await check('phone-portrait-lift', async () => {
            const { pic } = await liftOnPhone(page, 'regress_portrait_lift.png');
            const across = (b) => b.x0 >= -0.5 && b.x1 <= pic.win[0] + 0.5;
            need(across(pic.window) && across(pic.counter) && pic.window.y0 >= pic.canvas.y0 - 0.5 && pic.window.y1 <= pic.canvas.y1 + 0.5, { cutOff: { window: pic.window, counter: pic.counter }, win: pic.win, canvas: pic.canvas });
            need(pic.counterPx >= pic.floor[1] && pic.isHint && pic.hintPx >= pic.floor[0] && across(pic.hint) && pic.hint.y0 >= pic.frame.y1 - 0.5 && pic.hint.y1 <= pic.canvas.y1 + 0.5, { text: { counter: pic.counterPx, hint: pic.hintPx, box: pic.hint }, frame: pic.frame, canvas: pic.canvas });
            need(errors.length === 0, { errors });
        });

        // a key press on the portrait phone (a paired keyboard, #509): the controls go until the next touch and the canvas stays put
        await check('phone-portrait-keys', async () => {
            await boot(page, url(QUIET));
            await until(page, '__t.s.cameras.main.worldView.contains(__t.s.player.sprite.x, __t.s.player.sprite.y)', 2000);
            const read = () => page.evaluate(() => {
                const { s } = __t, r = window.game.canvas.getBoundingClientRect(), root = document.getElementById('touch-controls');
                const pad = document.querySelector('#touch-controls .tc-padzone'), pr = pad && pad.getBoundingClientRect();
                return { canvas: [r.left, r.top, r.right, r.bottom].map(Math.round), controls: s.touchControls.enabled,
                    display: root ? getComputedStyle(root).display : null, pad: pr && [pr.left, pr.top, pr.right, pr.bottom].map(Math.round),
                    view: [s.cameras.main.width, s.cameras.main.zoom], mode: Viewport.current && Viewport.current.mode,
                    screen: __t.onScreen(), pos: __t.pos() };
            });
            const same = (a, b) => JSON.stringify([a.canvas, a.view, a.mode]) === JSON.stringify([b.canvas, b.view, b.mode]);
            const boot0 = await read();
            need(boot0.controls && boot0.mode === 'portrait', { notPortraitAtBoot: boot0 });

            need(await press(page, 'ShiftLeft', '!__t.s.touchControls.enabled'), 'a real key did not take the controls away');
            const keyed = await read();
            need(keyed.display === 'none', { controlsStillShown: keyed.display });
            need(same(keyed, boot0), { canvasMoved: { before: [boot0.canvas, boot0.view, boot0.mode], after: [keyed.canvas, keyed.view, keyed.mode] } });
            need(keyed.screen.visible && keyed.screen.inView && keyed.screen.inWindow, { playerOffScreen: keyed.screen });
            await page.screenshot({ path: path.join(SHOTS, 'regress_portrait_keys.png') });

            const way = await page.evaluate('__t.wayOut()');
            need(way, 'no way out of the start');
            const from = await step(page, way.dx, way.dy);
            const walked = await read();
            need(walked.pos.x === from.x + way.dx && walked.pos.y === from.y + way.dy, { didNotStep: { from, to: walked.pos, way } });
            need(same(walked, boot0) && !walked.controls, { canvasMovedOnAStep: walked });

            // in the strip under the canvas: no control is there while they are away
            need(await tap(page, { x: 195, y: 800 }, '__t.s.touchControls.enabled', 2000), 'a touch did not bring the controls back');
            const back = await read();
            need(back.pad && back.pad[1] >= back.canvas[3] - 1 && back.pad[3] <= 844 && back.pad[0] >= 0, { controlsNotUnderTheCanvas: back.pad, canvas: back.canvas });
            need(same(back, boot0), { canvasMovedOnATouch: back });
            need(errors.length === 0, { errors });
        });
    });
}

// ------------------------------------------------------------------ run

const summary = () => {
    const passed = results.filter(r => r.ok).length;
    console.log(`${((Date.now() - T0) / 1000).toFixed(1)}s`);
    console.log(`${passed}/${results.length} checks passed`);
    return passed === results.length ? 0 : 1;
};

// the run's limit grows by a share with every check that finishes (limits.js), so it is looked at each second
const deadline = setInterval(() => {
    const done = results.length, limit = runMs(LIMITS, done);
    if (Date.now() - T0 < limit) return;
    clearInterval(deadline);
    // whatever was in flight (and everything after it) did not run to an answer: that is a failure
    const stuck = [...running];
    frameTime();
    for (const name of stuck.length ? stuck : ['deadline']) {
        results.push({ name, ok: false });
        console.log(`FAIL ${name} the suite did not finish within ${secs(limit)} (${secs(DEADLINE_MS)} and ${secs(SHARE_MS)} a check; still running: ${stuck.join(', ') || 'nothing'}; ${done} checks had finished)`);
    }
    summary();
    process.exit(1);
}, 1000);
deadline.unref();

(async () => {
    if (!ONLY.all) console.log(`only the checks named like ${ONLY.texts.join(', ')} and what they need: not the run to land on`);
    if (SCALE !== 1) console.log(`REGRESS_TIME_SCALE=${SCALE}: the run may take ${secs(DEADLINE_MS)} and ${secs(SHARE_MS)} more for each check that finishes, and a check ${secs(CHECK_MS)}; the assertions are unchanged`);
    const shared = {};
    // one page at a time: a second page booting on the shared Chrome stalls the first one's frames (#238)
    await desktop(shared);
    await firstTime();
    await phones();
    await trips(shared);
    await savedPlace();
    await progression();
    await music();

    await run('no-errors', async () => need(allErrors.length === 0, { errors: allErrors.slice(0, 10), count: allErrors.length }));
    for (const text of ONLY.unmatched()) await run(`only-${text}`, async () => need(false, `no check's name contains ${JSON.stringify(text)}`));
    frameTime();

    process.exit(summary());
})().catch((e) => {
    console.log(`FAIL harness ${String(e && e.stack || e).replace(/\s+/g, ' ').slice(0, 600)}`);
    console.log(`0/${results.length || 1} checks passed`);
    process.exit(1);
});
