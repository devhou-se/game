// Music in the game (#579): src/AudioSettings.js (the Music and Voice/SFX levels), src/Music.js (the playlist,
// the konbini's song and a drink's track) and the `music` field on the drinks in src/Shop.js.
module.exports = ({ test, assert, fs, path, GV2, ctx, game, realConfig }) => {
    const plain = (v) => JSON.parse(JSON.stringify(v));
    const AudioSettings = game('AudioSettings'), Music = game('Music');

    // a localStorage for one test, put back after it
    const withStore = (init, fn) => {
        const store = new Map(Object.entries(init || {})), saved = ctx.localStorage;
        ctx.localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)), removeItem: (k) => store.delete(k) };
        try { return fn(store); } finally { ctx.localStorage = saved; }
    };

    // ------------------------------------------------------------------ AudioSettings

    test('music: the audio settings default to music 5 and voice 10, and a saved blob is clamped to whole levels 0-10', () => {
        assert.deepStrictEqual(plain(AudioSettings.parse(null, false)), { music: 5, sfx: 10 });
        assert.deepStrictEqual(plain(AudioSettings.parse('{"v":1,"music":3,"sfx":0}', false)), { music: 3, sfx: 0 });
        assert.deepStrictEqual(plain(AudioSettings.parse('{"v":1,"music":14,"sfx":-2}', false)), { music: 10, sfx: 0 });
        assert.deepStrictEqual(plain(AudioSettings.parse('{"music":2.6,"sfx":"loud"}', false)), { music: 3, sfx: 10 });
        for (const rubbish of ['not json', '[1,2]', '7', 'null']) {
            const levels = plain(AudioSettings.parse(rubbish, false));
            assert.ok(levels.music === 5 && levels.sfx === 10, `${rubbish}: ${JSON.stringify(levels)}`);
        }
        // the old Voices: OFF starts the voice level at 0, unless there is a blob already
        assert.deepStrictEqual(plain(AudioSettings.parse(null, true)), { music: 5, sfx: 0 });
        assert.deepStrictEqual(plain(AudioSettings.parse('{"v":1,"music":5,"sfx":7}', true)), { music: 5, sfx: 7 });
    });

    test('music: a level steps one at a time between 0 and 10, toggles to 0 and back, and its gain rises from 0 to 1', () => {
        assert.strictEqual(AudioSettings.stepped(0, -1), 0);
        assert.strictEqual(AudioSettings.stepped(10, 1), 10);
        assert.strictEqual(AudioSettings.stepped(5, -1), 4);
        assert.strictEqual(AudioSettings.toggled(6, undefined, 5), 0);
        assert.strictEqual(AudioSettings.toggled(0, 8, 5), 8);
        assert.strictEqual(AudioSettings.toggled(0, undefined, 5), 5);
        assert.strictEqual(AudioSettings.gain(0), 0);
        assert.strictEqual(AudioSettings.gain(10), 1);
        assert.strictEqual(AudioSettings.gain(5), 0.25);
        for (let l = 1; l <= 10; l++) assert.ok(AudioSettings.gain(l) > AudioSettings.gain(l - 1), `gain(${l})`);
    });

    test('music: the settings are saved as gamev2_audio, the old voice mute key is read once and removed, and listeners hear each change', () => {
        withStore({ gamev2_voice_muted: '1' }, (store) => {
            const s = new AudioSettings();
            assert.strictEqual(s.level('sfx'), 0);
            assert.strictEqual(s.level('music'), 5);
            const heard = [];
            s.onChange((channel, level) => heard.push(`${channel}=${level}`));
            s.toggle('sfx');   // never above 0 this session: back to the default
            assert.strictEqual(s.level('sfx'), 10);
            assert.ok(!store.has('gamev2_voice_muted'), 'the old key is removed on save');
            assert.deepStrictEqual(JSON.parse(store.get('gamev2_audio')), { v: 1, music: 5, sfx: 10 });
            s.step('music', -1);
            s.step('music', -1);
            s.toggle('music');
            assert.strictEqual(s.level('music'), 0);
            s.toggle('music');
            assert.strictEqual(s.level('music'), 3, 'back to the level before 0');
            s.set('music', 99);
            assert.strictEqual(s.level('music'), 10);
            s.set('music', 10);   // no change: nobody told
            assert.deepStrictEqual(heard, ['sfx=10', 'music=4', 'music=3', 'music=0', 'music=3', 'music=10']);
            assert.deepStrictEqual(JSON.parse(store.get('gamev2_audio')), { v: 1, music: 10, sfx: 10 });
            // a new page reads it back
            const again = new AudioSettings();
            assert.strictEqual(again.level('music'), 10);
        });
    });

    test('music: a voice line plays nothing at voice level 0 and plays at the level\'s gain otherwise', () => {
        withStore({ gamev2_audio: '{"v":1,"music":5,"sfx":0}' }, () => {
            const made = [];
            const win = ctx.window, added = [];
            ctx.window = Object.assign({}, win, { addEventListener: (ev) => added.push(ev), removeEventListener() {} });
            ctx.Audio = class { constructor() { this.volume = 1; made.push(this); } addEventListener() {} play() { return Promise.resolve(); } pause() {} removeAttribute() {} load() {} };
            try {
                const settings = new AudioSettings();
                const voice = new (game('Voice'))(settings);
                assert.strictEqual(voice.playLine('someone', 0), null);
                assert.strictEqual(voice.playLine(null, 0), null);
                settings.set('sfx', 5);
                const audio = voice.playLine('someone', 1);
                assert.ok(audio, 'a clip at level 5');
                assert.strictEqual(audio.volume, 0.25);
                assert.ok(/assets\/voice\/someone\/1\.mp3$/.test(audio.src));
                settings.set('sfx', 10);
                assert.strictEqual(audio.volume, 1, 'the playing clip follows the slider');
                settings.set('sfx', 0);
                assert.strictEqual(voice.current, null, 'level 0 stops the clip');
            } finally { delete ctx.Audio; ctx.window = win; }
        });
    });

    // ------------------------------------------------------------------ Music's tables

    test('music: every track is a file in assets/music, and every file there is a track', () => {
        const dir = path.join(GV2, 'assets', 'music');
        const files = fs.readdirSync(dir).filter((f) => !f.startsWith('.')).sort();
        const tracks = Object.values(Music.TRACKS).map((t) => t.file).sort();
        assert.deepStrictEqual(tracks, files.map((f) => `assets/music/${f}`));
        for (const [key, t] of Object.entries(Music.TRACKS)) {
            assert.strictEqual(t.file, `assets/music/${key}.mp3`);
            assert.ok(t.gain > 0, `${key}: a gain`);
            const head = fs.readFileSync(path.join(GV2, t.file)).subarray(0, 3);
            assert.ok(head.toString('latin1') === 'ID3' || (head[0] === 0xff && (head[1] & 0xe0) === 0xe0), `${key}: an mp3`);
        }
    });

    test('music: the playlist holds songs only, without the konbini song and the drinks\' tracks', () => {
        const list = plain(Music.PLAYLIST);
        assert.ok(list.length >= 2);
        for (const key of list) assert.ok(Music.TRACKS[key], `${key} is a track`);
        for (const kept of ['song-3', 'discotek', 'drunk']) assert.ok(!list.includes(kept), `${kept} is not in the playlist`);
        assert.strictEqual(new Set(list).size, list.length);
    });

    test('music: discotek for the energy drinks, drunk for the alcohol, and no other item has a track', () => {
        const items = game('Shop.DEFAULT_ITEMS').filter((i) => i.music);
        const by = Object.fromEntries(items.map((i) => [i.id, i.music]));
        assert.deepStrictEqual(by, { 'zone-energy': 'discotek', 'vodka-redbull': 'discotek', highball: 'drunk', 'nama-beer': 'drunk', spritz: 'drunk' });
        for (const i of items) {
            assert.ok(Music.TRACKS[i.music], `${i.id}: ${i.music} is a track`);
            assert.strictEqual(game('Shop.slotOf')(i), 'drink', `${i.id} takes the drink slot`);
            assert.ok(i.effect && i.effect.secs > 0, `${i.id} has an effect for the track to follow`);
        }
    });

    test('music: the konbini song plays in exactly the rooms with a konbini counter', () => {
        const config = realConfig();
        const names = config.tilePalette;
        const counters = Object.keys(config.rooms).filter((key) => (config.rooms[key].layers || []).some((l) =>
            Object.values(l.tiles || {}).some((t) => String(typeof t === 'number' ? names[t] : t).startsWith('konbini-counter')))).sort();
        const konbini = Object.keys(config.rooms).filter((key) => Music.pick({ room: key }) === 'song-3').sort();
        assert.ok(konbini.length >= 15, `found only ${konbini}`);
        assert.deepStrictEqual(konbini, counters);
    });

    // ------------------------------------------------------------------ Music's decisions

    test('music: a drink\'s track wins over a room\'s, a room\'s over the playlist', () => {
        assert.strictEqual(Music.pick({ drink: 'discotek', room: 'KonbiniOsaka_1_1' }), 'discotek');
        assert.strictEqual(Music.pick({ drink: null, room: 'KonbiniOsaka_1_1' }), 'song-3');
        assert.strictEqual(Music.pick({ drink: 'drunk', room: 'Tokyo' }), 'drunk');
        assert.strictEqual(Music.pick({ room: 'Tokyo' }), null);
        assert.strictEqual(Music.pick({ drink: 'no-such-track', room: 'Tokyo' }), null);
        assert.strictEqual(Music.pick({}), null);
        assert.strictEqual(Music.pick(), null);
    });

    test('music: a short song repeats to about ninety seconds, the shuffle never starts on the last song, and a fade steps linearly', () => {
        assert.strictEqual(Music.plays(22.7), 4);
        assert.strictEqual(Music.plays(29.6), 3);
        assert.strictEqual(Music.plays(41.2), 2);
        assert.strictEqual(Music.plays(64.1), 1);
        assert.strictEqual(Music.plays(119.1), 1);
        assert.strictEqual(Music.plays(0), 1);
        let seed = 7;
        const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
        for (let i = 0; i < 200; i++) {
            const last = Music.PLAYLIST[i % Music.PLAYLIST.length];
            const order = plain(Music.order(Music.PLAYLIST, last, rand));
            assert.notStrictEqual(order[0], last);
            assert.deepStrictEqual(order.slice().sort(), plain(Music.PLAYLIST).sort());
        }
        assert.deepStrictEqual(plain(Music.order(['a'], 'a', rand)), ['a']);
        assert.strictEqual(Music.faded(0, 1, 100, 1000), 0.1);
        assert.strictEqual(Music.faded(0.95, 1, 100, 1000), 1);
        assert.strictEqual(Music.faded(0.05, 0, 100, 1000), 0);
        assert.strictEqual(Music.faded(0.5, 0, 100, 0), 0);
        assert.strictEqual(Music.fadeFor(null, 'drink'), Music.FADE.effect);
        assert.strictEqual(Music.fadeFor('drink', null), Music.FADE.back);
        assert.strictEqual(Music.fadeFor('drink', 'room'), Music.FADE.back);
        assert.strictEqual(Music.fadeFor(null, 'room'), Music.FADE.room);
        assert.strictEqual(Music.fadeFor('room', null), Music.FADE.room);
    });

    // ------------------------------------------------------------------ Music against a stubbed sound manager

    // A scene with Phaser's sound manager, audio cache and fetch stubbed: what Music asks of them is counted.
    const stubScene = (opts = {}) => {
        const fetched = [], decoded = [], cache = new Map(), sounds = [];
        const durations = opts.durations || {};
        const scene = {
            roomManager: { currentRoom: 'Tokyo' },
            shop: null,
            cache: { audio: { exists: (k) => cache.has(k), add: (k, v) => cache.set(k, v), remove: (k) => cache.delete(k) } },
            sound: {
                locked: !!opts.locked,
                context: {
                    decodeAudioData: (buf) => {
                        decoded.push(buf.key);
                        if (buf.byteLength === undefined) return Promise.reject(new Error('detached'));
                        return Promise.resolve({ key: buf.key });
                    },
                },
                add: (key) => {
                    assert.ok(cache.has(key), `${key} is decoded before it is added`);
                    const handlers = {};
                    const s = {
                        key, volume: 0, isPlaying: false, isPaused: false, seek: 0, destroyed: false,
                        duration: durations[key] || 60,
                        on: (ev, fn) => { handlers[ev] = fn; },
                        emit: (ev) => handlers[ev] && handlers[ev](),
                        play: (cfg) => { s.isPlaying = true; s.seek = cfg && cfg.seek || 0; s.started = s.seek; },
                        setVolume: (v) => { s.volume = v; },
                        destroy: () => { s.destroyed = true; s.isPlaying = false; },
                    };
                    sounds.push(s);
                    return s;
                },
            },
        };
        ctx.fetch = (url) => {
            fetched.push(url);
            const key = url.replace(/^.*\//, '').replace(/\.mp3$/, '');
            if (opts.fail && opts.fail.includes(key)) return Promise.resolve({ ok: false, status: 404 });
            // the bytes: an object that knows its track, and a slice() that copies it as an ArrayBuffer's does
            const bytes = { key, byteLength: 4, slice: () => ({ key, byteLength: 4 }) };
            return Promise.resolve({ ok: true, arrayBuffer: () => Promise.resolve(bytes) });
        };
        return { scene, fetched, decoded, cache, sounds };
    };
    const settle = () => new Promise((r) => setTimeout(r, 0));
    // run frames of `ms` each, letting the stubbed fetches and decodes resolve between them
    const run = async (music, frames, ms = 100) => {
        for (let i = 0; i < frames; i++) { music.update(ms); await settle(); }
    };
    const levels = (music, level) => ({ level: (c) => (c === 'music' ? level : 10), set() {}, onChange() {} });

    test('music: nothing is fetched while audio is locked or the music level is 0', async () => {
        try {
            const locked = stubScene({ locked: true });
            const m1 = new Music(locked.scene, levels(null, 5));
            await run(m1, 5);
            assert.deepStrictEqual(locked.fetched, []);
            const off = stubScene();
            const m2 = new Music(off.scene, levels(null, 0));
            await run(m2, 5);
            m2.warm('discotek');
            await run(m2, 2);
            assert.deepStrictEqual(off.fetched, []);
            assert.strictEqual(m2.state().track, null);
        } finally { delete ctx.fetch; }
    });

    test('music: a playlist song starts after the unlock, a konbini plays Song 3 and outside the song resumes where it paused', async () => {
        try {
            const st = stubScene();
            const music = new Music(st.scene, levels(null, 5));
            await run(music, 5);
            const song = music.state().track;
            assert.ok(Music.PLAYLIST.includes(song), `a playlist song: ${song}`);
            const first = st.sounds.find((s) => s.key === song);
            assert.ok(first.isPlaying);
            await run(music, 20);   // faded in: 2 s of 100 ms frames
            assert.strictEqual(first.volume, 0.25, 'full fade times the gain of level 5');
            first.seek = 31.5;
            st.scene.roomManager.currentRoom = 'KonbiniTokyo_3_4';
            await run(music, 3);
            assert.strictEqual(music.state().track, 'song-3');
            await run(music, 20);
            assert.ok(first.destroyed, 'the playlist song is freed under the konbini song');
            assert.ok(!st.cache.has(song), '...and its decoded audio dropped');
            assert.deepStrictEqual(plain(music.state().voices.map((v) => v.key)), ['song-3']);
            st.scene.roomManager.currentRoom = 'Tokyo';
            await run(music, 20);
            assert.strictEqual(music.state().track, song);
            const back = st.sounds.filter((s) => s.key === song).pop();
            assert.notStrictEqual(back, first);
            assert.strictEqual(back.started, 31.5, 'resumed from where it paused');
            assert.ok(st.sounds.find((s) => s.key === 'song-3').destroyed);
            // each track was downloaded once, however often it was wanted; the song was decoded twice from its bytes
            assert.strictEqual(st.fetched.filter((u) => u.endsWith(`/${song}.mp3`)).length, 1);
            assert.strictEqual(st.fetched.filter((u) => u.endsWith('/song-3.mp3')).length, 1);
            assert.strictEqual(st.decoded.filter((k) => k === song).length, 2);
        } finally { delete ctx.fetch; }
    });

    test('music: a drink plays its track while its effect lasts, then the music before fades back', async () => {
        try {
            const st = stubScene();
            const effects = [];
            st.scene.shop = { activeEffects: () => effects, itemById: (id) => game('Shop.DEFAULT_ITEMS').find((i) => i.id === id), items: { 'zone-energy': 1 }, visible: false };
            const music = new Music(st.scene, levels(null, 5));
            await run(music, 12);
            assert.ok(st.fetched.some((u) => u.endsWith('/discotek.mp3')), 'the drink in the bag is fetched ahead');
            assert.ok(!st.decoded.includes('discotek'), '...but not decoded');
            const song = music.state().track;
            effects.push({ id: 'zone-energy', slot: 'drink' });
            await run(music, 2);
            assert.strictEqual(music.state().track, 'discotek');
            await run(music, 10);
            assert.deepStrictEqual(plain(music.state().voices.map((v) => v.key)), ['discotek'], 'the song faded out over 600 ms');
            effects[0] = { id: 'highball', slot: 'drink' };
            await run(music, 10);
            assert.strictEqual(music.state().track, 'drunk');
            effects.length = 0;
            await run(music, 1);
            const drunk = st.sounds.find((s) => s.key === 'drunk');
            assert.ok(drunk.volume < 0.25 && !drunk.destroyed, 'the drink track fades out at once');
            await run(music, 25);
            assert.strictEqual(music.state().track, song);
            assert.ok(drunk.destroyed);
            assert.ok(!st.cache.has('drunk') && !st.cache.has('discotek'));
            assert.strictEqual(st.fetched.filter((u) => u.endsWith('/discotek.mp3')).length, 1);
        } finally { delete ctx.fetch; }
    });

    test('music: a song repeats its passes, then crossfades into the next; a track that fails is skipped', async () => {
        try {
            const durations = Object.fromEntries(Music.PLAYLIST.map((k) => [k, 30]));
            const st = stubScene({ durations, fail: ['song-1'] });
            const music = new Music(st.scene, levels(null, 5));
            await run(music, 8);
            const song = music.state().track;
            assert.ok(song && song !== 'song-1', `not the failed song: ${song}`);
            const s = st.sounds.find((x) => x.key === song);
            s.emit('looped'); s.emit('looped');   // plays(30) = 3: the last pass
            s.seek = 25;
            await run(music, 2);
            assert.strictEqual(music.state().track, song, 'not yet: 5 s left');
            s.seek = 28.5;
            await run(music, 3);
            const next = music.state().track;
            assert.ok(next !== song && next !== 'song-1' && Music.PLAYLIST.includes(next), `the next song: ${next}`);
            await run(music, 25);
            assert.ok(s.destroyed);
            assert.deepStrictEqual(plain(music.state().voices.map((v) => v.key)), [next]);
        } finally { delete ctx.fetch; }
    });

    test('music: the music level to 0 stops and frees everything, and back above 0 starts again', async () => {
        try {
            const st = stubScene();
            let level = 5;
            const music = new Music(st.scene, { level: () => level });
            await run(music, 5);
            assert.ok(music.state().track);
            level = 0;
            await run(music, 1);
            assert.deepStrictEqual(plain(music.state().voices), []);
            assert.strictEqual(st.cache.size, 0);
            assert.ok(st.sounds.every((s) => s.destroyed));
            level = 3;
            await run(music, 5);
            assert.ok(music.state().track);
            const v = music.state().voices[0];
            assert.ok(v.fade > 0 && Math.abs(v.volume - v.fade * 0.09) < 1e-9, `the volume is the fade times gain(3): ${JSON.stringify(v)}`);
        } finally { delete ctx.fetch; }
    });
};
