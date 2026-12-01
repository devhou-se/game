/**
 * CharacterCreator — make your own character (name + look).
 *
 * The hand-drawn cast sprites (james/bailey/damian/dylan/julia — the DONORS
 * table; the composites baked by tools/generate_cast.py are cast, but not
 * donors) are flat-palette pixel art drawn on one shared 64×64 template:
 * every body has the same shoulder line, waist line and feet rows per
 * animation frame. That makes real mix-and-match possible without new art:
 *
 *   HAIR  — the head band of any cast member (their hairstyle + face)
 *   TOP   — the torso band of any cast member (their shirt, arms included)
 *   LEGS  — the lower band of any cast member (trousers/shorts + shoes)
 *   BEARD — the facial-hair pixels of a bearded cast member (bailey/damian),
 *           overlaid on any face (all faces share the same geometry)
 *
 * Each part recolours independently by palette-swapping that donor's colour
 * slots; two-tone slots keep their light/dark offset from the slot's anchor
 * so shading survives any recolour. Long hair that hangs past the shoulder
 * line is carried by pixel class (hair colours), not by row, so it overlays
 * whatever top is worn.
 *
 * The composed frames become the `custom_front/back/side` sprite set, which
 * flows through SpriteSystem/Character/CharacterSelect exactly like a cast
 * character. The creation persists in localStorage and is rebuilt from the
 * base sprites on boot. Shown automatically on first ever play; afterwards
 * via Menu → Create Character (or the custom row in Menu → Character).
 *
 * Easter egg: name yourself after one of us (a cast member with a sprite
 * set — see castMatch) and you play AS them instead: the preview flips to
 * their sprite, the part rows lock, and START hands over to
 * CharacterSelect.become. A saved creation is left untouched.
 */
class CharacterCreator {
    // Per-donor palette slots, measured from the actual sprite frames. The
    // first colour in each slot is the anchor; the rest keep their lightness
    // offset from it when recoloured. `legs` lists the colours of the lower
    // garment where the sprite draws one (otherwise the legs reuse `top`
    // colours and are recoloured via the LEGS choice anyway, band-scoped).
    static DONORS = {
        james:  { skin: ['#f6c39a', '#fdcba2'], hair: ['#3c2e20'],            top: ['#a53137', '#ea757b'], legs: [] },
        bailey: { skin: ['#f4bc8e'],            hair: ['#58371b'],            top: ['#327345', '#63c64d'], legs: ['#afbfd2'] },
        damian: { skin: ['#f9cba4', '#f4bc8e'], hair: ['#e6af3a', '#ffd962'], top: ['#fa7c00'],            legs: ['#327345', '#63c64d'] },
        dylan:  { skin: ['#fdcba2'],            hair: ['#1c150e'],            top: ['#193d3f', '#245a5c'], legs: [] },
        julia:  { skin: ['#f2ab70'],            hair: ['#150b06'],            top: ['#032e48', '#011a29'], legs: ['#d9d9d9'] },
    };

    /** Cast members with facial hair to lend. */
    static BEARDS = ['bailey', 'damian'];

    // Template cut rows per direction, indexed by frame (walk frames shift
    // the template by 2px — measured across all 50 frames, identical for
    // every body). topStart = first torso row, bottomStart = first legs row.
    static CUTS = {
        front: { top: [38, 40, 38, 40], bottom: [46, 48, 46, 48] },
        back:  { top: [36, 34, 36, 34], bottom: [44, 42, 44, 42] },
        side:  { top: [36, 36],         bottom: [44, 46] },
    };

    /** Is (x,y) inside the facial-hair box for this direction/frame? */
    static inBeardBox(dir, frame, x, y) {
        if (dir === 'back') return false;
        if (dir === 'front') {
            const off = (frame % 2) * 2; // walk frames sit 2px lower
            return y >= 28 + off && y < 36 + off;
        }
        // side: chin/jaw of a right-facing profile; s1 sits 2px higher
        const off = frame === 1 ? -2 : 0;
        return y >= 26 + off && y < 34 + off && x >= 22;
    }

    static SKIN_TONES = ['#ffe3c9', '#fdcba2', '#f6c39a', '#f2ab70', '#c98a52', '#96613a', '#6b4226'];
    static HAIR_COLORS = ['#1a1208', '#3c2e20', '#58371b', '#8a5a2b', '#e6af3a', '#b0491f', '#e53b44', '#ff7eb6', '#7e4fc9', '#3a6fd8', '#2ea44f', '#d9d9d9'];
    static OUTFIT_COLORS = ['#a53137', '#e53b44', '#fa7c00', '#e6af3a', '#63c64d', '#327345', '#3a6fd8', '#032e48', '#7e4fc9', '#ff7eb6', '#8a5a2b', '#2b2b33', '#d9d9d9'];

    static STORAGE_KEY = 'gamev2_custom_character';
    static SEEN_KEY = 'gamev2_creator_seen';

    // ---------------------------------------------------------------- state

    /** The saved creation (migrated to the parts format), or null. */
    static load() {
        try {
            const data = JSON.parse(localStorage.getItem(CharacterCreator.STORAGE_KEY));
            if (!data) return null;
            // v1 creations had a single `body`; split it into parts
            if (!data.parts && data.body && CharacterCreator.DONORS[data.body]) {
                data.parts = { hair: data.body, top: data.body, legs: data.body, beard: null };
            }
            const p = data.parts;
            if (!p || !CharacterCreator.DONORS[p.hair] || !CharacterCreator.DONORS[p.top] ||
                !CharacterCreator.DONORS[p.legs]) return null;
            if (p.beard && !CharacterCreator.BEARDS.includes(p.beard)) p.beard = null;
            data.colors = data.colors || {};
            return data;
        } catch (e) { return null; }
    }

    static save(data) {
        try {
            localStorage.setItem(CharacterCreator.STORAGE_KEY, JSON.stringify(data));
            localStorage.setItem('gamev2_character', 'custom');
            localStorage.setItem(CharacterCreator.SEEN_KEY, '1');
        } catch (e) { /* play on without persistence */ }
    }

