/**
 * GameScene - Main game scene managing the game world
 */
class GameScene extends Phaser.Scene {
    constructor() {
        super('GameScene');
    }

    preload() {
        // Drive the HTML loading screen (index.html) with real progress
        // (bootProgress: the deployed game's bar is mostly the images pack)
        const boot = window.GAME_BUILD ? { images: 0, queued: false } : null;
        let pack = boot;   // null once the boot is loading loose files
        const onProgress = () => { if (window.updateLoader) window.updateLoader(GameScene.bootProgress(this.load.progress, pack)); };
        this.load.on('progress', onProgress);

        // Load pixel fonts
        this.load.font('PressStart2P', 'fonts/PressStart2P-Regular.ttf');
        this.load.font('PixelOperatorMono', 'fonts/PixelOperatorMono.ttf');
        this.load.font('PixelOperatorMonoBold', 'fonts/PixelOperatorMono-Bold.ttf');
        // Japanese glyphs for all three (2 MB, so fetched after boot, not in this queue)
        this.load.once('complete', () => JapaneseFont.load(this.game));

        // The boot pass is over: the bar is done with (the photos load later
        // through this same loader), and so are the packs and their blob: URLs
        this.load.once('complete', () => {
            this.load.off('progress', onProgress);
            Assets.release();
            this.cache.json.remove('pack-data');
            this.cache.binary.remove('pack-images');
        });

        // Working on the game: every file is loaded as it is
        if (!boot) {
            this.queueAssets();
            return;
        }

        // The deployed game (tools/build_dist.js): the JSON and the images
        // come in two packs, and everything else is queued from them once
        // both are here (files added during a load join the same pass). If
        // a pack cannot be had, the loose files are on the site too.
        const build = window.GAME_BUILD, got = {};
        let started = false;
        const queue = (packed) => {
            if (started) return;
            started = true;
            if (!packed || !Assets.install(got.data, got.images)) pack = null;
            got.data = got.images = null;   // Assets and the caches hold them now
            this.queueAssets();
            // registered after queueAssets' own handler, so the sprites and maps are in the queue by now
            this.load.once('filecomplete-json-config', () => { boot.queued = true; });
        };
        const arrived = (name) => (key, type, data) => {
            got[name] = data;
            if (name === 'images') boot.images = 1;
            if (got.data && got.images) queue(true);
        };
        this.load.json('pack-data', build.data);
        this.load.binary('pack-images', build.images);
        this.load.once('filecomplete-json-pack-data', arrived('data'));
        this.load.once('filecomplete-binary-pack-images', arrived('images'));
        this.load.on('fileprogress', (file, fraction) => {
            if (file.key !== 'pack-images' || started) return;
            boot.images = fraction;
            onProgress();
        });
        this.load.on('loaderror', (file) => {
            if (file.key === 'pack-data' || file.key === 'pack-images') queue(false);
        });
    }

    /**
     * How full the loading bar is (0..1) when the loader's own progress is
     * `v`. Loading loose files (`pack` null) that is `v`, as it always was.
     * The deployed game spends most of the wait downloading the images
     * pack: its download fraction (`pack.images`) fills the first 70%, and
     * the loader's count of the files queued from the packs the rest. That
     * count means something only once they are all queued (`pack.queued`):
     * before that `v` is the share of the fonts and packs that are done.
     */
    static bootProgress(v, pack) {
        if (!pack) return v;
        return 0.7 * pack.images + (pack.queued ? 0.3 * v : 0);
    }

    /**
     * Queue everything the game boots with. Every path goes through Assets
     * (the parsed JSON or a blob: URL from the packs in the deployed game,
     * the file itself otherwise): tools/build_dist.js runs preload() with
     * a recording loader to decide what the packs hold, and fails on a load
     * that bypasses Assets.
     */
    queueAssets() {
        // Load default sprites
        this.load.image("background", Assets.url("assets/background-grid.png"));
        this.load.image("tile", Assets.url("assets/single-tile.png"));
        this.load.image("npc-tile", Assets.url("assets/npc-tile.png"));
        this.load.image("transporter", Assets.url("assets/transporter.png"));
        this.load.image("object-tile", Assets.url("assets/object-tile.png"));

        // Load config (cache-busted when it is the loose file)
        this.load.json("config", Assets.json("config.json"));

        // world-map.json: where each room sits in the world (tools/make_worldmap.py)
        // — the stitched city's offsets are re-checked against it and trains
        // run the way their destination lies. Its picture is the studio's.
        this.load.json('worldMap', Assets.json('assets/map/world-map.json'));
        // Map screen: Japan, and the projection that puts a town's `geo` on
        // it (tools/make_japan_map.py)
        this.load.json('japanMap', Assets.json('assets/map/japan.json'));
        this.load.image('japan-map', Assets.url('assets/map/japan.png', true));

        // Advertisement signage (issue #26): the generated ad pool that
        // RoomManager.placeSignage mounts on building walls — regenerate
        // with tools/generate_ads.py
        this.load.json('adsManifest', Assets.json('assets/ads/manifest.json'));
        this.load.once('filecomplete-json-adsManifest', (key, type, data) => {
            for (const ad of (data.ads || [])) this.load.image(ad.key, Assets.url(`assets/ads/${ad.file}`));
        });

        // Item icon art (issue #82): a PNG listed here replaces the icon
        // ItemIcons would otherwise draw — see assets/items/README.md
        this.load.json('itemIconManifest', Assets.json('assets/items/manifest.json'));
        this.load.once('filecomplete-json-itemIconManifest', (key, type, data) => {
            const ids = Array.isArray(data && data.icons) ? data.icons : [];
            for (const id of ids) {
                if (typeof id === 'string' && /^[\w-]+$/.test(id)) this.load.image(`item-${id}`, Assets.url(`assets/items/${id}.png`, true));
            }
        });

        // Hand-drawn character portraits (issue #9): only the names listed in
        // the manifest are requested, so a character without art never 404s.
        // Dialogue and the title screen use `portrait-<name>` when it exists
        // and fall back to the character's sprite — see assets/portraits/README.md
        this.load.json('portraitManifest', Assets.json('assets/portraits/manifest.json'));
        this.load.once('filecomplete-json-portraitManifest', (key, type, data) => {
            // tolerate a hand-edited manifest that isn't { "portraits": [names] }
            const names = Array.isArray(data && data.portraits) ? data.portraits : [];
            for (const name of names) {
                if (typeof name !== 'string' || !/^[\w-]+$/.test(name)) continue;
                // cache-busted: replaced art must not be served stale
                this.load.image(`portrait-${name}`, Assets.url(`assets/portraits/${name}.png`, true));
            }
        });

        // Dynamically load sprite frames for animations when config loads
        this.load.once('filecomplete-json-config', (key, type, data) => {
            // Maps are authored in Tiled: enqueue every room's .tmj (files added
            // during a load event join the same preload pass). ?maps=config skips
            // this and renders the rooms baked into config.json instead.
            if (new URLSearchParams(location.search).get('maps') !== 'config') {
                for (const roomKey of Object.keys(data.rooms || {})) {
                    this.load.json(`tiled-${roomKey}`, Assets.json(`tiled/${roomKey.toLowerCase()}.tmj`));
                }
            }

            const spriteMetadata = data.spriteMetadata || {};

            // Initialize sprite system early for asset loading
            const tempSpriteSystem = {
                scene: this,
                loadSpriteAssets: SpriteSystem.prototype.loadSpriteAssets
            };

            // Load each sprite's assets
            for (const [spriteKey, metadata] of Object.entries(spriteMetadata)) {
                tempSpriteSystem.loadSpriteAssets.call(tempSpriteSystem, spriteKey, metadata);
            }
        });
    }

    /**
     * Queue the blog-post photos: dated NPC states may carry "photo": <post id>
     * (written by tools/blog_to_npc.py alongside assets/photos/<id>.png);
     * the dialogue box hangs the photo in a frame next to the author.
     */
    queuePhotos(config) {
        const photoIds = new Set();
        for (const room of Object.values(config.rooms || {})) {
            for (const npc of room.npcs || []) {
                if (npc.photo) photoIds.add(npc.photo);
                for (const st of Object.values(npc.states || {})) {
                    if (st.photo) photoIds.add(st.photo);
                }
            }
        }
        for (const id of photoIds) {
            this.load.image(`photo-${id}`, Assets.url(`assets/photos/${id}.png`));
        }
    }

    /**
     * Load the photos once the game is up. They are a third of the image
     * bytes and are seen only in a dialogue, which shows no photo while its
     * texture is missing (DialogueManager), so they do not hold up the boot.
     * The deployed game has them in a pack of their own (a new post must
     * not change the sprite pack); without it, they are the loose files.
     */
    loadPhotos() {
        const build = window.GAME_BUILD;
        // the pack could not be had: the photos are the loose files
        const onError = (file) => { if (file.key === 'pack-photos') queue(null); };
        let queued = false;
        const queue = (buffer) => {
            if (queued) return;
            queued = true;
            Assets.installPhotos(buffer);
            this.queuePhotos(this.config);
        };
        this.load.once('complete', () => {
            this.load.off('loaderror', onError);
            Assets.release();
            this.cache.binary.remove('pack-photos');
        });
        if (build && build.photos && Assets.photos) {
            this.load.binary('pack-photos', build.photos);
            this.load.once('filecomplete-binary-pack-photos', (key, type, data) => queue(data));
            this.load.on('loaderror', onError);
        } else {
            this.queuePhotos(this.config);
        }
        this.load.start();
    }

