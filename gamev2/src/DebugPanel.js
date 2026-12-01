/**
 * DebugPanel - debug mode's panel (DebugManager): a DOM column docked on the
 * right of the window, made for a desktop. From 1920 px of window width it
 * sits in the bar beside the canvas; on a narrower window it lies over the
 * canvas's right edge and its header collapses it. It is not a Phaser
 * object: UIScale, Viewport and the overlay list do not apply to it.
 *
 * DOM only: every decision is a call into the DebugManager. Keys typed in its
 * fields never reach the game (as CharacterCreator's name input), and a click
 * on a button, a checkbox or a list gives the focus back, so WASD walks again
 * at once. Text goes in with textContent: flag notes and room names are data.
 * At load this file only defines the class (the build and the unit tests
 * evaluate the script list where there is no document).
 */
class DebugPanel {
    constructor(debug) {
        this.debug = debug;
        this.scene = debug.scene;
        this.fields = {};          // name -> element
        this.shownInfo = debug.info;
        this.shownDistrict = null;
        DebugPanel.addStyle();

        const root = this.root = this.el('div', { id: 'debug-panel' });
        const head = this.el('div', { className: 'dbg-head' }, root);
        this.el('b', { textContent: 'DEBUG' }, head);
        this.collapse = this.el('button', { name: 'collapse', type: 'button' }, head);
        this.statusLine = this.el('span', { className: 'dbg-status' }, head);
        this.statusLine.dataset.debug = 'status';
        this.body = this.el('div', { className: 'dbg-body' }, root);

        this.buildWhere();
        this.buildCell();
        this.buildTeleport();
        this.buildState();
        this.buildWorld();
        this.buildFlags();
        this.listen();
        this.paintCollapsed();
        document.body.appendChild(root);
        this.sync();
        this.renderCell();
    }

    static addStyle() {
        if (document.getElementById('debug-panel-style')) return;
        const style = document.createElement('style');
        style.id = 'debug-panel-style';
        style.textContent = [
            '#debug-panel { position: fixed; top: 0; right: 0; bottom: 0; width: 320px; z-index: 2000;',
            '  overflow-y: auto; box-sizing: border-box; background: rgba(16,20,24,.95); color: #ddd;',
            '  font: 12px/1.5 monospace; border-left: 2px solid #00ff66; padding: 6px 8px; }',
            '#debug-panel.dbg-collapsed { bottom: auto; width: auto; border-bottom: 2px solid #00ff66; }',
            '#debug-panel.dbg-collapsed .dbg-body, #debug-panel.dbg-collapsed .dbg-status { display: none; }',
            '#debug-panel .dbg-head { display: flex; gap: 8px; align-items: baseline; }',
            '#debug-panel .dbg-head b { color: #00ff66; }',
            '#debug-panel .dbg-status { color: #ffff66; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; }',
            '#debug-panel details { margin-top: 6px; border-top: 1px solid #334; padding-top: 2px; }',
            '#debug-panel summary { color: #00ff66; cursor: pointer; }',
            '#debug-panel .dbg-lines { white-space: pre-wrap; word-break: break-all; }',
            '#debug-panel .dbg-hint { color: #888; }',
            '#debug-panel label { display: flex; gap: 6px; align-items: center; margin: 2px 0; }',
            '#debug-panel label > span { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }',
            '#debug-panel input, #debug-panel select, #debug-panel button { font: inherit; color: #eee;',
            '  background: #0b0e11; border: 1px solid #445; padding: 1px 4px; box-sizing: border-box; }',
            '#debug-panel input[type=number] { width: 80px; }',
            '#debug-panel input[type=checkbox] { width: auto; }',
            '#debug-panel select[name=room] { width: 100%; }',
            '#debug-panel input[name=room-filter] { width: 100%; }',
            '#debug-panel button { cursor: pointer; }',
            '#debug-panel button:hover { border-color: #00ff66; }',
            '#debug-panel .dbg-row { display: flex; gap: 6px; align-items: center; margin: 4px 0; }',
        ].join('\n');
        document.head.appendChild(style);
    }

    /** A new element with `props`, appended to `parent` when given. */
    el(tag, props, parent) {
        const e = document.createElement(tag);
        Object.assign(e, props || {});
        if (parent) parent.appendChild(e);
        return e;
    }

