/**
 * Music — the background music (#579): a shuffled playlist of the Dev House Beats everywhere, Song 3 in a
 * konbini, and a drink's own track (`music` on its Shop item) for as long as its effect lasts, after which
 * the music that was on fades back from where it paused.
 *
 * Playback is Phaser's Web Audio sound manager (scene.sound): Phaser unlocks it on the first key, click or
 * touch, its gain nodes give volume and fades on iOS too, a decoded buffer loops without a gap, and it
 * suspends when the window loses focus. Nothing happens, and nothing is downloaded, before that unlock or
 * while the music level (AudioSettings, the ESC menu's Music slider) is 0.
 *
 * The tracks are loose files under assets/music/, fetched by hand when first needed and never through
 * Phaser's loader or Assets (the deploy build copies them as they are). A track is loaded in two stages:
 * its compressed bytes are fetched once and kept for the session (10.4 MB for all nine), and it is decoded
 * into the audio cache only while it can be heard, since a decoded minute is about 23 MB. A song that an
 * override replaces is freed and its place remembered; on the way back it is decoded again from the kept
 * bytes and resumed from there. A fetch or decode that fails marks the track failed for the session.
 *
 * update(delta) runs every frame from GameScene.update; fades are stepped there. The decisions (which track
 * is wanted, how often a song repeats, the shuffle, a fade's step) are static and pure, for the unit tests.
 * The tables at the top are what to tune after a listen.
 */
class Music {
    constructor(scene, settings) {
        this.scene = scene;
        this.settings = settings;
        this.bytes = new Map();      // key -> compressed ArrayBuffer, kept for the session
        this.fetching = new Map();   // key -> promise of its bytes
        this.decoding = new Map();   // key -> promise of its decode into the audio cache
        this.failed = new Set();     // keys whose fetch or decode failed: never asked for again
        this.voices = [];            // { key, sound, fade 0-1, target 0|1, ms, override } heard now
        this.current = null;         // the voice fading in or playing: the one wanted
        this.queue = [];             // the shuffled playlist still to come
        this.song = null;            // the playlist's song: { key, pass, plays, seek } (seek while paused)
        this.last = null;            // the song before it, which the next shuffle does not start on
        this.kind = null;            // what the current voice is: 'drink', 'room' or null (the playlist)
        this.warmed = 0;             // ms since the bag and an open shop list were last warmed
    }

    // ---------------- the decisions ----------------

    /** The override track, or null for the playlist: a drink's track, then the first ROOMS rule for the room. */
    static pick(ctx) {
        const c = ctx || {};
        if (c.drink && Music.TRACKS[c.drink]) return c.drink;
        const rule = c.room ? Music.ROOMS.find(r => r.match.test(c.room)) : null;
        return rule ? rule.track : null;
    }

    /** How many times a playlist song of `duration` seconds runs before the next: about MIN_SECONDS. */
    static plays(duration) {
        return Math.max(1, Math.round(Music.MIN_SECONDS / (duration > 0 ? duration : Music.MIN_SECONDS)));
    }

    /** A shuffled copy of `playlist` whose first song is not `last` (when it has another). */
    static order(playlist, last, rand) {
        const r = rand || Math.random;
        const out = playlist.slice();
        for (let i = out.length - 1; i > 0; i--) {
            const j = Math.floor(r() * (i + 1));
            [out[i], out[j]] = [out[j], out[i]];
        }
        if (out.length > 1 && out[0] === last) {
            const k = 1 + Math.floor(r() * (out.length - 1));
            [out[0], out[k]] = [out[k], out[0]];
        }
        return out;
    }

    /** One frame of a linear fade from `volume` toward `target`, over `fadeMs` for the whole way. */
    static faded(volume, target, deltaMs, fadeMs) {
        if (!(fadeMs > 0)) return target;
        const step = deltaMs / fadeMs;
        return volume < target ? Math.min(target, volume + step) : Math.max(target, volume - step);
    }

    /** The fade (ms) from a voice of kind `from` to one of kind `to` ('drink', 'room' or null). */
    static fadeFor(from, to) {
        if (to === 'drink') return Music.FADE.effect;
        if (from === 'drink') return Music.FADE.back;
        return Music.FADE.room;
    }

