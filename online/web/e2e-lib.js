// What the online site's browser checks share (#559, #561): `node online/web/e2e.js`, `node online/web/e2e-live.js`.
//
// `harness()` builds the site into a temp folder for a backend at http://127.0.0.1:<p1>, serves it on <p2>
// (another origin, so CORS is real), starts the Go backend with DEV_MEMORY=1 GITHUB_MOCK=1 (the mock GitHub's
// form signs in) and the shared Chrome of gamev2/tools/browser/serve.js, and hands back the helpers that drive
// it with real keys. `finish()` stops everything it started, by pid. Screenshots go to $E2E_SHOTS (default
// /work/media when it exists, else the temp folder). The backend binary is $E2E_BIN, else built with `go build`.
const fs = require('fs');
const os = require('os');
const net = require('net');
const path = require('path');
const http = require('http');
const { spawn, execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..', '..');
const BROWSER = path.join(ROOT, 'gamev2', 'tools', 'browser');
const serve = require(path.join(BROWSER, 'serve.js'));
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const need = (cond, evidence) => { if (!cond) throw new Error(typeof evidence === 'string' ? evidence : JSON.stringify(evidence)); };
// the game scene, in the page
const S = 'window.game.scene.keys.GameScene';

const freePort = () => new Promise((ok, fail) => {
    const s = net.createServer();
    s.listen(0, '127.0.0.1', () => { const { port } = s.address(); s.close(() => ok(port)); });
    s.on('error', fail);
});
const answers = (url) => new Promise((ok) => {
    http.get(url, (res) => { res.resume(); ok(res.statusCode < 500); }).on('error', () => ok(false));
});
async function waitFor(url, ms = 20000) {
    for (const t0 = Date.now(); Date.now() - t0 < ms; await sleep(150)) if (await answers(url)) return;
    throw new Error(`${url} did not answer in ${ms / 1000}s`);
}

async function harness() {
    const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'online-e2e-'));
    const SHOTS = process.env.E2E_SHOTS || (fs.existsSync('/work/media') ? '/work/media' : TMP);
    const children = [];
    const run = (cmd, args, opts) => {
        const child = spawn(cmd, args, { stdio: ['ignore', 'pipe', 'pipe'], ...opts });
        let log = '';
        child.stdout.on('data', (d) => { log += d; });
        child.stderr.on('data', (d) => { log += d; });
        children.push(child);
        child.log = () => log;
        return child;
    };
    const backendBinary = () => {
        if (process.env.E2E_BIN) return process.env.E2E_BIN;
        const out = path.join(TMP, 'devhouse-online');
        execFileSync('go', ['build', '-o', out, './cmd/devhouse-online'], { cwd: path.join(ROOT, 'online', 'server'), stdio: 'inherit' });
        return out;
    };
    const h = { S, need, sleep, SHOTS, TMP, pages: [], failedRequests: [], checks: [], children };
    let started = null;
    h.finish = async () => {
        for (const d of h.pages) await d.close().catch(() => {});
        if (started) await serve.stop({ only: { ...started.started, root: started.root }, log: console.error }).catch(() => {});
        for (const c of children) { try { c.kill('SIGTERM'); } catch (e) { /* gone */ } }
        if (h.checks.some(([, ok]) => !ok) && h.backend) console.log('backend log:\n' + h.backend.log().split('\n').slice(-40).join('\n'));
        fs.rmSync(TMP, { recursive: true, force: true });
    };
    try {
        const api = await freePort(), site = await freePort();
        h.API = `http://127.0.0.1:${api}`;
        h.SITE = `http://127.0.0.1:${site}`;
        console.log(`building the site for ${h.API}`);
        const out = path.join(TMP, 'site');
        require('./build').build({ out, api: h.API, commit: 'e2e' });
        const bin = backendBinary();
        h.backend = run(bin, [], { env: { ...process.env, PUBLIC_URL: h.API, FRONTEND_ORIGINS: h.SITE, LISTEN_ADDR: `127.0.0.1:${api}`,
            DEV_MEMORY: '1', GITHUB_MOCK: '1' } });
        run('python3', ['-m', 'http.server', String(site), '--bind', '127.0.0.1'], { cwd: out });
        await waitFor(`${h.API}/healthz`);
        await waitFor(`${h.SITE}/index.html`);
        started = await serve.start({ log: console.error });
        process.env.PORT = String(started.port);
    } catch (e) {
        await h.finish();
        throw e;
    }
    const { open, ready, hold } = require(path.join(BROWSER, 'browser.js'));
    h.ready = ready;
    h.hold = hold;
    h.device = async (name, opts = {}) => {
        const d = await open({ fresh: true, ...opts });
        d.name = name;
        d.page.on('requestfailed', (r) => h.failedRequests.push(`${name}: ${r.url()} ${r.failure() && r.failure().errorText}`));
        h.pages.push(d);
        return d;
    };
    h.shot = async (d, file) => { await d.page.screenshot({ path: path.join(SHOTS, file) }); console.log(`  shot ${file}`); };
    h.ev = (d, expr) => d.page.evaluate(expr);
    h.press = async (d, key, expr, ms = 3000) => { await hold(d.page, key, expr, ms); return h.ev(d, expr); };
    h.check = async (name, fn) => {
        try { await fn(); h.checks.push([name, true]); console.log(`ok   ${name}`); }
        catch (e) {
            h.checks.push([name, false]);
            console.log(`FAIL ${name}\n     ${e.message}`);
            for (const d of h.pages) for (const err of d.errors.slice(-5)) console.log(`     ${d.name}: ${err}`);
            throw e;
        }
    };
    // through the game's own boot after a sign-in: the title, then (a first creation) the creator, then the intro
    h.intoWorld = async (d, { creator }) => {
        await d.page.waitForFunction(`window.game && ${S} && ${S}.titleScreen && (${S}.titleScreen.isVisible() || ${S}.player)`, null, { timeout: 60000 });
        await ready(d.page);
        await d.page.waitForFunction('!document.getElementById("loader")', null, { timeout: 30000 });
        if (await h.ev(d, `${S}.titleScreen.isVisible()`)) {
            need(await h.press(d, 'Enter', `!${S}.titleScreen.isVisible()`), 'the title did not start');
        }
        const shown = await h.ev(d, `${S}.characterCreator.isVisible()`);
        need(shown === creator, { creatorShown: shown, expected: creator });
        return shown;
    };
    h.skipIntro = async (d) => {
        if (await h.ev(d, `${S}.intro.isVisible()`)) need(await h.press(d, 'Escape', `!${S}.intro.isVisible()`), 'the intro did not close');
    };
    h.signIn = async (d, login) => {
        await d.page.waitForSelector('#online-signin', { state: 'visible', timeout: 30000 });
        await Promise.all([d.page.waitForURL((u) => u.href.startsWith(h.API + '/mock-github/'), { timeout: 20000 }), d.page.click('#online-signin')]);
        await d.page.fill('#login', login);
        await Promise.all([d.page.waitForURL((u) => u.href.startsWith(h.SITE), { timeout: 20000 }), d.page.click('#authorize')]);
    };
    h.save = (d) => h.ev(d, `({ shop: JSON.parse(localStorage.getItem('gamev2_shop') || 'null'),
        look: (({ name, ...look }) => look)(JSON.parse(localStorage.getItem('gamev2_custom_character') || '{}')),
        at: { room: ${S}.roomManager.currentRoom, x: ${S}.player.gridX, y: ${S}.player.gridY } })`);
    h.idle = (d, ms = 90000) => d.page.waitForFunction('window.Online && Online.idle()', null, { timeout: ms, polling: 250 });
    // no page error, and no console error but what `allowed` matches
    h.errors = (allowed = []) => h.pages.flatMap((d) => d.errors.map((e) => `${d.name}: ${e}`))
        .filter((e) => !allowed.some((re) => re.test(e)));
    return h;
}

module.exports = { harness, S, need, sleep, ROOT };