    /**
     * The name an online player plays under (#559): their GitHub login, which
     * they cannot change; null on the offline site (no window.Online).
     */
    static lockedName() {
        const online = typeof window !== 'undefined' && window.Online;
        return (online && online.user && online.user.login) || null;
    }

    /**
     * An online player with no creation yet: the first-run creator is the only
     * way in, so ESC and ✕ play the look shown instead of closing it.
     */
    static mustCreate() {
        return !!CharacterCreator.lockedName() && !CharacterCreator.load();
    }

    /** First ever visit: no character chosen and the creator never dismissed. */
    static shouldAutoShow() {
        try {
            return !localStorage.getItem('gamev2_character') && !localStorage.getItem(CharacterCreator.SEEN_KEY);
        } catch (e) { return false; }
    }

    // ------------------------------------------------------------ boot hooks

    /**
     * Patch config so a saved custom character is the player from frame one.
     * Call right after CharacterSelect.applySaved (before SpriteSystem boots).
     */
    static applySaved(config) {
        const data = CharacterCreator.load();
        let mode = null;
        try { mode = localStorage.getItem('gamev2_character'); } catch (e) { /* no storage */ }
        if (!data || mode !== 'custom' || !config.spriteMetadata[`${data.parts.hair}_front`]) return;

        CharacterCreator.injectMetadata(config.spriteMetadata, data.parts.hair);
        config.player.sprite = 'custom_front';
        config.player.directionalSprites = {
            down: 'custom_front', up: 'custom_back', right: 'custom_side', left: '',
        };
        config.player.autoFlip = { horizontal: true, vertical: false };
        if (data.name) config.player.name = data.name;
    }

    /**
     * Build the custom textures at boot. Call after spriteSystem.initialize()
     * (the base frames are loaded) and BEFORE createAnimations() (so the
     * custom walk cycles are created from the fresh textures).
     */
    static buildSavedTextures(scene) {
        const data = CharacterCreator.load();
        let mode = null;
        try { mode = localStorage.getItem('gamev2_character'); } catch (e) { /* no storage */ }
        if (data && mode === 'custom') CharacterCreator.buildTextures(scene, data);
    }

    /**
     * Clone a base body's sprite metadata as the custom_* sprite set (or the
     * `prefix`_* set: another player on the online site is `peer<id>`, #561).
     */
    static injectMetadata(spriteMetadata, body, prefix = 'custom') {
        for (const dir of ['front', 'back', 'side']) {
            const base = spriteMetadata[`${body}_${dir}`];
            if (base) spriteMetadata[`${prefix}_${dir}`] = JSON.parse(JSON.stringify(base));
        }
    }

    /** Rebuild metadata + textures + walk animations for a (new) creation. */
    static rebuild(scene, data) {
        for (const dir of ['front', 'back', 'side']) {
            const animKey = `custom_${dir}_anim`;
            if (scene.anims.exists(animKey)) scene.anims.remove(animKey);
        }
        CharacterCreator.injectMetadata(scene.spriteSystem.spriteMetadata, data.parts.hair);
        CharacterCreator.buildTextures(scene, data);
        scene.spriteSystem.createAnimations();
    }

    /** Make sure the custom textures exist (e.g. for CharacterSelect's preview). */
    static ensureTextures(scene) {
        const data = CharacterCreator.load();
        if (!data) return false;
        if (!scene.textures.exists('custom_front_frame_0')) CharacterCreator.rebuild(scene, data);
        return true;
    }

    /** Become the custom character: rebuild textures and swap the live player. */
    static applyToPlayer(scene, data) {
        if (!data || !data.parts) return;
        const p = scene.player;

        // detach the player from the custom textures before they're rebuilt
        if (p.sprite.texture && String(p.sprite.texture.key).startsWith('custom_')) {
            if (p.sprite.anims) p.sprite.anims.stop();
            p.sprite.setTexture(`${data.parts.hair}_front_frame_0`);
        }
        CharacterCreator.rebuild(scene, data);

        const meta = scene.spriteSystem.spriteMetadata.custom_front;
        meta.isDirectional = true;
        meta.directions = { down: 'custom_front', up: 'custom_back', right: 'custom_side', left: '' };
        meta.autoFlip = { horizontal: true, vertical: false };

        scene.config.player.name = data.name || 'Player';
        p.name = scene.config.player.name;
        p.baseSpriteKey = 'custom_front';
        p.isDirectional = true;
        p.currentDirection = 'none';        // force the texture swap below
        p.updateDirectionSprite(0, 1);      // face the camera as the new you

        scene.syncNpcPresence();            // playing custom: the whole cast exists
        if (scene.syncPlayerNameLabel) scene.syncPlayerNameLabel();
    }

    // -------------------------------------------------------- colour maths

    static hexToRgb(hex) {
        const n = parseInt(hex.slice(1), 16);
        return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
    }

    static rgbToHsl(r, g, b) {
        r /= 255; g /= 255; b /= 255;
        const max = Math.max(r, g, b), min = Math.min(r, g, b);
        const l = (max + min) / 2;
        if (max === min) return { h: 0, s: 0, l };
        const d = max - min;
        const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
        let h;
        if (max === r) h = ((g - b) / d + (g < b ? 6 : 0)) / 6;
        else if (max === g) h = ((b - r) / d + 2) / 6;
        else h = ((r - g) / d + 4) / 6;
        return { h, s, l };
    }

    static hslToRgb(h, s, l) {
        if (s === 0) { const v = Math.round(l * 255); return [v, v, v]; }
        const hue = (p, q, t) => {
            if (t < 0) t += 1;
            if (t > 1) t -= 1;
            if (t < 1 / 6) return p + (q - p) * 6 * t;
            if (t < 1 / 2) return q;
            if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
            return p;
        };
        const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
        const p = 2 * l - q;
        return [hue(p, q, h + 1 / 3), hue(p, q, h), hue(p, q, h - 1 / 3)].map(v => Math.round(v * 255));
    }