    section(title) {
        const d = this.el('details', { open: true }, this.body);
        this.el('summary', { textContent: title }, d);
        return d;
    }

    /** A labelled input: `<label><span>text</span><input></label>`. */
    field(parent, text, props) {
        const label = this.el('label', {}, parent);
        if (props.type === 'checkbox') {
            const input = this.el('input', props, label);
            this.el('span', { textContent: text }, label);
            this.fields[props.name] = input;
            return input;
        }
        this.el('span', { textContent: text }, label);
        const { tag, ...rest } = props;
        const input = this.el(tag || 'input', rest, label);
        this.fields[props.name] = input;
        return input;
    }

    buildWhere() {
        const d = this.section('Where');
        this.whereLines = this.el('div', { className: 'dbg-lines' }, d);
        this.whereLines.dataset.debug = 'where';
    }

    buildCell() {
        const d = this.section('Cell');
        this.cellLines = this.el('div', { className: 'dbg-lines' }, d);
        this.cellLines.dataset.debug = 'cell';
        this.el('div', { className: 'dbg-hint', textContent: 'click a cell to pin it' }, d);
    }

    buildTeleport() {
        const d = this.section('Teleport');
        const filter = this.el('input', { name: 'room-filter', type: 'text', placeholder: 'filter rooms…', autocomplete: 'off' }, d);
        this.fields['room-filter'] = filter;
        const room = this.el('select', { name: 'room', size: 8 }, d);
        this.fields.room = room;
        const row = this.el('div', { className: 'dbg-row' }, d);
        this.el('span', { textContent: 'cell' }, row);
        this.fields.x = this.el('input', { name: 'x', type: 'number', placeholder: 'arrival', min: 0 }, row);
        this.fields.y = this.el('input', { name: 'y', type: 'number', placeholder: 'arrival', min: 0 }, row);
        this.el('button', { name: 'go', type: 'button', textContent: 'go' }, row);
        this.field(d, 'click teleports', { name: 'clickTravel', type: 'checkbox' });
        this.field(d, 'map click travel', { name: 'mapTravel', type: 'checkbox' });
        this.field(d, 'open world (no rail pass)', { name: 'openWorld', type: 'checkbox' });
        this.fillRooms('');
    }

    fillRooms(filter) {
        const select = this.fields.room, here = this.scene.roomManager.currentDistrict();
        const keep = select.value;
        select.textContent = '';
        for (const r of DebugManager.roomList(this.scene.config, filter)) {
            this.el('option', { value: r.key, textContent: r.name ? `${r.key} — ${r.name}` : r.key }, select);
        }
        const values = Array.from(select.options).map(o => o.value);
        select.value = values.includes(keep) ? keep : values.includes(here) && !filter ? here : (values[0] || '');
    }

    buildState() {
        const d = this.section('State');
        this.field(d, 'wallet ¥', { name: 'money', type: 'number', min: 0 });
        this.field(d, 'energy', { name: 'energy', type: 'number', min: 0, max: Energy.MAX });
        const job = this.field(d, 'job', { name: 'job', tag: 'select' });
        this.el('option', { value: '', textContent: 'none' }, job);
        for (const j of Career.JOBS) this.el('option', { value: j.id, textContent: j.name }, job);
        this.field(d, 'tickets merged', { name: 'merged', type: 'number', min: 0 });
        this.el('div', { className: 'dbg-hint', textContent: 'items (0-99)' }, d);
        this.itemIds = this.scene.shop.catalogue.filter(i => !Shop.eatsIn(i)).map(i => i.id);
        for (const id of this.itemIds) {
            const item = this.scene.shop.itemById(id);
            this.field(d, item.name || id, { name: 'item:' + id, type: 'number', min: 0, max: 99 });
        }
    }

    buildWorld() {
        const d = this.section('World');
        const tod = this.field(d, 'time of day', { name: 'tod', tag: 'select' });
        for (const v of ['auto', 'day', 'dusk', 'night', 'dawn']) this.el('option', { value: v, textContent: v }, tod);
        this.field(d, 'game date', { name: 'date', type: 'date' });
        this.field(d, 'collision + flags', { name: 'grid', type: 'checkbox' });
        this.field(d, 'noclip', { name: 'noclip', type: 'checkbox' });
        this.field(d, 'fast hunger', { name: 'fastHunger', type: 'checkbox' });
    }