    create() {
        try {
            // Load configuration (expand the v2 tile-palette format to the
            // runtime "x,y" -> tileKey shape before anything reads it)
            this.config = decodeConfig(this.cache.json.get('config'));
            setTripDates(this.config);   // content days + config.trips: the default game date, NPC scoping
            this.journey = new JourneyManager(this);   // the progression's save (#542, #564)

            // Rooms are authored in Tiled (tiled/*.tmj is the map source of truth).
            // TiledAdapter outputs the exact room shape RoomManager renders, so the
            // whole existing renderer + Y-sort + collision is reused unchanged.
            // config.json still owns game settings, NPCs, sprite metadata and
            // achievements, and is the map fallback (?maps=config, or any room
            // whose .tmj failed to load).
            for (const key of Object.keys(this.config.rooms)) {
                if (!this.cache.json.exists(`tiled-${key}`)) continue;
                const built = TiledAdapter.toRoom(this.cache.json.get(`tiled-${key}`));
                const r = this.config.rooms[key];
                r.layers = built.layers;
                if (built.transporters.length) r.transporters = built.transporters;
                if (built.worldWidth) r.worldWidth = built.worldWidth;
                if (built.worldHeight) r.worldHeight = built.worldHeight;
                if (built.boundary) r.boundary = built.boundary;
                console.log(`[tiled] room "${key}" loaded from tiled/${key.toLowerCase()}.tmj — ${built.layers.length} layers, ${built.transporters.length} transporters`);
            }

            // A saved character choice replaces the default player sprite
            // (must happen before SpriteSystem reads config.player)
            CharacterSelect.applySaved(this.config);
            CharacterCreator.applySaved(this.config);

            // Apply game settings from config
            this.GRID_SIZE = this.config.game.gridSize;
            this.WORLD_WIDTH = this.config.game.worldWidth;
            this.WORLD_HEIGHT = this.config.game.worldHeight;
            this.DEADZONE_CELLS = this.config.game.deadzoneCells;
            this.DEADZONE_SIZE = this.DEADZONE_CELLS * this.GRID_SIZE;
            this.MOVE_DURATION = this.config.game.moveDuration;
            this.objectTypes = this.config.objectTypes || {};

            // Initialize systems
            this.spriteSystem = new SpriteSystem(this);
            this.spriteSystem.initialize(this.config);
            // a saved custom character's recoloured frames must exist before
            // createAnimations builds the custom walk cycles from them
            CharacterCreator.buildSavedTextures(this);
            this.spriteSystem.createAnimations();

            this.roomManager = new RoomManager(this);
            this.collisionSystem = new CollisionSystem(this);
            this.occlusion = new Occlusion(this);   // scenery fades when someone is behind it
            this.seating = new Seating(this);       // the player on a chair, a sofa, in a bed
            this.slurp = new Slurp(this);           // a bowl of ramen eaten at the counter
            this.npcManager = new NPCManager(this);
            this.inputHandler = new InputHandler(this);
            this.achievementManager = new AchievementManager(this);

            // Credits state
            this.creditsVisible = false;
            this.creditsCloseCallback = null;
            this.achievementsVisible = false;
            this.achievementsCloseCallback = null;
            this.mapVisible = false;
            this.mapCloseCallback = null;

            // Calculate grid boundaries
            const minGridX = 0;
            const maxGridX = (this.WORLD_WIDTH / this.GRID_SIZE) - 1;
            const minGridY = 0;
            const maxGridY = (this.WORLD_HEIGHT / this.GRID_SIZE) - 1;

            // Set world bounds
            this.physics.world.setBounds(0, 0, this.WORLD_WIDTH, this.WORLD_HEIGHT);

            // Add background
            const bg = this.add.image(0, 0, 'background');
            bg.setOrigin(0, 0);
            bg.setDepth(DEPTH.BACKGROUND);

            // Calculate center coordinates
            const centerGridX = Math.floor(this.WORLD_WIDTH / this.GRID_SIZE / 2);
            const centerGridY = Math.floor(this.WORLD_HEIGHT / this.GRID_SIZE / 2);

            // Initialize rooms
            this.roomManager.initializeRooms(this.config, centerGridX, centerGridY, maxGridX, maxGridY);

            // Cities (issues #40/#41): the districts listed in config `cities`
            // are stitched into ONE continuous room (?stitch=0 keeps them
            // apart). Everything that names a district — the start position
            // here, NPC homes, door targets — goes through roomManager.resolve
            this.roomManager.setupCities(this.config, this.cache.json.get('worldMap'));
            this.achievementManager.computeReachable();

            // where the game date's trip starts a player (see startPosition:
            // beside the cast, new player or not): a district cell, like a
            // door target, so through resolve
            this.newPlayer = Intro.isNewPlayer();
            // ...unless the player has a saved place (SavedPlace, #559): put back where
            // they chose to be, they are never resettled (bootStart null). A Time Travel
            // hop skips it and starts beside the cast of the day picked.
            // With the progression on (#542, #564) only in a region open today (in the prologue: at home)
            const place = SavedPlace.skipped() ? null : SavedPlace.read();
            const saved = place && this.journey.placeOk(place.room)
                ? SavedPlace.resolve(place, this.config, (room, x, y) => this.findWalkableNear(room, x, y)) : null;
            this.bootStart = saved ? null : this.startPosition();
            const from = saved || this.bootStart;
            const start = this.roomManager.resolve(from.room, from.x, from.y);
            this.roomManager.currentRoom = start.room;

            // Create player
            const playerStartX = start.x;
            const playerStartY = start.y;

            this.player = new Character(this, playerStartX, playerStartY, this.config.player.sprite, {
                gridSize: this.GRID_SIZE,
                worldSize: this.WORLD_WIDTH,
                moveDuration: this.MOVE_DURATION,
                isPlayer: true,
                name: this.config.player.name,
                minGridX: minGridX,
                maxGridX: maxGridX,
                minGridY: minGridY,
                maxGridY: maxGridY
            });

            // Spawn NPCs, resolved to their dated state (states on-or-before
            // the game date apply in order; ?date=YYYY-MM-DD time-travels,
            // default today or its trip day — see src/utils/NpcStates.js). Also excludes the
            // character the player is playing as.
            this.syncNpcPresence();

            // Load current room content
            this.roomManager.loadTransporters();
            this.roomManager.loadObjects();
            this.roomManager.loadFloorTiles();

            // Set up NPC wandering timer
            this.time.addEvent({
                delay: this.config.game.npcWanderInterval,
                callback: () => this.npcManager.handleWander(),
                callbackScope: this,
                loop: true
            });

            // Set up camera
            // Clamp the camera to the world so it never reveals the black void
            // outside the map at the edges.
            this.cameras.main.setBounds(0, 0, this.WORLD_WIDTH, this.WORLD_HEIGHT);
            this.cameras.main.startFollow(this.player.sprite);
            this.cameras.main.setDeadzone(this.DEADZONE_SIZE, this.DEADZONE_SIZE);
            this.cameras.main.setBackgroundColor(COLORS.CAMERA_BACKGROUND);

            // Size camera/physics/player bounds to the starting room (rooms can differ in size)
            this.applyRoomBounds(this.roomManager.currentRoom);

            // Set up input
            this.inputHandler.setupKeys();

            // Create managers
            this.audioSettings = new AudioSettings();      // the Music and Voice/SFX levels (#579)
            this.voice = new Voice(this.audioSettings);    // spoken dialogue
            this.menuManager = new MenuManager(this);
            this.datePicker = new DatePicker(this);
            this.stationPicker = new StationPicker(this);
            this.trainTravel = new TrainTravel(this);
            this.trainTravel.onRoomChange(this.roomManager.currentRoom);
            this.airTravel = new AirTravel(this);
            this.viewRide = new ViewRide(this);
            this.ambientTrains = new AmbientTrains(this);
            this.ambientBoats = new AmbientBoats(this);
            this.ambientTrams = new AmbientTrams(this);   // the streetcars on a room's `tramways`
            this.tramRide = new TramRide(this);           // ...and riding one (issue #245)
            this.trafficLights = new TrafficLights(this);   // decorative signal cycle
            this.dialogueManager = new DialogueManager(this);
            this.shop = new Shop(this);
            this.music = new Music(this, this.audioSettings);   // the background music and a drink's track (#579)
            this.bicycle = new Bicycle(this);             // the one bought and ridden (issue #438)
            this.fishing = new Fishing(this);
            this.shrineVisit = new ShrineVisit(this);
            this.palaceVisit = new PalaceVisit(this);
            this.templeVisit = new TempleVisit(this);
            this.career = new Career(this);
            this.drinkingGame = new DrinkingGame(this);
            this.characterSelect = new CharacterSelect(this);
            this.characterCreator = new CharacterCreator(this);
            this.titleScreen = new TitleScreen(this);
            this.intro = new Intro(this);
            this.dayNight = new DayNight(this);
            this.debugManager = new DebugManager(this);
            this.touchControls = new TouchControls(this); // on-screen d-pad (touch / ?touch=1)
            this.uiScale = new UIScale(this); // magnifies overlays on small viewports
            this.rotatePrompt = new RotatePrompt(this); // "rotate your phone", briefly, on a portrait phone
            this.landmarkView = new LandmarkView(this); // the camera looks up in front of a landmark
            this.souvenirs = new Souvenirs(this);         // the shelf at home (#564)

            // Create HUD
            this.createHUD();

            // custom characters wear their chosen name above their head
            this.playerNameLabel = null;
            this.syncPlayerNameLabel();

            // playable — drop the loading screen
            if (window.hideLoader) window.hideLoader();
            // and fetch what the boot did not wait for
            this.loadPhotos();

            // title screen first (every load; ?notitle=1 skips it), then on
            // the first ever visit: make your own character before you set
            // off, and once the creator closes (confirmed or not) the intro
            // (?nointro=1 skips it) — strictly one after the other
            const begin = () => {
                const firstVisit = CharacterCreator.shouldAutoShow();
                const intro = Intro.shouldAutoShow(firstVisit) ? () => this.intro.show({ firstRun: true }) : null;
                if (firstVisit) {
                    this.characterCreator.show({ firstRun: true, onClose: intro });
                    if (this.characterCreator.isVisible()) return;
                }
                if (intro) intro();
            };
            if (TitleScreen.shouldShow()) {
                this.titleScreen.show(begin);
            } else {
                begin();
            }
            // the online site's other players (#561); nothing offline
            OnlineSeam.call('attach', this);

        } catch (error) {
            console.error('Error creating game scene:', error);
            if (window.failLoader) window.failLoader();
            throw error;
        }
    }

    /**
     * Where this player starts on the game date — { room, x, y } in the same
     * terms as a door target (Trips.startFor): next to the cast, new
     * player or returning (issue #166), and the home of the date's trip
     * when nobody is anywhere. Never the member the player is playing as.
     */
    startPosition() {
        const sprite = (this.player && this.player.baseSpriteKey) || this.config.player.sprite;
        // the prologue's cell while getting ready, else beside the cast where the rail pass is open (#542, #564)
        const at = this.journey ? this.journey.startFor(Trips.baseOf(sprite))
            : Trips.startFor(this.config, gameDate(), { played: Trips.baseOf(sprite) });
        // a start with no cell (config.player.startX/Y null) is the middle of the world
        return {
            room: at.room,
            x: at.x != null ? at.x : Math.floor(this.WORLD_WIDTH / this.GRID_SIZE / 2),
            y: at.y != null ? at.y : Math.floor(this.WORLD_HEIGHT / this.GRID_SIZE / 2),
        };
    }

    /** Is the player standing on a startPosition() cell (a district's, so through resolve)? */
    playerIsAt(spot) {
        const rm = this.roomManager, at = rm.resolve(spot.room, spot.x, spot.y);
        return rm.currentRoom === at.room && this.player.gridX === at.x && this.player.gridY === at.y;
    }

    /**
     * A player who has not moved yet is put where startPosition() says
     * now, when becoming one of the cast (the first-run creator's name
     * Easter egg, or Menu → Character before taking a step) left the place
     * they were started in with nobody to talk to. With somebody still near
     * they stay put. CharacterSelect.become calls this; once the player has
     * taken a step (see update) it does nothing. (Named for the new player
     * it was written for, #59; a returning one starts beside the cast too
     * since #166.)
     */
    resettleNewPlayer() {
        const from = this.bootStart, rm = this.roomManager;
        if (!from || !this.playerIsAt(from)) return;
        // the prologue starts everyone at home, and its James stands in for whoever is played (#564)
        if (this.journey && this.journey.inPrologue()) return;
        const played = Trips.baseOf(this.player.baseSpriteKey);
        if (Trips.hasCompany(this.config, gameDate(), from.room, from.x, from.y, played)) return;
        const to = this.startPosition();
        if (to.room === from.room && to.x === from.x && to.y === from.y) return;
        this.bootStart = to;
        rm.switchRoomInstant(to.room, to.x, to.y);
    }

