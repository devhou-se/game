class MenuManager {
    constructor(scene) {
        this.scene = scene;
        this.visible = false;
        this.selectedIndex = 0;
        this.options = [];

        this.create();
    }

    /**
     * The menu's rows for a signed-in online player (#559): no Character (the
     * online site plays the custom character only), then Players (who is
     * online, and hiding them: #561) and Sign Out before Credits.
     */
    static forOnline(options) {
        const out = options.filter((o) => o.text !== 'Character');
        const credits = out.findIndex((o) => o.text === 'Credits');
        const players = { text: 'Players', action: () => window.Online.players() };
        const signOut = { text: 'Sign Out', action: () => window.Online.signOut() };
        out.splice(credits < 0 ? out.length : credits, 0, players, signOut);
        return out;
    }

    /**
     * The menu's rows for where the player is (#564): `online` (signed in on the online site: forOnline),
     * `prologue` (getting ready in San Franbourne: Time Travel is hidden, Checklist is in its place) and
     * `canSkip` (the prologue offline: Skip Prologue before Credits, which asks first — `skip` is the action
     * on the second press). The same rows otherwise.
     */
    static rows(options, ctx) {
        const c = ctx || {};
        let out = c.online ? MenuManager.forOnline(options) : options.slice();
        if (c.prologue) {
            out = out.map((o) => (o.text === 'Time Travel' ? { text: 'Checklist', action: c.checklist } : o));
            if (c.canSkip) {
                const credits = out.findIndex((o) => o.text === 'Credits');
                out.splice(credits < 0 ? out.length : credits, 0, { text: 'Skip Prologue', skip: c.skip });
            }
        }
        return out;
    }

    /** Lay the menu out again for the rows that fit now (the prologue began or ended, #564). */
    rebuild() {
        const was = this.visible;
        if (was) this.hide();
        this.overlay.destroy();
        this.container.destroy(true);
        this.titleText.destroy();
        this.options.forEach(o => o.textObject.destroy());
        this.create();
        if (was) this.show();
    }

    create() {
        // Semi-transparent background overlay
        this.overlay = this.scene.add.graphics();
        this.overlay.fillStyle(0x000000, 0.85);
        this.overlay.fillRect(0, 0, this.scene.cameras.main.width, this.scene.cameras.main.height);
        this.overlay.setScrollFactor(0);
        this.overlay.setDepth(2000);
        this.overlay.setInteractive(
            new Phaser.Geom.Rectangle(0, 0, this.scene.cameras.main.width, this.scene.cameras.main.height),
            Phaser.Geom.Rectangle.Contains
        );
        this.overlay.on('pointerdown', () => this.hide());

        // Menu container
        this.container = this.scene.add.container(0, 0);
        this.container.setScrollFactor(0);
        this.container.setDepth(2001);

        // Menu options
        const menuOptions = [
            { text: 'Items', action: () => this.scene.shop.showInventory() },
            { text: 'Character', action: () => this.scene.characterSelect.show() },
            { text: 'Create Character', action: () => this.scene.characterCreator.show() },
            { text: 'Achievements', action: () => this.scene.showAchievements() },
            { text: 'Stamp Card', action: () => this.scene.showStampCard() },
            { text: 'Career', action: () => this.scene.showCareer() },
            { text: 'Time Travel', action: () => this.scene.datePicker.show() },
            { text: 'Map', action: () => this.scene.showMap() },
            { text: 'How to Play', action: () => this.scene.intro.show() },
            // a setting, not a screen: flips in place and the menu stays open
            { label: () => `Voices: ${this.scene.voice.isMuted() ? 'OFF' : 'ON'}`,
              action: () => this.scene.voice.toggleMuted(), keepOpen: true },
            { text: 'Credits', action: () => this.scene.showCredits() }
        ];
        // signed in on the online site (#559): the custom character only, and a way to sign out;
        // getting ready in San Franbourne (#564): the Checklist for Time Travel, and offline a way to skip it
        const journey = this.scene.journey;
        const rows = MenuManager.rows(menuOptions, {
            online: typeof window !== 'undefined' && !!window.Online && !!window.Online.user,
            prologue: !!journey && journey.inPrologue(),
            canSkip: !!journey && journey.canSkip(),
            checklist: () => this.scene.showChecklist(),
            skip: () => journey.skip(),
        });
        // Skip Prologue asks first: the first press says so and keeps the menu open, the second skips
        for (const row of rows) {
            if (!row.skip) continue;
            let armed = false;
            row.label = () => (armed ? 'Skip? Press again' : 'Skip Prologue');
            row.keepOpen = true;
            row.action = () => {
                if (!armed) { armed = true; return; }
                armed = false;
                this.hide();
                row.skip();
            };
            row.disarm = () => { armed = false; };
        }
        menuOptions.splice(0, menuOptions.length, ...rows);

        // Menu panel (sized to fit however many options exist)
        const panelWidth = 360;
        const panelHeight = 110 + menuOptions.length * 50;
        const panelX = (this.scene.cameras.main.width - panelWidth) / 2;
        const panelY = (this.scene.cameras.main.height - panelHeight) / 2;

        const panel = this.scene.add.graphics();
        panel.fillStyle(0x1a1a1a, 1);
        panel.fillRect(panelX, panelY, panelWidth, panelHeight);
        panel.lineStyle(2, 0x666666, 1);
        panel.strokeRect(panelX, panelY, panelWidth, panelHeight);
        this.container.add(panel);

        // Menu title
        this.titleText = this.scene.add.text(
            this.scene.cameras.main.width / 2,
            panelY + 30,
            'MENU',
            {
                fontSize: '32px',
                fill: '#ffffff',
                fontFamily: 'PixelOperatorMonoBold'
            }
        );
        this.titleText.setOrigin(0.5, 0.5);
        this.titleText.setResolution(1);
        this.titleText.setScrollFactor(0);
        this.titleText.setDepth(2002);
        this.titleText.setVisible(false);

        const startY = panelY + 80;
        const spacing = 50;

        this.options = [];

        menuOptions.forEach((option, index) => {
            const optionText = this.scene.add.text(
                this.scene.cameras.main.width / 2,
                startY + (index * spacing),
                option.label ? option.label() : option.text,
                {
                    fontSize: '32px',
                    fill: '#ffffff',
                    fontFamily: 'PixelOperatorMono'
                }
            );
            optionText.setOrigin(0.5, 0.5);
            optionText.setResolution(1);
            optionText.setScrollFactor(0);
            optionText.setDepth(2002);
            optionText.setInteractive({ useHandCursor: true });
            optionText.setVisible(false);

            // Store reference with action
            this.options.push({
                textObject: optionText,
                action: option.action,
                label: option.label,
                keepOpen: !!option.keepOpen,
                disarm: option.disarm || null,
                index: index
            });

            // Hover effects
            optionText.on('pointerover', () => {
                this.select(index);
            });
            optionText.on('pointerdown', () => {
                // a touch has no hover before it: pick the tapped row first
                this.select(index);
                this.activate();
            });
        });

        // Hide menu initially
        this.container.setVisible(false);
        this.overlay.setVisible(false);
    }

    toggle() {
        if (this.visible) {
            this.hide();
        } else {
            this.show();
        }
    }

    show() {
        this.options.forEach(option => { if (option.disarm) option.disarm(); });
        this.visible = true;
        this.overlay.setVisible(true);
        this.container.setVisible(true);
        this.titleText.setVisible(true);
        this.options.forEach(option => {
            if (option.label) option.textObject.setText(option.label());
            option.textObject.setVisible(true);
        });
        this.selectedIndex = 0;
        this.updateSelection();
    }

    hide() {
        this.visible = false;
        this.overlay.setVisible(false);
        this.container.setVisible(false);
        this.titleText.setVisible(false);
        this.options.forEach(option => option.textObject.setVisible(false));
    }

    select(index) {
        this.selectedIndex = index;
        this.updateSelection();
    }

    updateSelection() {
        // Update visual feedback for all menu options
        this.options.forEach((option, index) => {
            if (index === this.selectedIndex) {
                option.textObject.setFill('#ffff00');
            } else {
                option.textObject.setFill('#ffffff');
            }
        });
    }

    activate() {
        const selectedOption = this.options[this.selectedIndex];
        if (selectedOption) {
            selectedOption.action();
            if (!this.visible) return;   // the action closed the menu itself (Skip Prologue)
            if (selectedOption.keepOpen) {
                selectedOption.textObject.setText(selectedOption.label());
            } else {
                this.hide();
            }
        }
    }

    selectPrevious() {
        this.selectedIndex = (this.selectedIndex - 1 + this.options.length) % this.options.length;
        this.updateSelection();
    }

    selectNext() {
        this.selectedIndex = (this.selectedIndex + 1) % this.options.length;
        this.updateSelection();
    }

    isVisible() {
        return this.visible;
    }
}
