// Waits on the game that mean the same on a slow machine as on a fast one (#408):
//
//   const { until, timer } = require('./waits');
//   await until(page, '__t.idle()', 5000);              // true as soon as it holds; false once 5s have passed
//   for (const t = await timer(page); !(await t.over(3000));) { ... }   // a loop that samples for 3s
//
// A bound of `ms` is over only when `ms` have passed on the wall clock AND on the game's own clock: the sum
// of the deltas Phaser hands the game each step (its 'step' event). At 60 frames a second the two are the
// same; on a slow machine the game's clock runs behind the wall's, and the game still gets the game time the
// bound was written for. A page with no game is waited on by the wall clock alone. A page whose game clock
// stands still for a check's time limit (limits().checkMs of wall time) ends the wait with what it saw.
//
// No dependency but ./limits: it is handed the playwright page, so the unit tests run it on a simulated page
// (tools/tests/browser-regress.test.js).
const { limits } = require('./limits');

// In the page: window.__waits counts the game's clock and frames from the first wait on that page.
// Self-contained: it is sent to the page as source.
function clocks() {
    const g = window.game;
    if (!window.__waits && g && g.events) {
        const w = window.__waits = { game: 0, frames: 0, since: performance.now(), starts: {} };
        g.events.on('step', (time, delta) => { w.game += delta; w.frames++; });
    }
    const w = window.__waits;
    return { wall: performance.now(), game: w ? w.game : null };
}

const stood = (game, wall) => new Error(`the game stood still: ${Math.round(game)}ms of its clock in ${+(wall / 1000).toFixed(1)}s`);
let next = 0;

/**
 * Until `expr` (a string, or a function run as `(${fn})()`, in the page) is true: true the moment it is, polled
 * every animation frame; false when `ms` have passed on both clocks. Throws when the game's clock stands still.
 * `freeze`: the moment `expr` is true the game runs no more steps until thaw(page) (slowMotion() in browser.js
 * skips them), so what the harness does next lands before the game has moved on, however slow the harness is.
 */
async function until(page, expr, ms = 3000, { freeze = false } = {}) {
    const body = typeof expr === 'function' ? `(${expr})()` : String(expr);
    const id = ++next, { checkMs } = limits();
    const predicate = ({ clocks, body, ms, id, freeze }) => {
        const now = (0, eval)(`(${clocks})`)();
        const w = window.__waits, starts = w ? w.starts : (window.__waitsWall = window.__waitsWall || {});
        if (!starts[id]) starts[id] = now;
        const from = starts[id];
        if ((0, eval)(body)) { delete starts[id]; if (freeze && w) w.frozen = true; return 'ok'; }
        if (now.wall - from.wall >= ms && (now.game === null || from.game === null || now.game - from.game >= ms)) { delete starts[id]; return 'over'; }
        return false;
    };
    let got;
    try {
        got = await page.waitForFunction(predicate, { clocks: String(clocks), body, ms, id, freeze }, { timeout: checkMs, polling: 'raf' });
    } catch (e) {
        if (!/timeout/i.test(e.message)) return false;   // the page went away or the expression threw: not true
        const at = await page.evaluate(({ id }) => {
            const w = window.__waits, from = w && w.starts[id];
            return from && { game: w.game - from.game, wall: performance.now() - from.wall };
        }, { id }).catch(() => null);
        throw stood(at ? at.game : 0, at ? at.wall : checkMs);
    }
    const v = got && typeof got.jsonValue === 'function' ? await got.jsonValue() : got;
    return v === 'ok';
}

/** Lets a game that until(..., { freeze: true }) stopped run again. */
async function thaw(page) {
    await page.evaluate('window.__waits && (window.__waits.frozen = false)');
}

/** { over(ms) }: true once `ms` have passed on both clocks since timer() was called. Throws when the game's clock stands still. */
async function timer(page) {
    const from = await page.evaluate(`(${clocks})()`);
    const { checkMs } = limits();
    return {
        async over(ms) {
            const now = await page.evaluate(`(${clocks})()`);
            const wall = now.wall - from.wall;
            const game = now.game === null || from.game === null ? null : now.game - from.game;
            if (wall >= ms && (game === null || game >= ms)) return true;
            if (wall >= checkMs) throw stood(game || 0, wall);
            return false;
        },
    };
}

module.exports = { until, thaw, timer, clocks };
