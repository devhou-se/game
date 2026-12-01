// node tools/browser/serve.js start [--dist]    (from gamev2/)
// node tools/browser/serve.js stop
//
// Starts and stops what the browser tools need (#420):
//  - start: this checkout's headless Chrome, a playwright launchServer on 127.0.0.1 at /pw (browser.js
//    connects there) on a port of the checkout's own (checkoutPort: 9400-9899 from its path, so two worktrees
//    do not run on one Chrome), and `python3 -m http.server` serving gamev2/ (or the build in ../dist
//    with --dist) on a free port. Stdout is exactly `PORT=<port>`; stderr says what happened. Again: reuses
//    what answers and prints the same port. If the Chromium build playwright-core asks for is missing, the
//    newest chromium_headless_shell-* under $PLAYWRIGHT_BROWSERS_PATH is launched, or else the installed Chrome.
//  - stop: stops this checkout's game servers, and Chrome once no server is left, by the pids saved in
//    gamev2-browser-serve-<chrome port>.json in the system temp directory, and only a pid whose command line shows it
//    is still that process. Nothing running is not an error.
// Never stop these with `pkill -f <name>`: the pattern matches the shell running it too (exit 144).
//
// CHROME_PORT picks the Chrome's port instead; SERVE_STATE moves the state file (the unit test uses both).
// No dependency at load time: browser.js and the unit tests require it; playwright-core is required where needed.
const fs = require('fs');
const os = require('os');
const path = require('path');
const net = require('net');
const http = require('http');
const { spawn, spawnSync } = require('child_process');

const GV2 = path.resolve(__dirname, '..', '..');
const DIST = path.resolve(GV2, '..', 'dist');
const DAEMON = '--chrome-daemon', PYTHON = 'http.server', BROWSER = '--remote-debugging-pipe';
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const squeeze = (s) => String(s).replace(/\s+/g, ' ').trim().slice(0, 600);

/** The Chrome port of the checkout whose gamev2/ is `root`: 9400-9899, the same every time. */
function checkoutPort(root = GV2) {
    let h = 0;
    for (const c of root) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    return 9400 + h % 500;
}

/** Where this checkout's Chrome listens: browser.js connects to `ws`. */
function address(env = process.env, root = GV2) {
    const port = Number(env.CHROME_PORT) || checkoutPort(root);
    return { host: '127.0.0.1', port, wsPath: '/pw', ws: `ws://127.0.0.1:${port}/pw` };
}

/** What launchServer is given. `host` matters: without it the server listens on IPv6 only. */
function launchOptions(env = process.env, executablePath) {
    const { host, port, wsPath } = address(env);
    const o = { host, port, wsPath, headless: true };
    if (executablePath) o.executablePath = executablePath;
    return o;
}

// the headless shell in a chromium_headless_shell-<n> folder, one folder down, or null
function headlessShell(build) {
    let subs;
    try { subs = fs.readdirSync(build, { withFileTypes: true }).filter((d) => d.isDirectory()); } catch (e) { return null; }
    for (const sub of subs) {
        for (const name of ['chrome-headless-shell', 'headless_shell']) {
            const file = path.join(build, sub.name, name);
            if (fs.existsSync(file)) return file;
        }
    }
    return null;
}

/** The newest headless shell under `dir` when the `wanted` revision is not there: { revision, executablePath }, else null. */
function fallbackChromium(dir, wanted) {
    if (!dir || !wanted) return null;
    let names;
    try { names = fs.readdirSync(dir); } catch (e) { return null; }
    if (headlessShell(path.join(dir, `chromium_headless_shell-${wanted}`))) return null;   // playwright launches it itself
    const builds = names.map((n) => /^chromium_headless_shell-(\d+)$/.exec(n)).filter(Boolean)
        .map((m) => ({ revision: m[1], n: Number(m[1]) })).sort((a, b) => b.n - a.n);
    for (const b of builds) {
        const executablePath = headlessShell(path.join(dir, `chromium_headless_shell-${b.revision}`));
        if (executablePath) return { revision: b.revision, executablePath };
    }
    return null;
}

