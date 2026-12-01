/**
 * SavedPlace — where the player last stood, so the next load starts there (#559).
 *
 * One localStorage key, `gamev2_location`: { v: 1, room, x, y }, the cell in the
 * district's own coordinates (RoomManager.localize), like the painted cells. The
 * game writes it as the player walks (GameScene.update), on both sites; the online
 * build syncs it as the save's `location` part. At boot GameScene.create starts
 * the player there when `resolve` still finds a walkable cell near it; otherwise
 * (a first visit, a room that is gone) the start is beside the cast as before.
 *
 * A Time Travel hop (setGameDate) sets the one-shot `gamev2_skip_place` in
 * sessionStorage, so the hop still lands beside the cast of the day picked.
 */
class SavedPlace {
    static KEY = 'gamev2_location';
    static SKIP_KEY = 'gamev2_skip_place';

    /** The saved place, { room, x, y }, or null when there is none or it is not one this version wrote. */
    static read() {
        let raw = null;
        try { raw = JSON.parse(localStorage.getItem(SavedPlace.KEY)); } catch (e) { return null; }
        return SavedPlace.clean(raw);
    }

    /** A blob as `read` takes it: version 1, a room name and whole cells; else null. */
    static clean(raw) {
        if (!raw || typeof raw !== 'object' || raw.v !== 1) return null;
        if (typeof raw.room !== 'string' || !raw.room) return null;
        if (!Number.isInteger(raw.x) || !Number.isInteger(raw.y)) return null;
        return { room: raw.room, x: raw.x, y: raw.y };
    }

    /** Store `at` ({ room, x, y }, district cells). */
    static write(at) {
        try {
            localStorage.setItem(SavedPlace.KEY, JSON.stringify({ v: 1, room: at.room, x: at.x, y: at.y }));
        } catch (e) { /* storage blocked or full: the next load starts beside the cast */ }
    }

    /** The next load (only) starts beside the cast: a Time Travel hop. */
    static skipNext() {
        try { sessionStorage.setItem(SavedPlace.SKIP_KEY, '1'); } catch (e) { /* storage blocked */ }
    }

    /** Is this load to start beside the cast? Consumes the flag, so call it once per boot. */
    static skipped() {
        try {
            const skip = sessionStorage.getItem(SavedPlace.SKIP_KEY) === '1';
            sessionStorage.removeItem(SavedPlace.SKIP_KEY);
            return skip;
        } catch (e) { return false; }
    }

    /**
     * Where a saved place puts the player now: { room, x, y } in district cells, or null.
     * The room follows config `roomRenames`, must still exist, and `near(room, x, y)`
     * (GameScene.findWalkableNear) must find a walkable cell near the saved one.
     */
    static resolve(saved, config, near) {
        if (!saved || !config || !config.rooms) return null;
        const room = AchievementManager.renamedKey(saved.room, config.roomRenames);
        if (!Object.prototype.hasOwnProperty.call(config.rooms, room)) return null;
        const cell = near(room, saved.x, saved.y);
        return cell ? { room, x: cell[0], y: cell[1] } : null;
    }
}

if (typeof window !== 'undefined') window.SavedPlace = SavedPlace;
