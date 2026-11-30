// Generated interiors keyed by their own front (issue #487): a house, tower lobby, shop or pagoda room is
// <Prefix><Town>_<x>_<y>, from its front's first door cell, so opening or removing another front renames no room.
module.exports = ({ test, assert, path, GV2, realConfig }) => {
    const { spawnSync } = require('child_process');
    const PREFIX = { house: 'House', lobby: 'Lobby', shop: 'Shop', pagoda: 'Pagoda' };

    test('an interior\'s key is its kind, its town and its front\'s door cell (#487)', () => {
        const c = realConfig();
        let seen = 0;
        for (const [key, room] of Object.entries(c.rooms)) {
            for (const [marker, prefix] of Object.entries(PREFIX)) {
                const m = room[marker];
                if (!m || !key.startsWith(prefix)) continue;
                seen++;
                // a room up from a front's room (Okayama's lookout, #521) is reached from that room alone: no door
                if (m.of && !m.door) {
                    assert.strictEqual(key, m.of + 'Up', key);
                    assert.strictEqual(c.rooms[m.of][marker].host, m.host, key);
                    continue;
                }
                const found = new RegExp(`^${prefix}${m.host}_(\\d+)_(\\d+)$`).exec(key);
                assert.ok(found, `${key}: not ${prefix}${m.host}_<x>_<y>`);
                const [x, y] = [Number(found[1]), Number(found[2])];
                // the marker's door is the first door, or the second of a pair whose first is shut
                assert.ok((m.door[0] === x || m.door[0] === x + 1) && m.door[1] === y, `${key}: its door is ${m.door}`);
                assert.ok(c.rooms[m.host].transporters.some((t) => t.gridX === m.door[0] && t.gridY === m.door[1] && t.targetRoom === key),
                    `${key}: no door of ${m.host} on ${m.door} leads into it`);
            }
            // a tower's office floor takes its lobby's key
            if (room.office) assert.strictEqual(key, 'Office' + room.office.lobby.slice('Lobby'.length), key);
        }
        assert.ok(seen >= 70, `only ${seen} generated interiors`);
        const numbered = Object.keys(c.rooms).filter((k) => /^(House|Lobby|Shop|Pagoda|Office)[A-Za-z]+\d+$/.test(k));
        assert.deepStrictEqual(numbered, [], 'a room still keyed by its door order');
    });

    test('taking one shopfront away renames no other shop room (#487)', () => {
        // Osaka's shops found as committed, then again with the front that is first in door order no longer a
        // shopfront: the rest are found with the keys they had, and those are the committed rooms
        const snippet = [
            'import json, roomgen as rg, generate_houses as gh',
            'cfg = rg.load_config()',
            "found = lambda: {f'{h[\"all_doors\"][0][0]},{h[\"all_doors\"][0][1]}': h['key'] for h in gh.find_houses(cfg, 'Osaka', 'shop') if 'key' in h}",
            'before = found()',
            "first = next(h for h in gh.find_houses(cfg, 'Osaka', 'shop') if 'key' in h)",
            "K = gh.KINDS['shop']",
            "gh.KINDS['shop'] = dict(K, doors={k: v for k, v in K['doors'].items() if k != first['family'] + '_0_0'})",
            'after = found()',
            "print(json.dumps({'before': before, 'after': after, 'first': first['family']}))",
        ].join('\n');
        const run = spawnSync('python3', ['-c', snippet], { cwd: GV2, encoding: 'utf8', maxBuffer: 1 << 26, timeout: 60000,
            env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: path.join(GV2, 'tools') } });
        assert.ok(!run.error, `python3 did not finish: ${run.error}`);
        assert.strictEqual(run.status, 0, run.stderr);
        const { before, after, first } = JSON.parse(run.stdout.trim().split('\n').pop());
        const c = realConfig();
        const gone = Object.keys(before).filter((xy) => !(xy in after));
        assert.ok(gone.length === 1 && Object.keys(after).length >= 3, `${first}: ${JSON.stringify({ before, after })}`);
        const want = { ...before };
        delete want[gone[0]];
        assert.deepStrictEqual(after, want, 'a shop room was renamed');
        for (const key of Object.values(after)) assert.ok(c.rooms[key] && c.rooms[key].shop.host === 'Osaka', key);
    });
};