// the headless-shell revision the installed playwright-core asks for, and the folder its browsers are in
function wantedChromium(env, chromium) {
    let wanted = null, dir = env.PLAYWRIGHT_BROWSERS_PATH || null;
    try {
        const json = JSON.parse(fs.readFileSync(path.join(path.dirname(require.resolve('playwright-core')), 'browsers.json'), 'utf8'));
        const b = json.browsers.find((x) => x.name === 'chromium-headless-shell');
        if (b) wanted = String(b.revision);
    } catch (e) { /* no browsers.json: let playwright choose */ }
    if (!dir) {
        try { const m = /^(.*)[\\/]chromium-\d+[\\/]/.exec(chromium.executablePath() || ''); if (m) dir = m[1]; } catch (e) { /* none */ }
    }
    return { wanted, dir };
}

function files(env = process.env) {
    const state = env.SERVE_STATE || path.join(os.tmpdir(), `gamev2-browser-serve-${address(env).port}.json`);
    return { state, lock: state + '.lock', log: state + '.log' };
}

function readState(env = process.env) {
    try {
        const s = JSON.parse(fs.readFileSync(files(env).state, 'utf8'));
        return { chrome: s.chrome || null, servers: Array.isArray(s.servers) ? s.servers : [] };
    } catch (e) { return { chrome: null, servers: [] }; }
}

// written by rename; removed when nothing is left in it
function writeState(env, state) {
    const f = files(env).state;
    if (!state.chrome && !state.servers.length) { fs.rmSync(f, { force: true }); return; }
    const tmp = `${f}.${process.pid}.tmp`;
    fs.writeFileSync(tmp, JSON.stringify(state, null, 2) + '\n');
    fs.renameSync(tmp, f);
}

// the command line of a running pid; '' when it is gone or a zombie (whose command line is empty)
function cmdline(pid) {
    if (!Number.isInteger(pid) || pid <= 1) return '';
    try { return fs.readFileSync(`/proc/${pid}/cmdline`, 'utf8').replace(/\0/g, ' ').trim(); } catch (e) { /* gone, or no /proc */ }
    if (fs.existsSync('/proc/self/cmdline')) return '';
    const ps = spawnSync('ps', ['-p', String(pid), '-o', 'args='], { encoding: 'utf8' });
    return ps.status === 0 ? ps.stdout.trim() : '';
}
const ours = (pid, marker) => cmdline(pid).includes(marker);

// until `fn()` is false, at most `ms`: true if it went
async function gone(fn, ms) {
    for (const t0 = Date.now(); Date.now() - t0 < ms; await sleep(100)) if (!fn()) return true;
    return !fn();
}

// SIGTERM, up to 5 s for it to go, then SIGKILL and 2 s more; false (and no signal) for a pid that is not ours
async function end(pid, marker) {
    if (!ours(pid, marker)) return false;
    try { process.kill(pid, 'SIGTERM'); } catch (e) { return false; }
    if (await gone(() => ours(pid, marker), 5000)) return true;
    try { process.kill(pid, 'SIGKILL'); } catch (e) { /* went */ }
    await gone(() => ours(pid, marker), 2000);
    return true;
}

// a directory as a lock: wait for it, take over one older than any start
async function locked(env, fn) {
    const { lock } = files(env);
    for (;;) {
        try { fs.mkdirSync(lock); break; } catch (e) {
            if (e.code !== 'EEXIST') throw e;
            try { if (Date.now() - fs.statSync(lock).mtimeMs > 120000) { fs.rmSync(lock, { recursive: true, force: true }); continue; } } catch (e2) { continue; }
            await sleep(200);
        }
    }
    try { return await fn(); } finally { fs.rmSync(lock, { recursive: true, force: true }); }
}

function playwright() {
    try { return require('playwright-core'); } catch (e) {
        throw new Error('playwright-core is not where node can find it: set NODE_PATH (tools/browser/README.md)');
    }
}

async function answering(chromium, ws) {
    try { const b = await chromium.connect(ws, { timeout: 3000 }); await b.close(); return true; } catch (e) { return false; }
}

const ok200 = (port) => new Promise((ok) => {
    const req = http.get({ host: '127.0.0.1', port, path: '/index.html', timeout: 2000 }, (res) => { res.resume(); ok(res.statusCode === 200); });
    req.on('timeout', () => { req.destroy(); ok(false); });
    req.on('error', () => ok(false));
});

const freePort = () => new Promise((ok, no) => {
    const s = net.createServer();
    s.on('error', no);
    s.listen(0, '127.0.0.1', () => { const { port } = s.address(); s.close(() => ok(port)); });
});