    // ---------------- every frame ----------------

    level() {
        return this.settings ? this.settings.level('music') : 0;
    }

    /** Sound can be made now: unlocked, a context, and the music level above 0. */
    ready() {
        const sound = this.scene.sound;
        return !!sound && !sound.locked && !!sound.context && this.level() > 0;
    }

    update(delta) {
        if (!this.ready()) {
            if (this.voices.length || this.song) this.silence();
            return;
        }
        const dt = Math.min(delta || 0, 250);
        this.warmed += dt;
        if (this.warmed >= 1000) { this.warmed = 0; this.warmItems(); }

        const kind = this.wantedKind();
        const wanted = kind.track || this.songKey();
        this.wanted = wanted;
        const cur = this.current;
        if (wanted && (!cur || cur.key !== wanted)) this.change(wanted, kind.kind);
        else if (cur && !cur.override) this.advance(cur);
        this.mix(dt);
    }

    /** What is wanted now: { track, kind } with kind 'drink' or 'room', or { track: null } for the playlist. */
    wantedKind() {
        const drink = this.drinkTrack();
        const room = this.scene.roomManager ? this.scene.roomManager.currentRoom : null;
        const track = Music.pick({ drink, room });
        if (!track || this.failed.has(track)) return { track: null, kind: null };
        return { track, kind: track === drink ? 'drink' : 'room' };
    }

    /** The `music` of the item behind the active drink effect, or null. */
    drinkTrack() {
        const shop = this.scene.shop;
        if (!shop || !shop.activeEffects) return null;
        const fx = shop.activeEffects().find(e => e.slot === 'drink');
        const item = fx && shop.itemById(fx.id);
        return (item && item.music) || null;
    }

    /** The playlist's song, choosing the next one when there is none (null when every track failed). */
    songKey() {
        if (this.song && !this.failed.has(this.song.key)) return this.song.key;
        this.song = null;
        for (let tries = 0; tries <= Music.PLAYLIST.length; tries++) {
            if (!this.queue.length) this.queue = Music.order(Music.PLAYLIST, this.last, Math.random);
            const key = this.queue.shift();
            if (this.failed.has(key)) continue;
            this.song = { key, pass: 0, plays: null, seek: 0 };
            return key;
        }
        return null;
    }

    /** Move to the wanted track: at once if it is already a voice or decoded, else when it has loaded. */
    change(wanted, kind) {
        const cur = this.current;
        const toSong = !kind;
        // an override that is no longer wanted fades out now, while the song it replaced is decoded again
        if (cur && cur.override && toSong && cur.target > 0) {
            cur.target = 0;
            cur.ms = Music.fadeFor(this.kind, null);
        }
        const voice = this.voices.find(v => v.key === wanted);
        if (voice) return this.takeOver(voice, kind);
        if (!this.decoded(wanted)) {
            this.load(wanted);
            return;
        }
        const seek = toSong && this.song && this.song.key === wanted ? this.song.seek : 0;
        const sound = this.start(wanted, seek);
        if (!sound) return;
        this.takeOver({ key: wanted, sound, fade: 0, target: 1, ms: 0, override: !toSong }, kind);
    }

    /** `voice` becomes the current one, fading in, and every other voice fades out over the same time. */
    takeOver(voice, kind) {
        const ms = Music.fadeFor(this.kind, kind || null);
        if (!this.voices.includes(voice)) this.voices.push(voice);
        voice.target = 1;
        voice.ms = ms;
        for (const v of this.voices) {
            if (v === voice || v.target === 0) continue;
            v.target = 0;
            v.ms = ms;
        }
        this.current = voice;
        this.kind = kind || null;
    }

