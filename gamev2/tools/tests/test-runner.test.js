// The runner itself (tools/test_game.js), run as a child: its name filter and its timing summary (#421), and
// how many workers it starts and that they do not outlive it (#569).
module.exports = ({ test, assert, path, require, __dirname }) => {
    const { spawnSync } = require('child_process');
    const runner = (...args) => spawnSync(process.execPath, [path.join(__dirname, 'test_game.js'), ...args], { encoding: 'utf8' });

    test.slow('test runner: a filter runs only the matching tests, says how many were left out, then the slowest and the total time', () => {
        const r = runner('hosting.test');
        assert.strictEqual(r.status, 0, r.stdout + r.stderr);
        const m = /^(\d+) ran, (\d+) left out$/m.exec(r.stdout);
        assert.ok(m, 'no "N ran, M left out" line:\n' + r.stdout);
        assert.ok(+m[1] > 0 && +m[2] > 0, m[0]);
        assert.ok(!/^ok {3}test runner:/m.test(r.stdout), 'the filter ran a test it does not match');
        assert.match(r.stdout, /^slowest tests:\n( {2}\d+\.\d\ds {2}.+\n)+total \d+\.\d\ds$/m);
        assert.match(r.stdout, new RegExp(`^${m[1]} passed$`, 'm'));
    });

    test.slow('test runner: a filter that matches nothing names its texts and exits 1', () => {
        const r = runner('no-such-text', '--reverse', 'nor-this');
        assert.strictEqual(r.status, 1, r.stdout + r.stderr);
        assert.match(r.stdout, /"no-such-text" or "nor-this"/);
    });

    test('test runner: an option it does not know is refused, and the whole suite runs its files several at a time', () => {
        const r = runner('--job=2');
        assert.strictEqual(r.status, 1, r.stdout + r.stderr);
        assert.match(r.stdout, /unknown option --job=2/);
        const src = require('fs').readFileSync(path.join(__dirname, 'test_game.js'), 'utf8');
        assert.ok(src.includes("childProcess.fork(__filename, ['--worker']"), 'a worker is the runner itself');
        assert.ok(src.includes('const jobs = filters.length || reverse ? 1 :'), 'a filter or --reverse stays in one process, in order');
    });

    test.slow('test runner: --express leaves out the tests registered with test.slow, and says the whole suite is the run before a commit (#567)', () => {
        const fast = [], slow = [];
        const count = (into) => (name) => into.push(name);
        const stub = Object.assign(count(fast), { slow: count(slow) });
        require(path.join(__dirname, 'tests', 'shrines.test.js'))(new Proxy({ test: stub }, { get: (o, k) => (k in o ? o[k] : () => {}) }));
        assert.ok(fast.length && slow.length, 'shrines.test.js has fast and slow tests');
        const r = runner('--express', 'shrines.test');
        assert.strictEqual(r.status, 0, r.stdout + r.stderr);
        assert.match(r.stdout, new RegExp(`^${fast.length} ran, \\d+ left out$`, 'm'));
        for (const name of slow) assert.ok(!r.stdout.includes('ok   ' + name), 'a slow test ran: ' + name);
        assert.match(r.stdout, /^an --express run: the slow tests were left out; the whole suite is the run before a commit$/m);
    });

    test('test runner: by default a worker a core up to 8, and no more than the free memory holds at 600 MB each', () => {
        const src = require('fs').readFileSync(path.join(__dirname, 'test_game.js'), 'utf8');
        const line = /^const defaultJobs = .*$/m.exec(src);
        assert.ok(line, 'no defaultJobs line');
        assert.ok(/^const WORKER_BYTES = 600 \* 2 \*\* 20;$/m.test(src), 'a worker is reckoned at 600 MB');
        const defaultJobs = new Function(`const WORKER_BYTES = 600 * 2 ** 20; ${line[0]} return defaultJobs;`)();
        const GB = 2 ** 30;
        assert.strictEqual(defaultJobs(12, 64 * GB), 8, 'never more than 8');
        assert.strictEqual(defaultJobs(4, 64 * GB), 4, 'never more than the cores');
        assert.strictEqual(defaultJobs(12, 3 * GB), 5, '3 GB free holds five workers');
        assert.strictEqual(defaultJobs(12, 100 * 2 ** 20), 1, 'always at least one');
        assert.ok(/process\.availableMemory\(\)/.test(src), 'the free memory counts a container\'s limit');
    });

    test('test runner: a worker exits when its runner goes, leaving no orphan', async () => {
        const { fork } = require('child_process');
        const child = fork(path.join(__dirname, 'test_game.js'), ['--worker'], { stdio: 'ignore' });
        await new Promise((resolve, reject) => {
            const timer = setTimeout(() => { child.kill('SIGKILL'); reject(new Error('the worker did not exit within 60s of its runner going')); }, 60000);
            // handed a file of 39 tests (about 10s), then left at once: it goes between two tests (exit 0), not after
            // the file, when sending its answer down the closed channel throws
            child.on('message', (m) => { if (m.ready) { child.send({ file: 'views.test.js' }); child.disconnect(); } });
            child.on('exit', (code) => { clearTimeout(timer); code === 0 ? resolve() : reject(new Error('the worker exited ' + code)); });
        });
    });
};
