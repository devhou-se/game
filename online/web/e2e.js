#!/usr/bin/env node
// The online site in a browser (#559): `node online/web/e2e.js` (from the repository root).
//
// Builds the site into a temp folder for a backend at http://127.0.0.1:<p1>, serves it on <p2> (another
// origin, so CORS is real), starts the Go backend with DEV_MEMORY=1 GITHUB_MOCK=1 (the mock GitHub's form
// signs in), drives it on the shared Chrome of gamev2/tools/browser/serve.js with real keys, and stops
// everything it started by pid. Screenshots go to $E2E_SHOTS (default /work/media when it exists, else a temp
// folder). The backend binary is $E2E_BIN, else built with `go build` into the temp folder.
//
//  1. a fresh visit: the login page, both buttons, the solo link; no pack downloaded
//  2. sign in through the mock as octocat: the game boots, the creator shows the login and no input, ESC plays
//     it, the name label is the login, the menu has Sign Out and no Character
//  3. buy at a konbini with real keys and walk; a second device (a phone) signs in: same wallet, bag, look, cell
//  4. both open: spend on one, earn on the other: both end on the composed wallet
//  5. the API unreachable: the toast, play goes on; back: saved
//  6. sign out, sign in as hubot: a new save; octocat again: theirs is back
//  7. no page error, and no console error but the failed requests step 5 made on purpose
const fs = require('fs');
const os = require('os');
const net = require('net');
const path = require('path');
const http = require('http');
const { spawn, execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..', '..');
const BROWSER = path.join(ROOT, 'gamev2', 'tools', 'browser');
const serve = require(path.join(BROWSER, 'serve.js'));
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'online-e2e-'));
const SHOTS = process.env.E2E_SHOTS || (fs.existsSync('/work/media') ? '/work/media' : TMP);
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const need = (cond, evidence) => { if (!cond) throw new Error(typeof evidence === 'string' ? evidence : JSON.stringify(evidence)); };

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

const children = [];
function run(cmd, args, opts) {
    const child = spawn(cmd, args, { stdio: ['ignore', 'pipe', 'pipe'], ...opts });
    let log = '';
    child.stdout.on('data', (d) => { log += d; });
    child.stderr.on('data', (d) => { log += d; });
    children.push(child);
    child.log = () => log;
    return child;
}

function backendBinary() {
    if (process.env.E2E_BIN) return process.env.E2E_BIN;
    const out = path.join(TMP, 'devhouse-online');
    execFileSync('go', ['build', '-o', out, './cmd/devhouse-online'], { cwd: path.join(ROOT, 'online', 'server'), stdio: 'inherit' });
    return out;
}

// ------------------------------------------------------------------ in the page

const S = 'window.game.scene.keys.GameScene';