    /** The playlist song's passes: the next song is loaded near the end of its last pass and crossfades in. */
    advance(voice) {
        const song = this.song;
        if (!song || song.key !== voice.key) return;
        const duration = voice.sound.duration || voice.sound.totalDuration || 0;
        if (song.plays == null) song.plays = Music.plays(duration);
        if (song.pass < song.plays - 1) return;
        const left = duration - (voice.sound.seek || 0);
        const next = this.nextKey();
        if (!next) return;
        if (left <= Music.PREPARE_SECONDS) this.load(next);
        else this.fetchBytes(next);
        if (left * 1000 > Music.FADE.next || !this.decoded(next)) return;   // not ready: it loops on
        this.last = song.key;
        this.queue.shift();
        this.song = { key: next, pass: 0, plays: null, seek: 0 };
        const sound = this.start(next, 0);
        if (!sound) return;
        const fresh = { key: next, sound, fade: 0, target: 1, ms: Music.FADE.next, override: false };
        this.voices.push(fresh);
        voice.target = 0;
        voice.ms = Music.FADE.next;
        this.current = fresh;
        this.kind = null;
    }

    /** The song after the playlist's current one (failed ones left out of the queue). */
    nextKey() {
        this.queue = this.queue.filter(k => !this.failed.has(k));
        if (!this.queue.length) this.queue = Music.order(Music.PLAYLIST.filter(k => !this.failed.has(k)), this.song && this.song.key, Math.random);
        return this.queue[0] || null;
    }

    /** Step the fades, set every voice's volume, and free the ones that have faded out. */
    mix(dt) {
        const gain = AudioSettings.gain(this.level());
        for (const v of this.voices.slice()) {
            v.fade = Music.faded(v.fade, v.target, dt, v.ms);
            if (v.target === 0 && v.fade <= 0) { this.free(v); continue; }
            v.sound.setVolume(v.fade * gain * (Music.TRACKS[v.key].gain || 1));
        }
    }

    // ---------------- sounds ----------------

    /** A voice of a decoded track, playing from `seek` seconds at volume 0; null if Phaser will not. */
    start(key, seek) {
        let sound = null;
        try {
            sound = this.scene.sound.add(key, { loop: true, volume: 0 });
            sound.on('looped', () => { if (this.song && this.song.key === key) this.song.pass++; });
            sound.play({ loop: true, volume: 0, seek: seek > 0 && seek < sound.duration ? seek : 0 });
        } catch (e) {
            if (sound) sound.destroy();
            this.failed.add(key);
            this.drop(key);
            return null;
        }
        return sound;
    }

    /** Stop and destroy a voice and drop its decoded audio; a paused playlist song remembers its place. */
    free(voice) {
        if (this.song && this.song.key === voice.key && voice !== this.current) this.song.seek = voice.sound.seek || 0;
        voice.sound.destroy();
        this.voices = this.voices.filter(v => v !== voice);
        if (this.current === voice) this.current = null;
        this.drop(voice.key);
    }

    /** Remove a decoded track from the audio cache unless a voice still plays it. */
    drop(key) {
        if (this.voices.some(v => v.key === key)) return;
        const cache = this.scene.cache.audio;
        if (cache.exists(key)) cache.remove(key);
    }

    /** Music to 0 (or audio locked again): every voice stopped and freed; it starts again as at boot. */
    silence() {
        for (const v of this.voices.slice()) {
            v.sound.destroy();
            this.voices = this.voices.filter(x => x !== v);
            this.drop(v.key);
        }
        this.current = null;
        this.kind = null;
        if (this.song) this.last = this.song.key;
        this.song = null;
    }

    // ---------------- loading ----------------

    decoded(key) {
        return this.scene.cache.audio.exists(key);
    }

    /** Fetch a track's bytes once (stage one). Resolves to them, or null when it failed. */
    fetchBytes(key) {
        if (this.bytes.has(key)) return Promise.resolve(this.bytes.get(key));
        if (this.failed.has(key) || !Music.TRACKS[key]) return Promise.resolve(null);
        if (this.fetching.has(key)) return this.fetching.get(key);
        const p = Promise.resolve()
            .then(() => fetch(Music.TRACKS[key].file))
            .then(res => { if (!res.ok) throw new Error(`${res.status}`); return res.arrayBuffer(); })
            .then(buf => { this.bytes.set(key, buf); return buf; })
            .catch(() => { this.failed.add(key); return null; })
            .finally(() => this.fetching.delete(key));
        this.fetching.set(key, p);
        return p;
    }

