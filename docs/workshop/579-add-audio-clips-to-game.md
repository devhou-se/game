# Design: music in the game (#579)

Paths are under `gamev2/` unless they start with `docs/workshop/`, `online/` or `firebase.json`. Read from the
code at `4a235759`; the tracks were decoded and measured, and the playback and the menu rows were tried, in the
harness's headless Chrome (nothing of that is committed). Mock-ups: `/work/media/579-design-menu-sliders-*.png`.

## Context

The game is silent: `src/Voice.js` can play a clip per dialogue line, but no NPC has clips yet, and its
`Voices: ON/OFF` menu row is the only audio setting. The owner supplied nine tracks and asked that songs always
play in the background, that `discotek` plays after a Zone Energy or a Vodka Redbull and `drunk` after drinking,
for as long as the effect lasts and then fading back, that Song 3 ("konbini vibes") is used somewhere fitting,
and that the menu gets volume/mute for music and for effects/speech in place of the Voices row.

The tracks are `Dev House Beats.zip` on `origin/audio` (commit `233b0a3f`, blob `e1c6364b`), MP3, 160 kbit/s,
48 kHz stereo, 10.4 MB together. Measured:

| In the zip | Ships as `assets/music/` | Bytes | Length | Notes |
|---|---|---|---|---|
| `Discotek.mp3` | `discotek.mp3` | 1186816 | 59.1 s | 128 bpm, loops |
| `Drunk.mp3` | `drunk.mp3` | 354496 | 17.5 s | loops |
| `Song 1.mp3` | `song-1.mp3` | 2026336 | 101.1 s | last second decays |
| `Song 2.mp3` | `song-2.mp3` | 828256 | 41.2 s | loops |
| `Song 3.mp3` | `song-3.mp3` | 1329376 | 66.3 s | loops; the konbini's |
| `Song 4.mp3` | `song-4.mp3` | 457216 | 22.7 s | 7 dB quieter than the rest, last second decays |
| `Song 5.mp3` | `song-5.mp3` | 1285216 | 64.1 s | loops |
| `Song 6.mp3` | `song-6.mp3` | 595936 | 29.6 s | loops |
| `Song 7.mp3` | `song-7.mp3` | 2385376 | 119.1 s | loops |

All but Song 4 sit at -14 to -16 dB RMS with peaks at full scale: loud masters, so the default music level is low.

Outcome: after the first key or tap, a shuffled playlist of the songs plays everywhere; a konbini plays Song 3;
a drink with a track plays it while its effect lasts, and the music that was on fades back. The menu has a
`Music` and a `Voice/SFX` slider. Nothing is downloaded at boot, or at all while music is at 0.

## Approach

**Playback is Phaser's Web Audio sound manager** (`scene.sound`, Phaser 4.2.0), not `<audio>` elements as `Voice`
uses. Reasons: one unlock that Phaser already does on the first key, click or touch (checked: a key and a d-pad
tap both take `sound.locked` to false and the context to `running`); gain nodes, so volume and fades work on iOS
(where `HTMLAudioElement.volume` is read-only); a decoded buffer loops without the gap an `<audio loop>` leaves;
and `pauseOnBlur` already suspends the context when the window loses focus. Tried in the harness's Chrome:
`fetch` + `context.decodeAudioData` + `scene.cache.audio.add(key, buffer)` + `scene.sound.add(key, { loop: true })`,
then `play`, `pause`, `resume`, `setVolume`, the `looped` event, `destroy` and `cache.audio.remove(key)` all behave.

**Tracks are loose files fetched when first needed**, never through Phaser's loader or `Assets`: `build_dist.js`
copies `gamev2/` whole into `dist/`, so they are published as they are (as the voice clips would be), and the
build's recording loader never sees them. The online build is that build, so it has them too.

**One settings object, two channels.** `AudioSettings` holds a level 0-10 for `music` and for `sfx` (voice clips
now, sound effects when there are some), saved per device. `Voice` and `Music` read it; the menu writes it.

