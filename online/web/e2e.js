#!/usr/bin/env node
// The online site in a browser (#559): `node online/web/e2e.js` (from the repository root).
//
// The site, the backend and Chrome are started by e2e-lib.js (which says how), driven with real keys, and
// stopped again. Screenshots go to $E2E_SHOTS (default /work/media when it exists, else a temp folder).
//
//  1. a fresh visit: the login page, both buttons, the solo link; no pack downloaded
//  2. sign in through the mock as octocat: the game boots, the creator shows the login and no input, ESC plays
//     it, the name label is the login, the menu has Players, Sign Out and no Character; a new account is in the
//     prologue (#564) with the Checklist and no Skip; then a journey past it is put in the save (as the
//     regression's returning player has), so the rest plays the open world
//  3. buy at a konbini with real keys and walk; a second device (a phone) signs in: same wallet, bag, look, cell
//  4. both open: spend on one, earn on the other: both end on the composed wallet
//  5. the API unreachable: the toast, play goes on; back: saved
//  6. a region picked on the laptop reaches the phone (gamev2_journey, the fifth part)
//  7. sign out, sign in as hubot: a new save; octocat again: theirs is back
//  8. no page error, and no console error but the failed requests step 5 made on purpose
const { harness, S, need } = require('./e2e-lib');

async function main() {
    const h = await harness();
    const { API, SITE, pages, device, shot, ev, press, check, intoWorld, skipIntro, signIn, save, idle } = h;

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

        await check('sign in as octocat: the creator shows the login and no input, ESC plays it, the menu has Players and Sign Out', async () => {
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
            need(rows.includes('Sign Out') && !rows.includes('Character') && rows.length === 12 &&
                rows.indexOf('Players') === rows.indexOf('Sign Out') - 1 && rows.indexOf('Sign Out') === rows.indexOf('Credits') - 1, rows);
            await shot(laptop, '559-menu-sign-out.png');
            // a new account is getting ready in San Franbourne (#564): the Checklist, and online no way to skip it
            const pro = await ev(laptop, `({ inPrologue: ${S}.journey.inPrologue(), room: ${S}.roomManager.currentRoom, start: Journey.prologue(${S}.config).room })`);
            need(pro.inPrologue && pro.room === pro.start && rows.includes('Checklist') && !rows.includes('Skip Prologue') && !rows.includes('Time Travel'), { pro, rows });
            await shot(laptop, '564-online-menu-prologue.png');
            need(await press(laptop, 'Escape', `!${S}.menuManager.isVisible()`), 'the menu did not close');
            // past the prologue, the four friends met (a slot on the pass), nothing picked: what the rest of the run plays
            await ev(laptop, `localStorage.setItem('gamev2_journey', JSON.stringify({ v: 1, prologue: 'done', settled: 1, picked: [], granted: [],
                asked: {}, tasks: {}, met: Object.fromEntries(Journey.prologue(${S}.config).steps.map(st => [st.member, 1])), read: {}, locals: {} }))`);
            await laptop.page.reload();
            await intoWorld(laptop, { creator: false });
            await skipIntro(laptop);
            need(!(await ev(laptop, `${S}.journey.inPrologue()`)), 'the journey put in the save did not end the prologue');
            await idle(laptop);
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

        await check('a region picked on the laptop reaches the phone (the journey part)', async () => {
            const id = await ev(laptop, `(() => { const s = ${S}; return Journey.pickable(s.config).find(id => !s.journey.open().has(id)); })()`);
            need(id && await ev(laptop, `${S}.journey.pick(${JSON.stringify(id)})`), { notPicked: id });
            await idle(laptop);
            await phone.page.reload();
            await phone.page.waitForFunction(`window.game && ${S} && ${S}.journey && window.Online && Online.user`, null, { timeout: 60000 });
            const got = await ev(phone, `${S}.journey.save.picked`);
            need(got.includes(id), { phonePicked: got, id });
            await intoWorld(phone, { creator: false });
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
            const errors = h.errors([/Failed to load resource: (net::ERR_FAILED|the server responded with a status of 409)/,
                /Access to fetch at .* has been blocked by CORS policy.*ERR_FAILED/, /WebSocket connection to .* failed/]);
            need(errors.length === 0, errors);
        });
    } finally {
        await h.finish();
    }
    const passed = h.checks.filter(([, ok]) => ok).length;
    console.log(`${passed}/8 checks passed`);
    return passed === 8 ? 0 : 1;
}

main().then((code) => process.exit(code), (e) => {
    console.log('FAILED', e.message);
    process.exit(1);
});