    static rgbInt(hex) {
        const [r, g, b] = CharacterCreator.hexToRgb(hex);
        return (r << 16) | (g << 8) | b;
    }

    /** Shade-preserving recolour of a slot: {srcRgbInt: [r,g,b]}, merged into map. */
    static addSlot(map, srcs, chosenHex) {
        if (!srcs || !srcs.length || !chosenHex) return;
        const anchor = CharacterCreator.rgbToHsl(...CharacterCreator.hexToRgb(srcs[0]));
        const chosen = CharacterCreator.rgbToHsl(...CharacterCreator.hexToRgb(chosenHex));
        for (const src of srcs) {
            const s = CharacterCreator.rgbToHsl(...CharacterCreator.hexToRgb(src));
            const l = Math.min(0.97, Math.max(0.04, chosen.l + (s.l - anchor.l)));
            map[CharacterCreator.rgbInt(src)] = CharacterCreator.hslToRgb(chosen.h, chosen.s, l);
        }
    }

    // ------------------------------------------------------- frame compose

    /** rgbInt → 'skin'|'hair'|'top'|'legs' classifier for one donor. */
    static classifier(donor) {
        const def = CharacterCreator.DONORS[donor];
        const cls = {};
        for (const slot of ['skin', 'hair', 'top', 'legs']) {
            for (const hex of def[slot]) cls[CharacterCreator.rgbInt(hex)] = slot;
        }
        return cls;
    }

    /** ImageData of one loaded base frame (or null). */
    static frameData(scene, key) {
        if (!scene.textures.exists(key)) return null;
        const tex = scene.textures.get(key);
        const img = tex.getSourceImage ? tex.getSourceImage() : tex.source[0].image;
        if (!img) return null;
        const c = document.createElement('canvas');
        c.width = img.width;
        c.height = img.height;
        const ctx = c.getContext('2d', { willReadFrequently: true });
        ctx.drawImage(img, 0, 0);
        return ctx.getImageData(0, 0, c.width, c.height);
    }

    /** The one mouth colour every cast sprite uses. */
    static MOUTH = 0xe53b44;

    /**
     * Compose one frame of the creation onto a fresh canvas:
     * legs band → torso band → head (+ trailing hair) → beard overlay.
     * Each part recoloured with its own donor-scoped palette map.
     */
    static composeFrame(scene, data, dir, frame) {
        const { parts } = data;
        const src = {};
        for (const part of ['hair', 'top', 'legs']) {
            src[part] = CharacterCreator.frameData(scene, `${parts[part]}_${dir}_frame_${frame}`);
            if (!src[part]) return null;
        }
        if (parts.beard) {
            src.beard = CharacterCreator.frameData(scene, `${parts.beard}_${dir}_frame_${frame}`);
        }
        const { width: W, height: H, data: pixels } = CharacterCreator.composePixels(src, data, dir, frame);
        const out = new ImageData(W, H);
        out.data.set(pixels);

        const canvas = document.createElement('canvas');
        canvas.width = W;
        canvas.height = H;
        canvas.getContext('2d').putImageData(out, 0, 0);
        return canvas;
    }

