// The runner itself (tools/test_game.js), run as a child: its name filter and its timing summary (#421).
module.exports = ({ test, assert, path, require, __dirname }) => {
    const { spawnSync } = require('child_process');
    const runner = (...args) => spawnSync(process.execPath, [path.join(__dirname, 'test_game.js'), ...args], { encoding: 'utf8' });

    test('test runner: a filter runs only the matching tests, says how many were left out, then the slowest and the total time', () => {
        const r = runner('hosting.test');
        assert.strictEqual(r.status, 0, r.stdout + r.stderr);
        const m = /^(\d+) ran, (\d+) left out$/m.exec(r.stdout);
        assert.ok(m, 'no "N ran, M left out" line:\n' + r.stdout);
        assert.ok(+m[1] > 0 && +m[2] > 0, m[0]);
        assert.ok(!/^ok {3}test runner:/m.test(r.stdout), 'the filter ran a test it does not match');
        assert.match(r.stdout, /^slowest tests:\n( {2}\d+\.\d\ds {2}.+\n)+total \d+\.\d\ds$/m);
        assert.match(r.stdout, new RegExp(`^${m[1]} passed$`, 'm'));
    });

    test('test runner: a filter that matches nothing names its texts and exits 1', () => {
        const r = runner('no-such-text', '--reverse', 'nor-this');
        assert.strictEqual(r.status, 1, r.stdout + r.stderr);
        assert.match(r.stdout, /"no-such-text" or "nor-this"/);
    });
};
