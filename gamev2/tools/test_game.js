#!/usr/bin/env node
// The unit tests' runner: `node tools/test_game.js` (from gamev2/). It loads the game's own source into a
// vm context, then runs every test registered by the files in tools/tests/*.test.js (found by name, in
// sorted order; `--reverse` runs files and tests backwards, to show that no test leans on another).
// `node tools/test_game.js <text> [<text> ...]` runs only the tests whose file name or test name contains
// one of the texts. After the run it prints the five slowest tests and the run's total time.
// The whole suite runs its files several at a time (one worker process a core, up to 8, and no more than the
// free memory holds at about 600 MB a worker; `--jobs=<n>` says how many, `--jobs=1` is one process), so a
// test must not write where another file's test reads.
// `--express` leaves out the slow tests, those registered with `test.slow(name, fn)` (one that took a second
// or more on a loaded Workshop host): a quick run while working, several at a time like the whole suite and
// with the texts too. The whole suite, without it, is still the run before a commit; it names a test of
// 5s or more that is not marked slow.
//
// A test file is `module.exports = ({ test, assert, game, ... }) => { test('name', () => { ... }); };`
// and takes what it needs from the helpers below (listed in `helpers` at the bottom). A new file needs no
// edit here. A test that returns a promise (an `async` one) is awaited before the next starts. Test names are unique across all files: a second test of the same name is an error.
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const os = require('os');
const { spawnSync } = require('child_process');

const GV2 = path.dirname(__dirname);
const fired = [];
const ctx = vm.createContext({
    console, URLSearchParams, setTimeout,
    location: { search: '' },
    performance: { now: () => Date.now() },
    KeyboardEvent: class { constructor(type, init) { Object.assign(this, init, { type }); } },
    navigator: { maxTouchPoints: 0 },
    window: { dispatchEvent: (e) => fired.push(e.type + ':' + e.code) },
});
const load = (f) => vm.runInContext(fs.readFileSync(path.join(GV2, 'src', f), 'utf8'), ctx, { filename: f });
['utils/ConfigCodec.js', 'systems/TiledAdapter.js', 'utils/Trips.js', 'utils/Places.js', 'utils/NpcStates.js', 'utils/Journey.js', 'utils/Hints.js', 'utils/SavedPlace.js', 'utils/OnlineSeam.js', 'AudioSettings.js', 'Voice.js', 'MenuManager.js', 'TrainTravel.js', 'StationPicker.js', 'DatePicker.js', 'DialogueManager.js', 'systems/Viewport.js', 'systems/UIScale.js', 'systems/TouchControls.js',
    'utils/JapaneseFont.js', 'ItemIcons.js', 'Energy.js', 'Rally.js', 'Shop.js', 'Music.js', 'Bicycle.js', 'Slurp.js', 'Fishing.js', 'DrinkingGame.js', 'ArchitectDiagram.js', 'Career.js', 'AchievementManager.js', 'JourneyManager.js', 'CharacterCreator.js', 'CharacterSelect.js', 'Intro.js', 'Souvenirs.js', 'systems/NPCManager.js',
    'utils/Seats.js', 'systems/RoomManager.js', 'systems/CollisionSystem.js', 'DebugManager.js', '../tools/world-model.js'].forEach(load);
const game = (expr) => vm.runInContext(expr, ctx);

// The shipped world as the game sees it: config.json decoded, rooms from tiled/*.tmj.
let shipped = null;
const realConfig = () => {
    if (shipped) return shipped;
    ctx.__raw = fs.readFileSync(path.join(GV2, 'config.json'), 'utf8');
    const config = game('decodeConfig(JSON.parse(__raw))');
    for (const key of Object.keys(config.rooms)) {
        const file = path.join(GV2, 'tiled', key.toLowerCase() + '.tmj');
        if (!fs.existsSync(file)) continue;
        ctx.__tmj = fs.readFileSync(file, 'utf8');
        const built = game('TiledAdapter.toRoom(JSON.parse(__tmj))');
        const r = config.rooms[key];
        r.layers = built.layers;
        if (built.transporters.length) r.transporters = built.transporters;
        if (built.worldWidth) r.worldWidth = built.worldWidth;
        if (built.worldHeight) r.worldHeight = built.worldHeight;
        if (built.boundary) r.boundary = built.boundary;
    }
    return (shipped = config);
};
// Boot the date code as the page does, on a stubbed clock and URL.
const bootOn = (today, search) => {
    ctx.__today = today;
    game('todayIso = () => __today');
    ctx.location.search = search || '';
    ctx.__cfg = realConfig();
    game('setTripDates(__cfg)');
    return game('gameDate()');
};
// The travelling cast on a date: "Room/Name" (the izakaya's opponents and staff are fixtures).
const castOn = (config, date) => {
    const resolveNpc = game('resolveNpc'), isCast = game('Trips.isCast'), trips = game('Trips.of')(config);
    const out = [];
    for (const [room, def] of Object.entries(config.rooms)) {
        for (const raw of def.npcs || []) {
            const npc = resolveNpc(raw, date, trips);
            if (npc && isCast(npc) && npc.name !== 'James') out.push(`${room}/${npc.name}`);
        }
    }
    return out.sort();
};