    /**
     * The compose itself, on plain pixel buffers (no DOM, so the unit tests
     * and tools/generate_cast.py's port can be held to it): src is
     * {hair, top, legs, beard?}, each {width, height, data: RGBA bytes} of
     * that donor's frame. Returns {width, height, data}.
     *
     * The five TIDY rules clean up what a plain band cut leaves behind when
     * the parts come from different donors.
     */
    static composePixels(src, data, dir, frame) {
        const { parts, colors } = data;
        const cuts = CharacterCreator.CUTS[dir];
        const topStart = cuts.top[frame];
        const bottomStart = cuts.bottom[frame];
        const W = src.hair.width, H = src.hair.height;

        // per-part recolour maps (skin applies everywhere so donors match)
        const D = CharacterCreator.DONORS;
        const maps = { hair: {}, top: {}, legs: {}, beard: {} };
        CharacterCreator.addSlot(maps.hair, D[parts.hair].skin, colors.skin);
        CharacterCreator.addSlot(maps.hair, D[parts.hair].hair, colors.hair);
        CharacterCreator.addSlot(maps.top, D[parts.top].skin, colors.skin);
        CharacterCreator.addSlot(maps.top, D[parts.top].top, colors.top);
        CharacterCreator.addSlot(maps.legs, D[parts.legs].skin, colors.skin);
        // the lower band recolours as one garment: donors with their own legs
        // colours anchor there; james/dylan draw legs in their top colours
        const legDef = D[parts.legs];
        const legSrcs = legDef.legs.length ? legDef.legs.concat(legDef.top) : legDef.top;
        CharacterCreator.addSlot(maps.legs, legSrcs, colors.legs);
        if (parts.beard) {
            CharacterCreator.addSlot(maps.beard, D[parts.beard].hair, colors.beard);
        }

        const cls = {
            hair: CharacterCreator.classifier(parts.hair),
            top: CharacterCreator.classifier(parts.top),
            legs: CharacterCreator.classifier(parts.legs),
            beard: parts.beard ? CharacterCreator.classifier(parts.beard) : null,
        };

        const out = new Uint8ClampedArray(W * H * 4);
        const drawn = (x, y) => out[(y * W + x) * 4 + 3] !== 0;
        const rgbAt = (d, i) => (d[i] << 16) | (d[i + 1] << 8) | d[i + 2];
        // recolour: false keeps the donor's own colour
        const put = (x, y, d, i, map, recolour = true) => {
            const t = recolour ? map[rgbAt(d, i)] : null;
            const o = (y * W + x) * 4;
            out[o] = t ? t[0] : d[i];
            out[o + 1] = t ? t[1] : d[i + 1];
            out[o + 2] = t ? t[2] : d[i + 2];
            out[o + 3] = d[i + 3];
        };
        const each = (part, fn) => {
            const d = src[part].data;
            const c = cls[part];
            for (let y = 0; y < H; y++) {
                for (let x = 0; x < W; x++) {
                    const i = (y * W + x) * 4;
                    if (d[i + 3] === 0) continue;
                    fn(x, y, d, i, c[rgbAt(d, i)]);
                }
            }
        };
        // Slot of a donor pixel: '' for an opaque unclassified one (outline,
        // eyes, mouth), null for transparent / out of frame.
        const klass = (part, x, y) => {
            if (x < 0 || y < 0 || x >= W || y >= H) return null;
            const d = src[part].data, i = (y * W + x) * 4;
            return d[i + 3] === 0 ? null : (cls[part][rgbAt(d, i)] || '');
        };
        // Does any donor pixel within one art pixel (the cast is drawn on a
        // 2px grid) of (x,y) pass test(klass, y, rgbInt)?
        const near = (part, x, y, test) => {
            const d = src[part].data;
            for (let ny = Math.max(0, y - 2); ny < Math.min(H, y + 3); ny++) {
                for (let nx = Math.max(0, x - 2); nx < Math.min(W, x + 3); nx++) {
                    if (test(klass(part, nx, ny), ny, rgbAt(d, (ny * W + nx) * 4))) return true;
                }
            }
            return false;
        };
        const mixedTop = parts.top !== parts.hair;

        // LEGS: everything from the waist down, plus this donor's legs-slot
        // pixels that poke above it (damian's high shoe tops)
        each('legs', (x, y, d, i, c) => {
            if (c === 'hair') return;
            if (y >= bottomStart || (c === 'legs' && y >= topStart)) put(x, y, d, i, maps.legs);
        });
        // TIDY 1: where the top donor shows its own trousers inside the torso
        // band (damian's hem) and someone else's legs are worn, nothing draws
        // those pixels — fill the holes with the top's colour.
        const topAnchor = CharacterCreator.rgbInt(D[parts.top].top[0]);
        const hem = maps.top[topAnchor] || [(topAnchor >> 16) & 255, (topAnchor >> 8) & 255, topAnchor & 255];
        for (let y = topStart; y < bottomStart; y++) {
            for (let x = 0; x < W; x++) {
                if (klass('top', x, y) === 'legs' && !drawn(x, y)) out.set([hem[0], hem[1], hem[2], 255], (y * W + x) * 4);
            }
        }
        // TOP: the torso band (arms included — skin recolours globally), plus
        // this donor's top-slot pixels above the shoulder line (high sleeves)
        // TIDY 5a: the top donor's own long hair (julia) hangs into the torso
        // band and is not worn with the top — nor is the part of its outline
        // that touches nothing but that hair, a stray strand behind the shoulder.
        const strandOutline = (x, y) => mixedTop && klass('top', x, y) === ''
            && near('top', x, y, (k) => k === 'hair')
            && !near('top', x, y, (k) => k === 'skin' || k === 'top' || k === 'legs');
        each('top', (x, y, d, i, c) => {
            if (c === 'hair' || c === 'legs') return;
            if (((y >= topStart && y < bottomStart) || (c === 'top' && y < topStart)) && !strandOutline(x, y)) put(x, y, d, i, maps.top);
        });
        // TIDY 2: the outline of the head donor's own high sleeve (james, side
        // view) is not part of the head — with another top it is a stray tick.
        const sleeveOutline = (x, y) => mixedTop && klass('hair', x, y) === ''
            && near('hair', x, y, (k, ny) => k === 'top' && ny < topStart)
            && !near('hair', x, y, (k) => k === 'skin' || k === 'hair');
        // TIDY 3: hair-coloured pixels touching the mouth are the inside of an
        // open mouth (dylan), not hair — recoloured they read as a moustache
        // that comes and goes with the walk cycle. Heads with facial hair are
        // exempt: there the pixels round the mouth really are beard.
        const mouthInside = (x, y, c) => c === 'hair' && !CharacterCreator.BEARDS.includes(parts.hair)
            && near('hair', x, y, (k, ny, rgb) => rgb === CharacterCreator.MOUTH);
        // HEAD: everything above the shoulder line except this donor's own
        // clothing, plus hair pixels at ANY row (long hair over the shirt)
        each('hair', (x, y, d, i, c) => {
            if (c === 'top' || c === 'legs') return;
            if ((y < topStart || c === 'hair') && !sleeveOutline(x, y)) put(x, y, d, i, maps.hair, !mouthInside(x, y, c));
        });
        // TIDY 4: close the shoulder line. The row of outline above the torso
        // band comes from the head donor; where its shoulders are narrower
        // than the top worn, the top's upper edge is left bare — borrow those
        // outline pixels from the top donor.
        if (mixedTop) {
            for (let y = Math.max(0, topStart - 2); y < topStart; y++) {
                for (let x = 0; x < W; x++) {
                    if (!drawn(x, y) && klass('top', x, y) === '' && drawn(x, y + 2) && klass('top', x, y + 2) === 'top') {
                        put(x, y, src.top.data, (y * W + x) * 4, maps.top, false);
                    }
                }
            }
        }
        // TIDY 5b: where that hair covered the back of the shirt, nothing drew
        // it: a see-through hole under the new head, over the hair's lower
        // outline. Fill what is enclosed with the top's colour, and turn the
        // outline right under it into shirt too.
        if (mixedTop) {
            // flood the transparent background in from the border: what is left is a hole
            const outside = new Uint8Array(W * H), stack = [];
            for (let x = 0; x < W; x++) stack.push(x, (H - 1) * W + x);
            for (let y = 0; y < H; y++) stack.push(y * W, y * W + W - 1);
            while (stack.length) {
                const p = stack.pop();
                if (outside[p] || out[p * 4 + 3] !== 0) continue;
                outside[p] = 1;
                const x = p % W;
                if (x > 0) stack.push(p - 1);
                if (x < W - 1) stack.push(p + 1);
                if (p >= W) stack.push(p - W);
                if (p < W * (H - 1)) stack.push(p + W);
            }
            const filled = new Uint8Array(W * H);
            for (let y = topStart; y < bottomStart; y++) {
                for (let x = 0; x < W; x++) {
                    const p = y * W + x;
                    const hole = klass('top', x, y) === 'hair' && !drawn(x, y) && !outside[p];
                    if (hole || (klass('top', x, y) === '' && y >= 2 && filled[p - 2 * W])) {
                        out.set([hem[0], hem[1], hem[2], 255], p * 4);
                        filled[p] = hole ? 1 : 0;
                    }
                }
            }
        }
        // BEARD: the donor's facial-hair pixels, on top of the new face
        if (parts.beard && src.beard) {
            each('beard', (x, y, d, i, c) => {
                if (c === 'hair' && CharacterCreator.inBeardBox(dir, frame, x, y)) put(x, y, d, i, maps.beard);
            });
        }
        return { width: W, height: H, data: out };
    }

