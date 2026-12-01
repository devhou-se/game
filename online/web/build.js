#!/usr/bin/env node
// The online site's build (#559): `node online/web/build.js --api <origin> [--out <dir>] [--commit <sha>]`.
//
// The online site is the offline game's deploy build (gamev2/tools/build_dist.js) with one more script, the
// gate (Merge.js, the #561 live files, then Online.js, as pack/online.<hash>.js), which signs the player in
// and pulls their save before it loads the game's bundle itself. So in the built index.html:
//   - the game's bundle tag becomes `window.GAME_ONLINE` (the backend's origin, the bundle to load, the
//     title, the solo link) and the online pack's tag;
//   - the two pack preload hints go (a visitor who never signs in does not download the packs; the gate adds
//     them once there is a session);
//   - the page's <title> and the loader's title name the online site.
// Nothing here is in gamev2/: the regular deploy, which publishes a copy of gamev2/, cannot publish it.
// `require('./build').build({ out, api, commit, copy })` is the same thing for the tests.
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const WEB = __dirname;
const ROOT = path.resolve(WEB, '..', '..');
const offline = require(path.join(ROOT, 'gamev2', 'tools', 'build_dist'));
// Online.js last: it starts the gate, and the seams it declares delegate to the classes before it
const SOURCES = ['Merge.js', 'Live.js', 'Peers.js', 'Players.js', 'Wheel.js', 'Follow.js', 'Pages.js', 'Ema.js', 'Trade.js', 'Gift.js', 'Online.js'];
const TITLE = 'mmo.devhou.se';
const SOLO = 'https://game.devhou.se';

const fail = (message) => { throw new Error('online build: ' + message); };
const hashOf = (buffer) => crypto.createHash('sha256').update(buffer).digest('hex').slice(0, 12);

/** `text` with the one match of `pattern` replaced; fails unless there is exactly one. */
function replaceOnce(text, pattern, to, what) {
    const all = text.match(new RegExp(pattern.source, pattern.flags.includes('g') ? pattern.flags : pattern.flags + 'g'));
    if (!all || all.length !== 1) fail(`the built index.html needs exactly one ${what} (found ${all ? all.length : 0})`);
    return text.replace(pattern, to);
}

/** An http(s) origin with no path, as the backend's address: 'https://mmo.devh.se'. */
function checkApi(api) {
    let url = null;
    try { url = new URL(api); } catch (e) { /* below */ }
    if (!url || !/^https?:$/.test(url.protocol) || url.origin !== api) {
        fail(`--api ${JSON.stringify(api)} is not an http(s) origin with no path (like https://mmo.devh.se)`);
    }
    return api;
}

function build({ out = path.join(ROOT, 'online', 'dist'), api, commit = 'dev', copy = true } = {}) {
    checkApi(api);
    const built = offline.build({ out, commit, copy });
    const bundle = Buffer.from(SOURCES.map((f) => `// online/web/${f}\n${fs.readFileSync(path.join(WEB, f), 'utf8')}`).join('\n;\n'), 'utf8');
    const online = `pack/online.${hashOf(bundle)}.js`;
    const page = path.join(built.out, 'index.html');
    let html = fs.readFileSync(page, 'utf8');
    const game = built.files.game;
    const settings = { api, game, title: TITLE, solo: SOLO };
    html = replaceOnce(html, new RegExp(`<script src="${game.replace(/[.]/g, '\\.')}"></script>`),
        `<script>window.GAME_ONLINE = ${JSON.stringify(settings)};</script>\n    <script src="${online}"></script>`,
        'game bundle tag');
    html = replaceOnce(html, /\n?[ \t]*<link rel="preload" as="fetch" crossorigin href="pack\/data\.[0-9a-f]+\.json">/, '', 'data preload hint');
    html = replaceOnce(html, /\n?[ \t]*<link rel="preload" as="fetch" crossorigin href="pack\/images\.[0-9a-f]+\.bin">/, '', 'images preload hint');
    html = replaceOnce(html, /<title>[^<]*<\/title>/, '<title>devhou.se online</title>', '<title>');
    html = replaceOnce(html, /<div id="loader-title">[^<]*<\/div>/, `<div id="loader-title">${TITLE}</div>`, 'loader title');
    fs.writeFileSync(path.join(built.out, online), bundle);
    fs.writeFileSync(page, html);
    return { ...built, files: { ...built.files, online }, api };
}

module.exports = { build, checkApi, SOURCES };

if (require.main === module) {
    const args = process.argv.slice(2), opts = {};
    while (args.length) {
        const flag = args.shift();
        if (!['--out', '--commit', '--api'].includes(flag) || !args.length) {
            console.error('usage: node online/web/build.js --api <origin> [--out <dir>] [--commit <sha>]');
            process.exit(2);
        }
        opts[flag.slice(2)] = args.shift();
    }
    if (!opts.api) {
        console.error('usage: node online/web/build.js --api <origin> [--out <dir>] [--commit <sha>]');
        process.exit(2);
    }
    if (!opts.commit) {
        try { opts.commit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); }
        catch (e) { opts.commit = 'dev'; }
    }
    try {
        const built = build(opts);
        console.log(`built ${built.out} at ${built.commit} for ${built.api}`);
        for (const f of Object.values(built.files)) console.log(`  ${f}  ${Math.round(fs.statSync(path.join(built.out, f)).size / 1024)} KB`);
    } catch (e) {
        console.error(e.message);
        process.exit(1);
    }
}
