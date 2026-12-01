#!/usr/bin/env node
// Playing together in a browser (#561): `node online/web/e2e-live.js` (from the repository root).
//
// The site, the backend and Chrome are started by e2e-lib.js. Two players: octocat on a 1280x960 desktop and
// hubot on an 844x390 phone (touch), both signed in through the mock GitHub and put in one room.
//
//  1. each sees the other: their character, in their look, with their login above it
//  2. a real key step on one moves the other's copy of them to that cell
//  3. one goes into another room: gone from the other's screen; back: there again
//  4. idle (the wait lowered to 3 s): the other's copy fades to half; a step brings it back
//  5. the emote wheel: SPACE opens it on the desktop, the arrows choose, ENTER sends: the bubble over octocat
//     on both screens; on the phone a tap on a phrase sends it; a SPACE held as the menu closes opens nothing
//  6. following: octocat faces hubot, SPACE, Follow: walks behind hubot, through a door after them and off a
//     train ride with them; hubot's Lose followers ends it
//  7. "X was here": hubot hears a blog NPC's story, then octocat does: octocat's dialogue says 2 have heard it,
//     the last hubot
//  8. the Devhouse guestbook: hubot bumps it with a real key, signs with a stamp; octocat bumps it and reads
//     hubot's line
//  9. ema: octocat hangs a plaque at a shrine with keys (¥300 leaves the wallet); hubot reads it on the wall
// 10. the stamp rally: octocat takes Tokyo Station's stamp with a real bump and sees it in the stamp book; with a
//     duplicate each, octocat asks hubot to swap from the wheel, hubot says yes, both confirm: each has the other's
// 11. a gift: octocat gives hubot an onigiri from the wheel with keys; hubot gets it (and a bubble of it over
//     octocat), and only then does it leave octocat's bag; the sixth gift of the day is refused
// 12. Menu → Players lists the other with their town; hiding them takes each off the other's screen and list,
//     showing them again brings them back (keys on the desktop, taps on the phone)
// 13. no page or console error
const { harness, S, need, sleep } = require('./e2e-lib');

const PEERS = 'OnlinePeers';