// the daemon, detached, reporting the browser's pid or the launch error over IPC
async function startChrome(env) {
    const f = files(env);
    const out = fs.openSync(f.log, 'w');
    let child;
    try {
        child = spawn(process.execPath, [__filename, DAEMON], { detached: true, stdio: ['ignore', out, out, 'ipc'], env });
    } finally { fs.closeSync(out); }
    const said = await new Promise((ok) => {
        const timer = setTimeout(() => ok({ error: 'no answer from the Chrome daemon in 30s' }), 30000);
        const done = (v) => { clearTimeout(timer); ok(v); };
        child.on('message', (m) => done(m || {}));
        child.on('error', (e) => done({ error: e.message }));
        child.on('exit', (code, sig) => done({ error: `the Chrome daemon exited (${sig || code})` }));
    });
    try { child.disconnect(); } catch (e) { /* gone */ }
    child.unref();
    if (said.error || !said.browserPid) {
        await end(child.pid, DAEMON);
        throw new Error(`could not start Chrome: ${squeeze(said.error || 'no browser pid')} (log: ${f.log})`);
    }
    return { pid: child.pid, browserPid: said.browserPid, ws: address(env).ws, executablePath: said.executablePath || null };
}

// python3 -m http.server on a free port, detached, answering /index.html
async function startServer(root) {
    let last;
    for (let i = 0; i < 3; i++) {
        const port = await freePort();
        const child = spawn('python3', ['-m', PYTHON, String(port), '--bind', '127.0.0.1'], { cwd: root, detached: true, stdio: 'ignore' });
        let failed = null;
        child.on('error', (e) => { failed = e.code === 'ENOENT' ? 'python3 not found' : e.message; });
        child.on('exit', (code, sig) => { failed = failed || `python3 -m http.server exited (${sig || code})`; });
        child.unref();
        for (const t0 = Date.now(); !failed && Date.now() - t0 < 10000; await sleep(100)) {
            if (await ok200(port)) return { root, pid: child.pid, port };
        }
        if (!failed) { await end(child.pid, PYTHON); failed = `port ${port} did not answer in 10s`; }
        last = failed;
        if (last === 'python3 not found') break;
    }
    throw new Error(`could not serve ${root}: ${last}`);
}

const label = (root) => path.basename(root) + '/';

/** Starts (or reuses) Chrome and a server for gamev2/ (or ../dist): { port, root, started: { chrome, server } }. */
async function start({ dist = false, env = process.env, log = () => {} } = {}) {
    const root = dist ? DIST : GV2;
    if (!fs.existsSync(path.join(root, 'index.html'))) {
        throw new Error(dist ? 'no build in ../dist: run node tools/build_dist.js first' : `no index.html in ${root}`);
    }
    return locked(env, async () => {
        const state = readState(env);
        state.servers = state.servers.filter((s) => ours(s.pid, PYTHON));
        if (state.chrome && !ours(state.chrome.pid, DAEMON)) state.chrome = null;
        const started = { chrome: false, server: false };
        const { chromium } = playwright();
        const { ws } = address(env);
        if (await answering(chromium, ws)) {
            log(`serve: Chrome already answering at ${ws}`);
        } else {
            if (state.chrome) { await end(state.chrome.pid, DAEMON); state.chrome = null; }
            state.chrome = await startChrome(env);
            started.chrome = true;
            writeState(env, state);
            log(`serve: Chrome started (pid ${state.chrome.pid}) at ${ws}`);
        }
        try {
            let entry = state.servers.find((s) => s.root === root);
            if (entry && !(await ok200(entry.port))) {
                await end(entry.pid, PYTHON);
                state.servers = state.servers.filter((s) => s !== entry);
                entry = null;
            }
            if (entry) {
                log(`serve: ${label(root)} already served on port ${entry.port}`);
            } else {
                entry = await startServer(root);
                state.servers.push(entry);
                started.server = true;
                log(`serve: ${label(root)} served on port ${entry.port} (pid ${entry.pid})`);
            }
            writeState(env, state);
            return { port: entry.port, root, started };
        } catch (e) {
            if (started.chrome) { await stopChrome(state.chrome, log); state.chrome = null; }
            writeState(env, state);
            throw e;
        }
    });
}

async function stopChrome(chrome, log) {
    const ended = await end(chrome.pid, DAEMON);
    // playwright closes the browser on the daemon's SIGTERM; this is the net if it did not
    if (chrome.browserPid && !(await gone(() => ours(chrome.browserPid, BROWSER), 3000))) {
        try { process.kill(chrome.browserPid, 'SIGKILL'); } catch (e) { /* went */ }
    }
    if (ended) log(`serve: stopped Chrome (pid ${chrome.pid})`);
    return ended;
}

