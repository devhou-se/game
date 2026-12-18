# Voiced dialogue, music and the audio settings

Spoken NPC lines (`src/Voice.js` and the `tools/post_voice.py` pipeline step), the background music
(`src/Music.js`), and the two volume levels both follow (`src/AudioSettings.js`).

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

### Voiced Dialogue (text-to-speech)

NPC dialogue can be read aloud. A resolved NPC state carrying `"voice": <voiceId>` (passed through
`syncNpcPresence` → `NPCManager.spawnNPC` exactly like `"photo"`) has one clip per dialogue line at
`assets/voice/<voiceId>/<lineIndex>.mp3` (0-based index into that state's `dialogue`).

- **Client** (`src/Voice.js`, `scene.voice`): `DialogueManager.updateText()` calls `voice.playLine()` as each
  line is shown (which stops the previous line's clip) and `close()` calls `voice.stop()`. Clips are NOT
  preloaded — the source is set at dialogue time on ONE shared `HTMLAudioElement`, which is created and
  unlocked (10 ms of silence played inside the first key press / tap, capture-phase listeners removed once
  it succeeds) because `playLine()` runs from Phaser's update loop and iOS Safari only lets a
  gesture-played element start from there (the unlock is untested on a real iOS device). An NPC without `voice`, a clip
  that fails to load/decode, or a rejected `play()` is a silent no-op (the only trace of a 404 is the
  browser's own network log line, which is why the pipeline never records a partial clip set).
- **Volume**: the clips play at the `sfx` level of `scene.audioSettings` (the menu's Voice/SFX slider; see
  The audio settings below): nothing plays at 0, and a change of level sets the playing clip's volume. On iOS
  an element's `volume` cannot be set, so there the slider only mutes at 0; routing the element through a Web
  Audio gain node can wait until clips exist.
- **State merging**: clips belong to the exact lines they were generated from, so in `resolveNpc` a state
  that sets `dialogue` without naming `voice` clears the inherited voice (and `tools/npc_state.py --dialogue`
  drops a state's `voice`).
- **Pipeline** (`tools/post_voice.py`, called by `tools/blog_to_npc.py` after the photo import): with
  `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_<NPC>` (e.g. `ELEVENLABS_VOICE_BAILEY`, `_DAMIAN`, `_DYLAN`,
  `_JULIA`, `_KHOI`, `_SAM`, `_XANDER` — the name is derived from the NPC name, so a new author needs no code
  change, only the secret AND a line passing it in the `env:` of www-jp's `game-npc-pipeline.yaml` /
  `game-npc-backfill.yaml`, which list each one by hand) set, each dialogue line is POSTed to the ElevenLabs text-to-speech REST API (stdlib `urllib`)
  and the dated state gets `"voice": "<npc>-<date>-<hash>"`. Optional: `ELEVENLABS_VOICE_<NPC>_DRUNK` (used
  when the LLM's new `drunk` boolean says the post reads as drunk; the state then also carries
  `"drunk": true`) and `ELEVENLABS_MODEL` (default `eleven_multilingual_v2`). Best-effort like photos:
  unconfigured or failing, it logs one `voice: ... — skipped` line and the placement lands with
  `"voice": null`. A clip set is all-or-nothing, and an unchanged re-run reuses the clips on disk.
  After every config write `prune_voices()` deletes clip directories no state references any more, so the
  pipeline workflow must commit `gamev2/assets/voice` (additions and deletions, e.g. `git add -A`) together
  with `config.json` — a recorded `voice` whose clips were not deployed 404s on every line.
  `prune_photos()` (`tools/post_photos.py`) does the same for `assets/photos/<id>.png` prints no state names
  any more (a later same-day post's photo won, the NPC left the room, `--reset`; it also runs when a run
  places nothing, for a post that failed after its photo was imported), so `gamev2/assets/photos`
  must be committed the same way; `test_blog_to_npc.py` fails on an orphaned or missing print.
- **Backfill**: `python3 tools/blog_to_npc.py --voice-backfill [--dry-run]` voices existing dated states
  that have dialogue but no voice (no LLM call, no placement). `--dry-run` prints the line/character
  totals ElevenLabs would bill for.
- **Not live yet**: no API key or cloned voice ids exist, so no state has a `voice` and the game is silent.

### The audio settings (#579)

`src/AudioSettings.js` (`scene.audioSettings`) holds two levels, whole numbers 0-10 where 0 is off: `music`
(default 5: the tracks are mastered loud) and `sfx` (default 10: the voice clips now, sound effects when there
are some). They are saved per device as localStorage `gamev2_audio`, `{"v":1,"music":5,"sfx":10}`; anything
unreadable is the default. They are not a synced part of the online save: volume belongs to the device. The
old `Voices: ON/OFF` row's key, `gamev2_voice_muted`, is read once (`'1'` starts `sfx` at 0) and removed on the
first save.

`level(channel)`, `set(channel, n)`, `step(channel, dir)`, `toggle(channel)` (to 0, or back to the level it had
before 0 this session, else the default) and `onChange(fn)`; `AudioSettings.gain(level)` is the factor a
channel's sounds are multiplied by, `(level / 10) ** 2` (5 is 0.25).

**In the ESC menu** the `Music` and `Voice/SFX` rows (`MenuManager.sliderRow`) each draw ten segments to the
right of the label, lit up to the level (yellow on the selected row). On the selected row left / A lowers and
right / D raises the level one step (`MenuManager.adjust`, from `InputHandler.handleMenuInput`), SPACE / ENTER
toggles it to 0 and back, and the menu stays open; a tap or click on a segment sets that level (segment `i` is
level `i + 1`), and on the label toggles it. Other rows ignore left and right.

### Music (#579)

`src/Music.js` (`scene.music`, `update(delta)` every frame from `GameScene.update`) plays the Dev House Beats,
nine MP3s in `assets/music/` (160 kbit/s, 48 kHz, 10.4 MB together), through Phaser's Web Audio sound manager
(`scene.sound`): Phaser unlocks it on the first key, click or touch, its gain nodes give volume and fades on
iOS too, a decoded buffer loops without a gap, and it is suspended while the window has lost focus.

- **What plays.** A shuffled playlist (`Music.PLAYLIST`: Songs 1, 2, 4, 5, 6 and 7) everywhere; a short song
  repeats until it has run about `Music.MIN_SECONDS` (90 s), then crossfades into the next over
  `FADE.next`. A room matching a `Music.ROOMS` rule plays its track instead: Song 3 in every `Konbini*` room
  (the 7-Elevens and the Family Mart), so it is kept out of the playlist. A drink whose Shop item has a `music`
  field plays that track while its effect lasts (`discotek` for Zone Energy and Vodka Redbull, `drunk` for
  Highball, Nama Beer and Spritz; `shop-and-economy.md`), over a room's: it follows the effect chip, so another
  drink replaces it and a reload while the effect lasts plays it again. `Music.pick({ drink, room })` decides.
- **Fades** (`Music.FADE`, ms): into a drink's track 600, into or out of a room's 800, back from a drink's 2000.
  The playlist song an override replaced resumes where it paused.
- **Loading.** Nothing is fetched before the unlock or while the music level is 0, and nothing goes through
  Phaser's loader or `Assets` (the deploy build copies the files as they are; architecture.md). A track's
  compressed bytes are fetched once and kept for the session; it is decoded (`decodeAudioData`, into
  `scene.cache.audio`) only while it can be heard, because a decoded minute is about 23 MB: a song that an
  override replaces is destroyed and dropped from the cache, its place remembered, and decoded again from the
  kept bytes on the way back. At most two tracks are decoded, during a fade. The drinks in the bag and in an
  open shop list have their track's bytes fetched ahead (`warm`), so a drink's track starts at once. A fetch
  or decode that fails marks the track failed for the session: the playlist skips it.
- **Volume** is each voice's fade times `AudioSettings.gain(music level)` times the track's `gain` in
  `Music.TRACKS` (all 1; Song 4 measured 7 dB quieter than the rest). Music at 0 stops and frees everything;
  above 0 again it starts as at boot. A reload (Time Travel) locks audio again until the next key or tap.
- **To tune after a listen**: `Music.TRACKS` gains, `Music.PLAYLIST`, `Music.ROOMS`, `Music.FADE`,
  `Music.MIN_SECONDS` and `AudioSettings.DEFAULTS`. The files are served `no-cache` (`firebase.json`), so a track
  re-encoded under the same name is heard at once. MP3 frames pad both ends of a file, so a loop may have a
  seam of a few tens of ms; loop points from each file's `iTunSMPB` would remove it.
- **Checks**: `tools/tests/music.test.js` (the settings, the tables, the decisions, and `Music` against a
  stubbed sound manager and `fetch`); the browser regression's `music-play`, `music-menu` and `music-phone-tap`.
  Every other browser profile opens with the music at 0 (`tools/browser/browser.js`).