async function main() {
    const api = await freePort(), site = await freePort();
    const API = `http://127.0.0.1:${api}`, SITE = `http://127.0.0.1:${site}`;
    console.log(`building the site for ${API}`);
    const out = path.join(TMP, 'site');
    require('./build').build({ out, api: API, commit: 'e2e' });
    const bin = backendBinary();
    const backend = run(bin, [], { env: { ...process.env, PUBLIC_URL: API, FRONTEND_ORIGINS: SITE, LISTEN_ADDR: `127.0.0.1:${api}`,
        DEV_MEMORY: '1', GITHUB_MOCK: '1' } });
    run('python3', ['-m', 'http.server', String(site), '--bind', '127.0.0.1'], { cwd: out });
    await waitFor(`${API}/healthz`);
    await waitFor(`${SITE}/index.html`);

    const started = await serve.start({ log: console.error });
    process.env.PORT = String(started.port);
    const { open, ready, hold } = require(path.join(BROWSER, 'browser.js'));
    const pages = [];
    const failedRequests = [];
    const device = async (name, opts = {}) => {
        const d = await open({ fresh: true, ...opts });
        d.name = name;
        d.page.on('requestfailed', (r) => failedRequests.push(`${name}: ${r.url()} ${r.failure() && r.failure().errorText}`));
        pages.push(d);
        return d;
    };
    const shot = async (d, file) => { await d.page.screenshot({ path: path.join(SHOTS, file) }); console.log(`  shot ${file}`); };
    const ev = (d, expr) => d.page.evaluate(expr);
    const press = async (d, key, expr, ms = 3000) => { await hold(d.page, key, expr, ms); return ev(d, expr); };
    const checks = [];
    const check = async (name, fn) => {
        try { await fn(); checks.push([name, true]); console.log(`ok   ${name}`); }
        catch (e) { checks.push([name, false]); console.log(`FAIL ${name}\n     ${e.message}`); throw e; }
    };

    // through the game's own boot after a sign-in: the title, then (a first creation) the creator, then the intro
    const intoWorld = async (d, { creator }) => {
        await d.page.waitForFunction(`window.game && ${S} && ${S}.titleScreen && (${S}.titleScreen.isVisible() || ${S}.player)`, null, { timeout: 60000 });
        await ready(d.page);
        await d.page.waitForFunction('!document.getElementById("loader")', null, { timeout: 30000 });
        if (await ev(d, `${S}.titleScreen.isVisible()`)) {
            need(await press(d, 'Enter', `!${S}.titleScreen.isVisible()`), 'the title did not start');
        }
        const shown = await ev(d, `${S}.characterCreator.isVisible()`);
        need(shown === creator, { creatorShown: shown, expected: creator });
        return shown;
    };
    const skipIntro = async (d) => {
        if (await ev(d, `${S}.intro.isVisible()`)) need(await press(d, 'Escape', `!${S}.intro.isVisible()`), 'the intro did not close');
    };
    const signIn = async (d, login) => {
        await d.page.waitForSelector('#online-signin', { state: 'visible', timeout: 30000 });
        await Promise.all([d.page.waitForURL((u) => u.href.startsWith(API + '/mock-github/'), { timeout: 20000 }), d.page.click('#online-signin')]);
        await d.page.fill('#login', login);
        await Promise.all([d.page.waitForURL((u) => u.href.startsWith(SITE), { timeout: 20000 }), d.page.click('#authorize')]);
    };
    const save = (d) => ev(d, `({ shop: JSON.parse(localStorage.getItem('gamev2_shop') || 'null'),
        look: (({ name, ...look }) => look)(JSON.parse(localStorage.getItem('gamev2_custom_character') || '{}')),
        at: { room: ${S}.roomManager.currentRoom, x: ${S}.player.gridX, y: ${S}.player.gridY } })`);
    const idle = (d, ms = 90000) => d.page.waitForFunction('window.Online && Online.idle()', null, { timeout: ms, polling: 250 });

    let laptop, phone;
    try {
        await check('login page: both buttons, the solo link, no pack downloaded', async () => {
            laptop = await device('laptop');
            const asked = [];
            laptop.page.on('request', (r) => asked.push(r.url()));
            await laptop.page.goto(SITE + '/');
            await laptop.page.waitForSelector('#online-login', { state: 'visible' });
            await laptop.page.evaluate(() => document.fonts.ready);
            const page = await ev(laptop, `({ signin: document.getElementById('online-signin').textContent,
                solo: document.getElementById('online-solo').href, soloText: document.getElementById('online-solo').textContent,
                title: document.querySelector('#online-login h1').textContent })`);
            need(page.signin === 'Sign in with GitHub' && page.solo === 'https://game.devhou.se/' && page.title === 'mmo.devhou.se' &&
                page.soloText === "Don't have a GitHub account?You can still play solo", page);
            need(!asked.some((u) => /\/pack\/(game|data|images|photos)\./.test(u)), { packs: asked.filter((u) => u.includes('/pack/')) });
            await shot(laptop, '559-login-desktop.png');
            for (const [w, h, file] of [[390, 844, '559-login-phone.png'], [844, 390, '559-login-phone-landscape.png']]) {
                const p = await device('login-' + w, { width: w, height: h, touch: true, mobile: true });
                await p.page.goto(SITE + '/');
                await p.page.waitForSelector('#online-login', { state: 'visible' });
                await p.page.evaluate(() => document.fonts.ready);
                const fits = await ev(p, `(() => { const r = [...document.querySelectorAll('#online-login > *')].map(e => e.getBoundingClientRect());
                    return r.every(b => b.left >= 0 && b.right <= innerWidth && b.top >= 0 && b.bottom <= innerHeight) &&
                        document.getElementById('online-signin').getBoundingClientRect().height >= 44; })()`);
                need(fits, `the login page does not fit ${w}x${h}`);
                await shot(p, file);
                await p.close();
                pages.splice(pages.indexOf(p), 1);
            }
        });

        await check('sign in as octocat: the creator shows the login and no input, ESC plays it, the menu has Sign Out', async () => {
            await signIn(laptop, 'octocat');
            await intoWorld(laptop, { creator: true });
            const c = await ev(laptop, `({ label: ${S}.characterCreator.lockedLabel && ${S}.characterCreator.lockedLabel.text,
                inputs: document.querySelectorAll('input').length, footer: ${S}.characterCreator.footer.text })`);
            need(c.label === 'octocat' && c.inputs === 0 && !c.footer.includes('ESC: cancel'), c);
            await shot(laptop, '559-creator-locked-name.png');
            need(await press(laptop, 'Escape', `!${S}.characterCreator.isVisible()`), 'ESC did not leave the creator');
            await skipIntro(laptop);
            const me = await ev(laptop, `({ name: ${S}.playerNameLabel && ${S}.playerNameLabel.text, sprite: ${S}.player.baseSpriteKey,
                saved: JSON.parse(localStorage.getItem('gamev2_custom_character')).name })`);
            need(me.name === 'octocat' && me.saved === 'octocat' && me.sprite.startsWith('custom'), me);
            need(await press(laptop, 'Escape', `${S}.menuManager.isVisible()`), 'the menu did not open');
            const rows = await ev(laptop, `${S}.menuManager.options.map(o => o.textObject.text)`);
            need(rows.includes('Sign Out') && !rows.includes('Character') && rows.length === 11 &&
                rows.indexOf('Sign Out') === rows.indexOf('Credits') - 1, rows);
            await shot(laptop, '559-menu-sign-out.png');
            need(await press(laptop, 'Escape', `!${S}.menuManager.isVisible()`), 'the menu did not close');
        });

        let laptopSave;
        await check('buy at a konbini with real keys and walk; a phone signs in to the same wallet, bag, look and cell', async () => {
            const till = await ev(laptop, `(() => {
                const s = ${S}, rm = s.roomManager;
                const room = Object.keys(s.config.rooms).find(k => /^Konbini/.test(k) && !rm.memberOf[k]);
                rm.switchRoomInstant(room, 1, 1);
                const r = rm.rooms[rm.currentRoom], w = Math.round(r.worldWidth / s.GRID_SIZE), h = Math.round(r.worldHeight / s.GRID_SIZE);
                const free = (x, y) => rm.checkBoundary(x, y) && !rm.isBlocked(x, y) && !rm.objectSprites.some(o => o.gridX === x && o.gridY === y) &&
                    !r.transporters.some(t => t.gridX === x && t.gridY === y) && !r.npcs.some(n => Math.abs(n.gridX - x) + Math.abs(n.gridY - y) <= 1);
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const hit = rm.interactionAt(x, y, 'shop');
                    if (!hit || hit.kind !== 'counter') continue;
                    for (const [dx, dy] of [[0, -1], [0, 1], [1, 0], [-1, 0]]) {
                        if (free(x - dx, y - dy)) { rm.switchRoomInstant(rm.currentRoom, x - dx, y - dy); return { room, dx, dy, money: s.shop.money }; }
                    }
                }
                return null;
            })()`);
            need(till, 'no konbini counter with a free cell beside it');
            const key = { '0,-1': 'ArrowUp', '0,1': 'ArrowDown', '1,0': 'ArrowRight', '-1,0': 'ArrowLeft' }[`${till.dx},${till.dy}`];
            need(await press(laptop, key, `${S}.shop.visible`), 'the till did not open');
            need(await press(laptop, 'Enter', `${S}.shop.money < ${till.money}`), 'Enter bought nothing');
            await shot(laptop, '559-konbini-bought.png');
            need(await press(laptop, 'Escape', `!${S}.shop.isVisible()`), 'the till did not close');
            // out into a town, and a few steps with real keys
            await ev(laptop, `(() => { const s = ${S}, rm = s.roomManager; const at = rm.resolve('Market', 25, 30);
                const c = s.findWalkableNear('Market', 25, 30); const to = rm.resolve('Market', c[0], c[1]); rm.switchRoomInstant(to.room, to.x, to.y); })()`);
            for (const k of ['ArrowRight', 'ArrowDown']) {
                const from = await ev(laptop, `${S}.player.gridX + ',' + ${S}.player.gridY`);
                await press(laptop, k, `${S}.player.gridX + ',' + ${S}.player.gridY !== '${from}' && !${S}.player.isMoving`);
            }
            await idle(laptop);
            laptopSave = await save(laptop);
            need(laptopSave.shop.money < 5000 && Object.keys(laptopSave.shop.items).length > 0, laptopSave);

            phone = await device('phone', { width: 390, height: 844, touch: true, mobile: true });
            await phone.page.goto(SITE + '/');
            await signIn(phone, 'octocat');
            await intoWorld(phone, { creator: false });
            await skipIntro(phone);
            const got = await save(phone);
            need(JSON.stringify(got) === JSON.stringify(laptopSave), { laptop: laptopSave, phone: got });
            await shot(phone, '559-phone-same-save.png');
        });

        await check('both open: spend on the laptop, earn on the phone: both end on the composed wallet', async () => {
            const before = laptopSave.shop.money;
            await ev(laptop, `${S}.shop.money -= 800, ${S}.shop.save(), ${S}.updateHUD()`);
            await ev(phone, `${S}.shop.money += 300, ${S}.shop.save(), ${S}.updateHUD()`);
            await idle(laptop);
            await idle(phone);
            for (const d of [laptop, phone]) {
                await d.page.reload();
                await d.page.waitForFunction(`window.game && ${S} && ${S}.shop && window.Online && Online.user`, null, { timeout: 60000 });
            }
            const money = await Promise.all([laptop, phone].map((d) => ev(d, `${S}.shop.money`)));
            need(money[0] === before - 500 && money[1] === before - 500, { before, money });
            for (const d of [laptop, phone]) await intoWorld(d, { creator: false });
            await skipIntro(laptop);
            await skipIntro(phone);
        });

        await check('the API unreachable: the toast, play goes on; back: saved', async () => {
            await laptop.page.route(API + '/**', (r) => r.abort());
            await ev(laptop, `${S}.shop.money -= 100, ${S}.shop.save()`);
            await laptop.page.waitForFunction(`(${S}.shop.toastText() || '').startsWith("can't reach the server")`, null, { timeout: 20000 });
            await shot(laptop, '559-offline-toast.png');
            const from = await ev(laptop, `${S}.player.gridX + ',' + ${S}.player.gridY`);
            for (const k of ['ArrowLeft', 'ArrowRight']) await press(laptop, k, `!${S}.player.isMoving && ${S}.player.gridX + ',' + ${S}.player.gridY !== '${from}' || false`, 1500);
            await laptop.page.unroute(API + '/**');
            await laptop.page.waitForFunction(`(${S}.shop.toastText() || '') === 'back online: progress saved'`, null, { timeout: 90000 });
            await idle(laptop);
        });

        await check('sign out, sign in as hubot: a new save; octocat again: theirs is back', async () => {
            const octo = await ev(laptop, `${S}.shop.money`);
            need(await press(laptop, 'Escape', `${S}.menuManager.isVisible()`), 'the menu did not open');
            const at = await ev(laptop, `${S}.menuManager.options.findIndex(o => o.textObject.text === 'Sign Out')`);
            for (let i = 0; i < 20 && (await ev(laptop, `${S}.menuManager.selectedIndex`)) !== at; i++) {
                const was = await ev(laptop, `${S}.menuManager.selectedIndex`);
                await press(laptop, 'ArrowDown', `${S}.menuManager.selectedIndex !== ${was}`);
            }
            // Sign Out reloads the page: the key goes down, and up once the login page is back
            await laptop.page.keyboard.down('Enter');
            await laptop.page.waitForSelector('#online-signin', { state: 'visible', timeout: 30000 });
            await laptop.page.keyboard.up('Enter');
            await signIn(laptop, 'hubot');
            await intoWorld(laptop, { creator: true });
            const fresh = await ev(laptop, `({ money: ${S}.shop.money, start: ${S}.shop.startingMoney, name: ${S}.characterCreator.lockedLabel.text })`);
            need(fresh.money === fresh.start && fresh.name === 'hubot', fresh);
            need(await press(laptop, 'Escape', `!${S}.characterCreator.isVisible()`), 'ESC did not leave the creator');
            await idle(laptop);
            await ev(laptop, 'Online.signOut(), null');
            await signIn(laptop, 'octocat');
            await intoWorld(laptop, { creator: false });
            const back = await ev(laptop, `({ money: ${S}.shop.money, name: ${S}.playerNameLabel.text })`);
            need(back.money === octo && back.name === 'octocat', { back, octo });
        });

        await check('no page or console error (but the requests step 5 failed on purpose)', async () => {
            const errors = pages.flatMap((d) => d.errors.map((e) => `${d.name}: ${e}`))
                .filter((e) => !/Failed to load resource: (net::ERR_FAILED|the server responded with a status of 409)/.test(e) &&
                    !/Access to fetch at .* has been blocked by CORS policy.*ERR_FAILED/.test(e));
            need(errors.length === 0, errors);
        });
    } finally {
        for (const d of pages) await d.close().catch(() => {});
        await serve.stop({ only: { ...started.started, root: started.root }, log: console.error }).catch(() => {});
        for (const c of children) { try { c.kill('SIGTERM'); } catch (e) { /* gone */ } }
        if (checks.some(([, ok]) => !ok)) console.log('backend log:\n' + backend.log().split('\n').slice(-40).join('\n'));
        fs.rmSync(TMP, { recursive: true, force: true });
    }
    const passed = checks.filter(([, ok]) => ok).length;
    console.log(`${passed}/7 checks passed`);
    return passed === 7 ? 0 : 1;
}

main().then((code) => process.exit(code), (e) => {
    console.log('FAILED', e.message);
    for (const c of children) { try { c.kill('SIGTERM'); } catch (err) { /* gone */ } }
    process.exit(1);
});
