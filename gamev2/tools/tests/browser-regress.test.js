// Issue #248: the browser regression's two time limits (the whole run, any one check) can be stretched on a
// slow machine with REGRESS_TIME_SCALE; unset, they are what they were. No browser is needed here: the limits
// are read by tools/browser/limits.js, and regress.js is run against a playwright-core that refuses to connect.
//
// Issue #252: the menu checks lost a press on a slow machine. tools/browser/menu.js moves the menu's cursor;
// it is run here against a page whose game is the real InputHandler, reading its keys once a frame.
//
// Issue #410: career-shift read the shift's BUILD FAILED, up for 600 ms, after letting the key go, and on a slow
// machine it was down by then; and the shift's 20 s clock ran out before the check's presses were through.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const os = require('os');
    const { limits, runMs } = require(path.join(GV2, 'tools', 'browser', 'limits.js'));

    // regress.js with `env` added, and no browser to connect to: { status, lines }
    const regress = (env) => {
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'browser-regress-'));
        try {
            const stub = path.join(tmp, 'node_modules', 'playwright-core');
            fs.mkdirSync(stub, { recursive: true });
            fs.writeFileSync(path.join(stub, 'index.js'), "module.exports = { chromium: { connect: async () => { throw new Error('stub: no browser'); } } };\n");
            const base = { ...process.env, NODE_PATH: path.join(tmp, 'node_modules'), SHOTS: path.join(tmp, 'shots'), PORT: '8123' };
            delete base.REGRESS_TIME_SCALE;
            const run = spawnSync(process.execPath, [path.join(GV2, 'tools', 'browser', 'regress.js')], { cwd: GV2, encoding: 'utf8', timeout: 60000, env: { ...base, ...env } });
            assert.ok(!run.error, `regress.js did not finish: ${run.error}`);
            return { status: run.status, lines: run.stdout.trim().split('\n') };
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
    };

    test('browser regression: REGRESS_TIME_SCALE multiplies the run, the per-check limit and the stall guards, and unset they are 80s (and 5s a finished check), 25s, 5s and 30s (#248, #408, #547)', () => {
        assert.deepStrictEqual(limits({}), { scale: 1, deadlineMs: 80000, shareMs: 5000, checkMs: 25000, stallMs: 5000, loadMs: 30000 });
        assert.deepStrictEqual(limits({ REGRESS_TIME_SCALE: '' }), limits({}));
        assert.deepStrictEqual(limits({ REGRESS_TIME_SCALE: '1' }), limits({}));
        assert.deepStrictEqual(limits({ REGRESS_TIME_SCALE: '2' }), { scale: 2, deadlineMs: 160000, shareMs: 10000, checkMs: 50000, stallMs: 10000, loadMs: 60000 });
        assert.deepStrictEqual(limits({ REGRESS_TIME_SCALE: '3' }), { scale: 3, deadlineMs: 240000, shareMs: 15000, checkMs: 75000, stallMs: 15000, loadMs: 90000 });
        assert.deepStrictEqual(limits({ REGRESS_TIME_SCALE: '1.5' }), { scale: 1.5, deadlineMs: 120000, shareMs: 7500, checkMs: 37500, stallMs: 7500, loadMs: 45000 });
        assert.deepStrictEqual(limits({ REGRESS_TIME_SCALE: '100' }), { scale: 100, deadlineMs: 8000000, shareMs: 500000, checkMs: 2500000, stallMs: 500000, loadMs: 3000000 });
    });

    // #547: a fixed 80s (240s at 3, 480s at 6) ran out in a Workshop container after 29 and 50 checks of a suite that had grown
    test('browser regression: the whole run is given 80s and a share for every check that has finished, both stretched by the scale (#547)', () => {
        assert.strictEqual(runMs(limits({}), 0), 80000);
        assert.strictEqual(runMs(limits({}), 1), 85000);
        assert.strictEqual(runMs(limits({}), 70), 430000);
        assert.strictEqual(runMs(limits({ REGRESS_TIME_SCALE: '3' }), 29), 3 * (80000 + 29 * 5000));
        // the two cut-offs in the ticket, at about 10s a check there: each check now brings more than it took
        for (const [scale, done] of [['3', 29], ['6', 50]]) {
            assert.ok(runMs(limits({ REGRESS_TIME_SCALE: scale }), done) >= limits({ REGRESS_TIME_SCALE: scale }).deadlineMs + done * 10000, `${scale}: ${done}`);
        }
    });

    test('browser regression: a REGRESS_TIME_SCALE that would shorten the limits, or is not a plain number, is refused (#248)', () => {
        for (const bad of ['0', '0.5', '0.99', '-2', '100.5', '101', 'abc', '2x', '2s', ' 2', '1e1', '0x10', 'Infinity', 'NaN', 'true']) {
            assert.throws(() => limits({ REGRESS_TIME_SCALE: bad }), /REGRESS_TIME_SCALE must be a number from 1 to 100/, `accepted ${JSON.stringify(bad)}`);
        }
    });

    test('browser regression: regress.js says when its limits are stretched, and fails at once on a bad REGRESS_TIME_SCALE (#248)', () => {
        const said = (lines) => lines.filter((l) => /REGRESS_TIME_SCALE/.test(l));
        // as committed: no word about a scale, and with no browser every profile fails
        const plain = regress({});
        assert.strictEqual(plain.status, 1, plain.lines.join('\n'));
        assert.deepStrictEqual(said(plain.lines), []);
        assert.ok(plain.lines.some((l) => /^FAIL desktop-profile stub: no browser/.test(l)), plain.lines.join('\n'));
        // stretched: the first line gives both limits; the run itself is the same
        const slow = regress({ REGRESS_TIME_SCALE: '3' });
        assert.strictEqual(slow.status, 1, slow.lines.join('\n'));
        assert.strictEqual(slow.lines[0], 'REGRESS_TIME_SCALE=3: the run may take 240s and 15s more for each check that finishes, and a check 75s; the assertions are unchanged');
        assert.deepStrictEqual(slow.lines.slice(1).filter((l) => /^(ok|FAIL) /.test(l)).map((l) => l.replace(/\(\d+ms\)$/, '')),
            plain.lines.filter((l) => /^(ok|FAIL) /.test(l)).map((l) => l.replace(/\(\d+ms\)$/, '')));
        // refused: one harness failure, in the run's own words, and no check is started
        const bad = regress({ REGRESS_TIME_SCALE: '0.5' });
        assert.strictEqual(bad.status, 1, bad.lines.join('\n'));
        assert.deepStrictEqual(bad.lines, ['FAIL harness REGRESS_TIME_SCALE must be a number from 1 to 100 (1 is the usual limits), not "0.5"', '0/1 checks passed']);
    });

    // tools/browser/menu.js against a page with no browser behind it. The game is src/systems/InputHandler.js
    // itself, reading keys that page.keyboard sets, over a menu of 11 rows that wraps; it runs a frame every
    // `frameMs` of a clock that only the page's own waits and calls move. Run with node -e in a process of its
    // own (the helpers are async, the tests are not), so it takes everything it needs as arguments.
    const simulate = async (GV2, frameMs, fault) => {
        const fs = require('fs'), path = require('path'), vm = require('vm');
        const menu = require(path.join(GV2, 'tools', 'browser', 'menu.js'));
        const ctx = vm.createContext({ Phaser: { Input: { Keyboard: { KeyCodes: {} } } } });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'utils', 'OnlineSeam.js'), 'utf8'), ctx, { filename: 'OnlineSeam.js' });
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', 'systems', 'InputHandler.js'), 'utf8'), ctx, { filename: 'InputHandler.js' });
        // a Phaser key as the handler uses it: isDown, and a 'down' event on keydown
        const key = () => ({ isDown: false, on(ev, fn) { this[ev] = fn; } });
        const N = 11;
        let moves = 0;
        // `fault`: the cursor's own moves go wrong - 'lost' drops the second one, 'far' makes it two rows, 'dead' drops them all
        const move = (m, by) => {
            moves++;
            if (fault === 'dead' || (fault === 'lost' && moves === 2)) return;
            m.selectedIndex = (m.selectedIndex + (fault === 'far' && moves === 2 ? 2 * by : by) + 2 * N) % N;
        };
        const m = { visible: true, selectedIndex: 0, options: new Array(N).fill(null), isVisible() { return this.visible; }, toggle() { this.visible = !this.visible; },
            selectNext() { move(this, 1); }, selectPrevious() { move(this, -1); }, activate() {} };
        ctx.scene = { input: { keyboard: { createCursorKeys: () => ({ up: key(), down: key(), left: key(), right: key() }), addKey: key } },
            dialogueManager: { isVisible: () => false }, menuManager: m };
        const ih = vm.runInContext('new InputHandler(scene)', ctx);
        ih.setupKeys();
        const keys = { ArrowDown: ih.cursors.down, ArrowUp: ih.cursors.up, s: ih.sKey, w: ih.wKey };
        const __t = { frames: 0, s: ctx.scene };
        let now = 0;
        const pass = (ms) => {
            for (const to = now + ms; now < to;) {
                now = Math.min(to, (Math.floor(now / frameMs) + 1) * frameMs);
                if (now % frameMs === 0) { ih.handleInput(); __t.frames++; }
            }
        };
        const read = (expr) => new Function('__t', `return (${expr});`)(__t);
        const page = {
            keyboard: {
                down: async (k) => { pass(2); if (!keys[k].isDown) { keys[k].isDown = true; keys[k].down(); } },
                up: async (k) => { pass(2); keys[k].isDown = false; },
            },
            evaluate: async (expr) => { pass(2); return read(expr); },
            waitForTimeout: async (ms) => pass(ms),
            // true now, or on a frame to come
            waitForFunction: async (expr, arg, { timeout }) => {
                for (const t0 = now; !read(expr);) {
                    if (now - t0 >= timeout) throw new Error('timeout');
                    pass(Math.min(frameMs - now % frameMs, timeout - (now - t0)));
                }
            },
        };
        const out = {};
        // the way the checks moved the cursor before #252: the key held until the cursor is on the row, then a fixed 120ms
        const old = async (k, want) => {
            await page.keyboard.down(k);
            try { await page.waitForFunction(`__t.s.menuManager.selectedIndex === ${want}`, null, { timeout: 1500 }); } catch (e) { /* read below */ }
            await page.keyboard.up(k);
            await page.waitForTimeout(120);
            return m.selectedIndex;
        };
        const reset = () => { m.selectedIndex = 0; moves = 0; };
        out.old = [await old('s', 1), await old('s', 2), await old('ArrowDown', 3)];
        await menu.frames(page);
        reset();
        // menu-entries: down every row with the two keys in turn, round the end, and back up over it
        out.down = [];
        for (let i = 1; i <= N; i++) out.down.push(await menu.step(page, i % 2 ? 'ArrowDown' : 's'));
        out.up = [await menu.step(page, 'w'), await menu.step(page, 'ArrowUp'), await menu.step(page, 'ArrowUp')];
        out.presses = moves;
        // menuTo: the rows the menu checks go to, from the top
        reset();
        out.to7 = await menu.moveTo(page, 7);
        out.to3 = await menu.moveTo(page, 3);
        out.stay = await menu.moveTo(page, 3);
        out.ms = now;
        return out;
    };
    const simulated = (frameMs, fault) => {
        const run = spawnSync(process.execPath, ['-e', `(${simulate})(${JSON.stringify(GV2)}, ${frameMs}, ${JSON.stringify(fault || null)})
            .then((out) => console.log(JSON.stringify(out)), (e) => console.log(JSON.stringify({ error: e.message })));`], { encoding: 'utf8', timeout: 60000 });
        assert.ok(!run.error && run.status === 0, `the simulated page did not finish: ${run.error || run.stderr}`);
        return JSON.parse(run.stdout);
    };

    test('browser regression: texts on the command line run the checks named like them and what those need', () => {
        const { only, NEEDS } = require(path.join(GV2, 'tools', 'browser', 'only.js'));
        const all = only([]);
        assert.ok(all.all && all.wants('anything') && all.unmatched().length === 0, 'no texts: every check');
        const o = only(['konbini-exit', 'tower']);
        assert.ok(!o.all);
        for (const name of ['konbini-exit', 'konbini-enter', 'tower-lift', 'tower-lift-skip', 'tower-deck-night', 'phone-landscape-tower']) assert.ok(o.wants(name), name);
        for (const name of ['konbini-shop', 'boot-returning', 'train-ride']) assert.ok(!o.wants(name), name);
        assert.deepStrictEqual(o.unmatched(), []);
        const chain = only(['c'], { c: ['b'], b: ['a'] });
        assert.ok(chain.wants('a') && chain.wants('b') && !chain.wants('d'), 'what a needed check needs');
        const none = only(['train', 'nosuch']);
        none.wants('train-ride'); none.wants('boot-returning');
        assert.deepStrictEqual(none.unmatched(), ['nosuch'], 'a text no check is named like is said');
        // every `need(x, 'needs <check>')` in regress.js is in the table under the check it is written in, and every name is a check
        const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'regress.js'), 'utf8');
        const names = new Set([...src.matchAll(/await (?:cleanly|check)\('([a-z0-9-]+)'/g)].map((m) => m[1]));
        for (const [name, needs] of Object.entries(NEEDS)) for (const n of [name, ...needs]) assert.ok(names.has(n), `no check called ${n}`);
        const marks = [...src.matchAll(/'needs ([a-z0-9-]+)'/g)];
        assert.ok(marks.length >= 7);
        for (const m of marks) {
            const before = [...src.slice(0, m.index).matchAll(/await (?:cleanly|check)\('([a-z0-9-]+)'|^async function (\w+)/gm)].pop();
            if (before[2]) { assert.ok(Object.values(NEEDS).some((v) => v.includes(m[1])), `${m[1]} (in ${before[2]})`); continue; }
            assert.ok((NEEDS[before[1]] || []).includes(m[1]), `${before[1]} needs ${m[1]}`);
        }
        assert.ok(src.includes("const { only } = require('./only')") && src.includes('ONLY.unmatched()'), 'regress.js runs by it and fails a text that matched nothing');
    });

    test('browser regression: the phone avenue check expects the lobby\'s whole name or its short form by whether it fits beside the date, today\'s (#577)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'regress.js'), 'utf8');
        const from = src.indexOf("cleanly('phone-landscape-avenue'"), body = src.slice(from, src.indexOf("check('phone-landscape-lift'", from));
        assert.ok(body.includes('const expected = st.whole.fits && st.whole.dated ? st.door.name : st.door.brief;'));
        assert.ok(!body.includes('st.bar.room.startsWith(st.door.brief)'), 'not the short form whatever the date');
        assert.ok(src.includes('whole: __t.hudRoom(${JSON.stringify(door.name)})') && src.includes('hudRoom: (name) => {'));
    });

    test('browser regression: the NPC check boots its day where that day starts, not at a place an earlier check saved (#580)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'regress.js'), 'utf8');
        const from = src.indexOf("cleanly('npc-dialogue'"), body = src.slice(from, src.indexOf("cleanly('tower-lift'", from));
        const skip = body.indexOf("await page.evaluate('SavedPlace.skipNext()');"), dated = body.indexOf('await boot(page, url(`${QUIET}&date=${date}`));');
        assert.ok(from > 0 && skip > 0 && skip < dated, 'the saved place is skipped for the dated boot');
        assert.ok(body.indexOf('notWhereTheDayStarts') > dated && body.indexOf('notWhereTheDayStarts') < body.indexOf('const talkTo'), 'and the player is where Trips.startFor says before anybody is talked to');
    });

    test('browser regression: the landmark interiors are a check each, so the three are not timed against one limit (#568)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'regress.js'), 'utf8');
        const names = [...src.matchAll(/await (?:cleanly|check)\('(landmark-[a-z0-9-]+)'/g)].map((m) => m[1]);
        assert.deepStrictEqual(names, ['landmark-interiors-pyramid', 'landmark-interiors-spire', 'landmark-interiors-hall']);
        for (const [name, where] of [['pyramid', 'plan.pyramid'], ['spire', 'plan.spire'], ['hall', 'plan.hall']]) {
            const from = src.indexOf(`cleanly('landmark-interiors-${name}'`), body = src.slice(from, src.indexOf('});', from));
            assert.ok(body.includes('landmarkPlan(page)') && body.includes(`landmarkDoors(page, ${where})`), `${name} walks its own doors`);
        }
        const { only } = require(path.join(GV2, 'tools', 'browser', 'only.js'));
        assert.ok(names.every((n) => only(['landmark-interiors']).wants(n)), 'the old name still runs all three');
    });

    test('browser regression: the short way round the menu, down on a tie (#252)', () => {
        const { route } = require(path.join(GV2, 'tools', 'browser', 'menu.js'));
        assert.deepStrictEqual(route(0, 0, 11), { dir: 1, steps: 0 });
        assert.deepStrictEqual(route(0, 5, 11), { dir: 1, steps: 5 });
        assert.deepStrictEqual(route(0, 6, 11), { dir: -1, steps: 5 });
        assert.deepStrictEqual(route(0, 7, 11), { dir: -1, steps: 4 });
        assert.deepStrictEqual(route(9, 1, 11), { dir: 1, steps: 3 });
        assert.deepStrictEqual(route(1, 9, 11), { dir: -1, steps: 3 });
        assert.deepStrictEqual(route(0, 5, 10), { dir: 1, steps: 5 });
        assert.deepStrictEqual(route(7, 2, 10), { dir: 1, steps: 5 });
    });

    test('browser regression: a menu key is a new press at any frame rate, one row a press (#252)', () => {
        const rows = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 0];
        for (const frameMs of [16, 100, 400, 1200, 2400]) {
            const out = simulated(frameMs);
            assert.ok(!out.error, `${frameMs}ms frames: ${out.error}`);
            assert.deepStrictEqual(out.down, rows, `${frameMs}ms frames: down each row and round the end`);
            assert.deepStrictEqual(out.up, [10, 9, 8], `${frameMs}ms frames: up over the end`);
            assert.strictEqual(out.presses, 14, `${frameMs}ms frames: the game moved the cursor once a press`);
            assert.deepStrictEqual(out.to7, { at: 7, rows: [0, 10, 9, 8, 7] }, `${frameMs}ms frames`);
            assert.deepStrictEqual(out.to3, { at: 3, rows: [7, 6, 5, 4, 3] }, `${frameMs}ms frames`);
            assert.deepStrictEqual(out.stay, { at: 3, rows: [3] }, `${frameMs}ms frames: already there, no press`);
        }
        // what it replaces, on the same page: fine at 60 frames a second, and on a slow frame the second press
        // of the key lands before the game has seen the first one let go, and is not a press
        assert.deepStrictEqual(simulated(16).old, [1, 2, 3]);
        assert.deepStrictEqual(simulated(400).old, [1, 1, 1]);
        // a game that runs no frames is said, not waited on
        assert.strictEqual(simulated(6000).error, 'the game ran fewer than 2 frames in 5s');
    });

    test('browser regression: the walk to a menu row reads the cursor after every press (#252)', () => {
        // a press the menu did not take is sent again; one that moved two rows is walked back
        assert.deepStrictEqual(simulated(100, 'lost').to7, { at: 7, rows: [0, 10, 10, 9, 8, 7] });
        assert.deepStrictEqual(simulated(100, 'far').to7, { at: 7, rows: [0, 10, 8, 7] });
        // a cursor that never moves: a press per row of the menu and no more, and where it stopped is returned
        const dead = simulated(100, 'dead');
        assert.deepStrictEqual(dead.to7, { at: 0, rows: new Array(12).fill(0) });
        // ...and the checks' steps do not take a press on trust either
        assert.deepStrictEqual(dead.down, new Array(11).fill(0));
        assert.deepStrictEqual(simulated(100, 'lost').down.slice(0, 3), [1, 1, 2]);
    });

    test('browser regression: the menu checks move the cursor through menu.js alone (#252)', () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'regress.js'), 'utf8');
        assert.ok(src.includes("const menu = require('./menu');"));
        assert.ok(src.includes('await menu.step(page, key)') && src.includes('await menu.moveTo(page, ix)'));
        // no key held until the cursor is on a given row: that is what lost the press
        const held = src.split('\n').filter((l) => /\b(press|hold)\(page,/.test(l) && /menuManager\.selectedIndex|\$\{lit\}/.test(l));
        assert.deepStrictEqual(held, []);
    });

    // Issue #408: tools/browser/waits.js on a page with no browser behind it. The page has a virtual clock
    // (performance.now()) that moves only with the page's own waits and calls; a frame comes every `frameMs`
    // of it, and the game's 'step' event hands the game min(frameMs, 20) (slowMotion()'s ceiling). `mode`:
    // 'stall' runs no game steps (the frames still come), 'nogame' has no window.game at all.
    const waitsOn = async (GV2, frameMs, mode) => {
        const path = require('path'), vm = require('vm');
        const { until, thaw, timer } = require(path.join(GV2, 'tools', 'browser', 'waits.js'));
        let now = 0;
        const steps = [];
        const game = { clock: 0, events: { on: (ev, fn) => { if (ev === 'step') steps.push(fn); } } };
        const window = mode === 'nogame' ? {} : { game };
        const ctx = vm.createContext({ window, performance: { now: () => now } });
        const pass = (ms) => {
            for (const to = now + ms; now < to;) {
                now = Math.min(to, (Math.floor(now / frameMs) + 1) * frameMs);
                if (now % frameMs === 0 && mode !== 'stall' && mode !== 'nogame') {
                    const d = Math.min(frameMs, 20);
                    game.clock += d;
                    for (const fn of steps) fn(now, d);
                }
            }
        };
        const run = (fn, arg) => (typeof fn === 'function' ? vm.runInContext(`(${fn})`, ctx)(arg) : vm.runInContext(fn, ctx));
        const page = {
            evaluate: async (fn, arg) => { pass(2); return run(fn, arg); },
            // polled once a frame, like playwright's polling: 'raf'
            waitForFunction: async (fn, arg, { timeout }) => {
                for (const t0 = now; ;) {
                    const v = run(fn, arg);
                    if (v) return { jsonValue: async () => v };
                    if (now - t0 >= timeout) throw new Error(`page.waitForFunction: Timeout ${timeout}ms exceeded.`);
                    pass(Math.min(frameMs - now % frameMs || frameMs, timeout - (now - t0)));
                }
            },
        };
        const out = {};
        const at = () => ({ wall: now, game: window.game ? window.game.clock : null });
        const spent = (from) => { const to = at(); return { wall: to.wall - from.wall, game: to.game === null ? null : to.game - from.game }; };
        const tryIt = async (fn) => { try { return await fn(); } catch (e) { return { error: e.message }; } };
        let from = at();
        out.comes = await tryIt(() => until(page, 'window.game ? window.game.clock >= ' + (game.clock + 1000) + ' : performance.now() >= 1000', 1500));
        out.comesAfter = spent(from);
        from = at();
        out.never = await tryIt(() => until(page, () => false, 1500));
        out.neverAfter = spent(from);
        // held still from the frame it came true until thawed (hold() lets its key go in between)
        out.froze = [await until(page, 'true', 100, { freeze: true }), !!(window.__waits && window.__waits.frozen)];
        await thaw(page);
        out.froze.push(!!(window.__waits && window.__waits.frozen));
        from = at();
        const t = await timer(page);
        out.ticks = 0;
        out.timer = await tryIt(async () => { while (!(await t.over(1200))) { out.ticks++; await page.evaluate('1'); pass(100); } return true; });
        out.timerAfter = spent(from);
        return out;
    };
    const waited = (frameMs, mode, scale) => {
        const run = spawnSync(process.execPath, ['-e', `(${waitsOn})(${JSON.stringify(GV2)}, ${frameMs}, ${JSON.stringify(mode || null)})
            .then((out) => console.log(JSON.stringify(out)), (e) => console.log(JSON.stringify({ error: e.stack })));`],
        { encoding: 'utf8', timeout: 60000, env: { ...process.env, REGRESS_TIME_SCALE: scale || '' } });
        assert.ok(!run.error && run.status === 0, `the simulated page did not finish: ${run.error || run.stderr}`);
        return JSON.parse(run.stdout);
    };

    test('browser regression: a wait is over only when its time has passed on the wall clock and the game\'s (#408)', () => {
        for (const frameMs of [16, 100, 400, 1200, 2400]) {
            // 2400ms frames are 20ms of game a frame: 1.5s of game is 3 minutes of wall, which needs the scale
            const out = waited(frameMs, null, '20');
            const say = `${frameMs}ms frames: ${JSON.stringify(out)}`;
            assert.strictEqual(out.comes, true, say);
            assert.strictEqual(out.never, false, say);
            assert.ok(out.neverAfter.wall >= 1500 && out.neverAfter.game >= 1500, say);
            assert.strictEqual(out.timer, true, say);
            assert.ok(out.timerAfter.wall >= 1200 && out.timerAfter.game >= 1200, say);
            assert.deepStrictEqual(out.froze, [true, true, false], say);
            if (frameMs <= 20) {
                // at full speed the two clocks are one: nothing waits longer than it did
                assert.ok(out.neverAfter.wall < 1500 + 2 * frameMs, say);
            }
        }
    });

    test('browser regression: a wait on a game whose clock stands still says so, and a page with no game waits by the wall (#408)', () => {
        const stall = waited(100, 'stall');
        assert.match(stall.comes.error, /^the game stood still: 0ms of its clock in 25(\.\d)?s$/, JSON.stringify(stall));
        assert.match(stall.timer.error, /^the game stood still: 0ms of its clock in 25(\.\d)?s$/, JSON.stringify(stall));
        const none = waited(100, 'nogame');
        assert.strictEqual(none.comes, true, JSON.stringify(none));
        assert.strictEqual(none.never, false, JSON.stringify(none));
        assert.ok(none.neverAfter.wall >= 1500 && none.neverAfter.wall < 1700, JSON.stringify(none));
        assert.strictEqual(none.timer, true, JSON.stringify(none));
        assert.ok(none.timerAfter.wall >= 1200 && none.timerAfter.wall < 1500, JSON.stringify(none));
    });

    test('browser regression: chrome.js finds the newest Chromium on disk, the headless shell first (#408)', () => {
        const { find } = require(path.join(GV2, 'tools', 'browser', 'chrome.js'));
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'browser-chrome-'));
        const put = (...parts) => { const f = path.join(tmp, ...parts); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, ''); return f; };
        try {
            const a = path.join(tmp, 'a'), b = path.join(tmp, 'b');
            assert.throws(() => find([a, b]), (e) => e.message.includes(a) && e.message.includes(b) && /no Chromium found/.test(e.message));
            const chromium = put('a', 'chromium-1300', 'chrome-linux', 'chrome');
            assert.strictEqual(find([a, b]), chromium);
            put('a', 'chromium_headless_shell-1223', 'chrome-linux', 'headless_shell');
            const newest = put('b', 'chromium_headless_shell-1248', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
            put('b', 'chromium_headless_shell-999', 'chrome-linux', 'headless_shell');
            // an empty revision folder is passed over
            fs.mkdirSync(path.join(tmp, 'a', 'chromium_headless_shell-1255'));
            assert.strictEqual(find([a, b]), newest);
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
    });

    test("browser regression: the shift's BUILD FAILED is read from the frames it was up, and its clock is stretched with the limits (#410)", () => {
        const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'regress.js'), 'utf8');
        // the status line is up for 600 ms: no press, tap or wait is on what it says now
        assert.deepStrictEqual(src.split('\n').filter((l) => /\b(press|hold|type|tap|until)\(/.test(l) && /statusText/.test(l)), []);
        assert.ok(src.includes('T.flashed[job.statusText.text]') && src.includes('__t.flashed["BUILD FAILED"] > 0'));
        // the shift's clock: stretched by the scale inside career-shift, and put back in the same check
        const from = src.indexOf("cleanly('career-shift'"), to = src.indexOf("cleanly('station-concourse'");
        const stretch = src.indexOf('Career.MIN_CLOCK_MS *= scale; Career.ARROW_MS *= scale;'), back = src.indexOf('Career.MIN_CLOCK_MS = k.min; Career.ARROW_MS = k.arrow;');
        assert.ok(from > 0 && from < stretch && stretch < back && back < to);
    });
};