// A Shop with no Phaser behind it: the save blob comes from (and goes to) `store`.
const shopWith = (saved) => {
    const store = { gamev2_shop: saved == null ? null : (typeof saved === 'string' ? saved : JSON.stringify(saved)) };
    ctx.localStorage = { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = v; } };
    const shop = game('Object.create(Shop.prototype)');
    const toasts = [];
    Object.assign(shop, {
        STORE_KEY: 'gamev2_shop', clockOffset: 0, startingMoney: 5000, woreOff: [], notices: [], energyDrain: 1, effects: {},
        catalogue: Array.from(game('Shop.DEFAULT_ITEMS.concat(Shop.fishItems())')),
        scene: { updateHUD() {}, achievementManager: game('Object.create(AchievementManager.prototype)') },
        toast: (m) => toasts.push(m), updateEffectChip() {}, repaint() { this.refreshStock(); },
    });
    shop.scene.shop = shop;
    shop.scene.achievementManager.scene = shop.scene;
    shop.load();
    return { shop, toasts, saved: () => JSON.parse(store.gamev2_shop) };
};

// A DrinkingGame at the izakaya table with `money` in the wallet and stubbed text objects.
const showdownWith = (money, player, bonus) => {
    const text = () => ({ setText() {}, setVisible() {}, setFill() {} });
    const shop = { money, save() {}, fmt: (n) => '¥' + n, buff: (k) => (k === 'prizeBonus' ? (bonus || 1) : 0),
        activeEffects: () => [], toast() {} };
    const g = game('Object.create(DrinkingGame.prototype)');
    Object.assign(g, {
        scene: { shop, updateHUD() {}, player: { baseSpriteKey: player + '_front' },
            time: { now: 0, addEvent: () => ({ remove() {} }), delayedCall: () => ({ remove() {} }) } },
        objs: [], stakeIndex: 0, staked: 0, durationMs: 15000, state: 'ready',
        opponent: game('DrinkingGame.opponentFor')(player),
        statusText: text(), hintText: text(), prizeText: text(), timerText: text(), rulesText: text(),
    });
    g.resetScores();
    return { g, shop };
};

