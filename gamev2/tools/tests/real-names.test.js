// Names on signs (#529, docs/generators-and-checks.md): a sign that copies a real thing carries its real
// name; the look-alike rule is gone from the tools and docs; the ad boards that imitated a chain or a drink
// name the real one.
module.exports = ({ test, assert, fs, path, GV2, require }) => {
    const png = require('./png');
    const src = (f) => fs.readFileSync(path.join(GV2, 'tools', f), 'utf8');
    const hex = (data, p) => data.readUIntBE(p, 3).toString(16).padStart(6, '0');

    test('signs: a sign that copies a real thing carries its name (#529)', () => {
        const WORDS = {
            'generate_asahikawa_art.py': [["'ASAHIYAMA'"], ["'ASAHI'"]],
            'generate_osaka_art.py': [['かに道楽', '大阪王将', '金龍', '串かつ だるま', 'ビリケン', "'HITACHI'", 'ＨＥＰ　ＦＩＶＥ', 'def chef('],
                ['SEAFOOD', 'ＧＹＯＺＡ', 'def oni(', "'福'"]],
            'generate_sapporo_art.py': [['ラーメン横丁'], []],
            'generate_sendai_art.py': [["'NIKKA'"], ["'WHISKY'"]],
            'generate_sendai_town_art.py': [["'NIKKA'", 'クリスロード'], ["'DISTILLERY'", "'KEYAKI'"]],
            'generate_kanazawa_art.py': [['箔一'], ["'HAKU'"]],
            'generate_fukuoka_town_art.py': [["'STARBUCKS'"], []],
        };
        for (const [file, [has, hasNot]] of Object.entries(WORDS)) {
            const s = src(file);
            for (const w of has) assert.ok(s.includes(w), `${file} does not letter ${w}`);
            for (const w of hasNot) assert.ok(!s.includes(w), `${file} still letters ${w}`);
        }
        // the zoo gate as drawn: ZOO moved east past the longer name, the penguin badge gone
        const { width, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', 'zoo-gate_0_0.png')));
        let zoo = 0, west = 0, badge = 0;
        for (let y = 58; y <= 85; y++) for (let x = 0; x < width; x++) {
            const p = (y * width + x) * 4;
            if (data[p + 3] && hex(data, p) === 'c6a663') { zoo++; if (x < 236) west++; }
        }
        for (let y = 52; y <= 92; y++) for (let x = 164; x <= 200; x++) {
            const p = (y * width + x) * 4;
            if (data[p + 3] && hex(data, p) === '191c2a') badge++;
        }
        assert.ok(zoo > 0, 'the zoo gate has no gold ZOO');
        assert.strictEqual(west, 0, 'gold in the lettering rows west of ZOO: the old layout');
        assert.strictEqual(badge, 0, 'the penguin badge is still on the zoo gate');
    });

    test('signs: no tool or doc states the look-alike rule (#529)', () => {
        const files = [
            ...fs.readdirSync(path.join(GV2, 'tools')).filter((f) => f.endsWith('.py')).map((f) => path.join(GV2, 'tools', f)),
            ...fs.readdirSync(path.join(GV2, 'docs')).filter((f) => f.endsWith('.md')).map((f) => path.join(GV2, 'docs', f)),
        ];
        for (const f of files) {
            assert.ok(!/look-alike (name|sign)|no real brand/i.test(fs.readFileSync(f, 'utf8')), `${path.basename(f)} states the look-alike rule`);
        }
        assert.ok(/^### Names on signs$/m.test(fs.readFileSync(path.join(GV2, 'docs', 'generators-and-checks.md'), 'utf8')),
            'generators-and-checks.md has no Names on signs section');
    });

    test('ads: the boards that named a look-alike name the real one (#529)', () => {
        const s = src('generate_ads.py');
        for (const w of ['アサヒ', 'カラオケ館', 'ヤマダ電機', '餃子の王将', 'ゼロ -196', 'ニッカ']) assert.ok(s.includes(w), `the ad pool has no ${w}`);
        for (const w of ['電器のヤマ', 'カラオケ星']) assert.ok(!s.includes(w), `the ad pool still has ${w}`);
    });
};
