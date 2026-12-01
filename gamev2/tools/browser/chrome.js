// node tools/browser/chrome.js — starts this checkout's headless Chrome where browser.js connects to it
// (serve.js' address(): 127.0.0.1, the checkout's own port or CHROME_PORT, at /pw) and stays up until it is stopped (kill <pid>, Ctrl-C), then closes it.
//
// It launches playwright's own Chromium when that is on disk. When it is not (an image whose playwright-core
// wants a revision it does not have), it takes the newest one under the browsers folders (find()).
// REGRESS_CHROME=<path> picks the executable instead. It listens on 127.0.0.1, where browser.js connects:
// launchServer's default host can be IPv6 only.
//
// find() needs nothing but node, so the unit tests load this file without playwright-core.
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');

const { host: HOST, port: PORT, ws: WS } = require('./serve').address();
const ROOTS = () => [process.env.PLAYWRIGHT_BROWSERS_PATH, '/opt/ms-playwright', path.join(os.homedir(), '.cache', 'ms-playwright')].filter(Boolean);
const NAMES = ['headless_shell', 'chrome-headless-shell', 'chrome'];

const dirs = (dir) => { try { return fs.readdirSync(dir, { withFileTypes: true }); } catch (e) { return []; } };

// the first executable called one of NAMES in `dir` or at most two folders down
function executableIn(dir, depth = 0) {
    const entries = dirs(dir);
    for (const name of NAMES) {
        const e = entries.find((x) => x.name === name && x.isFile());
        if (e) return path.join(dir, name);
    }
    if (depth === 2) return null;
    for (const e of entries.filter((x) => x.isDirectory()).sort((a, b) => a.name.localeCompare(b.name))) {
        const found = executableIn(path.join(dir, e.name), depth + 1);
        if (found) return found;
    }
    return null;
}

/** The newest Chromium in `roots`: the highest chromium_headless_shell-<n>, else the highest chromium-<n>. Throws naming the folders when there is none. */
function find(roots = ROOTS()) {
    for (const prefix of ['chromium_headless_shell-', 'chromium-']) {
        const found = [];
        for (const root of roots) {
            for (const e of dirs(root)) {
                const m = e.isDirectory() && e.name.startsWith(prefix) && /^\d+$/.test(e.name.slice(prefix.length));
                if (m) found.push({ rev: Number(e.name.slice(prefix.length)), dir: path.join(root, e.name) });
            }
        }
        for (const { dir } of found.sort((a, b) => b.rev - a.rev)) {
            const exe = executableIn(dir);
            if (exe) return exe;
        }
    }
    throw new Error(`no Chromium found in ${roots.join(', ')} (set REGRESS_CHROME=<path of a chrome or headless_shell>)`);
}

const answers = () => new Promise((resolve) => {
    const req = http.get({ host: HOST, port: PORT, path: '/', timeout: 2000 }, (res) => { res.resume(); resolve(true); });
    req.on('error', () => resolve(false));
    req.on('timeout', () => { req.destroy(); resolve(false); });
});

async function main() {
    if (await answers()) { console.log(`Chrome already at ${WS}`); return; }
    const { chromium } = require('playwright-core');
    const launch = (executablePath) => chromium.launchServer({ port: PORT, host: '127.0.0.1', wsPath: 'pw', executablePath });
    let exe = process.env.REGRESS_CHROME, server;
    if (exe) {
        if (!fs.existsSync(exe) || !fs.statSync(exe).isFile()) throw new Error(`REGRESS_CHROME is not a file: ${exe}`);
        server = await launch(exe);
    } else {
        try { server = await launch(undefined); } catch (e) {
            if (!/Executable doesn't exist/.test(e.message)) throw e;
            exe = find();
            server = await launch(exe);
        }
    }
    console.log(`Chrome ${exe || "playwright's own"} at ${WS} (pid ${process.pid})`);
    const stop = async () => { try { await server.close(); } finally { process.exit(0); } };
    process.on('SIGINT', stop);
    process.on('SIGTERM', stop);
}

if (require.main === module) {
    main().catch((e) => { console.error(`chrome.js: ${e.message}`); process.exit(1); });
}

module.exports = { find, WS, HOST, PORT };
