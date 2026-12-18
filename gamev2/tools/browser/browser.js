// const { open, ready, hold, frames } = require('./browser');
// const { page, errors, close, url } = await open({ storage: {k: 'v'}, touch: false, width: 1280, height: 960 });
// (music: true for a profile that plays the music: every other one has it at 0)
// Each open() is its own isolated context on this checkout's ONE browser (serve.js). ALWAYS close() (try/finally).
// A key goes down and up through hold(); a script that sends its own key-up waits frames(page) after it.
const { chromium } = require('playwright-core');
const { limits } = require('./limits');
const { until, thaw, timer } = require('./waits');
const { address } = require('./serve');
const PORT = process.env.PORT || 8123;
const BASE = `http://127.0.0.1:${PORT}/`;
// a returning player: no creator, no intro
const SEEN = { gamev2_creator_seen: '1', gamev2_intro_seen: '1' };
// ...who has finished the prologue and has every region on the rail pass (#542, #564), so the world is open
// as it was before the progression: the ride and flight checks are the same with the gate on or off. From
// config.json's journey block (every region but the hub picked, home granted); a fresh profile can ask for it.
const JOURNEY_DONE = (() => {
    const j = JSON.parse(require('fs').readFileSync(require('path').join(__dirname, '..', '..', 'config.json'), 'utf8')).journey || {};
    const ids = Object.keys(j.regions || {});
    return { gamev2_journey: JSON.stringify({ v: 1, prologue: 'done', settled: 1, picked: ids.filter(id => id !== j.hub && id !== j.home).sort(),
        granted: ids.filter(id => id === j.home), asked: {}, tasks: {}, met: {}, read: {}, locals: {} }) };
})();

const MUSIC_OFF = { gamev2_audio: JSON.stringify({ v: 1, music: 0, sfx: 10 }) };

async function open(opts = {}) {
    let browser;
    try { browser = await chromium.connect(address().ws); } catch (e) {
        if (/ECONNREFUSED/.test(e.message)) e.message += `: no Chrome at ${address().ws} (start it: node tools/browser/serve.js start)`;
        throw e;
    }
    const width = opts.width || 1280, height = opts.height || 960;
    const context = await browser.newContext({
        viewport: { width, height }, hasTouch: !!opts.touch, isMobile: !!opts.mobile,
        deviceScaleFactor: 1,
    });
    // every profile, a fresh one too, has the music at 0 unless it asks for it (opts.music): no other check
    // downloads or decodes a track, and none hears one (#579)
    const quiet = opts.music ? {} : MUSIC_OFF;
    const storage = opts.fresh ? { ...quiet, ...(opts.storage || {}) } : { ...SEEN, ...JOURNEY_DONE, ...quiet, ...(opts.storage || {}) };
    await context.addInitScript((s) => { for (const [k, v] of Object.entries(s)) if (localStorage.getItem(k) === null) localStorage.setItem(k, v); }, storage);
    if (opts.now) {   // stub the real clock: opts.now = '2027-02-20T12:00:00'
        await context.addInitScript((iso) => {
            const t0 = new Date(iso).getTime(), real = Date, start = real.now();
            class D extends real { constructor(...a) { if (a.length) super(...a); else super(t0 + (real.now() - start)); } static now() { return t0 + (real.now() - start); } }
            window.Date = D;
        }, opts.now);
    }
    const page = await context.newPage();
    page.setDefaultNavigationTimeout(limits().loadMs);
    const errors = [];
    page.on('pageerror', e => errors.push('pageerror: ' + e.message));
    page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
    const url = (q = '?notitle=1&nointro=1') => BASE + q;
    const close = async () => { await context.close(); await browser.close(); };
    return { page, context, errors, close, url, BASE };
}

// wait until the game scene has a player and the room is loaded; then the game runs in slow motion on a slow machine
async function ready(page) {
    await page.waitForFunction(() => {
        const s = window.game && window.game.scene && window.game.scene.keys.GameScene;
        return s && s.player && s.roomManager && s.roomManager.currentRoom && !s.roomManager.isTransitioning;
    }, null, { timeout: limits().loadMs });
    await slowMotion(page);
}

// Phaser counts a frame longer than its ceiling (TimeStep._min, 200ms) as a stale shorter one, and up to that
// as what it took, so on a slow machine the game skips ahead by a varying amount a frame. With the ceiling at
// 20ms a long frame counts as a frame the game has already had: the game's clock goes by frames, a slow run is
// the game in slow motion, and the harness's few frames a key always fit (#408). At 60 frames a second no
// frame is over 20ms and nothing changes.
// The scenes' `time` (scene.time.now, which Career's clock and flash read) is the frame's raw timestamp, so it
// is given one that moves by the same delta: the whole game is in the same slow motion, and at 60 frames a
// second the two timestamps are one. Phaser 4.2.0's private fields and its step callback: an upgrade must read
// TimeStep.step and smoothDelta again, and this says so rather than doing nothing.
const SLOW_FRAME_MS = 20;
async function slowMotion(page) {
    await page.evaluate((most) => {
        const loop = window.game.loop;
        if (typeof loop._min !== 'number' || typeof loop.callback !== 'function' || !Array.isArray(loop.deltaHistory)) throw new Error("Phaser's TimeStep has no _min, callback or deltaHistory: the slow-motion hook needs another look");
        loop._min = Math.min(loop._min, most);
        // the delta is the mean of the last frames: the long ones from before the hook are not had again
        for (let i = 0; i < loop.deltaHistory.length; i++) loop.deltaHistory[i] = Math.min(loop.deltaHistory[i], most);
        if (loop.__slow) return;
        const step = loop.callback;
        let now = null;
        // a frame while the harness holds the game still (until()'s `freeze`) is not a step of the game
        loop.callback = (time, delta) => { if (!(window.__waits && window.__waits.frozen)) step((now = now === null ? time : now + delta), delta); };
        loop.__slow = true;
    }, SLOW_FRAME_MS);
}

// until the game has run `n` more frames: whatever went down or up before this has been read by the
// game's once-a-frame input, at any frame rate
async function frames(page, n = 2) {
    const from = await page.evaluate('window.game.loop.frame');
    const { stallMs } = limits();
    try { await page.waitForFunction(`window.game.loop.frame >= ${from + n}`, null, { timeout: stallMs }); }
    catch (e) { throw new Error(`the game ran fewer than ${n} frames in ${+(stallMs / 1000).toFixed(1)}s`); }
}

// hold a key until `done()` (evaluated in the page) is true, at most `ms` on the wall clock and the game's
// (waits.js), then let it go until the game has run two frames with it up. A short tap can be dropped when
// the frame rate dips, so never rely on a fixed 80ms press; and a release shorter than a frame is never seen
// by the game, so the next press of that key is then not a press (#238). From the frame `done()` is true to
// the key-up the game is held still: a harness slower than the game's frames would otherwise let the key
// that started one step start another (#408)
async function hold(page, key, done, ms = 1500) {
    await page.keyboard.down(key);
    try { await until(page, done, ms, { freeze: true }); /* the caller asserts */ } finally {
        await page.keyboard.up(key);
        await thaw(page).catch(() => {});
    }
    await Promise.all([page.waitForTimeout(120), frames(page)]);
}

module.exports = { open, ready, hold, frames, until, thaw, timer, slowMotion, SLOW_FRAME_MS, BASE, PORT, JOURNEY_DONE };