    /**
     * Create the HUD overlay
     */
    /**
     * Resize camera, physics, and player-movement bounds to a room's own size.
     * Rooms can differ in dimensions, so this is applied on init and every switch.
     */
    applyRoomBounds(roomKey) {
        const room = this.roomManager.rooms[roomKey];
        if (!room) return;
        const ww = room.worldWidth || this.WORLD_WIDTH;
        const wh = room.worldHeight || this.WORLD_HEIGHT;
        // On a phone the view is narrower than the canvas (zoomed in, or a
        // portrait slice of it). A room whose outline is narrower still (an
        // interior) is held centred in it, not scrolled after the player:
        // following would push part of a room that fits off the screen.
        const cam = this.cameras.main, viewW = cam.width / cam.zoom;
        let bx = 0, bw = ww;
        if (viewW < this.scale.width) {
            const cols = this.roomManager.contentColumns(roomKey);
            if (cols && cols.x1 - cols.x0 <= viewW) { bx = (cols.x0 + cols.x1 - viewW) / 2; bw = viewW; }
        }
        // Down the screen likewise, when the view is shorter than the canvas
        // (zoomed in): a room no taller than the view keeps to the part of
        // it under the HUD bar - centred there if it fits, else scrolled no
        // further than from its back wall under the bar to its door; a
        // taller room is followed, down to its door and no further (#481).
        const viewH = cam.height / cam.zoom;
        let by = 0, bh = wh;
        if (viewH < this.scale.height) {
            const held = RoomManager.heldRows(this.roomManager.contentRows(roomKey), viewH, this.hudCover());
            if (held) { by = held.y; bh = held.height; }
        }
        cam.setBounds(bx, by, bw, bh);
        this.physics.world.setBounds(0, 0, ww, wh);
        if (this.player) {
            this.player.minGridX = 0;
            this.player.minGridY = 0;
            this.player.maxGridX = (ww / this.GRID_SIZE) - 1;
            this.player.maxGridY = (wh / this.GRID_SIZE) - 1;
        }
    }

    /** How far down the world view the HUD bar reaches, in world px (it is magnified apart from the world). */
    hudCover() {
        const ui = this.uiScale;
        return (this.hudBarHeight || UI.HUD_HEIGHT) * (ui ? ui.hudZoom : 1) / this.cameras.main.zoom;
    }

    /**
     * Spawn/despawn NPCs so the world cast matches the game date AND the
     * player's chosen character: playing as Bailey removes the Bailey NPC
     * entirely — no sprite, no wandering, no collision, no map dot (a
     * `staff` NPC stays whoever is played: Trips.spawns).
     * Idempotent; runs at boot and again after a character switch.
     */
    syncNpcPresence() {
        const npcDate = gameDate();
        const played = Trips.baseOf(this.player.baseSpriteKey);
        const drinkingOpponent = DrinkingGame.opponentFor(played);
        const centerGridX = Math.floor(this.WORLD_WIDTH / this.GRID_SIZE / 2);
        const centerGridY = Math.floor(this.WORLD_HEIGHT / this.GRID_SIZE / 2);

        for (const roomKey in this.config.rooms) {
            // NPCs are authored per room in that room's own coordinates; a
            // district of a stitched city keeps its NPCs in the city room, at
            // the district's offset (homeRoom remembers which district)
            const home = this.roomManager.resolve(roomKey, 0, 0);
            const room = this.roomManager.rooms[home.room];
            const member = (this.roomManager.memberOf[roomKey] || {}).member;
            // a local (a townsperson) never doubles the cast: it steps out
            // while a cast NPC of its look is in the room (castLooks)
            const npcs = roomNpcs(this.config, roomKey);   // the room's people and the prologue's (#564)
            const looks = castLooks(npcs, npcDate);
            for (const raw of npcs) {
                const resolved = resolveNpc(raw, npcDate);
                const shouldExist = Trips.spawns(resolved, played, drinkingOpponent) &&
                    !(resolved && resolved.local && looks.has(Trips.baseOf(resolved.sprite)));
                const idx = room.npcs.findIndex(n => n.name === raw.name && n.homeRoom === roomKey);

                if (shouldExist && idx === -1) {
                    const gx = home.x + (resolved.gridX !== null ? resolved.gridX : centerGridX + resolved.gridOffsetX);
                    const gy = home.y + (resolved.gridY !== null ? resolved.gridY : centerGridY + resolved.gridOffsetY);
                    const npc = this.npcManager.spawnNPC(gx, gy, resolved.sprite, resolved.name, {
                        dialogue: resolved.dialogue,
                        stationary: resolved.stationary,
                        staff: resolved.staff,
                        photo: resolved.photo,
                        voice: resolved.voice,
                        posts: resolved.posts,
                        local: resolved.local,
                        step: resolved.prologue,          // a prologue step's giver (#564)
                        standIn: resolved.standIn,        // ...or James standing in for a member
                        opponent: resolved.drinkingGameOpponent,
                        tends: resolved.tends && { x: home.x + resolved.tends[0], y: home.y + resolved.tends[1] },
                        depthRows: resolved.depthRows,
                        // a walk's far end is a cell of the NPC's own room, like its home
                        routine: resolved.routine && (resolved.routine.to
                            ? Object.assign({}, resolved.routine, { to: [home.x + resolved.routine.to[0], home.y + resolved.routine.to[1]] })
                            : resolved.routine),
                        // wandering stops at the district's edge, as it did
                        // when the district was a room of its own
                        within: member,
                    });
                    npc.homeRoom = roomKey;
                    const here = home.room === this.roomManager.currentRoom;
                    npc.sprite.setVisible(here);
                    if (npc.nameLabel) npc.nameLabel.setVisible(here);
                    room.npcs.push(npc);
                } else if (!shouldExist && idx !== -1) {
                    const npc = room.npcs[idx];
                    room.npcs.splice(idx, 1);
                    const ci = this.npcManager.characters.indexOf(npc);
                    if (ci !== -1) this.npcManager.characters.splice(ci, 1);
                    if (npc.nameLabel) npc.nameLabel.destroy();
                    npc.destroy();
                }
            }
        }
    }

    /**
     * A player using a created character shows their chosen name above their
     * head (NPC-label style). Cast characters stay unlabelled, as before.
     * Idempotent; runs at boot and after every character switch.
     */
    syncPlayerNameLabel() {
        const isCustom = (this.player.baseSpriteKey || '').startsWith('custom_');
        const name = isCustom ? (this.config.player.name || '') : '';
        if (name && !this.playerNameLabel) {
            this.playerNameLabel = this.add.text(0, 0, name, {
                fontSize: '16px',
                fill: '#ffe97f',
                fontFamily: 'PixelOperatorMonoBold',
                backgroundColor: '#000000'
            });
            this.playerNameLabel.setOrigin(0.5, 1);
            this.playerNameLabel.setDepth(900);
            this.playerNameLabel.setResolution(1);
        } else if (!name && this.playerNameLabel) {
            this.playerNameLabel.destroy();
            this.playerNameLabel = null;
        }
        // the name is typed by the player, so it may be Japanese; the label hangs from
        // its bottom edge, so only the top grows and the name stays as close to the head
        if (this.playerNameLabel) JapaneseFont.fit(this.playerNameLabel.setText(name), { below: false });
    }

    createHUD() {
        // Semi-transparent background bar (drawn by layoutHUD)
        this.hudBackground = this.add.graphics();
        this.hudBackground.setScrollFactor(0);
        this.hudBackground.setDepth(DEPTH.HUD_BACKGROUND);

        const segment = (color) => {
            const t = this.add.text(0, 0, '', { fontSize: FONTS.HUD_SIZE, fill: color, fontFamily: FONTS.HUD });
            t.setScrollFactor(0);
            t.setDepth(DEPTH.HUD_TEXT);
            t.setResolution(1);
            return t;
        };
        const button = (t, onTap) => {
            t.setInteractive({ useHandCursor: true });
            t.on('pointerdown', onTap);
            return t;
        };

        // Game info text; the date segment is the LIVE game date (?date=YYYY-MM-DD,
        // else today or its trip day) and clicking it opens a date picker — NPC states
        // re-resolve to the picked date on reload.
        this.hudText = segment(COLORS.HUD_TEXT);
        this.hudDateText = button(segment(COLORS.HUD_TEXT), () => this.datePicker.show());
        // Wallet (issue #12) — gold, after the date; clicking it opens the items screen
        this.hudMoneyText = button(segment('#ffd700'), () => this.shop.showInventory());
        // Menu button (right aligned)
        this.menuButton = button(segment(COLORS.HUD_TEXT).setText('menu'), () => this.menuManager.toggle());

        this.layoutHUD();
        // the bar is magnified on small screens (UIScale), which leaves it less width
        this.events.on('hudscalechange', this.layoutHUD, this);
        // ...and a zoomed or cropped world view has its own camera bounds (applyRoomBounds)
        this.events.on('worldviewchange', () => this.applyRoomBounds(this.roomManager.currentRoom));
    }

