module.exports = ({ test, assert, fs, path, GV2 }) => {
    test('checks: the Checks workflow runs each command tools/check.js runs, one job a check', () => {
        const { checks } = require(path.join(GV2, 'tools', 'check.js'));
        const workflow = fs.readFileSync(path.join(GV2, '..', '.github', 'workflows', 'checks.yml'), 'utf8');
        const runs = workflow.split('\n').map((l) => /^\s+run: (.+)$/.exec(l)).filter(Boolean).map((m) => m[1]);
        const local = checks('python3').map(([, cmd, args]) => [cmd, ...args.filter((a) => !a.startsWith('--jobs='))].join(' '));
        assert.strictEqual(local.length, 5);
        for (const cmd of local) assert.strictEqual(runs.filter((r) => r === cmd).length, 1, `checks.yml runs \`${cmd}\` once`);
        // the generators' job installs the pinned Pillow itself: nothing another job installed reaches it
        const job = workflow.slice(workflow.indexOf('\n  generators:'), workflow.indexOf('\n  online-server:'));
        assert.ok(job.indexOf('pip install -r tools/requirements-art.txt') > 0 && job.indexOf('pip install -r tools/requirements-art.txt') < job.indexOf('run: python3 tools/check_generators.py'));
    });

    test('checks: tools/check.js fails a generator check that skipped its art tools', () => {
        const { passed } = require(path.join(GV2, 'tools', 'check.js'));
        const gen = 'generators rebuild the committed world';
        assert.strictEqual(passed(gen, 0, 'ok    generate_fukuoka.py reproduces config.json\n'), true);
        assert.strictEqual(passed(gen, 0, 'ok    a.py\nskip  generate_ads.py needs Pillow - NOT checked\n'), false);
        assert.strictEqual(passed(gen, 1, 'DRIFT a.py'), false);
        assert.strictEqual(passed('unit tests', 0, 'skip this'), true, 'only the generator check has skips');
        assert.strictEqual(passed('unit tests', 1, ''), false);
    });
};