    /** Compose one frame and register it as a texture. Returns success. */
    static buildFrame(scene, data, dir, frame, destKey) {
        const canvas = CharacterCreator.composeFrame(scene, data, dir, frame);
        if (!canvas) return false;
        if (scene.textures.exists(destKey)) scene.textures.remove(destKey);
        scene.textures.addCanvas(destKey, canvas);
        return true;
    }

    /** Build the full custom_front/back/side frame set for a creation (or `prefix`_front/...). */
    static buildTextures(scene, data, prefix = 'custom') {
        const fallback = { front: 4, back: 4, side: 2 };
        const sm = (scene.spriteSystem && scene.spriteSystem.spriteMetadata) ||
            (scene.config && scene.config.spriteMetadata) || {};
        for (const dir of ['front', 'back', 'side']) {
            const meta = sm[`${data.parts.hair}_${dir}`];
            const count = (meta && meta.frameCount) || fallback[dir];
            for (let i = 0; i < count; i++) {
                CharacterCreator.buildFrame(scene, data, dir, i, `${prefix}_${dir}_frame_${i}`);
            }
        }
    }

    // ---------------------------------------------------------------- UI

    constructor(scene) {
        this.scene = scene;
        this.visible = false;
        this.objs = [];
        this.nameInput = null;
        this.previewCounter = 0;
        this.previewKey = null;
        this.onResize = () => this.positionNameInput();
        const K = Phaser.Input.Keyboard.KeyCodes;
        this.keys = scene.input.keyboard.addKeys({
            up: K.UP, down: K.DOWN, left: K.LEFT, right: K.RIGHT,
            w: K.W, s: K.S, a: K.A, d: K.D,
            enter: K.ENTER, space: K.SPACE, esc: K.ESC,
        });
        this.donors = Object.keys(CharacterCreator.DONORS)
            .filter(b => (scene.config.spriteMetadata || {})[`${b}_front`]);
        this.views = ['front', 'side', 'back'];
    }

    isVisible() { return this.visible; }

    show(opts = {}) {
        if (this.visible || !this.donors.length) return;
        this.firstRun = !!opts.firstRun;
        this.onClose = opts.onClose || null; // run once, after the creator is gone
        const saved = CharacterCreator.load();
        this.data = saved ? JSON.parse(JSON.stringify(saved)) : {
            name: '',
            parts: { hair: this.donors[0], top: this.donors[0], legs: this.donors[0], beard: null },
            colors: { skin: null, hair: null, top: null, legs: null, beard: null },
        };
        this.data.colors = this.data.colors || {};
        const locked = CharacterCreator.lockedName();
        if (locked) this.data.name = locked;
        this.view = 0;
        this.selectedRow = 0;
        // a creation saved under one of our names (before the egg existed)
        // opens as itself: the egg only arms once the name box is edited
        this.eggArmed = true;
        this.eggArmed = !this.castMatch();
        this.paintedCast = null;
        const JD = Phaser.Input.Keyboard.JustDown;
        Object.values(this.keys).forEach(k => JD(k)); // swallow stale presses
        this.visible = true;
        this.render();
    }

    hide() {
        if (!this.visible) return;
        this.visible = false;
        try { localStorage.setItem(CharacterCreator.SEEN_KEY, '1'); } catch (e) { /* fine */ }
        if (this.preview) this.scene.tweens.killTweensOf(this.preview);
        this.objs.forEach(o => o.destroy());
        this.objs = [];
        this.swatchRows = [];
        this.rowDefs = [];
        if (this.nameInput) {
            this.nameInput.remove();
            this.nameInput = null;
            window.removeEventListener('resize', this.onResize);
            this.scene.events.off('uiscalechange', this.onResize);
            this.scene.events.off('inputmodechange', this.onResize);
        }
        if (this.previewKey && this.scene.textures.exists(this.previewKey)) {
            this.scene.textures.remove(this.previewKey);
            this.previewKey = null;
        }
        const onClose = this.onClose;
        this.onClose = null;
        if (onClose) onClose();
    }

    /**
     * The Easter egg: the cast member whose name was typed as the player's
     * own (whole name, trimmed, any case), or null. Only people with a sprite
     * set qualify — exactly the Menu → Character roster.
     */
    castMatch() {
        const typed = ((this.data && this.data.name) || '').trim().toLowerCase();
        if (!typed || !this.eggArmed || CharacterCreator.lockedName() || !window.CharacterSelect) return null;
        return CharacterSelect.available(this.scene.config).includes(typed) ? typed : null;
    }

    confirm() {
        const cast = this.castMatch();
        if (cast) {
            // play as one of us: the same swap as Menu → Character. Nothing
            // is saved, so an earlier creation survives for switching back.
            this.hide();
            CharacterSelect.become(this.scene, cast);
            if (this.scene.shop) this.scene.shop.toast(`You are ${cast.charAt(0).toUpperCase() + cast.slice(1)}!`);
            return;
        }
        const data = this.data;
        const locked = CharacterCreator.lockedName();
        data.name = locked || (data.name || '').trim().slice(0, 12);
        CharacterCreator.save(data);
        CharacterCreator.applyToPlayer(this.scene, data);
        this.hide();
    }