### `src/AudioSettings.js` (new; no Phaser, no DOM beyond `localStorage`)

- Saved as `gamev2_audio`: `{"v":1,"music":5,"sfx":10}`. Defaults `music: 5`, `sfx: 10`. Anything unreadable is the
  default; levels are clamped to whole numbers 0-10. With no `gamev2_audio` saved, a legacy
  `gamev2_voice_muted === '1'` starts `sfx` at 0. Saving writes `gamev2_audio` and removes `gamev2_voice_muted`.
  It is not a synced part in `online/web/Online.js`: volume belongs to the device.
- `level(channel)`, `set(channel, n)`, `step(channel, dir)` (one level, clamped), `toggle(channel)` (to 0, or back to
  the level it had before 0 this session, else the default), `onChange(fn)` with `fn(channel, level)`.
- `static gain(level)`: `(level / 10) ** 2`, the factor a channel's sounds are multiplied by (5 is 0.25).
- The parsing, clamping, stepping and toggling are static pure functions so the unit tests reach them.

### `src/Music.js` (new; `scene.music = new Music(scene, settings)`)

Tables, all static:

- `Music.TRACKS`: key to `{ file, gain }`, the nine rows above (`'song-1': { file: 'assets/music/song-1.mp3', gain: 1 }`,
  ...). `gain` (all 1 for now) is the per-track trim for the owner's listen: Song 4 is the one expected to need it.
- `Music.PLAYLIST = ['song-1', 'song-2', 'song-4', 'song-5', 'song-6', 'song-7']`: Song 3 is kept for the konbini
  so the shop has its own sound.