    /** Decode a track into the audio cache (stage two), from its kept bytes; dropped again if no longer wanted. */
    load(key) {
        if (this.decoded(key) || this.decoding.has(key) || this.failed.has(key)) return;
        const p = this.fetchBytes(key).then(buf => {
            if (!buf) return;
            const context = this.scene.sound.context;
            // decodeAudioData detaches what it is given: the kept bytes are copied
            return context.decodeAudioData(buf.slice(0)).then(audio => {
                if (!this.needed(key)) return;
                this.scene.cache.audio.add(key, audio);
            });
        }).catch(() => { this.failed.add(key); })
            .finally(() => this.decoding.delete(key));
        this.decoding.set(key, p);
    }

    /** A decoded track is worth keeping while it is wanted, playing, or the playlist's next song. */
    needed(key) {
        if (this.level() === 0) return false;
        if (this.wanted === key || this.voices.some(v => v.key === key)) return true;
        return !!this.song && this.queue[0] === key;
    }

    /** Fetch a track's bytes ahead (no decode), so a drink's short track starts at once. */
    warm(key) {
        if (!key || !Music.TRACKS[key] || !this.ready()) return;
        this.fetchBytes(key);
    }

    /** Warm the tracks of the drinks in the bag and in an open shop list. */
    warmItems() {
        const shop = this.scene.shop;
        if (!shop) return;
        const ids = Object.keys(shop.items || {});
        if (shop.visible && shop.stock) shop.stock.forEach(i => ids.push(i.id));
        for (const id of ids) {
            const item = shop.itemById(id);
            if (item && item.music) this.warm(item.music);
        }
    }

    /** What is going on, for the browser regression and for debugging. */
    state() {
        return {
            track: this.current ? this.current.key : null,
            wanted: this.wanted || null,
            song: this.song ? Object.assign({}, this.song) : null,
            loading: Array.from(new Set([...this.fetching.keys(), ...this.decoding.keys()])),
            fetched: Array.from(this.bytes.keys()),
            failed: Array.from(this.failed),
            level: this.level(),
            voices: this.voices.map(v => ({
                key: v.key, fade: v.fade, volume: v.sound.volume, playing: !!v.sound.isPlaying,
                paused: !!v.sound.isPaused, seek: v.sound.seek || 0,
            })),
        };
    }
}

// key -> the file and a per-track trim of its volume (Song 4 measured 7 dB quieter than the rest)
Music.TRACKS = {
    'song-1':   { file: 'assets/music/song-1.mp3',   gain: 1 },
    'song-2':   { file: 'assets/music/song-2.mp3',   gain: 1 },
    'song-3':   { file: 'assets/music/song-3.mp3',   gain: 1 },
    'song-4':   { file: 'assets/music/song-4.mp3',   gain: 1 },
    'song-5':   { file: 'assets/music/song-5.mp3',   gain: 1 },
    'song-6':   { file: 'assets/music/song-6.mp3',   gain: 1 },
    'song-7':   { file: 'assets/music/song-7.mp3',   gain: 1 },
    'discotek': { file: 'assets/music/discotek.mp3', gain: 1 },
    'drunk':    { file: 'assets/music/drunk.mp3',    gain: 1 },
};
// the background, shuffled; Song 3 is kept for the konbini so the shop has its own sound
Music.PLAYLIST = ['song-1', 'song-2', 'song-4', 'song-5', 'song-6', 'song-7'];
// a room whose key matches plays its track instead of the playlist: the Konbini<Host>_<x>_<y> interiors
Music.ROOMS = [{ match: /^Konbini/, track: 'song-3' }];
// fades (ms): into a drink's track, into or out of a room's, back from a drink's, and one song into the next
Music.FADE = { effect: 600, room: 800, back: 2000, next: 2000 };
// a short song repeats until it has run about this long
Music.MIN_SECONDS = 90;
// the playlist's next song is decoded this close to the end of the current one's last pass
Music.PREPARE_SECONDS = 10;