    /** ESC and ✕: close, unless this is an online player's first creation (mustCreate), which plays it. */
    cancel() {
        return CharacterCreator.mustCreate() ? this.confirm() : this.hide();
    }

    randomise() {
        if (this.castMatch()) return; // the look is locked to that person
        const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
        this.data.parts = {
            hair: pick(this.donors),
            top: pick(this.donors),
            legs: pick(this.donors),
            beard: Math.random() < 0.35 ? pick(CharacterCreator.BEARDS) : null,
        };
        this.data.colors = {
            skin: pick(CharacterCreator.SKIN_TONES),
            hair: pick(CharacterCreator.HAIR_COLORS),
            top: pick(CharacterCreator.OUTFIT_COLORS),
            legs: pick(CharacterCreator.OUTFIT_COLORS),
            beard: pick(CharacterCreator.HAIR_COLORS),
        };
        this.paint();
    }

    // ------------------------------------------------------------- input

    handleInput() {
        // while typing a name, the DOM input owns the keyboard
        if (this.nameInput && document.activeElement === this.nameInput) return;
        const JD = Phaser.Input.Keyboard.JustDown, k = this.keys;
        if (JD(k.esc)) return this.cancel();
        // ENTER/SPACE always plays, on the RANDOM row too: rolls are ←/→, so
        // the roll you like is kept by the same key as everywhere else
        // (if ENTER rolled there, confirming would throw the look away)
        if (JD(k.enter) || JD(k.space)) return this.confirm();
        const n = this.rowDefs.length;
        if (!n || this.castMatch()) return; // rows are locked to that person
        if (JD(k.up) || JD(k.w)) { this.selectedRow = (this.selectedRow - 1 + n) % n; this.paint(); }
        if (JD(k.down) || JD(k.s)) { this.selectedRow = (this.selectedRow + 1) % n; this.paint(); }
        if (JD(k.left) || JD(k.a)) this.cycle(-1);
        if (JD(k.right) || JD(k.d)) this.cycle(1);
    }

    /** Left/right on the selected row: previous/next donor or swatch, or a re-roll. */
    cycle(step) {
        const row = this.rowDefs[this.selectedRow];
        if (!row || this.castMatch()) return;
        if (row.kind === 'donor') {
            const options = row.optional ? [null, ...row.donors] : row.donors;
            const i = options.indexOf(this.data.parts[row.part]);
            this.data.parts[row.part] = options[(Math.max(i, 0) + step + options.length) % options.length];
            this.paint();
        } else if (row.kind === 'color') {
            const options = [null, ...row.palette];
            const cur = options.indexOf(this.data.colors[row.slot] || null);
            this.data.colors[row.slot] = options[(Math.max(cur, 0) + step + options.length) % options.length];
            this.paint();
        } else if (row.kind === 'random') {
            this.randomise(); // either way is another roll
        }
    }

    // ---------------------------------------------------------- rendering

    /** Layout constants shared by render() and the DOM name input. */
    layout() {
        const cam = this.scene.cameras.main;
        const pw = 720, ph = 660;
        return {
            W: cam.width, H: cam.height, pw, ph,
            px: (cam.width - pw) / 2, py: (cam.height - ph) / 2,
        };
    }