// The world as tools/play.js and /studio/ model it (tools/world-model.js), in a context of its own:
// config.json + the .tmj maps, stitched like the game unless `stitch` is false. `edit(config)` may
// change the decoded config first.
// The sprites it sees are the shipped ones, which no test changes: each is looked up on disk once per
// run, not once per tile per world (a city's tile index asks for every tile of the city).
const spriteFound = new Map(), spriteCells = new Map();
const exists = (key) => {
    if (!spriteFound.has(key)) spriteFound.set(key, fs.existsSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
    return spriteFound.get(key);
};
const sizeOf = (key) => {
    if (!spriteCells.has(key)) {
        const b = Buffer.alloc(24), fd = fs.openSync(path.join(GV2, 'assets', 'sprites', key + '.png'), 'r');
        fs.readSync(fd, b, 0, 24, 0);
        fs.closeSync(fd);
        spriteCells.set(key, [Math.max(1, Math.round(b.readUInt32BE(16) / 64)), Math.max(1, Math.round(b.readUInt32BE(20) / 64))]);
    }
    return spriteCells.get(key).slice();
};
const worldWith = (stitch, edit) => {
    const w = vm.createContext({ console, URLSearchParams, location: { search: '' } });
    for (const f of ['utils/ConfigCodec.js', 'utils/Trips.js', 'utils/NpcStates.js', 'utils/Journey.js', 'utils/Interactions.js', 'utils/Seats.js', 'systems/TiledAdapter.js',
        'systems/RoomManager.js', 'systems/CollisionSystem.js', 'systems/CityStitcher.js', 'utils/OnlineSeam.js', 'systems/Occlusion.js', 'systems/NPCManager.js', 'Shop.js', 'TrainTravel.js',
        '../tools/world-model.js']) {
        vm.runInContext(fs.readFileSync(path.join(GV2, 'src', f), 'utf8'), w, { filename: f });
    }
    const run = (expr) => vm.runInContext(expr, w);
    const config = run('decodeConfig')(JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8')));
    run('WorldModel').applyTiled(config, (key) => {
        const file = path.join(GV2, 'tiled', key.toLowerCase() + '.tmj');
        return fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : null;
    });
    if (edit) edit(config);
    const world = new (run('WorldModel'))(config, { exists, sizeOf }, { date: '2025-11-11' }, { stitch });
    return { world, run, config };
};

// `python3 <args>` on the committed world, in a scratch project of its own (config.json copied; tools, assets
// and tiled linked), run once per command line and kept: { status, stdout, stderr, config } with `config`
// config.json's text after the run. For commands on the unchanged world only; a test that edits the config
// first keeps its own scratch (issue #422: four tests share one generate_houses.py run).
const reruns = new Map();
const rerun = (...args) => {
    const key = JSON.stringify(args);
    if (!reruns.has(key)) {
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'gamev2-rerun-'));
        try {
            for (const d of ['tools', 'assets', 'tiled']) fs.symlinkSync(path.join(GV2, d), path.join(tmp, d));
            fs.copyFileSync(path.join(GV2, 'config.json'), path.join(tmp, 'config.json'));
            const run = spawnSync('python3', args, { cwd: tmp, encoding: 'utf8', maxBuffer: 1 << 26,
                env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
            reruns.set(key, Object.freeze({ status: run.status, stdout: run.stdout, stderr: run.stderr,
                config: fs.readFileSync(path.join(tmp, 'config.json'), 'utf8') }));
        } finally {
            fs.rmSync(tmp, { recursive: true, force: true });
        }
    }
    return reruns.get(key);
};

// What a test file can ask for. `require` and `__dirname` are this file's, so `require('./png')` and
// paths under tools/ read the same from a test file as they did when the tests lived here.
const tests = new Map();
let file = null;
const test = (name, fn) => {
    if (typeof name !== 'string' || !name || typeof fn !== 'function') throw new Error(`${file}: test(name, fn) wants a name and a function`);
    if (tests.has(name)) throw new Error(`duplicate test name in ${file}${tests.get(name).file === file ? '' : ' and ' + tests.get(name).file}: ${name}`);
    tests.set(name, { fn, file });
};
test.slow = (name, fn) => { test(name, fn); tests.get(name).slow = true; };
const helpers = { test, assert, fs, path, vm, GV2, ctx, fired, load, game, realConfig, bootOn, castOn, shopWith, showdownWith, worldWith,
    rerun, require, __dirname };

// A child process that hangs fails its test by name instead of hanging the run: every spawnSync without a
// timeout of its own gets ten minutes (the slowest generator test takes about 80s on a loaded Workshop host).
const SPAWN_MS = 600000;
const childProcess = require('child_process');
const realSpawnSync = childProcess.spawnSync;
childProcess.spawnSync = (cmd, args, opts) => {
    if (args && !Array.isArray(args)) { opts = args; args = []; }
    return realSpawnSync(cmd, args || [], { ...(opts || {}), timeout: (opts && opts.timeout) || SPAWN_MS });
};

const TESTS = path.join(__dirname, 'tests');
const flags = process.argv.slice(2).filter((a) => a.startsWith('--'));
const reverse = flags.includes('--reverse');
const worker = flags.includes('--worker');
const express = flags.includes('--express');
const jobsFlag = flags.find((a) => /^--jobs=\d+$/.test(a));
const unknown = flags.filter((a) => a !== '--reverse' && a !== '--worker' && a !== '--express' && a !== jobsFlag);
if (unknown.length) { console.log('unknown option ' + unknown.join(' ') + ' (--reverse, --jobs=<n>, --express)'); process.exit(1); }
const filters = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const files = fs.readdirSync(TESTS).filter((f) => f.endsWith('.test.js')).sort();
if (!files.length) throw new Error('no test files in ' + TESTS);
for (file of files) {
    const register = require(path.join(TESTS, file));
    if (typeof register !== 'function') throw new Error(`${file}: module.exports must be a function taking the helpers`);
    const before = tests.size;
    register(helpers);
    if (tests.size === before) throw new Error(`${file}: registers no test`);
}
file = null;

const entries = Array.from(tests).filter(([name, t]) => (!filters.length || filters.some((f) => t.file.includes(f) || name.includes(f)))
    && !(express && t.slow));
if (!entries.length) {
    console.log('no test file or test name contains ' + filters.map((f) => JSON.stringify(f)).join(' or '));
    process.exit(1);
}

// the tests of `list`, one after another: { lines, times, failed }, each line said through `say` as it is known
const runTests = async (list, say) => {
    const out = { times: [], failed: 0 };
    for (const [name, { fn }] of list) {
        // a worker lets its IPC channel be read between tests, so it sees its runner go mid-file (below)
        if (worker) await new Promise((resolve) => setImmediate(resolve));
        const t0 = process.hrtime.bigint();
        // a test of 5s or more says how long it took: where the run's time goes
        const took = () => { const ms = Number(process.hrtime.bigint() - t0) / 1e6; return ms >= 5000 ? ` (${Math.round(ms / 1000)}s)` : ''; };
        try { await fn(); say('ok   ' + name + took()); }
        catch (e) { out.failed++; say('FAIL ' + name + took() + '\n     ' + e.message); }
        out.times.push([name, Number(process.hrtime.bigint() - t0) / 1e9]);
    }
    return out;
};

const summary = (times, failed, started, jobs) => {
    const total = Number(process.hrtime.bigint() - started) / 1e9;
    times.sort((a, b) => b[1] - a[1]);
    // the whole suite names the tests an --express run would still wait on (on a loaded host, many more)
    const unmarked = filters.length || express ? [] : times.filter(([name, s]) => s >= 5 && !tests.get(name).slow);
    if (unmarked.length) {
        console.log('\n5s or more but not marked slow (test.slow), so in --express runs:');
        for (const [name, s] of unmarked.slice(0, 10)) console.log(`  ${s.toFixed(2)}s  ${name}`);
        if (unmarked.length > 10) console.log(`  and ${unmarked.length - 10} more`);
    }
    console.log('\nslowest tests:');
    for (const [name, s] of times.slice(0, 5)) console.log(`  ${s.toFixed(2)}s  ${name}`);
    console.log(`total ${total.toFixed(2)}s` + (jobs > 1 ? ` (${jobs} at a time)` : ''));
    if (filters.length || express) console.log(`${entries.length} ran, ${tests.size - entries.length} left out`);
    if (express) console.log('an --express run: the slow tests were left out; the whole suite is the run before a commit');
    console.log(failed ? `${failed} failed` : `${entries.length} passed`);
    process.exitCode = failed ? 1 : 0;
};

// The whole suite runs its files several at a time, each file's tests in order in one process: a worker is
// this file run again with --worker, handed one file after another. `--jobs=1`, a filter or --reverse runs
// everything in this process, in order. An --express run hands out only the files with a test left in.
// By default a worker a core, up to 8, and as many as the memory free to this process holds (#569): a worker
// loads every test file and the game, about 450 MB, and on a shared 12 GB host eight of them were killed for
// memory. process.availableMemory() counts a container's memory limit, which os.freemem() does not.
const WORKER_BYTES = 600 * 2 ** 20;
const defaultJobs = (cores, free) => Math.max(1, Math.min(cores, 8, Math.floor(free / WORKER_BYTES)));
const queued = files.filter((f) => entries.some(([, t]) => t.file === f));
const jobs = filters.length || reverse ? 1 : Math.min(jobsFlag ? Number(jobsFlag.slice(7))
    : defaultJobs(os.cpus().length, process.availableMemory ? process.availableMemory() : os.freemem()), queued.length);
const started = process.hrtime.bigint();
if (worker) {
    // a worker whose runner has gone (killed, or done with it) goes too, instead of running on as an orphan
    process.on('disconnect', () => process.exit(0));
    process.on('message', async ({ file: f }) => {
        const lines = [];
        const out = await runTests(entries.filter(([, t]) => t.file === f), (line) => lines.push(line));
        process.send({ file: f, lines, ...out });
    });
    process.send({ ready: true });
} else if (jobs <= 1) {
    runTests(reverse ? entries.reverse() : entries, (line) => console.log(line)).then(({ times, failed }) => summary(times, failed, started, 1));
} else {
    const queue = queued.slice();
    const times = [];
    let failed = 0, left = jobs;
    for (let i = 0; i < jobs; i++) {
        const child = childProcess.fork(__filename, ['--worker'].concat(express ? ['--express'] : []), { stdio: 'inherit' });
        let doing = null;
        const next = () => { doing = queue.shift() || null; if (doing) child.send({ file: doing }); else child.disconnect(); };
        child.on('message', (m) => {
            if (!m.ready) { console.log(m.lines.join('\n')); times.push(...m.times); failed += m.failed; }
            next();
        });
        child.on('exit', (code, sig) => {
            // a worker that went with a file in hand: that file has no answer
            if (doing) { failed++; console.log(`FAIL ${doing}\n     its worker exited (${sig || code}) before the file's tests had an answer`); }
            if (--left === 0) summary(times, failed, started, jobs);
        });
    }
}