    /**
     * Lay the HUD bar out for the width it has. At 1:1 that is the canvas
     * and the bar reads `title | room | date | wallet ... menu` on one row.
     * On a small screen UIScale draws the HUD layer magnified (so its text
     * stays legible), and a portrait phone shows only a slice of the canvas;
     * either leaves the bar narrower: it drops the game's title first, then
     * (landscape only) abbreviates the date and the room's name — on a
     * lead-in day the countdown takes the date's place there — then moves
     * the date and wallet to a second row.
     * The date is the bare date, on a trip's own days too (issue #163: the
     * trip's name is never in the bar). Only a lead-in day's countdown
     * ("devhouse 3 in 8 days | February 10 2027", Trips.dateLabel) leads it,
     * as long a form of it as still ends two paddings clear of the menu
     * button, or as the second row has room for.
     * `hudWidth` / `hudBarHeight` are the bar's size in HUD coordinates, for
     * whatever else sits on the HUD layer (the shop's effect chips).
     */
    layoutHUD() {
        const zoom = this.uiScale.hudZoom, pad = UI.HUD_PADDING;
        const width = this.cameras.main.width / zoom, full = width >= this.scale.width;
        const room = this.hudRoomName();
        const bare = formatGameDate(gameDate());
        const counting = Trips.dateLabel(Trips.of(this.config), gameDate(), formatGameDate) !== bare;
        this.hudMoneyText.setText(` | ${this.shop.fmt(this.shop.money)}`);
        // does `lead` + `date` + wallet end `gap` short of the menu button?
        const fits = (lead, date, gap) => {
            JapaneseFont.fit(this.hudText.setText(lead));   // room for a Japanese room name
            this.hudDateText.setText(date);
            return pad + this.hudText.width + this.hudDateText.width + this.hudMoneyText.width +
                gap + this.menuButton.width + pad <= width;
        };
        const long = `${this.config.game.title} | ${room} | `, short = `${room} | `;
        // with the whole canvas to itself the bar is always the one authored row.
        // The date after `lead` is the bare date; on a lead-in day it is the longest
        // countdown that fits ("in 8 days", "in 8d", "soon", issue #164), else bare
        // (`counted`: only with a countdown in it)
        const row = (lead, counted) => {
            const label = counting ? Trips.dateLabel(Trips.of(this.config), gameDate(), formatGameDate,
                (l) => fits(lead, l, 2 * pad)) : bare;
            return label !== bare ? fits(lead, label, 2 * pad) : !counted && fits(lead, bare, pad);
        };
        // a magnified bar on a landscape phone is too narrow for a long room name (a
        // konbini, a station) and 60px of two rows is a lot of a 390px screen (issue
        // #202): there the row is kept by abbreviating instead — the month ("Nov 11
        // 2025"), then the name to its short form ("7-Eleven | Shiba Park 1" -> "7-Eleven", hudBrief),
        // then the date's year. A portrait slice has the height and keeps its two rows.
        const brief = hudBrief(room), whole = this.cameras.main.width >= this.scale.width;
        const compact = () => whole && [[room, true], [brief, true], [room, false], [brief, false]]
            .some(([name, year]) => fits(`${name} | `, shortGameDate(gameDate(), year), pad));
        // On a lead-in day that one row has no room for a countdown AND a date, and a
        // phone player in the empty base was given no reason for it: there the countdown
        // stands in place of the date ("Sapporo | devhouse 3 in 8d | ¥5,000",
        // Trips.countdown; the date is a tap on it away, in Time Travel). A name too
        // long for even "devhouse 3 soon" shows the date as on any other day.
        // A short form that leads with the town ("Kanazawa shrine", not a cut of the name) goes first,
        // so every shrine, lobby and house reads the same way whatever its town's length (issue #220).
        const names = room.startsWith(brief) ? [room, brief] : [brief, room];
        const count = () => whole && counting && (row(short, true) || names.some((name) =>
            !!Trips.countdown(Trips.of(this.config), gameDate(), (l) => fits(`${name} | `, l, pad))));
        let rows = 1;
        if (!row(long) && !full && !count() && !row(short) && !compact()) {
            rows = 2;
            JapaneseFont.fit(this.hudText.setText(room));
            this.hudDateText.setText(Trips.dateLabel(Trips.of(this.config), gameDate(), formatGameDate,
                (l) => pad + this.hudDateText.setText(l).width + this.hudMoneyText.width + pad <= width));
        }
        const rowHeight = rows === 1 ? UI.HUD_HEIGHT : UI.HUD_ROW_HEIGHT;

        this.hudWidth = width;
        this.hudBarHeight = rows * rowHeight;
        this.hudBackground.clear();
        this.hudBackground.fillStyle(COLORS.HUD_BACKGROUND, UI.HUD_ALPHA);
        this.hudBackground.fillRect(0, 0, width, this.hudBarHeight);

        const first = rowHeight / 2, last = this.hudBarHeight - rowHeight / 2;
        this.hudText.setOrigin(0, 0.5).setPosition(pad, first);
        this.hudDateText.setOrigin(0, 0.5).setPosition(rows === 1 ? pad + this.hudText.width : pad, last);
        this.hudMoneyText.setOrigin(0, 0.5).setPosition(this.hudDateText.x + this.hudDateText.width, last);
        this.menuButton.setOrigin(1, 0.5).setPosition(width - pad, first);
        // the buttons take taps over the whole height of their row, not just their glyphs
        for (const t of [this.hudDateText, this.hudMoneyText, this.menuButton]) {
            t.input.hitArea.setTo(0, (t.height - rowHeight) / 2, t.width, rowHeight);
        }
        if (this.shop) this.shop.updateEffectChip();
        // a bar that covers more or less of the world moves a held room (applyRoomBounds)
        if (this.hudBarHeight * zoom !== this.hudBarCover) {
            this.hudBarCover = this.hudBarHeight * zoom;
            this.applyRoomBounds(this.roomManager.currentRoom);
        }
    }

    /**
     * What the HUD calls the room the player is in: its display `name` from
     * config ("Sapporo Station"; "7-Eleven · Sapporo" reads "7-Eleven | Sapporo",
     * every separator on the bar is a pipe, hudName), never the bare room
     * key unless the room has no name. Inside a stitched city that is the
     * district underfoot (`hudDistrict`; update() re-asks when it changes).
     */
    hudRoomName() {
        const key = this.hudDistrict = this.roomManager.currentDistrict();
        const room = this.config.rooms[key];
        return hudName((room && room.name) || key);
    }

    /**
     * Update HUD text
     */
    updateHUD() {
        this.layoutHUD();
    }