async function main() {
    const h = await harness();
    const { SITE, device, shot, ev, press, check, intoWorld, skipIntro, signIn } = h;
    const TOTAL = 13;
    let desk, phone;
    // the other player's copy on device d: { cell, alpha, label, visible } or null
    const peerOn = (d, login) => ev(d, `(() => { for (const p of ${PEERS}.peers.values()) if (p.login === ${JSON.stringify(login)} && p.ch)
        return { x: p.ch.gridX, y: p.ch.gridY, alpha: p.ch.sprite.alpha, visible: p.ch.sprite.visible && p.shown,
            label: p.text.text, labelShown: p.label.visible, tex: p.ch.sprite.texture.key }; return null; })()`);
    const waitPeer = (d, login, cond = 'p', ms = 15000) => d.page.waitForFunction(`(() => { let p = null;
        for (const q of ${PEERS}.peers.values()) if (q.login === ${JSON.stringify(login)} && q.ch && q.shown) p = { x: q.ch.gridX, y: q.ch.gridY, alpha: q.ch.sprite.alpha, moving: q.ch.isMoving || q.queue.length > 0 };
        return !!(p && (${cond})); })()`, null, { timeout: ms, polling: 100 });
    const noPeer = (d, login, ms = 15000) => d.page.waitForFunction(`![...${PEERS}.peers.values()].some(q => q.login === ${JSON.stringify(login)} && q.ch && q.shown)`, null, { timeout: ms, polling: 100 });
    const at = (d) => ev(d, `({ room: ${S}.roomManager.currentRoom, x: ${S}.player.gridX, y: ${S}.player.gridY })`);
    const put = (d, room, x, y) => ev(d, `(() => { const s = ${S}, rm = s.roomManager; const c = s.findWalkableNear(${JSON.stringify(room)}, ${x}, ${y});
        const to = rm.resolve(${JSON.stringify(room)}, c[0], c[1]); rm.switchRoomInstant(to.room, to.x, to.y); return { x: c[0], y: c[1] }; })()`);

    try {
        await check('two players in one room see each other, in their looks, with their logins', async () => {
            desk = await device('desktop', { width: 1280, height: 960 });
            await desk.page.goto(SITE + '/');
            await signIn(desk, 'octocat');
            await intoWorld(desk, { creator: true });
            need(await press(desk, 'Escape', `!${S}.characterCreator.isVisible()`), 'ESC did not leave the creator');
            await skipIntro(desk);
            phone = await device('phone', { width: 844, height: 390, touch: true, mobile: true });
            await phone.page.goto(SITE + '/');
            await signIn(phone, 'hubot');
            await intoWorld(phone, { creator: true });
            need(await press(phone, 'Escape', `!${S}.characterCreator.isVisible()`), 'ESC did not leave the creator');
            await skipIntro(phone);
            // hubot dresses differently: the look reaches the other screen by itself
            await ev(phone, `(() => { const data = { parts: { hair: 'julia', top: 'damian', legs: 'bailey', beard: null }, colors: { top: '#3a6fd8' }, name: 'hubot' };
                CharacterCreator.save(data); CharacterCreator.applyToPlayer(${S}, data); })()`);
            const a = await put(desk, 'Market', 25, 30);
            await put(phone, 'Market', a.x + 2, a.y);
            for (const d of [desk, phone]) await d.page.waitForFunction('OnlineLive.open && OnlineLive.me', null, { timeout: 20000 });
            await waitPeer(desk, 'hubot');
            await waitPeer(phone, 'octocat');
            await desk.page.waitForFunction(`(() => { for (const p of ${PEERS}.peers.values()) if (p.login === 'hubot' && p.ch) return /^peer\\d+_/.test(p.ch.sprite.texture.key) && p.look && p.look.parts.hair === 'julia'; return false; })()`, null, { timeout: 10000 });
            const seen = await peerOn(desk, 'hubot'), seen2 = await peerOn(phone, 'octocat');
            const me = await at(phone), me2 = await at(desk);
            need(seen.x === me.x && seen.y === me.y && seen.label === 'hubot' && seen.labelShown, { seen, me });
            need(seen2.x === me2.x && seen2.y === me2.y && seen2.label === 'octocat' && seen2.labelShown, { seen2, me2 });
            await shot(desk, '561-desktop-sees-hubot.png');
            await shot(phone, '561-phone-sees-octocat.png');
        });

        await check('a real key step on one moves its copy on the other to that cell', async () => {
            for (const k of ['ArrowRight', 'ArrowDown', 'ArrowLeft']) {
                const from = await at(phone);
                await press(phone, k, `!${S}.player.isMoving && ${S}.player.gridX + ',' + ${S}.player.gridY !== '${from.x},${from.y}'`);
                const now = await at(phone);
                if (now.x === from.x && now.y === from.y) continue;   // a wall that way
                await waitPeer(desk, 'hubot', `p.x === ${now.x} && p.y === ${now.y} && !p.moving`);
            }
            const from = await at(desk);
            await press(desk, 'ArrowUp', `!${S}.player.isMoving && ${S}.player.gridY !== ${from.y}`);
            const now = await at(desk);
            await waitPeer(phone, 'octocat', `p.x === ${now.x} && p.y === ${now.y}`);
        });

        await check('into another room the other is gone, and back they are there again', async () => {
            const back = await at(phone);
            await ev(phone, `(() => { const s = ${S}, rm = s.roomManager; const room = Object.keys(s.config.rooms).find(k => /^Konbini/.test(k) && !rm.memberOf[k]);
                const c = s.findWalkableNear(room, 3, 3); rm.switchRoomInstant(room, c[0], c[1]); })()`);
            await noPeer(desk, 'hubot');
            await noPeer(phone, 'octocat');
            await ev(phone, `${S}.roomManager.switchRoomInstant(${JSON.stringify(back.room)}, ${back.x}, ${back.y})`);
            await waitPeer(desk, 'hubot', `p.x === ${back.x} && p.y === ${back.y}`);
            await waitPeer(phone, 'octocat');
        });

        await check('idle for the (lowered) wait: the copy fades to half; a step brings it back', async () => {
            // hubot two cells from octocat, so the copy is not under octocat's own sprite
            const d0 = await ev(desk, `${S}.roomManager.localize(${S}.player.gridX, ${S}.player.gridY)`);
            const spot = await put(phone, d0.room, d0.x + 2, d0.y);
            await waitPeer(desk, 'hubot', '!p.moving');
            need(JSON.stringify(spot) !== JSON.stringify({ x: d0.x, y: d0.y }), { spot, d0 });
            await ev(desk, `${PEERS}.IDLE_MS = 3000`);
            await waitPeer(desk, 'hubot', 'p.alpha === 0.5', 20000);
            await shot(desk, '561-desktop-hubot-idle.png');
            const from = await at(phone);
            const k = (await ev(phone, `${S}.roomManager.isBlocked(${S}.player.gridX + 1, ${S}.player.gridY)`)) ? 'ArrowLeft' : 'ArrowRight';
            await press(phone, k, `!${S}.player.isMoving && ${S}.player.gridX !== ${from.x}`);
            await waitPeer(desk, 'hubot', 'p.alpha === 1');
            await ev(desk, `${PEERS}.IDLE_MS = 180000`);
        });

        await check('the emote wheel: keys on the desktop, a tap on the phone, the bubble on both screens', async () => {
            const bubbleOver = (d, who) => ev(d, who === 'me' ? `OnlineEmotes.bubbles.has(${S}.player)`
                : `[...${PEERS}.peers.values()].some(p => p.ch && OnlineEmotes.bubbles.has(p.ch))`);
            need(await press(desk, ' ', '!!OnlineWheel.shown'), 'SPACE did not open the wheel');
            await shot(desk, '561-desktop-wheel.png');
            need(await press(desk, 'ArrowRight', 'OnlineWheel.shown.sel.slot === (OnlineWheel.last.slot + 1) % 8 || OnlineWheel.shown.sel.slot === 1'), 'right did not step');
            const sent = await ev(desk, 'OnlineWheel.shown.selected().id');
            need(await press(desk, 'Enter', '!OnlineWheel.shown'), 'ENTER did not send');
            need(await bubbleOver(desk, 'me'), 'no bubble over octocat on the desktop');
            await phone.page.waitForFunction(`[...${PEERS}.peers.values()].some(p => p.ch && OnlineEmotes.bubbles.has(p.ch))`, null, { timeout: 5000 });
            await shot(desk, '561-desktop-emote-' + sent + '.png');
            await shot(phone, '561-phone-sees-emote.png');
            // the phone: A (SPACE) opens it, ↓ to the phrases, a tap on one sends it
            await sleep(1100);
            need(await press(phone, ' ', '!!OnlineWheel.shown'), 'A did not open the wheel');
            need(await press(phone, 'ArrowDown', `OnlineWheel.shown.rings[OnlineWheel.shown.sel.ring].id === 'phrases'`), 'down did not change ring');
            await shot(phone, '561-phone-wheel-phrases.png');
            const tap = await ev(phone, `(() => { const s = ${S}, w = OnlineWheel.shown, p = w.spots[0];
                const ui = (s.uiScale && s.uiScale.active && s.uiScale.camera) || s.cameras.main;
                const ox = ui.width * ui.originX, oy = ui.height * ui.originY;
                const sx = ui.x + ox + (p.x - ox) * ui.zoom, sy = ui.y + oy + (p.y - oy) * ui.zoom;
                const c = s.game.canvas, r = c.getBoundingClientRect();
                return { x: r.left + sx * r.width / c.width, y: r.top + sy * r.height / c.height, id: w.selected().id }; })()`);
            await phone.page.touchscreen.tap(tap.x, tap.y);
            await phone.page.waitForFunction('!OnlineWheel.shown', null, { timeout: 5000 });
            need(await bubbleOver(phone, 'me'), 'no bubble over hubot on the phone');
            await desk.page.waitForFunction(`[...${PEERS}.peers.values()].some(p => p.ch && OnlineEmotes.bubbles.has(p.ch))`, null, { timeout: 5000 });
            await shot(desk, '561-desktop-sees-kanpai.png');
            await shot(phone, '561-phone-kanpai.png');
            // an ENTER that sends and is still held does not open the wheel again (#220)
            await sleep(1100);
            need(await press(desk, ' ', '!!OnlineWheel.shown'), 'SPACE did not open the wheel');
            await desk.page.keyboard.down('Enter');
            await desk.page.waitForFunction('!OnlineWheel.shown', null, { timeout: 5000 });
            await sleep(400);
            const reopened = await ev(desk, '!!OnlineWheel.shown');
            await desk.page.keyboard.up('Enter');
            need(!reopened, 'a held ENTER opened the wheel again');
        });

        await check('following: Follow from the wheel, walk behind, through a door and off a train after the leader, then shaken off', async () => {
            await sleep(1100);
            // octocat stands west of hubot, facing them
            const a = await put(desk, 'Market', 25, 30);
            await put(phone, 'Market', a.x + 1, a.y);
            need(JSON.stringify(await at(phone)) !== JSON.stringify(await at(desk)), 'no room for both');
            await ev(desk, `${S}.player.face(1, 0)`);
            await waitPeer(desk, 'hubot', '!p.moving');
            need(await press(desk, ' ', '!!OnlineWheel.shown'), 'SPACE did not open the wheel');
            const ring = await ev(desk, 'OnlineWheel.shown.rings[OnlineWheel.shown.sel.ring]');
            need(ring.id === 'peer' && ring.label === 'hubot', ring);
            await shot(desk, '561-desktop-wheel-follow.png');
            need(await press(desk, 'Enter', '!!OnlineFollow.leader'), 'Follow did not start');
            await phone.page.waitForFunction(`OnlineFollow.followers.size === 1`, null, { timeout: 5000 });
            need((await ev(phone, `${S}.shop.toastText()`)) === 'octocat is following you', await ev(phone, `${S}.shop.toastText()`));
            // hubot walks; octocat comes after, one cell behind
            const start = await at(desk);
            for (const k of ['ArrowRight', 'ArrowRight', 'ArrowDown']) {
                const from = await at(phone);
                await press(phone, k, `!${S}.player.isMoving && ${S}.player.gridX + ',' + ${S}.player.gridY !== '${from.x},${from.y}'`);
            }
            const lead = await at(phone);
            need(Math.abs(lead.x - start.x) + Math.abs(lead.y - start.y) >= 2, { lead, start, note: 'hubot did not get far' });
            // one cell behind the leader, on a cell they walked
            await desk.page.waitForFunction(`Math.abs(${S}.player.gridX - ${lead.x}) + Math.abs(${S}.player.gridY - ${lead.y}) === 1 && !${S}.player.isMoving &&
                (${S}.player.gridX !== ${start.x} || ${S}.player.gridY !== ${start.y})`, null, { timeout: 10000 });
            need(await ev(desk, `${S}.led === true`), 'not led');
            await shot(desk, '561-desktop-following.png');
            // through a door: the first door of the room that leads somewhere
            const door = await ev(phone, `(() => { const s = ${S}, rm = s.roomManager; const t = rm.rooms[rm.currentRoom].transporters.find(t => s.config.rooms[t.targetRoom] && !rm.memberOf[t.targetRoom]);
                rm.switchRoom(t.targetRoom, t.targetX, t.targetY); return t.targetRoom; })()`);
            await desk.page.waitForFunction(`${S}.roomManager.currentRoom === ${JSON.stringify(door)} && !${S}.roomManager.isTransitioning && OnlineFollow.leader`, null, { timeout: 15000 });
            await waitPeer(desk, 'hubot');
            await shot(desk, '561-desktop-followed-through-door.png');
            // onto a train: hubot is at Tokyo Station and rides to Osaka; octocat gets off there too
            await ev(phone, `(() => { const s = ${S}, st = s.config.stations.TokyoStation, b = st.board[0]; s.roomManager.switchRoom('TokyoStation', b[0], b[1] + 1); })()`);
            await desk.page.waitForFunction(`${S}.roomManager.currentRoom === 'TokyoStation' && !${S}.roomManager.isTransitioning && OnlineFollow.leader`, null, { timeout: 15000 });
            await phone.page.waitForFunction(`!${S}.roomManager.isTransitioning`, null, { timeout: 10000 });
            await waitPeer(desk, 'hubot');
            await ev(phone, `${S}.trainTravel.go('TokyoStation', 'OsakaStation')`);
            await phone.page.waitForFunction(`${S}.roomManager.currentRoom === 'OsakaStation' && !${S}.trainTravel.riding`, null, { timeout: 60000 });
            await desk.page.waitForFunction(`${S}.roomManager.currentRoom === 'OsakaStation' && !${S}.roomManager.isTransitioning && OnlineFollow.leader`, null, { timeout: 30000 });
            await waitPeer(desk, 'hubot');
            await shot(desk, '561-desktop-followed-off-train.png');
            await shot(phone, '561-phone-leader-off-train.png');
            // hubot loses their followers from the wheel (A, then the followers ring)
            await sleep(500);
            need(await press(phone, ' ', '!!OnlineWheel.shown'), 'A did not open the wheel');
            const rings = await ev(phone, 'OnlineWheel.shown.rings.map(r => r.id)');
            need(rings.includes('followers'), rings);
            for (let i = 0; i < 4 && (await ev(phone, 'OnlineWheel.shown.rings[OnlineWheel.shown.sel.ring].id')) !== 'followers'; i++) {
                const was = await ev(phone, 'OnlineWheel.shown.sel.ring');
                await press(phone, 'ArrowUp', `OnlineWheel.shown.sel.ring !== ${was}`);
            }
            await shot(phone, '561-phone-wheel-lose-followers.png');
            need(await press(phone, 'Enter', '!OnlineWheel.shown'), 'did not send');
            await desk.page.waitForFunction('!OnlineFollow.leader', null, { timeout: 5000 });
            need((await ev(desk, `${S}.shop.toastText()`)) === 'stopped following hubot' && !(await ev(desk, `${S}.led`)), 'no stop');
            // and both back to Market for the rest
            const b = await put(desk, 'Market', 25, 30);
            await put(phone, 'Market', b.x + 2, b.y);
            await waitPeer(desk, 'hubot');
        });

        await check('"X was here": the second listener of a blog post is told who heard it before', async () => {
            // a blog NPC (a line with a titled post) in any room, on today's game date
            const talk = (d) => ev(d, `(() => { const s = ${S}, rm = s.roomManager;
                for (const [key, room] of Object.entries(rm.rooms)) for (const npc of room.npcs || []) {
                    const post = npc.posts && postForLine(npc.posts, 0, npc.dialogue.length);
                    if (!post || post.id == null) continue;
                    if (rm.currentRoom !== key) rm.switchRoomInstant(key, npc.gridX, npc.gridY + 1);
                    s.dialogueManager.show(npc);
                    return { npc: npc.name, post: String(post.id), room: key };
                }
                return null; })()`);
            const heard = await talk(phone);
            need(heard, 'no blog NPC with a post on this date');
            await phone.page.waitForFunction(`${S}.dialogueManager.heardNote.visible`, null, { timeout: 10000 });
            const first = await ev(phone, `${S}.dialogueManager.heardNote.text`);
            need(first === '1 player has heard this story: you are the first', first);
            await shot(phone, '561-phone-heard-first.png');
            await press(phone, 'Escape', `!${S}.dialogueManager.isVisible()`);
            const again = await talk(desk);
            need(again && again.post === heard.post, { heard, again });
            await desk.page.waitForFunction(`${S}.dialogueManager.heardNote.visible`, null, { timeout: 10000 });
            const second = await ev(desk, `${S}.dialogueManager.heardNote.text`);
            need(second === '2 players have heard this story · last: hubot', second);
            await shot(desk, '561-desktop-heard-second.png');
            await press(desk, 'Escape', `!${S}.dialogueManager.isVisible()`);
            const b = await put(desk, 'Market', 25, 30);
            await put(phone, 'Market', b.x + 2, b.y);
            await waitPeer(desk, 'hubot');
        });

        await check('the Devhouse guestbook: signed on the phone with keys, read on the desktop', async () => {
            // beside the book in Tokyo's 3F, facing it: the key toward it is the bump
            const toBook = (d) => ev(d, `(() => { const s = ${S}, rm = s.roomManager;
                rm.switchRoomInstant('DevhouseTokyo3F', 1, 1);
                const r = rm.rooms[rm.currentRoom], w = Math.round(r.worldWidth / s.GRID_SIZE), h = Math.round(r.worldHeight / s.GRID_SIZE);
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const hit = rm.interactionAt(x, y, 'social');
                    if (!hit || hit.kind !== 'house-book') continue;
                    for (const [dx, dy, key] of [[0, 1, 'ArrowUp'], [0, -1, 'ArrowDown'], [1, 0, 'ArrowLeft'], [-1, 0, 'ArrowRight']]) {
                        const fx = x + dx, fy = y + dy;
                        if (rm.checkBoundary(fx, fy) && !rm.isBlocked(fx, fy) && !rm.interactionAt(fx, fy)) { rm.switchRoomInstant('DevhouseTokyo3F', fx, fy); return key; }
                    }
                }
                return null; })()`);
            const key = await toBook(phone);
            need(key, 'no free cell beside the guestbook');
            need(await press(phone, key, '!!OnlineBook.shown', 8000), 'the bump did not open the book');
            await shot(phone, '561-phone-guestbook-empty.png');
            need(await press(phone, ' ', `OnlineBook.shown.mode === 'sign'`), 'SPACE did not start signing');
            need(await press(phone, 'ArrowRight', 'OnlineBook.shown.stamp === 1'), 'right did not choose');
            await shot(phone, '561-phone-guestbook-stamps.png');
            need(await press(phone, ' ', `OnlineBook.shown.mode === 'read' && OnlineBook.shown.signed`, 8000), 'signing did not finish');
            const line = await ev(phone, 'OnlineBook.shown.entries[0]');
            need(line.login === 'hubot' && line.choice === 'wave', line);
            await shot(phone, '561-phone-guestbook-signed.png');
            need(await press(phone, 'Escape', '!OnlineBook.shown'), 'ESC did not close the book');
            const key2 = await toBook(desk);
            need(await press(desk, key2, '!!OnlineBook.shown', 8000), 'the bump did not open the book on the desktop');
            const read = await ev(desk, '({ total: OnlineBook.shown.total, first: OnlineBook.shown.entries[0], signed: OnlineBook.shown.signed })');
            need(read.total === 1 && read.first.login === 'hubot' && read.first.choice === 'wave' && !read.signed, read);
            await shot(desk, '561-desktop-guestbook-read.png');
            need(await press(desk, 'Escape', '!OnlineBook.shown'), 'ESC did not close the book');
            const b = await put(desk, 'Market', 25, 30);
            await put(phone, 'Market', b.x + 2, b.y);
            await waitPeer(desk, 'hubot');
        });

        await check('ema: hung with keys at a shrine for ¥300, read on the other device', async () => {
            // beside the rack in Park's shrine hall, facing it
            const toRack = (d) => ev(d, `(() => { const s = ${S}, rm = s.roomManager, room = 'ShrinePark_41_13';
                rm.switchRoomInstant(room, 1, 1);
                const r = rm.rooms[rm.currentRoom], w = Math.round(r.worldWidth / s.GRID_SIZE), h = Math.round(r.worldHeight / s.GRID_SIZE);
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const hit = rm.interactionAt(x, y, 'social');
                    if (!hit || hit.kind !== 'ema') continue;
                    for (const [dx, dy, key] of [[0, 1, 'ArrowUp'], [0, -1, 'ArrowDown'], [1, 0, 'ArrowLeft'], [-1, 0, 'ArrowRight']]) {
                        const fx = x + dx, fy = y + dy;
                        if (rm.checkBoundary(fx, fy) && !rm.isBlocked(fx, fy) && !rm.interactionAt(fx, fy) && !rm.seatAt(fx, fy)) { rm.switchRoomInstant(room, fx, fy); return key; }
                    }
                }
                return null; })()`);
            const key = await toRack(desk);
            need(key, 'no free cell beside the ema rack');
            const money = await ev(desk, `${S}.shop.money`);
            need(await press(desk, key, '!!OnlineEma.shown', 8000), 'the bump did not open the wall');
            await shot(desk, '561-desktop-ema-wall-empty.png');
            need(await press(desk, ' ', `OnlineEma.shown.mode === 'pick'`), 'SPACE did not start hanging');
            for (let i = 0; i < 3; i++) {
                const was = await ev(desk, 'OnlineEma.shown.pick');
                await press(desk, 'ArrowDown', `OnlineEma.shown.pick !== ${was}`);
            }
            need((await ev(desk, 'OnlineEma.WISHES[OnlineEma.shown.pick].id')) === 'bugs', 'not on bugs');
            await shot(desk, '561-desktop-ema-wishes.png');
            need(await press(desk, ' ', `OnlineEma.shown.mode === 'wall' && OnlineEma.shown.signed`, 8000), 'hanging did not finish');
            need((await ev(desk, `${S}.shop.money`)) === money - 300, { before: money, after: await ev(desk, `${S}.shop.money`) });
            await shot(desk, '561-desktop-ema-hung.png');
            need(await press(desk, 'Escape', '!OnlineEma.shown'), 'ESC did not close the wall');
            const key2 = await toRack(phone);
            need(await press(phone, key2, '!!OnlineEma.shown', 8000), 'the bump did not open the wall on the phone');
            const first = await ev(phone, 'OnlineEma.shown.entries[0]');
            need(first.login === 'octocat' && first.choice === 'bugs', first);
            need(await press(phone, 'ArrowRight', 'OnlineEma.shown.sel === 1'), 'right did not move to the plaque');
            await shot(phone, '561-phone-ema-read.png');
            need(await press(phone, 'Escape', '!OnlineEma.shown'), 'ESC did not close the wall');
            const b = await put(desk, 'Market', 25, 30);
            await put(phone, 'Market', b.x + 2, b.y);
            await waitPeer(desk, 'hubot');
        });

        await check('the stamp rally: a station stamp by a bump, the stamp book, and a swap face to face', async () => {
            // beside Tokyo Station's stamp stand, facing it
            const key = await ev(desk, `(() => { const s = ${S}, rm = s.roomManager, room = 'TokyoStation';
                rm.switchRoomInstant(room, 1, 5);
                const r = rm.rooms[rm.currentRoom], w = Math.round(r.worldWidth / s.GRID_SIZE), h = Math.round(r.worldHeight / s.GRID_SIZE);
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                    const hit = rm.interactionAt(x, y, 'rally');
                    if (!hit) continue;
                    for (const [dx, dy, key] of [[0, 1, 'ArrowUp'], [-1, 0, 'ArrowRight'], [1, 0, 'ArrowLeft']]) {
                        const fx = x + dx, fy = y + dy;
                        if (!rm.isBlocked(fx, fy) && !rm.interactionAt(fx, fy)) { rm.switchRoomInstant(room, fx, fy); return key; }
                    }
                }
                return null; })()`);
            need(key, 'no free cell beside the stamp stand');
            need(await press(desk, key, `(${S}.shop.rally.got['st:TokyoStation'] || 0) === 1`, 5000), 'the bump took no stamp');
            const said = await ev(desk, `${S}.shop.toastText()`);
            need(/^stamp: 東京 Tokyo Station!/.test(said), said);
            await shot(desk, '561-desktop-rally-stamp.png');
            // the stamp book: the Stamp Card's second page
            await ev(desk, `${S}.showStampCard()`);
            need(await press(desk, 'ArrowRight', `!!${S}.achievementsTurnCallback && ${S}.children.list.some(o => o.text === 'STAMP BOOK')`), 'right did not turn to the stamp book');
            await shot(desk, '561-desktop-stamp-book.png');
            need(await press(desk, 'Escape', `!${S}.achievementsVisible`), 'ESC did not close the book');
            // a duplicate each (as if a day had passed), side by side in Market, octocat facing hubot
            await ev(desk, `${S}.shop.rally = { got: { 'st:TokyoStation': 2 }, last: {} }, ${S}.shop.save()`);
            await ev(phone, `${S}.shop.rally = { got: { 'lm:himeji': 2 }, last: {} }, ${S}.shop.save()`);
            await sleep(1100);
            const a = await put(desk, 'Market', 25, 30);
            await put(phone, 'Market', a.x + 1, a.y);
            await ev(desk, `${S}.player.face(1, 0)`);
            await waitPeer(desk, 'hubot', '!p.moving');
            await waitPeer(phone, 'octocat', '!p.moving');
            need(await press(desk, ' ', '!!OnlineWheel.shown'), 'SPACE did not open the wheel');
            need(await press(desk, 'ArrowRight', `OnlineWheel.shown.selected().id === 'swap'`), 'right did not reach Swap stamps');
            await shot(desk, '561-desktop-wheel-swap.png');
            need(await press(desk, 'Enter', '!OnlineWheel.shown'), 'Swap stamps did not go');
            await phone.page.waitForFunction(`OnlineTrade.shown && OnlineTrade.shown.phase === 'asked'`, null, { timeout: 5000 });
            await shot(phone, '561-phone-swap-asked.png');
            need(await press(phone, ' ', `OnlineTrade.shown && OnlineTrade.shown.phase === 'open'`), 'SPACE did not say yes');
            await desk.page.waitForFunction(`OnlineTrade.shown && OnlineTrade.shown.theirs === 'lm:himeji'`, null, { timeout: 5000 });
            await phone.page.waitForFunction(`OnlineTrade.shown && OnlineTrade.shown.theirs === 'st:TokyoStation'`, null, { timeout: 5000 });
            await shot(desk, '561-desktop-swap-screen.png');
            need(await press(desk, ' ', 'OnlineTrade.shown.mineConfirmed'), 'SPACE did not confirm on the desktop');
            await phone.page.waitForFunction('OnlineTrade.shown && OnlineTrade.shown.theirsConfirmed', null, { timeout: 5000 });
            await shot(phone, '561-phone-swap-ready.png');
            await press(phone, ' ', '!OnlineTrade.shown');
            await desk.page.waitForFunction(`${S}.shop.rally.got['lm:himeji'] === 1 && ${S}.shop.rally.got['st:TokyoStation'] === 1`, null, { timeout: 5000 });
            await phone.page.waitForFunction(`${S}.shop.rally.got['st:TokyoStation'] === 1 && ${S}.shop.rally.got['lm:himeji'] === 1`, null, { timeout: 5000 });
            await shot(phone, '561-phone-swapped.png');
        });

        await check('a gift with keys from the wheel: in the other bag, out of the giver\'s only once taken; five a day', async () => {
            await ev(desk, `${S}.shop.items.onigiri = 10, ${S}.shop.save(), ${S}.updateHUD()`);
            const before = await ev(phone, `${S}.shop.items.onigiri || 0`);
            await ev(desk, `${S}.player.face(1, 0)`);
            await sleep(1100);
            need(await press(desk, ' ', '!!OnlineWheel.shown'), 'SPACE did not open the wheel');
            for (let i = 0; i < 3 && (await ev(desk, 'OnlineWheel.shown.selected().id')) !== 'give'; i++) {
                const was = await ev(desk, 'OnlineWheel.shown.sel.slot');
                await press(desk, 'ArrowRight', `OnlineWheel.shown.sel.slot !== ${was}`);
            }
            need((await ev(desk, 'OnlineWheel.shown.selected().id')) === 'give', 'no Give');
            need(await press(desk, 'Enter', '!!OnlineGift.shown'), 'Give did not open the list');
            await shot(desk, '561-desktop-gift-list.png');
            const first = await ev(desk, 'OnlineGift.shown.list()[0].item.id');
            need(first === 'onigiri', first);
            need(await press(desk, 'Enter', '!OnlineGift.shown'), 'ENTER did not give');
            await phone.page.waitForFunction(`(${S}.shop.items.onigiri || 0) === ${before + 1}`, null, { timeout: 8000 });
            need((await ev(phone, `${S}.shop.toastText()`)) === 'octocat gave you Onigiri', await ev(phone, `${S}.shop.toastText()`));
            need(await ev(phone, `[...OnlinePeers.peers.values()].some(p => p.ch && OnlineEmotes.bubbles.has(p.ch))`), 'no bubble over octocat');
            await shot(phone, '561-phone-gift-received.png');
            await desk.page.waitForFunction(`${S}.shop.items.onigiri === 9`, null, { timeout: 8000 });
            // four more go; the sixth is refused and the bag keeps it
            for (let i = 0; i < 5; i++) await ev(desk, `OnlineGift.give({ id: [...OnlinePeers.peers.values()][0].id, login: 'hubot' }, ${S}.shop.itemById('onigiri'))`);
            await desk.page.waitForFunction(`(${S}.shop.toastText() || '').startsWith('five gifts a day')`, null, { timeout: 8000 });
            await desk.page.waitForFunction(`OnlineGift.sent.size === 0`, null, { timeout: 8000 });
            const left = await ev(desk, `${S}.shop.items.onigiri || 0`);
            need(left === 5, { left, note: 'four more taken (five a day in all), the sixth kept' });
        });

        await check('Menu → Players lists the other and their town; hide takes each off the other\'s screen, show brings them back', async () => {
            need(await press(desk, 'Escape', `${S}.menuManager.isVisible()`), 'the menu did not open');
            const rows = await ev(desk, `${S}.menuManager.options.map(o => o.textObject.text)`);
            need(rows.length === 12 && rows.indexOf('Players') === rows.indexOf('Sign Out') - 1, rows);
            const target = rows.indexOf('Players');
            for (let i = 0; i < 20 && (await ev(desk, `${S}.menuManager.selectedIndex`)) !== target; i++) {
                const was = await ev(desk, `${S}.menuManager.selectedIndex`);
                await press(desk, 'ArrowDown', `${S}.menuManager.selectedIndex !== ${was}`);
            }
            need(await press(desk, 'Enter', `!!OnlinePlayers.shown`), 'Players did not open');
            await desk.page.waitForFunction(`OnlinePlayers.shown && OnlinePlayers.shown.list.some(r => r.login === 'hubot' && !r.hidden)`, null, { timeout: 10000 });
            const list = await ev(desk, `OnlinePlayers.shown.list.map(r => r.text)`);
            need(list.length === 1 && list[0] === 'hubot · Tokyo', list);
            await shot(desk, '561-desktop-players.png');
            // SPACE hides hubot: off both screens, and grey in the list
            need(await press(desk, ' ', `OnlinePlayers.shown.list.some(r => r.login === 'hubot' && r.hidden)`, 8000), 'hide did not take');
            await noPeer(desk, 'hubot');
            await noPeer(phone, 'octocat');
            await shot(desk, '561-desktop-players-hidden.png');
            // hubot, on the phone, opens Players with taps: octocat is not there
            await ev(phone, `${S}.menuManager.isVisible() || ${S}.menuManager.toggle()`);
            await ev(phone, `${S}.menuManager.selectedIndex = ${S}.menuManager.options.findIndex(o => o.textObject.text === 'Players'), ${S}.menuManager.activate()`);
            await phone.page.waitForFunction(`OnlinePlayers.shown && OnlinePlayers.players !== null`, null, { timeout: 10000 });
            const theirs = await ev(phone, `OnlinePlayers.shown.list.map(r => r.text)`);
            need(theirs.length === 0, { theirs, note: 'a hide is mutual: the hidden player does not see the one who hid them either' });
            await shot(phone, '561-phone-players-nobody.png');
            // show again (ENTER on the desktop): both back
            need(await press(desk, 'Enter', `OnlinePlayers.shown.list.some(r => r.login === 'hubot' && !r.hidden)`, 8000), 'show did not take');
            await waitPeer(desk, 'hubot');
            await waitPeer(phone, 'octocat');
            // the phone's list fills on its next ask; a tap on the dimmer closes it
            await phone.page.waitForFunction(`OnlinePlayers.shown && OnlinePlayers.shown.list.some(r => r.login === 'octocat')`, null, { timeout: 10000 });
            await shot(phone, '561-phone-players.png');
            await phone.page.tap('canvas', { position: { x: 8, y: 380 } });
            await phone.page.waitForFunction('!OnlinePlayers.shown', null, { timeout: 5000 });
            need(await press(desk, 'Escape', `!OnlinePlayers.shown`), 'ESC did not close Players');
        });

        await check('no page or console error', async () => {
            // a request to a host other than this machine's (a blog photo) may fail where there is no DNS: that is
            // the machine's, and it is named here; anything of the site's or the backend's is not allowed to fail
            const away = h.failedRequests.filter((r) => !/https?:\/\/127\.0\.0\.1[:/]/.test(r.split(' ')[1] || ''));
            if (away.length) console.log('     outside requests that failed:', away.join('; '));
            const errors = h.errors(away.length ? [/Failed to load resource: net::ERR_NAME_NOT_RESOLVED/] : []);
            need(errors.length === 0 && away.length === h.failedRequests.length, { errors, failed: h.failedRequests });
        });
    } finally {
        await h.finish();
    }
    const passed = h.checks.filter(([, ok]) => ok).length;
    console.log(`${passed}/${TOTAL} checks passed`);
    await sleep(0);
    return passed === TOTAL ? 0 : 1;
}

main().then((code) => process.exit(code), (e) => {
    console.log('FAILED', e.message);
    process.exit(1);
});