- `Music.ROOMS = [{ match: /^Konbini/, track: 'song-3' }]`: tested against `roomManager.currentRoom`. That is the
  fifteen `Konbini<Host>_<x>_<y>` interiors (the 7-Elevens and Osaka's Family Mart). Don Quijote, the station
  kiosks and every other shop keep the playlist. No room data changes.
- `Music.FADE = { effect: 600, room: 800, back: 2000, next: 2000 }` (ms) and `Music.MIN_SECONDS = 90`.

Pure static decisions (unit-tested):

- `Music.pick({ drink, room })`: the override track, or `null` for the playlist. `drink` (the `music` of the item
  behind the active drink effect) wins, then the first `ROOMS` rule that matches `room`.
- `Music.plays(duration)`: `Math.max(1, Math.round(MIN_SECONDS / duration))`, how many times a playlist song runs
  before the next (Song 4 four times, Song 6 three, Song 2 twice, the long ones once: about nine minutes a cycle).
- `Music.order(playlist, last, rand)`: a shuffled copy whose first song is not `last`; the playlist is consumed
  from it and reshuffled when empty.
- `Music.faded(volume, target, deltaMs, fadeMs)`: one frame of a linear fade, clamped at `target`.

Behaviour (`update(delta)`, called every frame from `GameScene.update`; fades are stepped here, not with scene tweens):

1. Nothing happens, and nothing is fetched, while `scene.sound.locked`, while there is no `scene.sound.context`, or
   while the music level is 0. Going to 0 stops and frees every voice; coming back starts again as at boot.
2. Each frame the wanted track is `Music.pick(...)` from `shop.activeEffects()` (the `drink` slot's item, through
   `shop.itemById(fx.id).music`) and the current room; `null` means the playlist's current song.
3. A track is loaded on demand in two stages. **Bytes**: `fetch(file)` once, and the compressed `ArrayBuffer` kept in
   a `Map` for the session (at most the 10.4 MB of all nine; `decodeAudioData` detaches the buffer it is given, so it
   is handed `bytes.slice(0)`). **Decoded**: `decodeAudioData(copy)`, `cache.audio.add`, only for a track that is
   about to be heard. While it loads, what is playing carries on; when it is ready it starts only if it is still wanted. A failed fetch or decode marks the track
   failed for the session (never retried each frame, nothing thrown): the playlist skips it, an override that
   failed leaves the music as it is.
4. **To an override** (a drink's track or a room's): the override starts from 0:00, looping, and fades in
   (`FADE.effect` or `FADE.room`) while what was playing fades out over the same time. The playlist song is then
   stopped and freed, and its key and position (`sound.seek`) remembered; an override that is replaced is stopped
   and freed.
5. **Back from an override**: it fades out and is freed; the next wanted track fades in over `FADE.back` after an
   effect, `FADE.room` after a room. The playlist song resumes where it was paused. An effect that ends inside a
   konbini goes to Song 3, and a drink inside a konbini plays over Song 3. The remembered playlist song is decoded
   again from the kept bytes (no network) as soon as the override starts fading out, and plays from its remembered
   position (`play({ seek })`) when ready, fading in; a decode of a couple of MB takes well under the 2 s fade.
6. **Playlist**: a song loops `plays(duration)` times. When its last pass begins the next song is loaded; over the
   last `FADE.next` of that pass the two crossfade (if the next is not ready, the song loops on until it is).
7. Every voice's volume is its fade (0-1) times `AudioSettings.gain(music level)`, set with `sound.setVolume`, so the
   slider is heard at once. The manager's own `sound.volume` is left at 1.
8. Freed means `sound.destroy()` and `cache.audio.remove(key)`: a decoded minute of 48 kHz stereo float is about
   23 MB (Song 7 alone is about 46 MB), so only what is audible stays decoded: at most two tracks, during a fade or
   crossfade (worst case about 70 MB, Song 7 into Song 1), and the compressed bytes besides.
9. `warm(key)`: fetch the file into the bytes `Map` (stage one of step 3), without decoding. Called, when music is on and
   unlocked, for each `music` of an item in the inventory and when a shop list that sells one opens: the two
   effect tracks are heard for only 20-90 s, so they should start at once.
10. `state()`: `{ track, wanted, loading, level, voices: [{ key, volume, playing, paused }] }` for the regression
    and for debugging.

### Drinks (`src/Shop.js`)

A new optional item field `music: <track key>` in `Shop.DEFAULT_ITEMS`: `'discotek'` on `zone-energy` and
`vodka-redbull`; `'drunk'` on `highball`, `nama-beer` and `spritz` (the alcohol; tea, coffee, ramune and the tonic
have none: green tea is the drink that "settles a wobbly drink"). Nothing else in `Shop` changes but the two
`warm` calls: `Music` reads the active drink effect, so the track follows the effect chip exactly: replaced when
another drink replaces the effect, back on after a reload while the effect is still running, over when it expires.

### Voice (`src/Voice.js`)

`new Voice(settings)`. `playLine` plays nothing when the `sfx` level is 0 and otherwise sets
`audio.volume = AudioSettings.gain(level)`; a change of level sets the playing clip's volume, and 0 stops it.
`muted`, `setMuted`, `toggleMuted`, `onMuteChange`, `isMuted` and `Voice.STORE_KEY` go (the menu row was their only
caller). On iOS an element's volume cannot be set, so there the slider only mutes at 0; no clip exists yet, and
routing the element through a gain node can wait until one does.

### Menu (`src/MenuManager.js`, `src/systems/InputHandler.js`)

The `Voices` row is replaced by two rows, `{ text: 'Music', label: () => 'Music', slider: 'music', keepOpen: true,
action: () => settings.toggle('music') }` and the same for `'Voice/SFX'` / `'sfx'`. Both `label` and `action` are
needed: `activate()` calls `label()` on every `keepOpen` row after its action, and would throw without one. The
`options.push` in `create()` copies `slider` too (it copies only known fields now), and the segments hang off that
option (thirteen rows at most; the 13-row menu was tried at 667x375 and fits,
`UIScale` shrinks it). They have `text`, so `MenuManager.rows` / `forOnline` treat them as any row.

- Drawn as the label, right-aligned, and ten segments to its right (10x24 px, 14 px apart; lit white, or yellow
  on the selected row, unlit `#555555`), the two bars in one column and the wider row centred in the panel. Each
  segment is its own game object at the rows' depth with `setScrollFactor(0)`, shown, hidden and destroyed with
  the rows (`show`, `hide`, `rebuild`).
- Keys: on a slider row a fresh press of left / A lowers and right / D raises one level (`MenuManager.adjust(dir)`
  from `handleMenuInput`, with its own `lastKeyState.left` / `.right`, as up and down have); SPACE / ENTER toggles
  between 0 and the last level. The menu stays open (`keepOpen`). On other rows left and right do nothing, as now.
  The touch d-pad sends the same keys.
- Pointer: a press on a segment sets that level (segment `i` is level `i + 1`; give each a hit area as tall as the
  row pitch and as wide as the 14 px step); a press on the label toggles like SPACE.

### Wiring

- `src/GameScene.js`: `this.audioSettings = new AudioSettings(); this.voice = new Voice(this.audioSettings);`, and
  `this.music = new Music(this, this.audioSettings)` once `this.shop` exists; `update()` calls
  `this.music.update(this.game.loop.delta)`.
- `index.html`: `src/AudioSettings.js` before `src/Voice.js`, `src/Music.js` after `src/Shop.js`, inside the
  `build:scripts` marks.
- `firebase.json` and `online/firebase.json` (a test holds their `headers` equal): a rule
  `{ "source": "**/*.mp3", "headers": [{ "key": "Cache-Control", "value": "no-cache" }] }`, as the PNGs have.
  Without it Firebase's one-hour default applies; with it a returning browser revalidates and gets a `304`, not
  the song again, and a track re-encoded after the owner's listen is heard at once under the same name. It
  covers the voice clips too.

## Files

| File | Change |
|---|---|
| `assets/music/*.mp3` | new: the nine tracks, byte for byte from the zip (`git show "origin/audio:Dev House Beats.zip"`, or `git cat-file -p e1c6364b`; the image has no `unzip`, use Python's `zipfile`). Not re-encoded: no encoder in the image |
| `src/AudioSettings.js`, `src/Music.js` | new |
| `src/Voice.js`, `src/MenuManager.js`, `src/systems/InputHandler.js`, `src/Shop.js`, `src/GameScene.js`, `index.html` | as above |
| `firebase.json`, `online/firebase.json` | the cache rule |
| `tools/test_game.js` | `AudioSettings.js`, `Voice.js`, `Music.js` in the list of sources it loads |
| `tools/tests/music.test.js` | new (below) |
| `tools/tests/journey.test.js`, `tools/tests/online.test.js`, `tools/tests/hosting.test.js` | the menu's rows; the cache rule |
| `tools/browser/browser.js`, `tools/browser/regress.js`, `tools/browser/README.md` | below |
| `docs/voice.md`, `CLAUDE.md` (the index row for `voice.md`), `docs/architecture.md`, `docs/shop-and-economy.md`, `docs/hud-input-touch.md` | Music and the audio settings as sections of `voice.md` (its mute paragraph rewritten); the two new files in the file list and "Loading and the deploy build" (music is loose files, fetched on demand); the item field `music`; left / right on a slider row |

No `config.json`, map or generator change. The new save key is `gamev2_audio`; `gamev2_voice_muted` is read once
and removed.

## Tests

Unit (`node tools/test_game.js music menu hosting`, then the whole suite once):

- `AudioSettings`: defaults; a saved blob is clamped; rubbish is the default; the legacy mute starts `sfx` at 0 and
  is removed on save; `step` stops at 0 and 10; `toggle` returns to the level before; `gain(0) === 0`,
  `gain(10) === 1`, rising between.
- `Music.pick`: drink over room over `null`; `ROOMS` matches exactly the shipped config's `Konbini*` rooms.
- The tables: every `TRACKS` file is in `assets/music/` and every file there is in `TRACKS`; the playlist's keys
  are tracks and leave out `song-3`, `discotek` and `drunk`; every item `music` is a track; `zone-energy` and
  `vodka-redbull` are `discotek`, `highball`, `nama-beer` and `spritz` are `drunk`, and no other item has one.
- `Music.plays`, `Music.order` (never starts on `last`, holds each song once), `Music.faded`.
- `Voice.playLine` returns `null` at `sfx` 0 (stub `Audio`).
- The menu has `Music` and `Voice/SFX` where `Voices` was, offline, online and in the prologue.
- Both hosting files give `/assets/music/song-1.mp3` (and `/assets/voice/x/0.mp3`) `no-cache`.
- `Music` with stubbed `fetch` / `decodeAudioData` (if the sound side is reachable without Phaser; else in the
  browser check): a track is fetched once however often it is wanted, and is decoded again from the kept bytes
  after it was freed.

Browser (`node tools/browser/regress.js music menu`, then the whole suite once):

- `browser.js` `open()`: every profile, fresh ones too, gets `gamev2_audio` with `music: 0` unless `opts.music`, so
  no other check downloads or decodes a track (the comment says why). Update what the harness's unit tests
  say about the default storage.
- New check `music` on a profile opened with `{ music: true }`: before a key, no voice and no `.mp3` request;
  after one, `music.state().track` is a playlist song, playing, volume above 0; placed in a konbini it becomes
  `song-3` and outside again the same playlist song with its place kept; `shop.use('zone-energy')` (item put in
  the bag) gives `discotek`, and with the effect's `until` set to now the playlist song is back; `highball` gives
  `drunk`. Then the menu with real keys: on `Music`, left lowers the level by one (the saved blob and the voice's
  volume follow), ENTER takes it to 0 (no voices left) and back; the bars are inside the window. On the 844x390
  phone a tap on a segment sets that level. An `AnalyserNode` on `sound.masterVolumeNode` reads signal while a
  song plays and none at 0. No console error.
- `prologue-menu-phone` expects 13 rows (strictly, `regress.js` about line 3320, now 12), the settled-player menu
  check 12 (about line 3411, now 11), and the README's "twelve rows" becomes thirteen.
- The `music` check also: back from a drink, the playlist song resumes within a second of where it was paused
  (its `seek` before and after), and the page made one request per track however often it was wanted.
- Build the deploy once (`node tools/build_dist.js`, `serve.js start --dist`) and run the `music` check against it:
  the tracks are served from `dist/assets/music/`.

Then the other four checks, and play it on desktop and at a phone size with screenshots of the menu.

## Risks and open points

- **Nobody in the pipeline can hear it.** Levels, fades, the default of 5, which songs are in the playlist and
  the loudness of Song 4 are from measurement, not listening. They are all in the tables at the top of `Music.js`
  and `AudioSettings.js` for the owner to tune after a listen.
- **Loop seam**: MP3 frames pad both ends, so a loop has a seam of a few tens of ms. If it is heard, give
  `Music.TRACKS` loop points from each file's `iTunSMPB` numbers; not built now.
- **Memory on small phones**: decoded PCM, see step 8 (at most two tracks decoded). If it is still a problem, re-encode the tracks mono or at a
  lower rate (needs an encoder the image lacks).
- **A reload locks audio again** (Time Travel reloads the page): music restarts with the next key or tap. The
  iPhone's silent switch mutes Web Audio.
- **10.4 MB more in the repository and in each deploy**, none of it loaded at boot. The owner put the tracks in
  the public repository; they are published with the game as they are.
- Decisions taken where the ticket left room, each one line to change: `drunk` is for the alcoholic drinks, not
  every drink; the nomikai showdown starts no track; Song 3 is every konbini and nowhere else; the second
  slider is labelled `Voice/SFX`.

## Review

Design review against the code at `8b00ae49` (Phaser 4.2.0's source read for the sound manager; nothing built).
Confirmed as the design says: the game is one scene (`src/game.js`), so `scene.sound` is the game's only sound
manager; `GameScene.update` has no early return, so `music.update` runs every frame; the fifteen `Konbini*` rooms
are the only konbini (no other room has a konbini `shopMenu`); `config.json` has no `shop.items`, so the `music`
field on `Shop.DEFAULT_ITEMS` is what the game uses; `build_dist.js` copies `gamev2/` whole; Phaser's
`WebAudioSoundManager` unlocks on `keydown`, `touchstart`/`touchend` and `mousedown`/`mouseup` on `document.body`;
`WebAudioSound.play({ seek })` resumes from an offset; and `tools/tests/build.test.js` stops the build on a
`load.audio()` call, so loose files fetched by hand are the only way that fits the build.

1. **The slider rows as written would throw.** `MenuManager.activate()` calls `selectedOption.label()` after the
   action of every `keepOpen` row, and the rows were given `text` only; `create()` also copies only known fields
   into `this.options`, so `slider` would be lost. *Fix*: each slider row has `label`, `action` (toggle),
   `keepOpen` and `slider`, and `create()` copies `slider`. **Adopted** (Menu).
2. **A 30-day cache on the tracks fights the plan to tune them.** The Risks say levels are for the owner to adjust
   after a listen; a re-encoded `song-4.mp3` under the same name would be stale for a month, and "give it a new
   name" is a rule nothing enforces. *Fix*: `**/*.mp3` gets `no-cache`, as the PNGs do: a returning browser
   revalidates (`304`, a few hundred bytes) instead of downloading, and the voice clips are covered too.
   **Adopted** (Wiring, Tests).
3. **Keeping the paused playlist song decoded costs the most memory for the least gain.** Song 7 decoded is about
   46 MB at 48 kHz, and it sat paused under a drink's track and the crossfade back (the design's own worst case,
   about 100 MB, on a phone). *Fix*: keep each track's compressed bytes for the session (10.4 MB at most), decode
   only what is audible, free the paused song and remember its position, and decode it again from the bytes on the
   way back, playing from that position. This also makes `warm()` independent of the HTTP cache. **Adopted**
   (Behaviour 3, 4, 5, 8, 9).
4. **Song 4 is 7 dB quieter and there was nowhere to trim it.** *Fix*: `TRACKS` rows carry a `gain` (all 1 now),
   multiplied into the voice's volume, so the owner's listen ends in a one-number change. **Adopted**.
5. **The regression's other menu checks count rows.** `regress.js` expects 12 rows in the prologue (about line
   3320) and 11 for a settled player (about line 3411); both grow by one, not only `prologue-menu-phone`. *Fix*:
   named in Tests. **Adopted**.
6. **No test that a track is fetched only once.** The on-demand loader is the part most likely to refetch every
   frame or after a free. *Fix*: the browser `music` check counts requests per track, and a unit test with stubbed
   `fetch` / decode where reachable. **Adopted**.
7. **`pauseOnBlur` stops music whenever the window loses focus**, not only when the tab is hidden (a click into
   another window on a desktop silences it; Phaser's default). *Fix considered*: `audio: { pauseOnBlur: false }`
   in `src/game.js`. **Not adopted**: Phaser also resumes the context on focus, a game that goes quiet when you
   look away is the common behaviour, and the game loop itself sleeps when hidden; noted here in case the owner
   wants music behind other windows.
8. **Streaming through `<audio>` + `createMediaElementSource` instead of decoded buffers** would use almost no
   memory and give iOS volume to the voice clips too. **Not adopted**: an element loop leaves an audible gap, the
   design's buffer route was tried in the browser and this one was not, and with (3) memory is bounded at two
   tracks.
9. **A `steady` food (edamame, a rice burger) cancels the wobble but not the `drunk` track.** **Not adopted** as a
   change: the track follows the drink's effect chip, which is still shown, and the owner asked for it "after
   drinking"; one line in `Music.pick` if wanted.
10. **`Music.pick` reads the effect through `shop.activeEffects()`**, which also expires effects and queues the
    "wore off" toast. That already happens every frame from the HUD chip, so calling it again changes nothing.
    No change.

Decisions left as the design took them (Song 3 in konbini only, `drunk` for the alcohol, no track for the
nomikai showdown, music level 5 by default) are within what the owner left to the implementer; none needs the
owner before building.