    /**
     * Show the achievements overlay (first achievement: "Paint the Board"). With the progression on (#542)
     * it is headed by the rail pass (JourneyManager.header) and lists a ladder as one entry, its next tier
     * with a star for each tier earned, what can be worked on first, a locked region's rows dimmed after
     * them and the complete last (AchievementManager.listed, #574): they scroll, at most
     * AchievementManager.VISIBLE under Paint the Board at once (arrows / W S, the wheel, a drag, or the
     * arrows above and below the list). With seven rows it is the panel it always was.
     */
    showAchievements() {
        if (this.achievementsVisible) return;   // only one overlay at a time
        const cam = this.cameras.main, W = cam.width, H = cam.height;
        // the progression's (#542, #574), food & drink (issue #46), fishing (#83), ...: one entry a ladder
        const rows = this.achievementManager.rows().slice(1), live = !!(this.journey && this.journey.live());
        const extra = live ? AchievementManager.listed(rows, this.journey.open())
            : rows.map(r => Object.assign({}, r, { stars: r.complete ? 1 : 0, locked: false }));   // the gate off: as it was
        const head = this.journey ? this.journey.header() : [];
        const shown = Math.min(extra.length, AchievementManager.VISIBLE), scrolls = extra.length > shown;
        const hy = head.length * 26, more = scrolls ? 22 : 0;
        const pw = 560, ph = 260 + hy + shown * 64 + (shown ? 14 : 0) + 2 * more, px = (W - pw) / 2, py = (H - ph) / 2;
        const objs = [];
        const overlay = this.add.graphics();
        overlay.fillStyle(0x000000, 0.85); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);
        const panel = this.add.graphics();
        panel.fillStyle(0x1a1a1a, 1); panel.fillRect(px, py, pw, ph);
        panel.lineStyle(2, 0x666666, 1); panel.strokeRect(px, py, pw, ph);
        panel.setScrollFactor(0); panel.setDepth(2001); objs.push(panel);
        const text = (x, y, t, size, bold, color, origin) => {
            const o = this.add.text(x, y, t, { fontSize: size, fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(origin != null ? origin : 0.5, 0.5); o.setResolution(1);
            o.setScrollFactor(0); o.setDepth(2002); objs.push(o); return o;
        };
        const cx = W / 2;
        text(cx, py + 34, 'ACHIEVEMENTS', '32px', true);
        head.forEach((line, i) => text(cx, py + 66 + i * 26, line.text, '18px', !!line.bold, line.color || '#ffd700'));
        const p = this.achievementManager.paintProgress();
        text(cx, py + hy + 88, (p.complete ? '★ ' : '') + 'Paint the Board', '24px', true, p.complete ? '#ffd700' : '#ffffff');
        text(cx, py + hy + 118, 'Step on every reachable tile in the world', '18px', false, '#bbbbbb');
        const barW = pw - 80, barX = px + 40, barY = py + hy + 142, barH = 26;
        const bar = this.add.graphics(); bar.setScrollFactor(0); bar.setDepth(2002);
        bar.fillStyle(0x333333, 1); bar.fillRect(barX, barY, barW, barH);
        bar.fillStyle(p.complete ? 0xffd700 : 0x33cc66, 1);
        bar.fillRect(barX, barY, barW * (p.total ? Math.min(1, p.painted / p.total) : 0), barH);
        bar.lineStyle(2, 0x666666, 1); bar.strokeRect(barX, barY, barW, barH);
        objs.push(bar);
        text(cx, barY + barH + 22, `${p.percent}% painted`, '20px', true);
        // the rows: one slot each on screen, filled from `top` down (paint)
        const listY = barY + barH + 70 + more;
        const slots = [];
        for (let i = 0; i < shown; i++) {
            const y = listY + i * 64;
            slots.push({ name: text(cx, y, '', '24px', true), desc: text(cx, y + 28, '', '18px', false, '#bbbbbb') });
        }
        let top = 0;
        const arrows = { up: null, down: null };
        const paint = () => {
            slots.forEach((slot, i) => {
                const a = extra[top + i];
                slot.name.setText((a.stars ? '★'.repeat(a.stars) + ' ' : '') + a.name)
                    .setFill(a.complete ? '#ffd700' : a.locked ? '#888888' : '#ffffff');
                slot.desc.setText(a.locked ? `${a.desc} — region not open yet` : `${a.desc} — ${a.value}/${a.total}`)
                    .setFill(a.locked ? '#777777' : '#bbbbbb');
            });
            if (arrows.up) arrows.up.setVisible(top > 0);
            if (arrows.down) arrows.down.setVisible(top + shown < extra.length);
        };
        const scroll = (n) => {
            const next = Math.max(0, Math.min(extra.length - shown, top + n));
            if (next !== top) { top = next; paint(); }
        };
        if (scrolls) {
            const arrow = (y, dir) => {
                const g = this.add.graphics();
                g.fillStyle(0xaaaaaa, 1);
                g.fillTriangle(cx - 12, y - dir * 5, cx + 12, y - dir * 5, cx, y + dir * 6);
                g.setScrollFactor(0); g.setDepth(2003);
                const hit = new Phaser.Geom.Rectangle(px + 12, y - more / 2, pw - 24, more);
                g.setInteractive({ hitArea: hit, hitAreaCallback: Phaser.Geom.Rectangle.Contains, useHandCursor: true });
                g.on('pointerdown', (pointer, x, yy, event) => { if (event) event.stopPropagation(); scroll(dir * (shown - 1)); });
                objs.push(g);
                return g;
            };
            arrows.up = arrow(listY - 40, -1);
            arrows.down = arrow(listY + (shown - 1) * 64 + 52, 1);
        }
        paint();
        text(cx, py + ph - 26, Hints.text(this, scrolls ? '↑/↓: scroll · (click or ESC to close)' : '(click or ESC to close)'), '16px', false, '#888888');
        // a drag on the list scrolls it, and the wheel; a click that did not drag closes, as ever
        let press = null;
        const onWheel = (pointer, over, dx, dy) => { if (dy) scroll(Math.sign(dy)); };
        const onMove = (pointer) => {
            if (!press || !pointer.isDown) return;
            const zoom = (this.uiScale && this.uiScale.zoom) || 1, dy = (pointer.y - press.y) / zoom;
            if (Math.abs(dy) > StationPicker.DRAG_SLOP) press.moved = true;
            if (press.moved) { const want = press.top - Math.round(dy / 64); scroll(want - top); }
        };
        if (scrolls) {
            this.input.on('wheel', onWheel);
            this.input.on('pointermove', onMove);
        }
        const close = () => {
            this.achievementsVisible = false;
            this.achievementsCloseCallback = null;
            this.achievementsScroll = null;
            this.input.off('wheel', onWheel);
            this.input.off('pointermove', onMove);
            objs.forEach(o => o.destroy());
        };
        this.achievementsVisible = true;
        this.achievementsCloseCallback = close;
        this.achievementsScroll = scrolls ? scroll : null;
        if (!scrolls) overlay.on('pointerdown', close);
        else {
            overlay.on('pointerdown', (pointer) => { press = { y: pointer.y, top, moved: false }; });
            overlay.on('pointerup', () => { const was = press; press = null; if (was && !was.moved) close(); });
        }
        // what is on screen, for the browser checks
        this.achievementsRows = () => ({ top, shown, rows: extra.length,
            entries: extra.map(e => ({ name: e.name, stars: e.stars, complete: e.complete, locked: e.locked })) });
    }

    /**
     * The konbini stamp card (issue #209; menu -> Stamp Card): every store in
     * the world (Stamps.stores, from config) as a stamp that is inked once
     * you have bought something there, the vending-machine areas stamped, and
     * the rewards. It is the achievements overlay's kind of panel and closes
     * the same way (ESC, a click or tap), through the same input branch.
     */
    showStampCard(page = 0) {
        if (this.achievementsVisible) return;
        if (page === 1) return this.showStampBook();
        const cam = this.cameras.main, W = cam.width, H = cam.height;
        const shop = this.shop, stamps = shop.stamps;
        const stores = Stamps.stores(this.config), count = Stamps.count(stamps);
        // a stamp from a place that has left the world still counts; the card says how many (Stamps.closed)
        const closed = Stamps.closed(this.config, stamps);
        const vending = Object.keys(stamps).filter(id => id.startsWith('vending:') && !closed.includes(id)).length;
        const cols = 2, rows = Math.ceil(stores.length / cols);
        const rowH = Math.max(22, Math.min(30, Math.floor((H - 16 - 300) / Math.max(1, rows))));
        const pw = 640, ph = 300 + rows * rowH, px = (W - pw) / 2, py = (H - ph) / 2;
        const objs = [];
        const overlay = this.add.graphics();
        overlay.fillStyle(0x000000, 0.85); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);
        const g = this.add.graphics();
        g.fillStyle(0x1a1a1a, 1); g.fillRect(px, py, pw, ph);
        g.lineStyle(2, 0x666666, 1); g.strokeRect(px, py, pw, ph);
        g.setScrollFactor(0); g.setDepth(2001); objs.push(g);
        const text = (x, y, t, size, bold, color, origin) => {
            const o = this.add.text(x, y, t, { fontSize: size, fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(origin != null ? origin : 0.5, 0.5); o.setResolution(1);
            o.setScrollFactor(0); o.setDepth(2002); objs.push(o); return o;
        };
        const cx = W / 2;
        text(cx, py + 34, 'STAMP CARD', '32px', true);
        text(cx, py + 72, 'every new shop or vending machine you buy from is a stamp', '18px', false, '#bbbbbb');
        // one ring per store, inked red once it is stamped
        const ink = this.add.graphics(); ink.setScrollFactor(0); ink.setDepth(2002); objs.push(ink);
        const colW = (pw - 60) / cols;
        stores.forEach((s, i) => {
            const x = px + 30 + Math.floor(i / rows) * colW, y = py + 108 + (i % rows) * rowH;
            const done = !!stamps[s.id];
            ink.lineStyle(2, done ? 0xe0463c : 0x666666, 1); ink.strokeCircle(x + 9, y, 8);
            if (done) { ink.fillStyle(0xe0463c, 1); ink.fillCircle(x + 9, y, 5); }
            JapaneseFont.fit(text(x + 28, y, s.name, '20px', done, done ? '#ffffff' : '#888888', 0));
        });
        let y = py + 108 + rows * rowH + 12;
        text(cx, y, `vending machines: ${vending} area${vending === 1 ? '' : 's'} stamped`, '20px', false,
            vending ? '#ffffff' : '#888888');
        y += 36;
        const nameOf = (id) => (shop.itemById(id) || { name: id }).name, fmt = (n) => shop.fmt(n);
        text(cx, y, `${count} stamp${count === 1 ? '' : 's'}` + (closed.length ? ` (${closed.length} from places since closed)` : ''),
            '24px', true, '#ffd700');
        y += 32;
        const next = Stamps.next(count);
        text(cx, y, next ? `at ${next.at} stamps: ${Stamps.describe(next, nameOf, fmt)}` : 'every reward collected',
            '20px', false, '#66ff88');
        y += 28;
        text(cx, y, 'rewards at ' + Stamps.MILESTONES.map(m => m.at).join(', ') + ' stamps', '18px', false, '#888888');
        this.stampPages(objs, overlay, 0, text, px, pw, py, ph);
    }

    /**
     * The Stamp Card's second page (#561): the stamp rally's book (Rally.js). One ring per station and
     * landmark, inked with its Japanese name once its stamp is taken, ×n on a duplicate (one to swap online).
     */
    showStampBook() {
        if (this.achievementsVisible) return;
        const cam = this.cameras.main, W = cam.width, H = cam.height;
        const rally = this.shop.rally, stamps = Rally.stamps(this.config);
        const cols = 4, rows = Math.ceil(stamps.length / cols), cell = 116;
        const pw = 640, ph = 200 + rows * cell, px = (W - pw) / 2, py = Math.max(8, (H - ph) / 2);
        const objs = [];
        const overlay = this.add.graphics();
        overlay.fillStyle(0x000000, 0.85); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);
        const g = this.add.graphics();
        g.fillStyle(0x1a1a1a, 1); g.fillRect(px, py, pw, ph);
        g.lineStyle(2, 0x666666, 1); g.strokeRect(px, py, pw, ph);
        g.setScrollFactor(0); g.setDepth(2001); objs.push(g);
        const text = (x, y, t, size, bold, color, origin) => {
            const o = this.add.text(x, y, t, { fontSize: size, fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(origin != null ? origin : 0.5, 0.5); o.setResolution(1);
            JapaneseFont.fit(o);
            o.setScrollFactor(0); o.setDepth(2002); objs.push(o); return o;
        };
        const cx = W / 2;
        text(cx, py + 34, 'STAMP BOOK', '32px', true);
        const held = stamps.filter(s => rally.got[s.id]).length;
        text(cx, py + 72, `${held} of ${stamps.length} stations and landmarks · a stamp a day at each`, '18px', false, '#bbbbbb');
        const ink = this.add.graphics(); ink.setScrollFactor(0); ink.setDepth(2002); objs.push(ink);
        const x0 = px + (pw - cols * 150) / 2 + 75;
        stamps.forEach((s, i) => {
            const x = x0 + (i % cols) * 150, y = py + 160 + Math.floor(i / cols) * cell;
            const n = rally.got[s.id] || 0;
            // the stamp: a ring of red ink with the place's name in it, or a dashed grey ring where it goes
            ink.lineStyle(n ? 4 : 2, n ? 0xe0463c : 0x555555, 1); ink.strokeCircle(x, y - 10, 38);
            if (n) { ink.lineStyle(1, 0xe0463c, 1); ink.strokeCircle(x, y - 10, 32); }
            text(x, y - 16, s.ja || s.label, (s.ja || s.label).length > 3 ? '12px' : '18px', !!n, n ? '#ff8a80' : '#666666');
            text(x, y + 6, s.kind === 'station' ? '駅' : '★', '12px', false, n ? '#ff8a80' : '#555555');
            text(x, y + 42, s.label, '14px', false, n ? '#ffffff' : '#888888');
            if (n > 1) text(x + 34, y - 44, `×${n}`, '16px', true, '#ffd700');
        });
        text(cx, py + ph - 56, 'take one again on another day to swap it with a friend online', '16px', false, '#888888');
        this.stampPages(objs, overlay, 1, text, px, pw, py, ph);
    }

    /** The two pages of the Stamp Card: the footer, ←/→ (and a tap on the arrows) between them, ESC or a click to close. */
    stampPages(objs, overlay, page, text, px, pw, py, ph) {
        text(this.cameras.main.width / 2, py + ph - 26, Hints.text(this, '←/→: card or stamp book · (click or ESC to close)'), '16px', false, '#888888');
        const close = () => {
            this.achievementsVisible = false;
            this.achievementsCloseCallback = null;
            this.achievementsTurnCallback = null;
            objs.forEach(o => o.destroy());
        };
        const turn = () => { close(); this.showStampCard(1 - page); };
        for (const [x, label] of [[px + 24, '◀'], [px + pw - 24, '▶']]) {
            const arrow = text(x, py + 34, label, '24px', true, '#ffd700');
            arrow.setInteractive({ useHandCursor: true });
            arrow.on('pointerdown', (p, lx, ly, ev) => { if (ev) ev.stopPropagation(); turn(); });
        }
        this.achievementsVisible = true;
        this.achievementsCloseCallback = close;
        this.achievementsTurnCallback = turn;
        overlay.on('pointerdown', close);
    }

    /**
     * The prologue's checklist (#564; menu -> Checklist, in Time Travel's place while getting ready): each
     * friend's step, ticked once done, with where to go. The stamp card's kind of panel, closed the same way.
     */
    showChecklist() {
        if (this.achievementsVisible) return;
        const cam = this.cameras.main, W = cam.width, H = cam.height;
        const list = this.journey ? Journey.checklist(this.config, this.journey.save) : [];
        const pw = 640, ph = 230 + list.length * 64, px = (W - pw) / 2, py = (H - ph) / 2;
        const objs = [];
        const overlay = this.add.graphics();
        overlay.fillStyle(0x000000, 0.85); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);
        const g = this.add.graphics();
        g.fillStyle(0x1a1a1a, 1); g.fillRect(px, py, pw, ph);
        g.lineStyle(2, 0x666666, 1); g.strokeRect(px, py, pw, ph);
        g.setScrollFactor(0); g.setDepth(2001); objs.push(g);
        const text = (x, y, t, size, bold, color, origin) => {
            const o = this.add.text(x, y, t, { fontSize: size, fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(origin != null ? origin : 0.5, 0.5); o.setResolution(1);
            o.setScrollFactor(0); o.setDepth(2002); objs.push(o); return o;
        };
        const cx = W / 2, done = list.filter(st => st.done).length;
        text(cx, py + 34, 'CHECKLIST', '32px', true);
        text(cx, py + 72, `getting ready for the flight: ${done} of ${list.length}`, '18px', false, '#bbbbbb');
        const ink = this.add.graphics(); ink.setScrollFactor(0); ink.setDepth(2002); objs.push(ink);
        list.forEach((st, i) => {
            const y = py + 120 + i * 64;
            ink.lineStyle(2, st.done ? 0x66ff88 : 0x666666, 1); ink.strokeRect(px + 40, y - 11, 22, 22);
            if (st.done) { ink.fillStyle(0x66ff88, 1); ink.fillRect(px + 45, y - 6, 12, 12); }
            text(px + 80, y, st.label, '24px', true, st.done ? '#66ff88' : '#ffffff', 0);
            text(px + 80, y + 26, `${Trips.displayName(st.member)} · ${st.where}`, '18px', false, '#bbbbbb', 0);
        });
        text(cx, py + ph - 62, done === list.length ? 'everyone is ready: the flight is boarding' : 'walk into each friend to ask what they need',
            '18px', false, '#66ff88');
        text(cx, py + ph - 26, Hints.text(this, '(click or ESC to close)'), '16px', false, '#888888');
        const close = () => {
            this.achievementsVisible = false;
            this.achievementsCloseCallback = null;
            this.checklistVisible = false;
            objs.forEach(o => o.destroy());
        };
        this.achievementsVisible = true;
        this.checklistVisible = true;
        this.achievementsCloseCallback = close;
        overlay.on('pointerdown', close);
    }

    /**
     * The job (issue #226; menu -> Career): the title, the tickets merged, the
     * shifts worked and the money earned, what is left to the next promotion
     * and the whole ladder of the job held (Career.JOBS) with your step picked out. Before
     * you are hired it says which towns have a tower that is hiring
     * (Career.where, from config). The achievements overlay's kind of panel,
     * closed the same way (ESC, a click or tap), through the same input branch.
     */
    showCareer() {
        if (this.achievementsVisible) return;
        const cam = this.cameras.main, W = cam.width, H = cam.height;
        const shop = this.shop, career = shop.career;
        const towns = Array.from(new Set(Career.where(this.config).map(w => w.name)));
        const job = Career.jobOf(career), record = Career.recordOf(career);
        const pw = 640, ph = career ? 276 + job.levels.length * 30 : 250 + towns.length * 32;
        const px = (W - pw) / 2, py = (H - ph) / 2;
        const objs = [];
        const overlay = this.add.graphics();
        overlay.fillStyle(0x000000, 0.85); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);
        const g = this.add.graphics();
        g.fillStyle(0x1a1a1a, 1); g.fillRect(px, py, pw, ph);
        g.lineStyle(2, 0x666666, 1); g.strokeRect(px, py, pw, ph);
        g.setScrollFactor(0); g.setDepth(2001); objs.push(g);
        const text = (x, y, t, size, bold, color, origin) => {
            const o = this.add.text(x, y, t, { fontSize: size, fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono' });
            o.setOrigin(origin != null ? origin : 0.5, 0.5); o.setResolution(1);
            o.setScrollFactor(0); o.setDepth(2002); objs.push(o); return o;
        };
        const cx = W / 2;
        text(cx, py + 34, 'CAREER', '32px', true);
        if (career) {
            const level = Career.levelOf(record.merged, job.levels), next = Career.next(record.merged, job.levels);
            text(cx, py + 70, job.name, '20px', false, '#bbbbbb');
            text(cx, py + 106, level.title, '28px', true, '#ffd700');
            text(cx, py + 144, `${Career.count(record.merged)} · ${record.shifts} shift${record.shifts === 1 ? '' : 's'} · earned ${shop.fmt(record.earned)}`,
                '20px', false, '#bbbbbb');
            text(cx, py + 176, next ? `${next.left} more to ${next.title}` : 'nowhere left to go but meetings', '20px', false, '#66ff88');
            // the ladder: the steps behind you white, yours gold, the ones ahead grey
            job.levels.forEach((row, i) => {
                const y = py + 224 + i * 30, mine = row === level;
                const color = mine ? '#ffd700' : (row.at < level.at ? '#ffffff' : '#888888');
                text(px + 70, y, row.title, '20px', mine, color, 0);
                text(px + 320, y, `${row.len} arrows`, '20px', mine, color, 0);
                text(px + 440, y, `${shop.fmt(row.pay)} a ticket`, '20px', mine, color, 0);
            });
        } else {
            text(cx, py + 80, 'no job yet', '28px', true, '#888888');
            text(cx, py + 124, 'the office towers are hiring:', '20px', false, '#bbbbbb');
            towns.forEach((name, i) => JapaneseFont.fit(text(cx, py + 164 + i * 32, name, '24px', true)));
            text(cx, py + 172 + towns.length * 32, 'ask at the reception desk', '20px', false, '#66ff88');
        }
        text(cx, py + ph - 26, Hints.text(this, '(click or ESC to close)'), '16px', false, '#888888');
        const close = () => {
            this.achievementsVisible = false;
            this.achievementsCloseCallback = null;
            objs.forEach(o => o.destroy());
        };
        this.achievementsVisible = true;
        this.achievementsCloseCallback = close;
        overlay.on('pointerdown', close);
    }

    /**
     * Nearest walkable cell to (gx, gy) in a room (spiral search): must have
     * floor, no collider, inside bounds, and not sit on a transporter (that
     * would immediately teleport the arriving player).
     */
    findWalkableNear(roomName, gx, gy) {
        const r = this.config.rooms[roomName];
        const cellsW = Math.round((r.worldWidth || this.config.game.worldWidth) / this.GRID_SIZE);
        const cellsH = Math.round((r.worldHeight || this.config.game.worldHeight) / this.GRID_SIZE);
        const blocked = new Set(), floored = new Set();
        for (const L of r.layers) {
            const target = L.collision ? blocked : (L.name === 'Floor' ? floored : null);
            if (target) for (const xy in L.tiles) target.add(xy);
        }
        const portals = new Set((r.transporters || []).map(t => `${t.gridX},${t.gridY}`));
        const ok = (x, y) => x >= 0 && x < cellsW && y >= 0 && y < cellsH &&
            floored.has(`${x},${y}`) && !blocked.has(`${x},${y}`) && !portals.has(`${x},${y}`);
        for (let rad = 0; rad <= 8; rad++) {
            for (let dx = -rad; dx <= rad; dx++) {
                for (let dy = -rad; dy <= rad; dy++) {
                    if (Math.max(Math.abs(dx), Math.abs(dy)) !== rad) continue;
                    if (ok(gx + dx, gy + dy)) return [gx + dx, gy + dy];
                }
            }
        }
        return null;
    }

    /**
     * The Map: Japan, with a dot for every town in the game (issue #211).
     * Which towns and where is config `places` (src/utils/Places.js), put on
     * the picture by their real longitude / latitude. A town with friends in
     * it on the game date has a different dot — no names, no faces, no count:
     * the player goes and finds out — and the town the player is in is ringed.
     */
    showMap() {
        if (this.mapVisible) return;   // only one overlay at a time
        const meta = this.cache.json.get('japanMap');
        if (!meta || !meta.pxPerLon || !this.textures.exists('japan-map')) {
            console.warn('map assets missing — run tools/make_japan_map.py');
            return;
        }
        const cam = this.cameras.main, W = cam.width, H = cam.height;
        const objs = [];

        const overlay = this.add.graphics();
        overlay.fillStyle(0x000000, 0.85); overlay.fillRect(0, 0, W, H);
        overlay.setScrollFactor(0); overlay.setDepth(2000);
        overlay.setInteractive(new Phaser.Geom.Rectangle(0, 0, W, H), Phaser.Geom.Rectangle.Contains);
        objs.push(overlay);

        // fit Japan into the viewport, in half steps where there is room
        // (its pixels stay even); a portrait phone's cropped
        // view is the narrow one, so it keeps less margin
        const s = UIScale.mapFit(W, H, meta.width, meta.height, W < this.scale.width, UIScale.MAP_MAX_SCALE);
        const dw = meta.width * s, dh = meta.height * s;
        const px = Math.round((W - dw) / 2), py = Math.round((H - dh) / 2 + 4);

        const img = this.add.image(px, py, 'japan-map');
        img.setOrigin(0, 0); img.setDisplaySize(dw, dh);
        img.setScrollFactor(0); img.setDepth(2001); objs.push(img);
        const frame = this.add.graphics();
        frame.lineStyle(2, 0x666666, 1); frame.strokeRect(px, py, dw, dh);
        frame.setScrollFactor(0); frame.setDepth(2002); objs.push(frame);

        const config = this.config;
        const places = Places.list(config);
        // an interior, a station or a district is in its town
        const hereRoom = this.roomManager.currentDistrict();
        const here = Places.of(config, hereRoom);
        const played = Trips.baseOf((this.player && this.player.baseSpriteKey) || config.player.sprite);
        const present = Places.present(config, gameDate(), { played });
        // the rail pass (#542): a place whose region is not open today is grey (its red mark still shows)
        const live = this.journey && this.journey.live(), open = live ? this.journey.open() : null;
        const shut = (p) => !!open && !open.has(Journey.regionOf(config, p.rooms[0]));

        // click a town's dot to travel there (outside its station, Places.arrival) — debug-only:
        // off unless enabled in debug mode's panel, so the map is
        // normally just a viewer. The image always swallows its clicks so
        // clicking the map never falls through to the close-overlay:
        // closing is the dark surround, ESC, or actually travelling.
        const mapTravel = this.debugManager && this.debugManager.on('mapTravel');
        img.setInteractive(mapTravel ? { useHandCursor: true } : undefined);
        img.on('pointerdown', (pointer, localX, localY, event) => {
            if (event) event.stopPropagation();
            if (!mapTravel) return;
            // image px, from the hit point local to the image (holds under UIScale's zoom)
            const ix = localX * meta.width / img.width, iy = localY * meta.height / img.height;
            const place = Places.nearest(meta, places, ix, iy, UIScale.MAP_CLICK_REACH / s);
            if (!place) return;
            const to = Places.arrival(config, place.key);
            // the arrival cell itself, unless something stands on it
            const cell = to && this.findWalkableNear(to.room, to.x, to.y);
            if (!cell) return;
            close();
            this.roomManager.switchRoom(to.room, cell[0], cell[1]);
        });

        const text = (x, y, t, size, bold, color, bg) => {
            const o = this.add.text(x, y, t, { fontSize: this.uiScale.textSize(size), fill: color || '#ffffff',
                fontFamily: bold ? 'PixelOperatorMonoBold' : 'PixelOperatorMono',
                backgroundColor: bg });
            o.setOrigin(0.5, 0.5); o.setResolution(1);
            o.setScrollFactor(0); o.setDepth(2005); objs.push(o); return o;
        };
        // on a small screen the map is magnified until its title is up in the
        // (magnified) HUD row, which shows through the dimmer: blank it there
        const title = text(W / 2, py - 24, 'MAP', '26px', true, null, this.uiScale.hudZoom > 1 ? '#000000' : undefined);
        if (this.uiScale.hudZoom > 1) title.setPadding(14, 2, 14, 2);

        // dots and labels grow with the text where the canvas is shown small
        const k = parseFloat(this.uiScale.textSize('100px')) / 100;
        const lines = this.add.graphics();
        lines.setScrollFactor(0); lines.setDepth(2003); objs.push(lines);
        const circle = (x, y, draw) => {
            const g = this.add.graphics();
            draw(g);
            g.setPosition(x, y); g.setScrollFactor(0); g.setDepth(2004);
            objs.push(g); return g;
        };
        const pulse = (targets, props) => {
            const tween = this.tweens.add({ targets, duration: 900, yoyo: true, repeat: -1, ease: 'Sine.easeInOut', ...props });
            objs.push({ destroy: () => tween.stop() });
        };

        const dots = places.map(p => {
            const [ix, iy] = Places.project(meta, p.lon, p.lat);
            const isHere = p.key === here, isPresent = present.has(p.key), isShut = shut(p);
            const label = text(0, 0, p.label, '16px', true, isHere ? '#ffd700' : isShut ? '#9a9a9a' : '#ffffff', 'rgba(10,22,39,0.72)');
            label.setPadding(3, 1, 3, 1);
            // (a small place's label is laid out after the towns', unless it is the one being looked for)
            return { key: p.key, label: p.label, here: isHere, present: isPresent, overseas: p.overseas, shut: isShut,
                x: Math.round(px + ix * s), y: Math.round(py + iy * s), r: Places.reach(isHere, isPresent) * k,
                minor: p.minor && !isHere && !isPresent,
                w: label.width, h: label.height, text: label };
        });
        // an overseas place's plane flies a dashed course to the corner of the map (unless friends
        // are there: then it is a red dot like any town); no label may sit on the dashes
        const mapBox = { x: px, y: py, w: dw, h: dh };
        for (const d of dots) d.course = d.overseas && !d.present ? Places.course(d, mapBox, k) : [];
        const spots = Places.layout(dots, mapBox, dots.flatMap(d => d.course));
        for (const d of dots) d.course = Places.uncovered(d.course, spots);   // a label with nowhere else to go
        for (const d of dots) {
            const at = spots[d.key];
            d.text.setPosition(Math.round(at.x), Math.round(at.y));
            if (at.leader) {
                // from the dot to the nearest point of its label
                const tx = Math.max(at.box.x0, Math.min(d.x, at.box.x1)), ty = Math.max(at.box.y0, Math.min(d.y, at.box.y1));
                lines.lineStyle(2, 0x0a1627, 1); lines.lineBetween(d.x, d.y, tx, ty);
            }
            if (d.present) {
                // friends are in town: a red dot in a white ring, with a halo that breathes
                const halo = circle(d.x, d.y, g => { g.fillStyle(0xff5a4d, 1); g.fillCircle(0, 0, Places.DOT_HALO * k); });
                halo.setAlpha(0.2);
                pulse(halo, { alpha: 0.55 });
                circle(d.x, d.y, g => {
                    g.fillStyle(0xff5a4d, 1); g.fillCircle(0, 0, Places.DOT_PRESENT * k);
                    g.lineStyle(2 * k, 0xffffff, 1); g.strokeCircle(0, 0, Places.DOT_PRESENT * k);
                });
            } else if (d.overseas) {
                // not in Japan: a little plane heading out over the sea, and its
                // dashed course on to the corner of the map (issue #218)
                const ex = px + dw - 4, ey = py + dh - 4;
                lines.fillStyle(0xf4f0e0, 1);
                for (const dash of d.course) lines.fillRect(dash.x0, dash.y0, dash.x1 - dash.x0, dash.y1 - dash.y0);
                circle(d.x, d.y, g => {
                    const r = Places.PLANE * k;
                    const plane = () => {
                        g.fillTriangle(-r, -r * 0.2, r, 0, -r, r * 0.2);                 // the fuselage, nose to the east
                        g.fillTriangle(-r * 0.1, 0, -r * 0.6, -r, r * 0.35, 0);          // the wings
                        g.fillTriangle(-r * 0.1, 0, -r * 0.6, r, r * 0.35, 0);
                        g.fillTriangle(-r, 0, -r * 1.2, -r * 0.45, -r * 0.6, 0);         // the tail
                        g.fillTriangle(-r, 0, -r * 1.2, r * 0.45, -r * 0.6, 0);
                    };
                    g.fillStyle(0x0a1627, 1); g.fillCircle(0, 0, r * 1.15);
                    g.fillStyle(0xf4f0e0, 1); plane();
                }).setRotation(Math.atan2(ey - d.y, ex - d.x));
            } else if (d.shut) {
                // not on the rail pass today: a grey ring, hollow
                circle(d.x, d.y, g => {
                    g.fillStyle(0x0a1627, 1); g.fillCircle(0, 0, Places.DOT * k + k);
                    g.lineStyle(2 * k, 0xb4b4b4, 1); g.strokeCircle(0, 0, Places.DOT * k);
                });
            } else {
                circle(d.x, d.y, g => {
                    g.fillStyle(0xf4f0e0, 1); g.fillCircle(0, 0, Places.DOT * k);
                    g.lineStyle(2, 0x0a1627, 1); g.strokeCircle(0, 0, Places.DOT * k);
                });
            }
            if (d.here) {
                // "you are here": a gold ring round the town's dot
                const ring = circle(d.x, d.y, g => {
                    g.lineStyle(5 * k, 0x0a1627, 1); g.strokeCircle(0, 0, Places.DOT_YOU * k);
                    g.lineStyle(3 * k, 0xffd700, 1); g.strokeCircle(0, 0, Places.DOT_YOU * k);
                });
                pulse(ring, { scale: Places.YOU_PULSE });
            }
        }
        // what is on the map, for the debug console and the browser checks
        this.mapDots = dots.map(d => ({ key: d.key, label: d.label, here: d.here, present: d.present, overseas: d.overseas, shut: d.shut, x: d.x, y: d.y,
            fits: spots[d.key].fits, leader: spots[d.key].leader, box: spots[d.key].box, course: d.course }));

        const where = Places.whereText(config, hereRoom);
        const travelHint = mapTravel ? '   ·   click a dot to travel there' : '';
        text(W / 2, py + dh + 18, Hints.text(this, Places.LEGEND + (live ? Places.LEGEND_PASS : '')), '16px', false, '#bbbbbb');
        text(W / 2, py + dh + 18 + 24 * k, Hints.text(this, `you are here: ${where}${travelHint}   ·   ESC to close`), '16px', false, '#bbbbbb');

        const close = () => {
            this.mapVisible = false;
            this.mapCloseCallback = null;
            this.mapDots = null;
            objs.forEach(o => o.destroy());
        };
        this.mapVisible = true;
        this.mapCloseCallback = close;
        overlay.on('pointerdown', close);
    }

    /**
     * Show credits overlay
     */
    showCredits() {
        // Create overlay
        const overlay = this.add.graphics();
        overlay.fillStyle(COLORS.CREDITS_OVERLAY, UI.CREDITS_OVERLAY_ALPHA);
        overlay.fillRect(0, 0, this.cameras.main.width, this.cameras.main.height);
        overlay.setScrollFactor(0);
        overlay.setDepth(DEPTH.CREDITS_OVERLAY);
        overlay.setInteractive(
            new Phaser.Geom.Rectangle(0, 0, this.cameras.main.width, this.cameras.main.height),
            Phaser.Geom.Rectangle.Contains
        );

        // Create panel
        const panelX = (this.cameras.main.width - UI.CREDITS_PANEL_WIDTH) / 2;
        const panelY = (this.cameras.main.height - UI.CREDITS_PANEL_HEIGHT) / 2;

        const panel = this.add.graphics();
        panel.fillStyle(COLORS.CREDITS_PANEL, 1);
        panel.fillRect(panelX, panelY, UI.CREDITS_PANEL_WIDTH, UI.CREDITS_PANEL_HEIGHT);
        panel.lineStyle(UI.CREDITS_BORDER_WIDTH, COLORS.CREDITS_BORDER, 1);
        panel.strokeRect(panelX, panelY, UI.CREDITS_PANEL_WIDTH, UI.CREDITS_PANEL_HEIGHT);
        panel.setScrollFactor(0);
        panel.setDepth(DEPTH.CREDITS_PANEL);

        // Title
        const title = this.add.text(
            this.cameras.main.width / 2,
            panelY + 30,
            'CREDITS',
            {
                fontSize: FONTS.CREDITS_TITLE_SIZE,
                fill: COLORS.HUD_TEXT,
                fontFamily: FONTS.CREDITS_TITLE
            }
        );
        title.setOrigin(0.5, 0.5);
        title.setResolution(1);
        title.setScrollFactor(0);
        title.setDepth(DEPTH.CREDITS_TEXT);

        // Credits content
        const startY = panelY + 80;

        const creditsTexts = this.config.credits.map((line, index) => {
            const text = this.add.text(
                this.cameras.main.width / 2,
                startY + (index * UI.CREDITS_LINE_HEIGHT),
                line,
                {
                    fontSize: FONTS.CREDITS_TEXT_SIZE,
                    fill: COLORS.HUD_TEXT,
                    fontFamily: index === 0 ? FONTS.CREDITS_TEXT : FONTS.CREDITS_TEXT_BOLD
                }
            );
            text.setOrigin(0.5, 0.5);
            text.setResolution(1);
            text.setScrollFactor(0);
            text.setDepth(DEPTH.CREDITS_TEXT);
            return text;
        });

        // Close handler
        const closeCredits = () => {
            this.creditsVisible = false;
            this.creditsCloseCallback = null;
            overlay.destroy();
            panel.destroy();
            title.destroy();
            creditsTexts.forEach(text => text.destroy());
        };

        this.creditsVisible = true;
        this.creditsCloseCallback = closeCredits;

        overlay.on('pointerdown', closeCredits);
    }

    /**
     * Check if player is trying to interact with an NPC
     * @param {number} targetGridX - Target grid X position
     * @param {number} targetGridY - Target grid Y position
     */
    checkNPCInteraction(targetGridX, targetGridY) {
        // The Izakaya's configured table owns the bump before generic
        // counter/shop detection sees its placeholder furniture.
        if (this.drinkingGame && !this.dialogueManager.isVisible() &&
            this.drinkingGame.checkStart(targetGridX, targetGridY)) return;
        // somebody on the cell answers; a person without a fixture is the whole bump, and a
        // receptionist or clerk hands on the desk or counter they tend (issue #540)
        const bumped = { x: targetGridX, y: targetGridY };
        const next = this.npcManager.checkInteraction(targetGridX, targetGridY);
        if (!next) return;
        ({ x: targetGridX, y: targetGridY } = next);
        // bumping a streetcar standing at a stop is getting on it (issue #245)
        if (this.tramRide && !this.dialogueManager.isVisible() && this.tramRide.check(targetGridX, targetGridY)) return;
        // bumping an airport's gate or its departures board opens the flights (issue #218)
        if (this.airTravel && this.stationPicker && !this.dialogueManager.isVisible() && !this.airTravel.flying &&
            !(this.shop && this.shop.isVisible()) && this.roomManager.interactionAt(targetGridX, targetGridY, 'flights')) {
            this.stationPicker.show(this.roomManager.currentRoom, { flights: true });
            return;
        }
        // bumping the gondola at the foot of the wheel is one turn of it, and the view (issue #242)
        if (this.viewRide && !this.viewRide.riding && !this.dialogueManager.isVisible() &&
            !(this.shop && this.shop.isVisible()) && this.viewRide.check(targetGridX, targetGridY)) return;
        // bumping a vending machine / konbini counter or shelf / izakaya bar opens its store
        if (this.shop && !this.dialogueManager.isVisible()) {
            this.shop.checkShopInteraction(targetGridX, targetGridY);
        }
        // bumping a konbini's water cooler is a free cup of water (issue #209)
        if (this.shop && !this.dialogueManager.isVisible() && !this.shop.isVisible() &&
            this.roomManager.interactionAt(targetGridX, targetGridY, 'water')) {
            this.shop.drinkWater();
        }
        // bumping pond water casts a line (the fishing mini game)
        if (this.fishing && !this.dialogueManager.isVisible() && !this.shop.isVisible()) {
            this.fishing.checkStart(targetGridX, targetGridY);
        }
        // bumping a shrine's offering box or fortune stand: an offering, a fortune
        if (this.shrineVisit && !this.dialogueManager.isVisible() && !this.shop.isVisible()) {
            this.shrineVisit.check(targetGridX, targetGridY);
        }
        // bumping the palace's dais or its visitors' book: an audience requested, the book signed
        if (this.palaceVisit && !this.dialogueManager.isVisible() && !this.shop.isVisible()) {
            this.palaceVisit.check(targetGridX, targetGridY);
        }
        // bumping a tower lobby's reception desk (or its receptionist) or a lift: signed on for the job (issue #226), which floor (#452); an office computer: the shift (#454)
        if (this.career && !this.dialogueManager.isVisible() && !this.shop.isVisible()) {
            this.career.check(targetGridX, targetGridY, bumped);
        }
        // bumping a temple's incense burner, offering box or fortune drawers: smoke, a coin, a fortune
        if (this.templeVisit && !this.dialogueManager.isVisible() && !this.shop.isVisible()) {
            this.templeVisit.check(targetGridX, targetGridY);
        }
        // bumping a wall clock or calendar opens the time-travel picker
        if (!this.dialogueManager.isVisible() && !this.shop.isVisible() &&
            this.datePicker && !this.datePicker.isVisible()) {
            if (this.roomManager.interactionAt(targetGridX, targetGridY, 'clock')) {
                this.datePicker.show();
            }
        }
        // bumping what other players leave their mark on (the house guestbook, #561): the online site opens it,
        // offline it says its line
        if (this.shop && !this.dialogueManager.isVisible() && !this.shop.isVisible() &&
            !(this.datePicker && this.datePicker.isVisible())) {
            const social = this.roomManager.interactionAt(targetGridX, targetGridY, 'social');
            if (social && !OnlineSeam.call('bump', this, social) && social.say && this.shop.toastText() !== social.say) {
                this.shop.toast(social.say);
            }
        }
        // bumping a home's kotatsu, hearth, stove, television or bookshelf says one line - unless it is a stamp of
        // the stamp rally (#561: a station's stand, a landmark's fixture), which takes the day's stamp and says so
        if (this.shop && !this.dialogueManager.isVisible() && !this.shop.isVisible() &&
            !(this.datePicker && this.datePicker.isVisible()) && !Rally.bump(this, targetGridX, targetGridY)) {
            const flavour = this.roomManager.interactionAt(targetGridX, targetGridY, 'flavour');
            // the souvenir shelf says what is on it (#564)
            const say = flavour && (flavour.kind === 'souvenirs' && this.souvenirs ? this.souvenirs.say() : flavour.say);
            if (say && this.shop.toastText() !== say) this.shop.toast(say);
        }
    }

    /**
     * Check if player is on a transporter
     */
    checkTransporter() {
        // following another player on the online site (#561): their doors are taken after them, never our own
        if (this.led) return false;
        const playerPos = this.player.getGridPosition();
        if (this.roomManager.checkTransporter(playerPos)) return true;
        // walking up to the train (a board cell in a station) opens departures —
        // but never mid-ride (e.g. while the player is stepping off at arrival)
        const st = (this.config.stations || {})[this.roomManager.currentRoom];
        if (st && this.stationPicker && !(this.trainTravel && this.trainTravel.riding) &&
            st.board.some(([bx, by]) => bx === playerPos.x && by === playerPos.y)) {
            this.stationPicker.show(this.roomManager.currentRoom);
        }
        return false;
    }

    /**
     * Collision detection wrapper
     * @param {Character} character - Character to check collision for
     * @param {number} targetGridX - Target grid X
     * @param {number} targetGridY - Target grid Y
     * @param {number} fromGridX - Starting grid X
     * @param {number} fromGridY - Starting grid Y
     * @returns {boolean} True if movement is allowed
     */
    checkCollision(character, targetGridX, targetGridY, fromGridX, fromGridY) {
        // furniture to sit on stays blocked, but the player may step straight onto it (Seats)
        return this.collisionSystem.checkCollision(character, targetGridX, targetGridY, fromGridX, fromGridY) ||
            this.collisionSystem.checkSeatStep(character, this.roomManager.seatAt(targetGridX, targetGridY),
                targetGridX, targetGridY, fromGridX, fromGridY);
    }

    /**
     * Get sprite configuration from sprite system
     * @param {string} spriteKey - Sprite key
     * @returns {Object} Sprite configuration
     */
    getSpriteConfig(spriteKey) {
        return this.spriteSystem.getSpriteConfig(spriteKey);
    }

    /**
     * Get directional sprite key
     * @param {string} baseSpriteKey - Base sprite key
     * @param {string} direction - Direction
     * @returns {string} Directional sprite key
     */
    getDirectionalSpriteKey(baseSpriteKey, direction) {
        return this.spriteSystem.getDirectionalSpriteKey(baseSpriteKey, direction);
    }

    /**
     * Get directional flip information
     * @param {string} baseSpriteKey - Base sprite key
     * @param {string} direction - Direction
     * @returns {Object} Flip info {flipX, flipY}
     */
    getDirectionalFlipInfo(baseSpriteKey, direction) {
        return this.spriteSystem.getDirectionalFlipInfo(baseSpriteKey, direction);
    }

    /**
     * Main update loop
     */
    update() {
        this.inputHandler.handleInput();
        // a key still held against the offering box is the same bump, menu or no menu
        if (this.shrineVisit) this.shrineVisit.hold(this.inputHandler.heading());
        if (this.palaceVisit) this.palaceVisit.hold(this.inputHandler.heading());
        if (this.templeVisit) this.templeVisit.hold(this.inputHandler.heading());
        if (this.career) this.career.hold(this.inputHandler.heading());
        if (this.viewRide) this.viewRide.hold(this.inputHandler.heading());
        this.npcManager.hold(this.inputHandler.heading());
        // stop walk cycles on characters that didn't chain another step this
        // frame (player's own depth/anim are left to TrainTravel while riding)
        if (this.player && !(this.trainTravel && this.trainTravel.riding)) {
            this.player.settleIdle();
        }
        this.roomManager.rooms[this.roomManager.currentRoom].npcs.forEach(npc => npc.settleIdle());
        // in front of a landmark the camera looks up at it
        if (this.landmarkView) this.landmarkView.update();
        // a stitched city only keeps the tile sprites near the camera
        this.roomManager.updateStreaming();
        if (this.dayNight) this.dayNight.cullGlows();   // ...and the lamp halos
        if (this.ambientTrams) this.ambientTrams.update(this.game.loop.delta);
        if (this.tramRide) this.tramRide.update();   // the rider goes where the car went
        this.npcManager.update();     // walkers along their lines
        this.npcManager.updateLabels();
        if (this.playerNameLabel && this.player) {
            this.playerNameLabel.setPosition(
                this.player.sprite.x,
                this.player.sprite.y + this.player.lift - this.GRID_SIZE / 2 - 5
            );
            // not over the bowl while one is eaten at the counter (Slurp)
            this.playerNameLabel.setVisible(this.player.sprite.visible && this.npcManager.labelsShown() && !this.slurp.active);
        }
        this.updateCharacterDepths();
        if (this.bicycle) this.bicycle.update();
        this.seating.update();
        this.slurp.update(this.game.loop.delta);
        this.occlusion.update();
        if (this.debugManager) this.debugManager.update();
        if (this.music) this.music.update(this.game.loop.delta);
        // a player who has left their start cell is where they chose to be (resettleNewPlayer)
        const boot = this.bootStart;
        if (boot && this.player && !this.playerIsAt(boot)) this.bootStart = null;
        // where the player stands, for the next load (SavedPlace): district cells, like the painting below.
        // Only once they have stepped off where the game put them: a player who never moves starts beside
        // the cast again (or at the place saved before)
        if (this.player && !this.bootStart && !this.roomManager.isTransitioning) {
            const here = this.roomManager.currentRoom + ':' + this.player.gridX + ',' + this.player.gridY;
            if (this._placeCell !== here) {
                this._placeCell = here;
                SavedPlace.write(this.roomManager.localize(this.player.gridX, this.player.gridY));
            }
        }
        // Achievement "Paint the board": record the tile the player stands on.
        if (this.player && this.achievementManager) {
            const k = this.player.gridX + ',' + this.player.gridY;
            if (this._paintCell !== k) {
                this._paintCell = k;
                // painted per district, in the district's own cells — so
                // progress saved before the city was stitched still counts
                // (a cell two districts share is painted in both)
                for (const at of this.roomManager.districtsAt(this.player.gridX, this.player.gridY)) {
                    this.achievementManager.markVisited(at.room, at.x, at.y);
                }
                // walking into another district of a stitched city
                if (this.hudText && this.roomManager.currentDistrict() !== this.hudDistrict) this.updateHUD();
            }
        }
    }

    /**
     * Y-sort the player and NPCs by their feet position so they render in
     * front of objects below them and behind objects above them. Matches the
     * feet-based depth used for standing tiles in RoomManager.loadLayer.
     */
    updateCharacterDepths() {
        // While riding, TrainTravel owns the player's depth (it renders him in the
        // train doorway, above the train, as he steps off) — don't sink him back.
        if (this.player && !(this.trainTravel && this.trainTravel.riding))
            this.player.sprite.setDepth(this.feetDepth(this.player.sprite));
        const npcs = this.roomManager.rooms[this.roomManager.currentRoom].npcs;
        npcs.forEach(npc => npc.sprite.setDepth(this.feetDepth(npc.sprite, npc.depthRows)));
    }

    /**
     * The depth of a character standing where `sprite` is, by its feet. An NPC's `depthRows`
     * sorts them that many rows nearer: staff in an aisle the counter's picture covers (#540).
     * The online site's other players are sorted by it too (#561).
     */
    feetDepth(sprite, rows = 0) {
        const GS = this.GRID_SIZE;
        return this.roomManager.yDepth(((sprite.y + GS / 2) / GS + rows) * 10 + 5);
    }
}
