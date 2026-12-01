#!/usr/bin/env node
// Every check to pass before a push, in one command: `node tools/check.js` (from gamev2/). It runs the five
// no-browser checks at once (the unit tests, the blog pipeline's tests, `play.js check`, `check_generators.py`
// and `sync_cities.py --check`), prints each as it finishes with its time, and the whole output of one that
// failed. The exit code is 0 only when all five passed.
//
// The art tools need the Pillow pinned in tools/requirements-art.txt. The first run makes gamev2/.venv with it
// (not committed) and every run after uses that, so the generator check never skips its art tools and draws
// with the Pillow the Checks workflow draws with. PYTHON=<interpreter> uses that one instead and makes nothing.
//
// `--browser` runs the browser regression (tools/browser/regress.js) after the five, when they passed: never
// beside them, since each slows the other down.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawn, spawnSync } = require('child_process');

const GV2 = path.dirname(__dirname);
const PINNED = path.join(GV2, 'tools', 'requirements-art.txt');
const VENV = path.join(GV2, '.venv');

// The interpreter the generator check runs on: PYTHON, or gamev2/.venv made from the pinned requirements.
function python() {
    if (process.env.PYTHON) return process.env.PYTHON;
    const own = path.join(VENV, 'bin', 'python');
    const want = /^Pillow==(\S+)/m.exec(fs.readFileSync(PINNED, 'utf8'))[1];
    const has = () => spawnSync(own, ['-c', 'import PIL; print(PIL.__version__)'], { encoding: 'utf8' }).stdout === want + '\n';
    if (has()) return own;
    console.log(`making gamev2/.venv with Pillow ${want} (once)`);
    const made = spawnSync('python3', ['-m', 'venv', '--clear', VENV], { stdio: 'inherit' }).status === 0
        && spawnSync(own, ['-m', 'pip', 'install', '-q', '--disable-pip-version-check', '-r', PINNED], { stdio: 'inherit' }).status === 0;
    if (made && has()) return own;
    console.log('gamev2/.venv could not be made: the generator check runs on python3, and fails if that has no Pillow');
    return 'python3';
}

// the three that run several processes of their own share the cores between them
const share = Math.max(1, Math.floor(os.cpus().length / 3));
const checks = (py) => [
    ['unit tests', 'node', ['tools/test_game.js', `--jobs=${share}`]],
    ['blog pipeline tests', 'python3', ['tools/test_blog_to_npc.py', `--jobs=${share}`]],
    ['the world is playable', 'node', ['tools/play.js', 'check']],
    ['generators rebuild the committed world', py, ['tools/check_generators.py', `--jobs=${share}`]],
    ['cities and devhouse.world agree', 'python3', ['tools/sync_cities.py', '--check']],
];

// A generator check that skipped its art tools has not checked them: that is a failure here.
const passed = (name, code, out) => code === 0 && !(name.startsWith('generators') && /^skip /m.test(out));

function run([name, cmd, args]) {
    return new Promise((resolve) => {
        const started = Date.now();
        let out = '';
        const child = spawn(cmd, args, { cwd: GV2, env: { ...process.env, OPENSSL_CONF: process.env.OPENSSL_CONF || '/dev/null' } });
        child.stdout.on('data', (d) => { out += d; });
        child.stderr.on('data', (d) => { out += d; });
        child.on('error', (e) => { out += String(e); resolve(false); });
        child.on('close', (code) => {
            const ok = passed(name, code, out);
            console.log(`${ok ? 'ok  ' : 'FAIL'} ${name} (${Math.round((Date.now() - started) / 1000)}s)`);
            if (!ok) console.log(out.trimEnd().split('\n').map((l) => '     ' + l).join('\n'));
            resolve(ok);
        });
    });
}

async function main(argv) {
    const unknown = argv.filter((a) => a !== '--browser');
    if (unknown.length) {
        console.log(`unknown argument(s) ${unknown.join(' ')}: node tools/check.js [--browser]`);
        return 2;
    }
    const started = Date.now();
    const results = await Promise.all(checks(python()).map(run));
    const failed = results.filter((ok) => !ok).length;
    console.log(`${failed ? `${failed} of ${results.length} checks failed` : `${results.length} checks passed`} (${Math.round((Date.now() - started) / 1000)}s)`);
    if (failed) return 1;
    if (!argv.includes('--browser')) return 0;
    return spawnSync('node', ['tools/browser/regress.js'], { cwd: GV2, stdio: 'inherit' }).status === 0 ? 0 : 1;
}

if (require.main === module) main(process.argv.slice(2)).then((code) => process.exit(code));
module.exports = { checks, passed };