    render() {
        const scene = this.scene;
        const { W, H, pw, ph, px, py } = this.drawn = this.layout();
        const objs = this.objs;

        const overlay = scene.add.graphics();
        overlay.fillStyle(0x000000, 0.8);
        overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0);
        overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);

        const panel = scene.add.graphics();
        panel.fillStyle(0x1a1a1a, 1);
        panel.fillRect(px, py, pw, ph);
        panel.lineStyle(2, 0x666666, 1);
        panel.strokeRect(px, py, pw, ph);
        panel.setScrollFactor(0);
        panel.setDepth(2001);
        objs.push(panel);

        const text = (x, y, t, size, opts = {}) => {
            const o = scene.add.text(x, y, t, {
                fontSize: size, fill: opts.color || '#ffffff',
                fontFamily: opts.bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono',
            });
            o.setOrigin(opts.originX !== undefined ? opts.originX : 0.5, 0.5);
            o.setResolution(1);
            o.setScrollFactor(0);
            o.setDepth(2002);
            objs.push(o);
            return o;
        };

        text(W / 2, py + 34, 'CREATE YOUR CHARACTER', '28px', { bold: true });

        // ✕ close (the touch-screen ESC)
        const close = text(px + pw - 24, py + 26, '✕', '24px', { color: '#888888' });
        close.setInteractive({ useHandCursor: true });
        close.on('pointerdown', () => this.cancel());

        // live preview + view rotation
        this.preview = scene.add.image(px + 130, py + 240, 'tile');
        this.preview.setScale(2);
        this.preview.setScrollFactor(0);
        this.preview.setDepth(2002);
        objs.push(this.preview);
        const mkViewArrow = (x, step) => {
            const a = text(x, py + 340, step < 0 ? '‹' : '›', '32px', { bold: true, color: '#aaaaaa' });
            a.setInteractive({ useHandCursor: true });
            a.on('pointerdown', () => {
                this.view = (this.view + step + this.views.length) % this.views.length;
                this.paint();
            });
        };
        mkViewArrow(px + 60, -1);
        mkViewArrow(px + 200, 1);
        this.viewLabel = text(px + 130, py + 340, 'FRONT', '16px', { color: '#888888' });
        // shown only while the typed name is one of ours (see castMatch)
        this.castHint = text(px + 130, py + 384, '', '18px', { bold: true, color: '#ffe97f' });

        // name (a real DOM input so typing works on desktop AND mobile)
        text(px + 250, py + 88, 'NAME', '20px', { bold: true, originX: 0 });
        const locked = CharacterCreator.lockedName();
        if (locked) {
            // online (#559): the GitHub login, shown where the input would be and not editable
            const box = scene.add.graphics();
            box.fillStyle(0x000000, 1);
            box.fillRect(px + 340, py + 68, 330, 40);
            box.lineStyle(2, 0x666666, 1);
            box.strokeRect(px + 340, py + 68, 330, 40);
            box.setScrollFactor(0);
            box.setDepth(2002);
            objs.push(box);
            const size = Math.min(20, Math.floor(330 / (locked.length * 0.55)));
            this.lockedLabel = text(px + 505, py + 88, locked, `${size}px`, { color: '#aaaaaa' });
        } else {
            this.createNameInput();
        }

        // sections: one donor row + one colour row per part, plus skin
        this.rowDefs = [
            { kind: 'donor', part: 'hair', label: 'HAIR', donors: this.donors },
            { kind: 'color', slot: 'hair', palette: CharacterCreator.HAIR_COLORS, of: 'hair' },
            { kind: 'donor', part: 'beard', label: 'BEARD', donors: CharacterCreator.BEARDS, optional: true },
            { kind: 'color', slot: 'beard', palette: CharacterCreator.HAIR_COLORS, of: 'beard' },
            { kind: 'color', slot: 'skin', label: 'SKIN', palette: CharacterCreator.SKIN_TONES },
            { kind: 'donor', part: 'top', label: 'TOP', donors: this.donors },
            { kind: 'color', slot: 'top', palette: CharacterCreator.OUTFIT_COLORS, of: 'top' },
            { kind: 'donor', part: 'legs', label: 'LEGS', donors: this.donors },
            { kind: 'color', slot: 'legs', palette: CharacterCreator.OUTFIT_COLORS, of: 'legs' },
            // the RANDOM button is the last row, so the keyboard reaches it
            // with the same keys as everything else (no key of its own)
            { kind: 'random' },
        ];

        this.rowLabels = [];
        this.donorValues = {};
        this.swatchRows = [];
        let y = py + 136;
        const firstRowObj = objs.length;
        this.rowDefs.forEach((row, rowIndex) => {
            if (row.kind === 'random') return; // drawn with the buttons below
            if (row.kind === 'donor') {
                this.rowLabels.push(text(px + 250, y, row.label, '20px', { bold: true, originX: 0 }));
                const mk = (x, step) => {
                    const a = text(x, y, step < 0 ? '‹' : '›', '26px', { bold: true, color: '#aaaaaa' });
                    a.setInteractive({ useHandCursor: true });
                    a.on('pointerdown', () => {
                        if (this.castMatch()) return;
                        this.selectedRow = rowIndex;
                        this.cycle(step);
                    });
                };
                mk(px + 440, -1);
                mk(px + 662, 1);
                this.donorValues[row.part] = text(px + 551, y, '', '20px', { bold: true });
                y += 34;
            } else {
                if (row.label) {
                    this.rowLabels.push(text(px + 250, y, row.label, '20px', { bold: true, originX: 0 }));
                    y += 30;
                } else {
                    // colour strip belonging to the donor row above it
                    this.rowLabels.push(this.rowLabels[this.rowLabels.length - 1]);
                }
                const swatches = [];
                const options = [null, ...row.palette];
                options.forEach((hex, i) => {
                    const sx = px + 262 + i * 31;
                    const r = scene.add.rectangle(sx, y, 22, 22, 0x000000);
                    r.setScrollFactor(0);
                    r.setDepth(2002);
                    r.setInteractive({ useHandCursor: true });
                    r.on('pointerdown', () => {
                        if (this.castMatch()) return;
                        this.selectedRow = rowIndex;
                        this.data.colors[row.slot] = hex;
                        this.paint();
                    });
                    objs.push(r);
                    swatches.push({ rect: r, hex });
                });
                this.swatchRows[rowIndex] = swatches;
                y += row.label ? 40 : 46;
            }
        });

        // everything a name match locks: the part/colour rows (+ RANDOM below)
        this.lockable = objs.slice(firstRowObj);

        // buttons
        const btn = (x, label, cb) => {
            const b = scene.add.rectangle(x, py + ph - 66, 190, 44, 0x2b2b2b);
            b.setStrokeStyle(2, 0x666666);
            b.setScrollFactor(0);
            b.setDepth(2002);
            b.setInteractive({ useHandCursor: true });
            b.on('pointerdown', cb);
            objs.push(b);
            return [b, text(x, py + ph - 66, label, '20px', { bold: true })];
        };
        const random = btn(px + 360, '‹ RANDOM ›', () => {
            if (this.castMatch()) return;
            this.selectedRow = this.rowDefs.length - 1;
            this.randomise();
        });
        this.lockable.push(...random);
        [this.randomBox, this.randomLabel] = random;
        this.rowLabels.push(this.randomLabel); // its row label: yellow while selected
        btn(px + 570, 'START ▶', () => this.confirm());

        this.footer = text(W / 2, py + ph - 24, '', '14px', { color: '#888888' });

        this.paint();
    }

    /** Update everything that changes without a full re-render. */
    paint() {
        if (!this.visible) return;
        const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
        if (this.viewLabel) this.viewLabel.setText(this.views[this.view].toUpperCase());

        // named after one of us: the rows give way to that person
        const cast = this.castMatch();
        const justMatched = cast && cast !== this.paintedCast;
        this.paintedCast = cast;
        (this.lockable || []).forEach(o => o.setAlpha(cast ? 0.25 : 1));
        if (this.castHint) this.castHint.setText(cast ? `hey, it's ${cap(cast)}!` : '');
        if (this.footer) {
            const esc = CharacterCreator.mustCreate() ? '' : ' · ESC: cancel';
            this.footer.setText(Hints.text(this.scene, cast
                ? `play as ${cap(cast)} · ENTER: play${esc}`
                : `↑/↓ pick a row · ←/→ change it · ENTER: play${esc}`));
        }
        // a little hop on the match, so it lands even when the sprite barely
        // changes (the default composite is all-James)
        if (justMatched && this.preview) {
            this.scene.tweens.killTweensOf(this.preview);
            this.preview.setScale(2);
            this.scene.tweens.add({
                targets: this.preview, scale: { from: 2.6, to: 2 }, duration: 260, ease: 'Back.easeOut',
            });
        }

        for (const part of ['hair', 'top', 'legs', 'beard']) {
            const v = this.donorValues[part];
            if (v) v.setText(this.data.parts[part] ? cap(this.data.parts[part]) : 'None');
        }

        // donor + colour rows of one section share a label object — highlight
        // the label when EITHER of its rows is selected
        const selectedLabel = cast ? null : this.rowLabels[this.selectedRow];
        this.rowLabels.forEach(l => l.setFill(l === selectedLabel ? '#ffff00' : '#ffffff'));
        if (this.randomBox) {
            const on = selectedLabel === this.randomLabel;
            this.randomBox.setStrokeStyle(on ? 3 : 2, on ? 0xffff00 : 0x666666);
        }

        this.rowDefs.forEach((row, i) => {
            if (row.kind !== 'color') return;
            const chosen = this.data.colors[row.slot] || null;
            // the leading "original" swatch previews the relevant donor's colour
            const donorOf = row.of === 'beard' ? (this.data.parts.beard || CharacterCreator.BEARDS[0])
                : row.of ? this.data.parts[row.of] : null;
            const def = donorOf ? CharacterCreator.DONORS[donorOf] : null;
            const original = row.slot === 'skin' ? '#f6c39a'
                : def ? (row.slot === 'legs'
                    ? (def.legs[0] || def.top[0])
                    : def[row.slot === 'beard' ? 'hair' : row.slot][0])
                : '#f6c39a';
            this.swatchRows[i].forEach((s, j) => {
                s.rect.setFillStyle(parseInt((s.hex || original).slice(1), 16));
                const selected = s.hex === chosen;
                s.rect.setStrokeStyle(selected ? 3 : 1, selected ? 0xffff00 : 0x666666);
            });
        });
        this.paintPreview();
    }

    /** Rebuild the preview texture for the current selection + view. */
    paintPreview() {
        const scene = this.scene;
        const view = this.views[this.view];
        // side sheets idle on frame 1 (feet together); front/back on frame 0
        const frame = view === 'side' ? 1 : 0;
        // a name match previews that cast member's own sprite, untouched
        const cast = this.castMatch();
        const castKey = cast ? `${cast}_${view}_frame_${frame}` : null;
        let key = null;
        if (castKey && scene.textures.exists(castKey)) {
            this.preview.setTexture(castKey);
        } else {
            const canvas = CharacterCreator.composeFrame(scene, this.data, view, frame);
            if (!canvas) return;
            key = `__creator_preview_${this.previewCounter++}`;
            scene.textures.addCanvas(key, canvas);
            this.preview.setTexture(key);
        }
        if (this.previewKey && scene.textures.exists(this.previewKey)) {
            scene.textures.remove(this.previewKey);
        }
        this.previewKey = key;
    }

    // ------------------------------------------------------- DOM name input

    createNameInput() {
        const el = document.createElement('input');
        el.type = 'text';
        el.maxLength = 12;
        el.placeholder = 'your name…';
        el.value = this.data.name || '';
        el.autocomplete = 'off';
        el.style.cssText = [
            'position:fixed', 'z-index:1000', 'box-sizing:border-box',
            'background:#000', 'color:#fff', 'border:2px solid #666',
            'text-align:center', "font-family:'PixelOperatorMono',monospace",
            'outline:none',
        ].join(';');
        el.addEventListener('input', () => {
            this.data.name = el.value;
            this.eggArmed = true;
            // repaint only when the name starts/stops matching a cast member
            if (this.castMatch() !== this.paintedCast) this.paint();
        });
        // keep typed keys (arrows, WASD, space, enter…) away from Phaser
        el.addEventListener('keydown', (e) => {
            e.stopPropagation();
            if (e.key === 'Enter' || e.key === 'Escape') el.blur();
        });
        el.addEventListener('focus', () => {
            const kb = this.scene.input.keyboard;
            if (kb.disableGlobalCapture) kb.disableGlobalCapture();
        });
        el.addEventListener('blur', () => {
            const kb = this.scene.input.keyboard;
            if (kb.enableGlobalCapture) kb.enableGlobalCapture();
        });
        document.body.appendChild(el);
        this.nameInput = el;
        window.addEventListener('resize', this.onResize);
        this.scene.events.on('uiscalechange', this.onResize);
        // the touch controls coming or going can move the canvas with no resize and no zoom change
        this.scene.events.on('inputmodechange', this.onResize);
        this.positionNameInput();
    }

    /** Map panel game-coords onto the (scaled, centered) canvas. */
    positionNameInput() {
        if (!this.nameInput) return;
        const canvas = this.scene.game.canvas;
        if (!canvas) return;
        const rect = canvas.getBoundingClientRect();
        const sx = rect.width / this.scene.game.config.width;
        const sy = rect.height / this.scene.game.config.height;
        // where the panel was drawn: the view may have changed width since (a phone turned)
        const { px, py } = this.drawn || this.layout();
        // the panel may be magnified on small viewports (see UIScale)
        const ui = this.scene.uiScale, zoom = ui ? ui.zoom : 1;
        const at = ui ? ui.project(px + 340, py + 68) : { x: px + 340, y: py + 68 };
        const gw = 330 * zoom, gh = 40 * zoom;
        const st = this.nameInput.style;
        st.left = (rect.left + at.x * sx) + 'px';
        st.top = (rect.top + at.y * sy) + 'px';
        st.width = (gw * sx) + 'px';
        st.height = (gh * sy) + 'px';
        st.fontSize = (20 * zoom * sy) + 'px';
    }
}

if (typeof window !== 'undefined') window.CharacterCreator = CharacterCreator;
