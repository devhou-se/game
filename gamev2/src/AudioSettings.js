/**
 * AudioSettings — the game's two volume levels (#579): `music` (Music.js) and `sfx` (the voice clips in
 * Voice.js now, sound effects when there are some), each a whole number 0-10 where 0 is off. The ESC menu's
 * Music and Voice/SFX sliders write them; Music and Voice read them and listen with onChange.
 *
 * Saved per device in localStorage as gamev2_audio, {"v":1,"music":5,"sfx":10}. It is not a synced part of the
 * online save: volume belongs to the device. A player who had muted the voices under the old menu row
 * (gamev2_voice_muted === '1') starts with `sfx` at 0; the first save removes that key.
 *
 * The parsing, clamping, stepping and toggling are static and pure, for the unit tests.
 */
class AudioSettings {
    constructor() {
        let saved = null, legacyMuted = false;
        try {
            saved = localStorage.getItem(AudioSettings.STORE_KEY);
            legacyMuted = localStorage.getItem(AudioSettings.LEGACY_KEY) === '1';
        } catch (e) { /* no storage: the defaults */ }
        this.levels = AudioSettings.parse(saved, legacyMuted);
        // the level each channel had before it went to 0 this session, for toggle()
        this.before = {};
        this.listeners = [];
    }

    level(channel) {
        return this.levels[channel];
    }

    set(channel, n) {
        if (!(channel in AudioSettings.DEFAULTS)) return;
        const level = AudioSettings.clamp(n, this.levels[channel]);
        if (level === this.levels[channel]) return;
        if (level === 0) this.before[channel] = this.levels[channel];
        this.levels[channel] = level;
        this.save();
        this.listeners.forEach(fn => fn(channel, level));
    }

    /** One level up (dir 1) or down (dir -1), stopping at 0 and 10. */
    step(channel, dir) {
        this.set(channel, AudioSettings.stepped(this.levels[channel], dir));
    }

    /** To 0, or from 0 back to the level it had before this session (else the default). */
    toggle(channel) {
        this.set(channel, AudioSettings.toggled(this.levels[channel], this.before[channel], AudioSettings.DEFAULTS[channel]));
    }

    /** fn(channel, level) is called whenever a level changes. */
    onChange(fn) {
        this.listeners.push(fn);
    }

    save() {
        try {
            localStorage.setItem(AudioSettings.STORE_KEY, JSON.stringify({ v: 1, music: this.levels.music, sfx: this.levels.sfx }));
            localStorage.removeItem(AudioSettings.LEGACY_KEY);
        } catch (e) { /* play on */ }
    }

    /** The saved blob as levels: anything unreadable is the default, and every level a whole number 0-10. */
    static parse(raw, legacyMuted) {
        const out = Object.assign({}, AudioSettings.DEFAULTS);
        let blob = null;
        try { blob = raw ? JSON.parse(raw) : null; } catch (e) { blob = null; }
        if (blob && typeof blob === 'object') {
            for (const channel in out) out[channel] = AudioSettings.clamp(blob[channel], out[channel]);
        } else if (legacyMuted) {
            out.sfx = 0;
        }
        return out;
    }

    /** A whole level 0-10, or `fallback` for anything that is not a number. */
    static clamp(n, fallback) {
        if (typeof n !== 'number' || !isFinite(n)) return fallback;
        return Math.max(0, Math.min(AudioSettings.MAX, Math.round(n)));
    }

    static stepped(level, dir) {
        return Math.max(0, Math.min(AudioSettings.MAX, level + (dir < 0 ? -1 : 1)));
    }

    static toggled(level, before, fallback) {
        if (level > 0) return 0;
        return before > 0 ? before : fallback;
    }

    /** The factor a channel's sounds are multiplied by: 0 at 0, 1 at 10, a square between (5 is 0.25). */
    static gain(level) {
        return Math.pow(Math.max(0, Math.min(AudioSettings.MAX, level)) / AudioSettings.MAX, 2);
    }
}

AudioSettings.STORE_KEY = 'gamev2_audio';
AudioSettings.LEGACY_KEY = 'gamev2_voice_muted';   // the old Voices: ON/OFF row's key, read once
AudioSettings.MAX = 10;
// the tracks are mastered loud, so music starts low (Music.js)
AudioSettings.DEFAULTS = { music: 5, sfx: 10 };
