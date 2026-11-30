// How long regress.js may take: the whole run, any one check, and the guards against a page that has stopped
// (2 frames in 5s, a page loaded in 30s). The whole run's limit grows with the suite: 80s, and 5s more for every
// check that has finished, so a run with more checks is given more time and a stall is still caught (#547). They are there to stop a stalled browser hanging the queue, not to
// judge the game, so a slow machine may stretch them:
//
//   REGRESS_TIME_SCALE=2 PORT=<port> node regress.js     # twice as long for the run, each check and the guards
//
// Nothing else changes: every assertion is as written, and the waits on game state inside a check are bounded
// on the game's own clock as well as the wall's (waits.js), so they need no scale.
// No dependencies, so the unit tests can load it without playwright-core.
const DEADLINE_MS = 80000;   // the run's limit before any check has finished
const SHARE_MS = 5000;       // and what each check that finishes adds to it (a check is ~0.7s at full speed, ~10s in a Workshop container)
const CHECK_MS = 25000;
const STALL_MS = 5000;       // frames(): the game ran 2 frames in this
const LOAD_MS = 30000;       // a page loaded and the game ready in this
const MAX_SCALE = 100;       // a run that needs more than this is not slow, it is stuck

/** { scale, deadlineMs, shareMs, checkMs, stallMs, loadMs } for an environment; throws on a REGRESS_TIME_SCALE that is not a number from 1 to 100. */
function limits(env = process.env) {
    const raw = env.REGRESS_TIME_SCALE;
    let scale = 1;
    if (raw !== undefined && raw !== '') {
        scale = /^\d+(\.\d+)?$/.test(raw) ? Number(raw) : NaN;
        // below 1 would only shorten the limits; a plain number is asked for so a typo cannot pass as one
        if (!(scale >= 1 && scale <= MAX_SCALE)) {
            throw new Error(`REGRESS_TIME_SCALE must be a number from 1 to ${MAX_SCALE} (1 is the usual limits), not ${JSON.stringify(raw)}`);
        }
    }
    const by = (ms) => Math.round(ms * scale);
    return { scale, deadlineMs: by(DEADLINE_MS), shareMs: by(SHARE_MS), checkMs: by(CHECK_MS), stallMs: by(STALL_MS), loadMs: by(LOAD_MS) };
}

/** The whole run's limit in ms once `finished` checks have an answer: the deadline and a share for each of them. */
const runMs = ({ deadlineMs, shareMs }, finished) => deadlineMs + shareMs * finished;

module.exports = { limits, runMs, DEADLINE_MS, SHARE_MS, CHECK_MS, STALL_MS, LOAD_MS, MAX_SCALE };