    buildFlags() {
        const d = this.section('Flags');
        this.field(d, 'N/E/X keys', { name: 'flagKeys', type: 'checkbox' });
        const row = this.el('div', { className: 'dbg-row' }, d);
        this.el('button', { name: 'note', type: 'button', textContent: 'note' }, row);
        this.el('button', { name: 'export', type: 'button', textContent: 'export' }, row);
        this.el('button', { name: 'clear', type: 'button', textContent: 'clear' }, row);
        this.flagLines = this.el('div', { className: 'dbg-lines' }, d);
    }

    // ---- events ----

    static isField(t) {
        return !!t && ['INPUT', 'SELECT', 'TEXTAREA'].includes(t.tagName);
    }

    listen() {
        const root = this.root, kb = this.scene.input.keyboard;
        const keys = (e) => {
            if (!DebugPanel.isField(e.target)) return;
            // keep typed keys (WASD, arrows, space, enter, ESC…) away from Phaser, which listens on window
            e.stopPropagation();
            if (e.type !== 'keydown') return;
            if (e.key === 'Enter' && e.target.tagName === 'INPUT' && e.target.type !== 'checkbox') e.target.blur();
            if (e.key === 'Escape') {
                if (e.target.name !== 'room-filter') this.syncField(e.target, true);
                e.target.blur();
            }
        };
        ['keydown', 'keyup', 'keypress'].forEach(type => root.addEventListener(type, keys));
        root.addEventListener('focusin', (e) => {
            if (DebugPanel.isField(e.target) && kb.disableGlobalCapture) kb.disableGlobalCapture();
        });
        root.addEventListener('focusout', (e) => {
            if (DebugPanel.isField(e.target) && kb.enableGlobalCapture) kb.enableGlobalCapture();
        });
        root.addEventListener('input', (e) => {
            if (e.target.name === 'room-filter') this.fillRooms(e.target.value);
        });
        root.addEventListener('change', (e) => {
            const t = e.target;
            if (!DebugPanel.isField(t)) return;
            this.commit(t);
            if (t.tagName === 'SELECT' || t.type === 'checkbox') this.blur();
        });
        root.addEventListener('click', (e) => {
            const b = e.target.closest('button');
            if (!b || !root.contains(b)) return;
            this.press(b.name);
            this.blur();
        });
        root.addEventListener('dblclick', (e) => {
            if (e.target.tagName === 'OPTION') this.go(e.target.value);
        });
    }

    blur() {
        const a = document.activeElement;
        if (a && this.root.contains(a) && a.blur) a.blur();
    }

    press(name) {
        const debug = this.debug;
        if (name === 'collapse') {
            debug.set('panel', !debug.settings.panel);
            this.paintCollapsed();
        } else if (name === 'go') this.go(this.fields.room.value);
        else if (name === 'note') debug.addNote();
        else if (name === 'export') debug.exportCSV();
        else if (name === 'clear') debug.clearFlags();
        this.sync();
    }

    go(room) {
        if (!room) return this.status('pick a room');
        const num = (f) => (f.value === '' ? undefined : Number(f.value));
        this.status(this.debug.teleport(room, num(this.fields.x), num(this.fields.y)));
    }

    /** A field's change, applied to the game. */
    commit(t) {
        const debug = this.debug, f = this.fields, name = t.name;
        const edit = (fn) => this.status(debug.edit(fn));
        if (name === 'money') edit(s => DebugManager.setMoney(s, t.value));
        else if (name === 'energy') edit(s => DebugManager.setEnergy(s, t.value));
        else if (name === 'merged' && !f.job.value) this.status('pick a job first');
        else if (name === 'job' || name === 'merged') edit(s => DebugManager.setCareer(s, f.job.value, name === 'job' ? '' : f.merged.value));
        else if (name.startsWith('item:')) edit(s => DebugManager.setItem(s, name.slice(5), t.value));
        else if (name === 'tod') debug.setTod(t.value === 'auto' ? null : t.value);
        else if (name === 'date') setGameDate(t.value);
        else if (name === 'fastHunger') this.scene.shop.energyDrain = t.checked ? Energy.DEBUG_FACTOR : 1;
        else if (['clickTravel', 'mapTravel', 'openWorld', 'grid', 'noclip', 'flagKeys'].includes(name)) debug.set(name, t.checked);
        else return;
        this.sync();
    }

