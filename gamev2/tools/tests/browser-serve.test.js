// Issue #420: tools/browser/serve.js starts and stops the shared Chrome and the game server the browser tools
// need. No browser here: every run gets a stub playwright-core on NODE_PATH, a free CHROME_PORT and a
// SERVE_STATE in a temp folder of its own, so it can run beside a real shared Chrome. The game server is the
// real `python3 -m http.server`.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const { spawnSync } = require('child_process');
    const os = require('os');
    const BROWSER = path.join(GV2, 'tools', 'browser');
    const serve = require(path.join(BROWSER, 'serve.js'));

    const WORKS = `const net = require('net'), fs = require('fs');
module.exports = { chromium: {
    executablePath: () => '',
    connect: (ws) => new Promise((ok, no) => { const u = new URL(ws); const s = net.connect(+u.port, u.hostname, () => { s.destroy(); ok({ close: async () => {} }); }); s.on('error', no); }),
    launchServer: async (o) => {
        fs.writeFileSync(process.env.STUB_LAUNCHED, JSON.stringify(o));
        const srv = net.createServer((c) => c.destroy());
        await new Promise((ok, no) => { srv.on('error', no); srv.listen(o.port, o.host, ok); });
        return { process: () => ({ pid: process.pid }), wsEndpoint: () => '', close: async () => srv.close(), on: () => {} };
    },
} };
`;
    const BROKEN = `module.exports = { chromium: {
    executablePath: () => '',
    connect: async () => { throw new Error('stub: no browser'); },
    launchServer: async () => { throw new Error('stub: no Chromium'); },
} };
`;

    // a temp folder with a stub playwright-core and the environment that points at it; fn(box) then stop and remove
    const sandbox = (stub, fn) => {
        const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'browser-serve-'));
        const mod = path.join(tmp, 'node_modules', 'playwright-core');
        fs.mkdirSync(mod, { recursive: true });
        fs.writeFileSync(path.join(mod, 'index.js'), stub);
        const port = spawnSync(process.execPath, ['-e', "const s = require('net').createServer().listen(0, '127.0.0.1', () => { console.log(s.address().port); s.close(); })"], { encoding: 'utf8' }).stdout.trim();
        const env = { ...process.env, NODE_PATH: path.join(tmp, 'node_modules'), CHROME_PORT: port, SERVE_STATE: path.join(tmp, 'state.json'),
            STUB_LAUNCHED: path.join(tmp, 'launched.json'), SHOTS: path.join(tmp, 'shots') };
        for (const k of ['PORT', 'REGRESS_TIME_SCALE', 'PLAYWRIGHT_BROWSERS_PATH']) delete env[k];
        const run = (file, args = [], more = {}) => {
            const r = spawnSync(process.execPath, [file, ...args], { cwd: GV2, encoding: 'utf8', timeout: 90000, env: { ...env, ...more } });
            assert.ok(!r.error, `${path.basename(file)} ${args.join(' ')} did not finish: ${r.error}`);
            return r;
        };
        const box = { tmp, env, port: Number(port), state: env.SERVE_STATE, run, cli: (...args) => run(path.join(BROWSER, 'serve.js'), args) };
        try { return fn(box); } finally {
            box.cli('stop');
            fs.rmSync(tmp, { recursive: true, force: true });
        }
    };
    const get200 = (port) => spawnSync(process.execPath, ['-e', `require('http').get('http://127.0.0.1:${port}/index.html', (r) => { console.log(r.statusCode); r.resume(); }).on('error', () => console.log('error'))`], { encoding: 'utf8' }).stdout.trim();
    const pids = (text) => [...text.matchAll(/\(pid (\d+)\)/g)].map((m) => Number(m[1]));

    test('browser serve: each checkout has a Chrome port of its own on 127.0.0.1 at /pw, and browser.js connects to that address (#420)', () => {
        const mine = serve.checkoutPort();
        assert.ok(Number.isInteger(mine) && mine >= 9400 && mine <= 9899, `9400-9899: ${mine}`);
        assert.strictEqual(serve.checkoutPort(serve.GV2), mine, 'the same every time');
        assert.strictEqual(serve.checkoutPort('/work/game/gamev2'), 9692);
        assert.notStrictEqual(serve.checkoutPort('/work/game/gamev2'), serve.checkoutPort('/work/game-two/gamev2'), 'another worktree, another Chrome');
        assert.deepStrictEqual(serve.address({}), { host: '127.0.0.1', port: mine, wsPath: '/pw', ws: `ws://127.0.0.1:${mine}/pw` });
        assert.strictEqual(serve.address({}, '/work/game-two/gamev2').port, serve.checkoutPort('/work/game-two/gamev2'));
        assert.strictEqual(serve.address({ CHROME_PORT: '9444' }).ws, 'ws://127.0.0.1:9444/pw');
        assert.deepStrictEqual(serve.launchOptions({}), { host: '127.0.0.1', port: mine, wsPath: '/pw', headless: true });
        assert.deepStrictEqual(serve.launchOptions({ CHROME_PORT: '9444' }, '/x/chrome-headless-shell'), { host: '127.0.0.1', port: 9444, wsPath: '/pw', headless: true, executablePath: '/x/chrome-headless-shell' });
        const src = fs.readFileSync(path.join(BROWSER, 'browser.js'), 'utf8');
        assert.ok(/require\('\.\/serve'\)/.test(src), 'browser.js requires ./serve');
        assert.ok(src.includes('chromium.connect(address().ws)'), 'browser.js connects to address().ws');
        assert.ok(!src.includes('9333'), 'browser.js writes the port itself');
    });

    test('browser serve: the newest headless shell is used only when the build playwright wants is missing (#420)', () => {
        const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'browser-serve-pw-'));
        try {
            const put = (rel) => { fs.mkdirSync(path.dirname(path.join(dir, rel)), { recursive: true }); fs.writeFileSync(path.join(dir, rel), ''); };
            put('chromium_headless_shell-999/chrome-linux/headless_shell');
            put('chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell');
            fs.mkdirSync(path.join(dir, 'chromium-1300'));
            fs.mkdirSync(path.join(dir, 'ffmpeg-1011'));
            fs.mkdirSync(path.join(dir, 'chromium_headless_shell-1300'));   // no shell in it
            assert.strictEqual(serve.fallbackChromium(dir, '1248'), null);
            assert.deepStrictEqual(serve.fallbackChromium(dir, '1255'),
                { revision: '1248', executablePath: path.join(dir, 'chromium_headless_shell-1248', 'chrome-headless-shell-linux64', 'chrome-headless-shell') });
            fs.rmSync(path.join(dir, 'chromium_headless_shell-1248'), { recursive: true });
            assert.deepStrictEqual(serve.fallbackChromium(dir, '1255'),
                { revision: '999', executablePath: path.join(dir, 'chromium_headless_shell-999', 'chrome-linux', 'headless_shell') });
            fs.rmSync(path.join(dir, 'chromium_headless_shell-999'), { recursive: true });
            assert.strictEqual(serve.fallbackChromium(dir, '1255'), null);
            assert.strictEqual(serve.fallbackChromium(path.join(dir, 'missing'), '1255'), null);
            assert.strictEqual(serve.fallbackChromium(null, '1255'), null);
        } finally { fs.rmSync(dir, { recursive: true, force: true }); }
    });

    test('browser serve: stop with nothing running exits 0, twice, and leaves no state file (#420)', () => sandbox(WORKS, (box) => {
        for (let i = 0; i < 2; i++) {
            const r = box.cli('stop');
            assert.strictEqual(r.status, 0, r.stderr);
            assert.ok(/nothing was running/.test(r.stderr), r.stderr);
            assert.ok(!fs.existsSync(box.state));
        }
    }));

    test('browser serve: stop never signals a saved pid that is no longer its process (#420)', () => sandbox(WORKS, (box) => {
        const me = process.pid;
        fs.writeFileSync(box.state, JSON.stringify({ chrome: { pid: me, browserPid: me, ws: '', executablePath: null }, servers: [{ root: GV2, pid: me, port: 1 }] }));
        assert.ok(!serve.ours(me, 'http.server') && !serve.ours(me, '--chrome-daemon'));
        const r = box.cli('stop');
        assert.strictEqual(r.status, 0, r.stderr);
        assert.ok(/nothing was running/.test(r.stderr), r.stderr);
        assert.ok(!fs.existsSync(box.state));
        // still here to say so
    }));

    test('browser serve: start serves the game and starts Chrome, start again reuses both, stop stops both (#420)', () => sandbox(WORKS, (box) => {
        const first = box.cli('start');
        assert.strictEqual(first.status, 0, first.stderr);
        const m = /^PORT=(\d+)\n$/.exec(first.stdout);
        assert.ok(m, `stdout is ${JSON.stringify(first.stdout)}`);
        const port = Number(m[1]);
        assert.deepStrictEqual(JSON.parse(fs.readFileSync(box.env.STUB_LAUNCHED, 'utf8')), serve.launchOptions({ CHROME_PORT: String(box.port) }));
        const state = serve.readState(box.env);
        assert.ok(state.chrome && serve.ours(state.chrome.pid, '--chrome-daemon'), JSON.stringify(state));
        assert.strictEqual(state.servers.length, 1, JSON.stringify(state));
        assert.strictEqual(state.servers[0].root, GV2);
        assert.strictEqual(state.servers[0].port, port);
        assert.ok(serve.ours(state.servers[0].pid, 'http.server'));
        assert.strictEqual(get200(port), '200');

        const again = box.cli('start');
        assert.strictEqual(again.status, 0, again.stderr);
        assert.strictEqual(again.stdout, first.stdout);
        assert.ok(/already answering/.test(again.stderr) && /already served/.test(again.stderr), again.stderr);
        assert.deepStrictEqual(serve.readState(box.env), state);

        const stopped = box.cli('stop');
        assert.strictEqual(stopped.status, 0, stopped.stderr);
        assert.ok(/stopped the game server/.test(stopped.stderr) && /stopped Chrome/.test(stopped.stderr), stopped.stderr);
        assert.ok(!fs.existsSync(box.state));
        assert.ok(!serve.ours(state.chrome.pid, '--chrome-daemon') && !serve.ours(state.servers[0].pid, 'http.server'));
        assert.strictEqual(box.cli('stop').status, 0);
    }));

    test('browser serve: regress.js with no PORT starts its servers and stops them when the run fails (#420)', () => sandbox(WORKS, (box) => {
        const r = box.run(path.join(BROWSER, 'regress.js'));
        assert.strictEqual(r.status, 1, r.stdout + r.stderr);
        const lines = r.stdout.trim().split('\n');
        assert.ok(lines.some((l) => /^FAIL desktop-profile /.test(l)), r.stdout);
        assert.ok(/^\d+\/\d+ checks passed$/.test(lines[lines.length - 1]), r.stdout);
        const started = pids(r.stderr.split('\n').filter((l) => /started|served on/.test(l)).join('\n'));
        const stopped = pids(r.stderr.split('\n').filter((l) => /stopped/.test(l)).join('\n'));
        assert.ok(/Chrome started/.test(r.stderr) && /gamev2\/ served on port/.test(r.stderr), r.stderr);
        assert.strictEqual(started.length, 2, r.stderr);
        assert.deepStrictEqual(stopped.sort(), started.sort(), r.stderr);
        assert.ok(!fs.existsSync(box.state));
        for (const pid of started) assert.ok(!serve.ours(pid, 'http.server') && !serve.ours(pid, '--chrome-daemon'), `pid ${pid} still runs`);
    }));

    test('browser serve: regress.js with no PORT and no Chrome to start fails the harness and leaves nothing (#420)', () => sandbox(BROKEN, (box) => {
        const r = box.run(path.join(BROWSER, 'regress.js'));
        assert.strictEqual(r.status, 1, r.stdout + r.stderr);
        const lines = r.stdout.trim().split('\n');
        assert.strictEqual(lines.length, 2, r.stdout);
        assert.ok(/^FAIL harness could not start Chrome: stub: no Chromium .*\(log: /.test(lines[0]), lines[0]);
        assert.strictEqual(lines[1], '0/1 checks passed');
        assert.ok(!fs.existsSync(box.state));
        // a bad scale fails first, with nothing started
        const bad = box.run(path.join(BROWSER, 'regress.js'), [], { REGRESS_TIME_SCALE: '0.5' });
        assert.strictEqual(bad.status, 1);
        assert.deepStrictEqual(bad.stdout.trim().split('\n'), ['FAIL harness REGRESS_TIME_SCALE must be a number from 1 to 100 (1 is the usual limits), not "0.5"', '0/1 checks passed']);
        assert.ok(!/serve:/.test(bad.stderr), bad.stderr);
    }));

    test('browser serve: smoke.js with no PORT starts its servers before it requires browser.js, as regress.js does (#420)', () => {
        for (const f of ['smoke.js', 'regress.js']) {
            const src = fs.readFileSync(path.join(BROWSER, f), 'utf8');
            const rerun = src.indexOf("require('./serve').rerunWithServers(__filename)"), browser = src.indexOf("require('./browser')");
            assert.ok(rerun > 0 && browser > rerun, `${f}: the rerunWithServers block comes before require('./browser')`);
            assert.ok(/if \(!process\.env\.PORT\) \{/.test(src.slice(0, browser)), `${f}: only with no PORT`);
        }
    });
};