/** Stops this checkout's servers (or, with `only`, what one start started), and Chrome when no server is left. */
async function stop({ only = null, env = process.env, log = () => {} } = {}) {
    return locked(env, async () => {
        const state = readState(env);
        state.servers = state.servers.filter((s) => ours(s.pid, PYTHON));
        if (state.chrome && !ours(state.chrome.pid, DAEMON)) state.chrome = null;
        const mine = only ? (only.server ? [only.root] : []) : [GV2, DIST];
        const stopped = [];
        for (const s of state.servers.filter((x) => mine.includes(x.root))) {
            if (await end(s.pid, PYTHON)) {
                log(`serve: stopped the game server on port ${s.port} (pid ${s.pid})`);
                stopped.push({ server: s });
            }
            state.servers = state.servers.filter((x) => x !== s);
        }
        if (state.chrome && !state.servers.length && (!only || only.chrome)) {
            if (await stopChrome(state.chrome, log)) stopped.push({ chrome: state.chrome });
            state.chrome = null;
        }
        writeState(env, state);
        if (state.chrome && state.servers.length) log(`serve: Chrome left running for ${state.servers.map((s) => s.root).join(', ')}`);
        if (!stopped.length) log('serve: nothing was running');
        return stopped;
    });
}

/** For regress.js and smoke.js with no PORT: start, run `script` again with PORT, stop what was started, exit with its code. */
async function rerunWithServers(script, args = process.argv.slice(2)) {
    const { port, root, started } = await start({ log: console.error });
    const child = spawn(process.execPath, [script, ...args], { stdio: 'inherit', env: { ...process.env, PORT: String(port) } });
    for (const sig of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(sig, () => { try { child.kill(sig); } catch (e) { /* gone */ } });
    const code = await new Promise((ok) => {
        child.on('error', (e) => { console.error(`serve: could not run ${script}: ${e.message}`); ok(1); });
        child.on('exit', (c) => ok(c === null ? 1 : c));
    });
    await stop({ only: { ...started, root }, log: console.error });
    process.exit(code);
}

// --chrome-daemon: launch Chrome, tell the parent, stay alive while it runs. playwright's own SIGTERM handler
// closes the browser and exits.
async function daemon() {
    try {
        const { chromium } = playwright();
        const { wanted, dir } = wantedChromium(process.env, chromium);
        const fallback = fallbackChromium(dir, wanted);
        if (fallback) console.log(`playwright-core wants chromium_headless_shell-${wanted}, using ${fallback.revision} (${fallback.executablePath})`);
        const options = launchOptions(process.env, fallback && fallback.executablePath);
        let server;
        try { server = await chromium.launchServer(options); } catch (e) {
            if (fallback || !/Executable doesn't exist/.test(e.message)) throw e;
            console.log('no Chromium of playwright-core on disk, using the installed Chrome');
            server = await chromium.launchServer({ ...options, channel: 'chrome' });
        }
        server.on('close', () => process.exit(0));
        const proc = server.process && server.process();
        console.log(`launched at ${address().ws} (browser pid ${proc && proc.pid})`);
        process.send({ browserPid: proc && proc.pid, executablePath: fallback ? fallback.executablePath : null }, () => process.disconnect());
    } catch (e) {
        console.log(e && e.stack || e);
        if (process.send) process.send({ error: e && e.message || String(e) }, () => process.exit(1));
        else process.exit(1);
    }
}

if (require.main === module) {
    const [cmd, ...rest] = process.argv.slice(2);
    if (cmd === DAEMON) daemon();
    else if (cmd === 'start' && rest.every((a) => a === '--dist')) {
        start({ dist: rest.includes('--dist'), log: console.error }).then(({ port }) => {
            console.log(`PORT=${port}`);
            console.error('serve: stop both with: node tools/browser/serve.js stop');
        }, (e) => { console.error(`serve: ${e.message}`); process.exitCode = 1; });
    } else if (cmd === 'stop' && !rest.length) {
        stop({ log: console.error }).catch((e) => { console.error(`serve: ${e.message}`); process.exitCode = 1; });
    } else {
        console.error('usage: node tools/browser/serve.js start [--dist] | stop');
        process.exitCode = 2;
    }
}

module.exports = { address, checkoutPort, launchOptions, fallbackChromium, files, readState, ours, start, stop, rerunWithServers, GV2, DIST };
