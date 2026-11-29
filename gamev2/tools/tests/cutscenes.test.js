// The riding pictures' shared blocks, src/Cutscene.js (#435): the train ride and the flight are built
// from the same stage, cabin, seat, sway and fade, the lift and the wheel from the same stage, and the
// stage is a view-sized backdrop to UIScale so nothing that runs off the view gets the picture squeezed.
module.exports = ({ test, assert, fs, path, GV2, game, load }) => {
    if (game('typeof Cutscene') === 'undefined') load('Cutscene.js');
    const C = game('Cutscene');
    const src = (f) => fs.readFileSync(path.join(GV2, f), 'utf8');

    test('the cabin pictures are magnified with the world, never past the height of the view', () => {
        const scale = C.cabinScale;
        assert.strictEqual(scale(1, 960, 480), 1, 'desktop: as authored');
        assert.strictEqual(scale(undefined, 960, 480), 1, 'no UIScale: as authored');
        assert.strictEqual(scale(1.5, 960, 480), 1.5, 'tablet: as far as the world is zoomed');
        assert.strictEqual(scale(2, 960, 480), 2, 'landscape phone: the car fills the height');
        assert.strictEqual(scale(2, 960, 600), 1.6, 'a taller car stops at the height of the view');
        assert.strictEqual(scale(2, 400, 480), 1, 'never shrunk');
    });

    test('a cabin picture is framed at 2k, centred, on whole canvas px (#435)', () => {
        const cases = [1, 1.25, 1.5, 1.75, 2].map((z) => [z, 1280, 960]).concat([[1, 612, 960], [1, 613, 960], [2, 613, 960]]);
        for (const [zoom, W, H] of cases) {
            const f = C.cabinFrame(zoom, W, H, 728, 240), at = `zoom ${zoom} in ${W}x${H}`;
            assert.strictEqual(f.k, zoom, at);
            assert.strictEqual(f.width, 1456 * f.k, at);
            assert.strictEqual(f.height, 480 * f.k, at);
            assert.ok(Number.isInteger(f.left) && Number.isInteger(f.top), `${at}: left ${f.left}, top ${f.top}`);
            assert.ok(Number.isInteger(4 * f.k), `${at}: one art px is ${4 * f.k} canvas px`);
            assert.ok(Math.abs(f.left + f.width / 2 - W / 2) <= 0.5, `${at}: centred`);
        }
    });

    test('the sway steps whole pixels, from 0 to the sway and never back while it rises (#435)', () => {
        for (const px of [3, 3.75, 4, 6]) {
            let last = -1;
            for (let i = 0; i <= 100; i++) {
                const dy = C.swayStep(i / 100, px);
                assert.ok(Number.isInteger(dy), `${dy} at ${i / 100} of ${px}`);
                assert.ok(dy >= last, `falls at ${i / 100} of ${px}`);
                last = dy;
            }
            assert.strictEqual(C.swayStep(0, px), 0);
            assert.strictEqual(C.swayStep(1, px), Math.round(px));
        }
    });

    test('the stage is a view-sized backdrop to UIScale whatever is added to it (#435)', () => {
        const made = [];
        const obj = () => {
            const o = { children: [], calls: {} };
            for (const m of ['setDepth', 'setScrollFactor', 'setOrigin']) o[m] = (...a) => { o.calls[m] = a; return o; };
            o.add = (child) => { o.children.push(child); return o; };
            made.push(o);
            return o;
        };
        const scene = { cameras: { main: { width: 612, height: 960 } }, add: { container: () => obj(), rectangle: (...a) => Object.assign(obj(), { args: a }) } };
        const { c, W, H } = C.stage(scene);
        assert.deepStrictEqual([W, H], [612, 960]);
        assert.deepStrictEqual(c.calls.setDepth, [3000]);
        assert.deepStrictEqual(c.calls.setScrollFactor, [0]);
        assert.strictEqual(c.children.length, 1, 'the dark surround');
        assert.deepStrictEqual(c.children[0].args, [0, 0, 612, 960, C.SURROUND]);
        c.add({ x: -5000, width: 20000 });
        let got = null;
        c.getBounds({ setTo: (...a) => { got = a; return got; } });
        assert.deepStrictEqual(got, [0, 0, 612, 960]);
    });

    test('the train and plane pictures are 2x art, 728x240 (#435)', () => {
        const png = require(path.join(GV2, 'tools', 'png.js'));
        for (const key of ['train-interior-wood', 'train-interior-metro', 'plane-interior']) {
            const im = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([im.width, im.height], [728, 240], key);
            const px = (x, y) => im.data.readUInt32BE((y * im.width + x) * 4);
            for (let y = 0; y < im.height; y += 2) {
                for (let x = 0; x < im.width; x += 2) {
                    const a = px(x, y);
                    if (px(x + 1, y) !== a || px(x, y + 1) !== a || px(x + 1, y + 1) !== a) assert.fail(`${key}: the 2x2 block at ${x},${y} is not one colour`);
                }
            }
        }
    });

    test('one copy of each block: the rides build their pictures from Cutscene (#435)', () => {
        const cut = src('src/Cutscene.js');
        assert.ok(cut.includes('c.getBounds = (out) => (out || new Phaser.Geom.Rectangle()).setTo(0, 0, W, H);'));
        for (const f of ['TrainTravel.js', 'AirTravel.js', 'ViewRide.js']) {
            const s = src('src/' + f);
            for (const no of ['add.container(', 'getBounds', 'cutsceneScale']) assert.ok(!s.includes(no), `${f} has ${no}`);
        }
        for (const f of ['TrainTravel.js', 'AirTravel.js']) {
            const s = src('src/' + f);
            for (const yes of ['Cutscene.cabin(', 'Cutscene.seat(', 'Cutscene.show(']) assert.ok(s.includes(yes), `${f} calls ${yes}`);
            assert.ok(!s.includes('yoyo'), `${f} tweens y itself`);
        }
        assert.ok(src('src/ViewRide.js').includes('Cutscene.stage(scene)'));
        const html = src('index.html'), at = html.indexOf("'src/Cutscene.js'");
        assert.ok(at > 0 && at < html.indexOf("'src/TrainTravel.js'"), 'index.html loads Cutscene.js before TrainTravel.js');
    });
};