    paintCollapsed() {
        const open = !!this.debug.settings.panel;
        this.root.classList.toggle('dbg-collapsed', !open);
        this.collapse.textContent = open ? 'hide' : 'show';
    }

    // ---- painting ----

    status(text) {
        this.statusLine.textContent = text || '';
        this.statusLine.title = text || '';
    }

    lines(el, rows) {
        el.textContent = rows.join('\n');
    }

    /** What the game holds for a field, as the field's value (checkboxes: checked). */
    gameValue(name) {
        const shop = this.scene.shop, s = this.debug.settings;
        if (name === 'money') return String(shop.money);
        if (name === 'energy') return String(Math.round(shop.energy));
        if (name === 'job') return shop.career ? shop.career.job : '';
        if (name === 'merged') { const r = Career.recordOf(shop.career); return r ? String(r.merged) : ''; }
        if (name.startsWith('item:')) return String(shop.items[name.slice(5)] || 0);
        if (name === 'tod') return s.tod || 'auto';
        if (name === 'date') return typeof gameDate === 'function' ? gameDate() : '';
        if (name === 'fastHunger') return shop.energyDrain > 1;
        if (name in s) return !!s[name];
        return undefined;
    }

    syncField(el, force) {
        if (!force && el === document.activeElement) return;
        const v = this.gameValue(el.name);
        if (v === undefined) return;
        if (el.type === 'checkbox') el.checked = !!v;
        else if (el.value !== v) el.value = v;
    }

    sync() {
        const debug = this.debug;
        this.lines(this.whereLines, debug.where().map(([k, v]) => `${k.padEnd(7)}${v}`));
        const recent = debug.flags.slice(-4).map(f => `${f.room} ${f.x},${f.y}: ${f.note || '(flag)'}`);
        this.lines(this.flagLines, recent.length ? recent : ['no flags']);
        for (const name in this.fields) this.syncField(this.fields[name]);
        if (debug.info !== this.shownInfo) { this.shownInfo = debug.info; this.status(debug.info); }
        // the list follows the player from district to district unless something else is picked
        const here = this.scene.roomManager.currentDistrict();
        if (here !== this.shownDistrict) {
            const select = this.fields.room;
            if (select !== document.activeElement && (!select.value || select.value === this.shownDistrict) &&
                Array.from(select.options).some(o => o.value === here)) select.value = here;
            this.shownDistrict = here;
        }
    }

    renderCell() {
        const c = this.debug.cell;
        if (!c) { this.lines(this.cellLines, ['(move the mouse over the map)']); return; }
        const out = [`cell ${c.x},${c.y}` + (c.room !== this.scene.roomManager.currentRoom || c.lx !== c.x || c.ly !== c.y ? ` = ${c.room} (${c.lx},${c.ly})` : '') +
            (this.debug.pinned ? '  pinned' : '')];
        out.push(c.blocked ? 'blocked' : 'walkable');
        out.push(...(c.tiles.length ? c.tiles : ['(no tiles)']));
        if (c.door) out.push(`door → ${c.door.targetRoom} (${c.door.targetX},${c.door.targetY})`);
        if (c.bump) out.push(`bump: ${c.bump.kind}${c.bump.group ? ' / ' + c.bump.group : ''}`);
        if (c.seat) out.push('seat');
        if (c.npc) out.push(`npc: ${c.npc.name}${c.npc.homeRoom ? ' of ' + c.npc.homeRoom : ''}${c.npc.staff ? ' (staff)' : c.npc.local ? ' (local)' : ''}`);
        if (c.flag) out.push(`flag: ${c.flag}`);
        this.lines(this.cellLines, out);
    }

    destroy() {
        this.root.remove();
        const kb = this.scene.input.keyboard;
        if (kb.enableGlobalCapture) kb.enableGlobalCapture();
    }
}
