/**
 * OnlineSeam - the one way the game reaches the online site's code (#561).
 *
 * Only the online build (online/web/build.js) defines `window.Online`; on game.devhou.se there is none and
 * every call here does nothing and answers undefined. The seams the game calls are static methods of
 * `Online` (online/web/Online.js lists them): `attach(scene)` at the end of GameScene.create, `overlay()` in
 * InputHandler's overlay list, `peers()` in Occlusion's list of characters. gamev2/docs/online.md, part 2.
 */
class OnlineSeam {
    /** window.Online, or null on the offline site. */
    static get() {
        return (typeof window !== 'undefined' && window.Online) || null;
    }

    /** Online[name](...args) when the online site has that seam, else undefined. */
    static call(name, ...args) {
        const online = OnlineSeam.get();
        if (!online || typeof online[name] !== 'function') return undefined;
        return online[name](...args);
    }
}

if (typeof window !== 'undefined') window.OnlineSeam = OnlineSeam;
