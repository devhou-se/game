# Sapporo: Tanukikoji's shop modules and south row in the house look (#365, part 2 of 4 of #305, part of #289)

## Context

`gamev2/tools/generate_sapporo_art.py` draws the three shop modules of Tanukikoji's north row
(`tanukikoji-shop-souvenir_0_0`, `-crab_0_0`, `-drug_0_0`, 3x4 cells each) and the two backs of its south row
(`tanukikoji-south-row-a_0_0`, `-b_0_0`, 3x3). Below the eaves they predate the house look ("House look:
GuttyKreum" in `gamev2/docs/generators-and-checks.md`, helpers in `gamev2/tools/house_look.py`): flat fills in
off-pack colours, windows lit yellow (`f6dc8c`, `f9c22e`), a loud yellow board, no light direction.

Outcome: the same five keys at the same sizes, anchors and `door` / `solid` entries, redrawn below the eaves
in sheet colours: dark glass with a slanted glare and the goods seen through it, nothing lit, faces shaded
from the upper left, the props in front edged in ink, the red crab and the kani board still themselves.
Nothing on the map moves.

**Where this stands (rework 1).** The branch already holds an implementation of the first design (`dd569406`
the art, `ec62834f` the world map), built on a base that is now 78 commits behind `origin/master`
(`fc576b8e`). It is right on that base and wrong on master, which has since gained, in the same tool:

- #364: `arcade_roof`, the gate, rib, end sign and brick in the house look, with a palette block `T_STEEL`,
  `T_RED`, `T_NAVY`, `T_GLASS`, `T_GLARE`, `T_DEEP`, `T_BRICK` above the `# Tanukikoji` banner. It left the
  posts and the step (under `if not posts: return`) in the old stone, for this ticket.
- #368: the station, Akarenga and konbini, with a block `S_WHITE`, `S_STONE`, `S_CREAM`, `S_BLUE`, `S_WOOD`,
  `S_GLASS`, `S_SHELF`, `S_GOODS`, ... about 1000 lines **below** the shop functions. The first design named
  its palette `S_*` too. Git merges the two without a text conflict, Python keeps the later definition, and
  `shop_souvenir` dies on `S_WOOD[3]` (code review, severe).
- the Susukino redraw: `import house_look as hl` and `from generate_sendai_art import (..., pane as dark_pane)`
  under the `# Susukino` banner. #412: the tool saves a PNG only when its pixels changed. #357: the snow tiles.

So what is left is: merge master into the branch, give the shop code names nothing else in the module binds,
regenerate. No drawing changes: every pixel below the eaves is the first design's.

Not in this ticket: `arcade_roof` and everything else #364 drew; `generate_hokkaido.py`, the shared snow
helpers and the pack art. #298 (the same keys at 2x2) has not landed (`PIECES` on `origin/master` still has
them at `(3, 4)` / `(3, 3)`): all five stay 3x4 / 3x3. If it has landed when this is built and a key is 2x2,
skip that key and say so.

The code below was run: in a scratch worktree of `origin/master` (`fc576b8e`) with the branch merged in and
the names changed as below, the tool, the world map, the five checks (`test_game.js`: 680 passed) and the game
in a browser by day and night with no console errors. Pictures are with the ticket's media
(`365-rework-*.png`; the earlier `365-design-prototype-*.png` and `365-impl-*.png` show the same bodies under
the old roof); they may not be on the implementer's disk.

## Approach

- **Merge, do not rebase.** `git merge origin/master` on the Workshop branch (a pushed branch is not rebased;
  #219's design did the same). The tool, the test and the doc merge without conflict; the five PNGs and the
  world map conflict, are taken from master, and are then regenerated.
- **No palette of its own where master has one.** The shop code uses #364's arcade tones, which hold the very
  colours the first design repeated (`S_STEEL` = `T_STEEL`, `S_RED` = `T_RED`, `S_BLUE` = `T_NAVY`, `S_DEEP` =
  `T_DEEP`, `S_GLASS` = `T_GLASS[1]`, the glare = `T_GLARE`), and adds only what the arcade lacks, under the
  same prefix: `T_WOOD`, `T_CREAM`, `T_SHELF`, `T_PINK`, `T_GREEN`, `T_CYAN`, `T_GOODS`, `T_BEAR`, `T_KUMA`.
  The helpers become `t_mat`, `t_box`, `t_snow`, `t_window` (`s_*` is the station's family now: `s_brick`,
  `s_door`, `s_star`, `s_finish`); `shop_frame` keeps its name. Reusing master's `S_*` lists with other
  indices was the other option; they are the station's (other lengths, no `a68777`, a lighter blue first) and
  would tie the shops to the next change there.
- **No imports of its own.** `hl` and `dark_pane` are master's, bound under the `# Susukino` banner; the shop
  functions use them only when called, after the whole module has loaded (as they already use `O_SNOW`,
  `O_GOLD` and `form()` from further down).
- **A check that no module-level name is bound twice** in the merged tool, run once after the edits (below):
  the reviewed failure is one git cannot see. It finds none on `origin/master` and none in the prototype.

Unchanged from the first design:

- **Redraw the bodies, leave the roof.** Each function still starts with `arcade_roof(d)` and then draws
  everything from half-size row 44 down (file row 88). The posts and the step that `arcade_roof` draws are
  drawn over by `shop_frame(d)`. The crab's claws and the vent's steam still cross the roof band.
- **Windows are the pack's own**: `dark_pane` (`generate_sendai_art.pane`: dark glass `2c2d51`, glare
  `4b6396`, shaded head `2a3151`). Goods on shelves are small blocks of sheet colours seen through the glass.
- **Props in front on a layer**: boxes, the wooden bear, baskets, crates, AC units, gas bottles, the crabs'
  shells and the fish are drawn on a second canvas, `outline(layer)`, then `im.alpha_composite(layer)`, so
  each is edged in ink the way the pack's objects are. The ink stays `0a1627` (`outline(im)`).
- **The crab**: `crab()` (only `shop_crab` calls it) is split into `legs` (thin lines in the reds' dark tone,
  drawn on the board and the ice, not inked) and `shell` (drawn on the layer in the old flat reds, then lit by
  `form(layer, T_RED, ...)` and inked).
- **Snow** on the south row is drawn by a small `t_snow` in `O_SNOW` tones, not `snow_cap` (old whites).
- Gold only as the dim `c6a663` family: the drugstore's board is dim gold, not yellow.

## Changes

### Bring the branch onto master (first, from the repository root)

```bash
git fetch origin; git merge origin/master      # conflicts: the five PNGs and the world map, nothing else
git checkout origin/master -- $(git diff --name-only --diff-filter=U)
git commit -m "gamev2: master merged under Tanukikoji's shop modules (#289)"
```

If anything other than those six binary files conflicts, master has moved again: merge the text by hand,
keeping master's side of everything this design does not name. The tree at this commit does not generate (the
`S_*` clash); the next commit fixes it, and nothing is pushed in between.

Then make the edits to the tool below, and check that nothing in it is bound twice (prints nothing when
clean; from `gamev2/`):

```bash
python3 -c "
import ast, collections
n = collections.Counter()
for node in ast.parse(open('tools/generate_sapporo_art.py').read()).body:
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)): n[node.name] += 1
    elif isinstance(node, ast.Assign): n.update(x.id for t in node.targets for x in ast.walk(t) if isinstance(x, ast.Name))
    elif isinstance(node, (ast.Import, ast.ImportFrom)): n.update(a.asname or a.name for a in node.names)
print('\n'.join(f'bound twice: {k}' for k, v in n.items() if v > 1))
"
```

If a newer master binds one of the `T_*` or `t_*` names this design adds, rename this design's, not master's.

### `gamev2/tools/generate_sapporo_art.py`

The merged tool has the first design's code under the old names. Change it to the text below; from the
branch's text that is exactly: delete the two import lines above the palette block; replace the palette
block's head (its comment through `S_GOODS`) by block 1's lines above `T_BEAR`; then rename as in the table,
**only between the end of `arcade_roof` and the `# Susukino` banner, and inside `arcade_south`** (master's
station code further down uses `S_*` names of its own and must not be touched):

| was | is | | was | is |
|---|---|---|---|---|
| `S_STEEL` | `T_STEEL` (#364's) | | `S_WOOD`, `S_CREAM`, `S_SHELF` | `T_WOOD`, `T_CREAM`, `T_SHELF` |
| `S_RED` | `T_RED` (#364's) | | `S_PINK`, `S_GREEN`, `S_CYAN`, `S_GOODS` | `T_PINK`, `T_GREEN`, `T_CYAN`, `T_GOODS` |
| `S_BLUE` | `T_NAVY` (#364's) | | `S_BEAR`, `S_KUMA` | `T_BEAR`, `T_KUMA` |
| `S_DEEP` | `T_DEEP` (#364's) | | `s_mat`, `s_box`, `s_snow`, `s_window` | `t_mat`, `t_box`, `t_snow`, `t_window` |
| `S_GLASS` | `T_GLASS[1]` (#364's) | | `rgb('4b6396')` (in `shop_drug`) | `T_GLARE` (#364's) |

When done, every Python block below is in the tool word for word, and the tool differs from `origin/master`'s
only by them and the `PIECES` wording (6).

**1. Directly above `def shop_souvenir`** (two blank lines either side; no imports):

```python
# The shop modules and the south row (#365) in the arcade's tones above (T_STEEL, T_RED, T_NAVY, T_GLASS,
# T_GLARE, T_DEEP), and these of their own: the pack's colours, light to dark
T_WOOD = [rgb(c) for c in ('be9e8c', 'bb8971', '86624f', '594b45')]
T_CREAM = [rgb(c) for c in ('fafcfd', 'e4cecc', 'be9e8c', 'a68777', '8e7366')]
T_SHELF = rgb('8689a6')                                 # a shelf seen through dark glass
T_PINK, T_GREEN, T_CYAN = rgb('ff9b92'), rgb('6c8e7f'), rgb('76cae3')
T_GOODS = [T_STEEL[0], T_NAVY[0], T_RED[1], T_GREEN, T_PINK, rgb('c6a663')]
T_BEAR = ('..o...oooo..',                               # a carved bear, side on (o lit, # in shade)
          '.oooo.ooooo.',
          'o###########',
          '############',
          '.###########',
          '...########.',
          '...##...##..',
          '...##...##..')
T_KUMA = ('......oo......oooooo..',                     # the wooden bear by the door, a salmon in its jaws
          '.....o##o..oooo####oo.',
          '....oo##oooo########o.',
          '...o#################o',
          '..o#k################x',
          '.o###################x',
          'ss####.##############x',
          'tsst.x###############x',
          '.ttt..x#############xx',
          '.......###xxxxxx####x.',
          '.......###xxxxxx####x.',
          '.......###xxxxxx###xx.',
          '......####xxxxxx###xx.')


def t_mat(ramp, i):
    """house_look's (base, hi, lo, line) from a light-to-dark ramp."""
    t = lambda k: ramp[max(0, min(len(ramp) - 1, k))]
    return t(i), t(i - 1), t(i + 1), t(i + 2)


def t_box(d, x0, y0, x1, y1, base, hi, lo):
    """A small lit box: its top row `hi`, its right column and bottom row `lo`."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    d.line([(x0, y0), (x1, y0)], fill=hi)
    d.line([(x1, y0 + 1), (x1, y1)], fill=lo); d.line([(x0, y1), (x1, y1)], fill=lo)


def t_snow(d, x0, x1, y, depth=3, seed=0):
    """snow_cap's lumps in the pack's blues: lit on top, the lower edge in shadow."""
    for x in range(x0, x1 + 1):
        h = depth + ((x * 7 + seed * 13) % 5 in (0, 1)) - ((x * 3 + seed) % 7 == 0)
        d.line([(x, y), (x, y + h - 1)], fill=O_SNOW[1]); d.point((x, y), fill=O_SNOW[0])
        d.point((x, y + h), fill=O_SNOW[3])


def t_window(d, x0, y0, x1, y1, lit, frame, shelves=(), goods=T_GOODS, w=4, pitch=6, h=6):
    """A window: a frame lit on its top and left, dark glass with a slanted glare, and shelves of goods
    seen through it (`w` wide, one every `pitch`, `h` tall; every other one a pixel shorter if h < 6)."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.line([(x0, y0), (x1, y0)], fill=lit); d.line([(x0, y0), (x0, y1)], fill=lit)
    dark_pane(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    for sy in shelves:
        d.line([(x0 + 1, sy), (x1 - 1, sy)], fill=T_SHELF)
        for k, bx in enumerate(range(x0 + 3, x1 - w, pitch)):
            d.rectangle([bx, sy - h + (k % 2 if h < 6 else 0), bx + w - 1, sy - 1], fill=goods[(k * 5 + sy) % len(goods)])


def shop_frame(d):
    """A shop module's two posts and its step, over arcade_roof's: steel lit from the left, the eaves'
    shadow on the posts' heads, the step's lip lit and its riser in shade."""
    for x in (0, 92):
        for i, k in enumerate((0, 2, 2, 4)):
            d.line([(x + i, 40), (x + i, 123)], fill=T_STEEL[k])
            d.line([(x + i, 40), (x + i, 43)], fill=T_STEEL[5]); d.line([(x + i, 44), (x + i, 45)], fill=T_STEEL[4])
    d.line([(0, 124), (95, 124)], fill=T_STEEL[1])
    d.rectangle([0, 125, 95, 126], fill=T_STEEL[3])
    d.line([(0, 127), (95, 127)], fill=T_STEEL[5])
```

**2. Replace `shop_souvenir` whole:**

```python
def shop_souvenir():
    im, d = canvas(3, 4)                 # 96 x 128
    arcade_roof(d)
    shop_frame(d)
    hl.shade(im, (4, 44, 91, 60), t_mat(T_WOOD, 1))               # a timber sign board
    for x in range(10, 90, 14):
        d.line([(x, 45), (x, 58)], fill=T_WOOD[2])
    d.rectangle([4, 59, 91, 60], fill=T_WOOD[3])
    d.rectangle([22, 47, 73, 57], fill=T_WOOD[3])                 # its cream plate
    d.rectangle([23, 48, 72, 56], fill=T_CREAM[1]); d.line([(23, 48), (72, 48)], fill=T_CREAM[0])
    text(d, 'OMIYAGE', 48 - text_w('OMIYAGE') // 2, 49, T_RED[3])
    bear = hl.pixmap(T_BEAR, {'o': T_WOOD[2], '#': T_WOOD[3]})    # a carved bear either side, facing the plate
    hl.stamp(im, bear, 77, 49); hl.stamp(im, bear.transpose(Image.FLIP_LEFT_RIGHT), 7, 49)
    hl.shade(im, (4, 61, 91, 123), t_mat(T_CREAM, 1))             # the plastered front, the board's shadow on it
    d.line([(4, 61), (91, 61)], fill=T_WOOD[2]); d.line([(4, 62), (91, 62)], fill=T_CREAM[2])
    for x0, x1 in ((7, 34), (61, 88)):                            # two windows of gift boxes, a ribbon round each
        t_window(d, x0, 68, x1, 108, T_WOOD[2], T_WOOD[3], shelves=(81, 94, 107))
        for sy in (81, 94, 107):
            for bx in range(x0 + 3, x1 - 4, 6):
                d.line([(bx, sy - 4), (bx + 3, sy - 4)], fill=T_STEEL[3])
        hl.shade(im, (x0, 109, x1, 123), t_mat(T_WOOD, 1))        # the timber dado under them
        for x in range(x0, x1, 5):
            d.line([(x, 110), (x, 123)], fill=T_WOOD[2])
        d.line([(x0, 123), (x1, 123)], fill=T_WOOD[3])
    d.rectangle([37, 65, 58, 123], fill=T_WOOD[3])                # the open doorway (cell 1,3): dark inside,
    d.rectangle([38, 66, 57, 123], fill=T_DEEP)                   # a counter with two boxes on it
    t_box(d, 41, 100, 54, 112, T_WOOD[2], T_WOOD[1], T_WOOD[3])
    d.rectangle([43, 95, 46, 99], fill=T_RED[1]); d.rectangle([49, 96, 52, 99], fill=T_STEEL[0])
    for x in range(38, 58, 5):                                    # a navy noren
        d.rectangle([x, 66, x + 3, 80], fill=T_NAVY[1])
        d.line([(x, 66), (x, 80)], fill=T_NAVY[0])
        d.point((x + 1, 73), fill=T_STEEL[0]); d.point((x + 2, 73), fill=T_STEEL[0])
    layer, p = canvas(3, 4)              # what stands on the step, each edged in ink as the pack's objects are
    t_box(p, 10, 112, 22, 123, T_STEEL[0], T_STEEL[0], T_STEEL[2])      # boxes stacked by the window
    p.rectangle([10, 112, 21, 114], fill=T_NAVY[0])
    t_box(p, 14, 105, 24, 111, T_PINK, T_STEEL[0], T_RED[1])
    t_box(p, 66, 112, 84, 123, T_WOOD[3], T_WOOD[2], T_DEEP)            # the wooden bear by the door, on its block
    hl.stamp(layer, hl.pixmap(T_KUMA, {'o': T_WOOD[1], '#': T_WOOD[2], 'x': T_WOOD[3], 'k': INK,
                                       's': T_STEEL[1], 't': T_STEEL[3]}), 62, 99)
    outline(layer)
    im.alpha_composite(layer)
    outline(im)
    return im
```

**3. Replace `crab` and `shop_crab` whole:**

```python
def crab(d, cx, cy, s=1.0, legs=True, shell=True):
    """A crab. Its `legs` are thin lines in the reds' dark tone, to lie on a board or on ice; its `shell`
    (the body, the raised claws, the eye stalks) is flat RED / RED_DK / RED_HI, for form() to light."""
    w, h = int(13 * s), int(8 * s)
    for k in range(4 if legs else 0):
        dy = int((k - 1.5) * 3 * s)
        d.line([(cx - w + 2, cy + dy), (cx - w - int(8 * s), cy + dy + int(4 * s) + k)], fill=T_RED[2], width=max(1, int(s)))
        d.line([(cx + w - 2, cy + dy), (cx + w + int(8 * s), cy + dy + int(4 * s) + k)], fill=T_RED[2], width=max(1, int(s)))
    if not shell:
        return
    for sx in (-1, 1):                                            # claws, raised
        d.line([(cx + sx * (w - 3), cy - h + 2), (cx + sx * (w + int(5 * s)), cy - h - int(5 * s))], fill=RED, width=max(2, int(2 * s)))
        ex, ey = cx + sx * (w + int(5 * s)), cy - h - int(6 * s)
        d.ellipse([ex - int(4 * s), ey - int(4 * s), ex + int(4 * s), ey + int(3 * s)], fill=RED)
        d.line([(ex, ey - int(2 * s)), (ex + sx * int(3 * s), ey - int(4 * s))], fill=RED_DK)
    d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=RED)
    d.arc([cx - w + 2, cy - h + 1, cx + w - 2, cy + h - 3], 190, 350, fill=RED_HI)
    d.arc([cx - w, cy - h, cx + w, cy + h], 10, 170, fill=RED_DK)
    for sx in (-3, 3):
        d.line([(cx + sx, cy - h), (cx + sx, cy - h - 2)], fill=RED_DK)
        d.point((cx + sx, cy - h - 3), fill=INK)


def shop_crab():
    im, d = canvas(3, 4)
    arcade_roof(d)
    shop_frame(d)
    hl.shade(im, (4, 44, 91, 60), t_mat(T_STEEL, 0))              # white board, red kana
    d.line([(4, 44), (91, 44)], fill=T_RED[0]); d.line([(4, 45), (91, 45)], fill=T_RED[1])
    d.line([(4, 59), (91, 59)], fill=T_RED[1]); d.line([(4, 60), (91, 60)], fill=T_RED[2])
    kana(d, ('ka', 'ni'), 5, 48, T_RED[3])                        # clear of the big crab's legs
    kana(d, ('ka', 'ni'), 76, 48, T_RED[3])
    d.rectangle([4, 61, 91, 123], fill=T_NAVY[1])                 # a blue tiled front, each tile lit on top
    for y in range(64, 124, 6):
        d.line([(4, y), (91, y)], fill=T_NAVY[2]); d.line([(4, y + 1), (91, y + 1)], fill=T_NAVY[0])
    for x in range(8, 92, 8):
        d.line([(x, 61), (x, 123)], fill=T_NAVY[2])
    d.line([(4, 61), (91, 61)], fill=T_NAVY[2])                   # the board's shadow
    d.rectangle([36, 64, 59, 123], fill=T_WOOD[3])                # the entrance (cell 1,3): a pair of
    for x0 in (38, 49):                                           # timber sliding doors, paper panes,
        d.rectangle([x0, 66, x0 + 9, 123], fill=T_WOOD[1])        # under a short noren
        d.line([(x0, 66), (x0, 123)], fill=T_WOOD[0]); d.line([(x0 + 9, 66), (x0 + 9, 123)], fill=T_WOOD[2])
        d.rectangle([x0 + 2, 82, x0 + 7, 108], fill=T_CREAM[1])
        d.line([(x0 + 2, 82), (x0 + 7, 82)], fill=T_CREAM[2])     # the rail's shadow on the paper
        for y in (90, 99):
            d.line([(x0 + 2, y), (x0 + 7, y)], fill=T_WOOD[2])
        d.line([(x0 + 4, 82), (x0 + 4, 108)], fill=T_WOOD[2])
        t_box(d, x0 + 1, 112, x0 + 8, 121, T_WOOD[2], T_WOOD[3], T_WOOD[1])   # a sunk panel
    d.line([(48, 66), (48, 123)], fill=T_WOOD[3])
    d.point((46, 104), fill=INK); d.point((50, 104), fill=INK)    # the finger pulls
    for x in range(37, 59, 6):                                    # the noren: white, a red crab mark
        d.rectangle([x, 66, x + 4, 79], fill=T_STEEL[0])
        d.line([(x + 4, 66), (x + 4, 79)], fill=T_STEEL[1]); d.line([(x, 79), (x + 4, 79)], fill=T_STEEL[2])
        d.rectangle([x + 1, 71, x + 3, 73], fill=T_RED[1]); d.point((x + 1, 70), fill=T_RED[1]); d.point((x + 3, 70), fill=T_RED[1])
    d.rectangle([36, 64, 59, 65], fill=T_WOOD[3])
    for x0, x1 in ((6, 35), (60, 89)):                            # a dark window over each sloping tray of ice
        t_window(d, x0, 70, x1, 92, T_WOOD[2], T_WOOD[3])
        d.line([(x0 + 1, 78), (x1 - 1, 78)], fill=T_STEEL[3])     # price cards hung on a line
        for k, px in enumerate(range(x0 + 3, x1 - 6, 9)):
            t_box(d, px, 79, px + 5, 85, *((O_GOLD[1], T_CREAM[1], T_WOOD[2]) if k % 2 else (T_STEEL[0], T_STEEL[0], T_STEEL[2])))
            d.line([(px + 1, 82), (px + 4, 82)], fill=T_RED[1])
        for y in range(93, 113):
            w = (y - 93) // 7
            d.line([(x0 - w, y), (x1 + w, y)], fill=T_STEEL[1] if y % 3 else T_STEEL[0])
        d.line([(x0 - 2, 112), (x1 + 2, 112)], fill=T_STEEL[2])
        hl.shade(im, (x0 - 2, 113, x1 + 2, 123), t_mat(T_STEEL, 3))   # the tray's steel front
        d.line([(x0 - 2, 113), (x1 + 2, 113)], fill=T_STEEL[1])
    layer, p = canvas(3, 4)              # the crabs and the fish on a layer of their own: lit shells, edged in ink
    for x0 in (6, 60):                                            # two crabs and a fish on each tray
        for cx, cy in ((x0 + 9, 100), (x0 + 22, 105)):
            crab(d, cx, cy, 0.45, shell=False); crab(p, cx, cy, 0.45, legs=False)
        p.rectangle([x0 + 16, 95, x0 + 23, 97], fill=T_STEEL[3]); p.line([(x0 + 16, 95), (x0 + 23, 95)], fill=T_STEEL[2])
        p.rectangle([x0 + 24, 94, x0 + 25, 98], fill=T_STEEL[3]); p.point((x0 + 17, 96), fill=INK)
    crab(d, 48, 44, 1.25, shell=False); crab(p, 48, 44, 1.25, legs=False)   # the big crab over the door
    form(layer, T_RED, {RED_HI: 0, RED: 1, RED_DK: 2})
    outline(layer)
    im.alpha_composite(layer)
    outline(im)
    return im
```

**4. Replace `shop_drug` whole:**

```python
def shop_drug():
    im, d = canvas(3, 4)
    arcade_roof(d)
    shop_frame(d)
    hl.shade(im, (4, 44, 91, 56), t_mat(O_GOLD, 1))               # a gold board, a red band under it
    d.rectangle([4, 57, 91, 59], fill=T_RED[1]); d.line([(4, 60), (91, 60)], fill=T_RED[2])
    kana(d, ('ku', 'su', 'ri'), 48 - kana_w(3) // 2, 47, T_RED[3])
    for x in (12, 78):                                            # a green cross each side
        d.rectangle([x, 49, x + 6, 51], fill=rgb('506b6b')); d.rectangle([x + 2, 47, x + 4, 53], fill=rgb('506b6b'))
        d.line([(x + 2, 47), (x + 4, 47)], fill=T_GREEN); d.line([(x, 49), (x + 1, 49)], fill=T_GREEN)
        d.line([(x + 5, 49), (x + 6, 49)], fill=T_GREEN)
    hl.shade(im, (4, 61, 91, 123), t_mat(T_STEEL, 0))             # a white front, a red stripe along its head
    d.line([(4, 61), (91, 61)], fill=T_RED[3]); d.rectangle([4, 62, 91, 63], fill=T_RED[1])
    d.line([(4, 64), (91, 64)], fill=T_RED[2])
    goods = [T_PINK, T_CYAN, O_GOLD[1], T_GREEN, T_NAVY[0], T_RED[1]]
    for x0, x1 in ((7, 35), (60, 88)):                            # shelves of bottles and boxes, sale posters on the glass
        t_window(d, x0, 67, x1, 110, T_NAVY[0], T_NAVY[2], shelves=(80, 91, 102), goods=goods, w=3, pitch=4, h=5)
        t_box(d, x0 + 2, 70, x0 + 13, 77, T_PINK, T_STEEL[0], T_RED[1])
        d.line([(x0 + 4, 73), (x0 + 10, 73)], fill=T_STEEL[0])
        t_box(d, x1 - 12, 100, x1 - 2, 108, O_GOLD[1], O_GOLD[0], O_GOLD[2])
        d.line([(x1 - 10, 103), (x1 - 4, 103)], fill=T_RED[1]); d.line([(x1 - 10, 105), (x1 - 6, 105)], fill=T_RED[1])
    d.rectangle([37, 67, 58, 123], fill=T_NAVY[2])                # automatic doors (cell 1,3) under a red transom
    d.rectangle([38, 68, 57, 71], fill=T_RED[1]); d.line([(38, 71), (57, 71)], fill=T_RED[2])
    for x0, x1 in ((38, 46), (49, 57)):
        d.rectangle([x0, 72, x1, 123], fill=T_STEEL[3])
        d.rectangle([x0 + 1, 73, x1 - 1, 120], fill=T_NAVY[0])
        d.rectangle([x0 + 1, 73, x1 - 1, 74], fill=T_GLASS[1])
        for t in range(30):                                       # a streak of daylight up each leaf
            x, y = x0 + 2 + t // 3, 118 - t
            if x <= x1 - 2:
                d.point((x, y), fill=T_GLARE)
        d.rectangle([x0 + 1, 121, x1 - 1, 123], fill=T_STEEL[5])
    d.rectangle([47, 72, 48, 123], fill=INK)
    d.rectangle([45, 94, 46, 99], fill=T_STEEL[1]); d.rectangle([49, 94, 50, 99], fill=T_STEEL[1])   # the pulls
    layer, p = canvas(3, 4)              # wire baskets of tissue boxes outside, edged in ink
    for x0 in (8, 66):
        p.rectangle([x0, 112, x0 + 20, 123], fill=T_STEEL[2])
        for x in range(x0, x0 + 21, 4):
            p.line([(x, 113), (x, 123)], fill=T_STEEL[4])
        p.line([(x0, 112), (x0 + 20, 112)], fill=T_STEEL[0]); p.line([(x0, 117), (x0 + 20, 117)], fill=T_STEEL[4])
        p.line([(x0, 123), (x0 + 20, 123)], fill=T_STEEL[5])
        for k, c in enumerate((T_CYAN, T_PINK, T_GREEN, O_GOLD[1])):
            p.rectangle([x0 + 1 + k * 5, 107, x0 + 4 + k * 5, 111], fill=c)
            p.line([(x0 + 1 + k * 5, 107), (x0 + 4 + k * 5, 107)], fill=T_STEEL[0])
    outline(layer)
    im.alpha_composite(layer)
    outline(im)
    return im
```

**5. Replace `arcade_south` whole** (the top cell row stays roof only; no door):

```python
def arcade_south(variant='a'):
    """The arcade's other side: the south row of shops seen from behind - the
    same glass roof over them (it tiles with itself and overhangs the street
    row north of it), then their back wall in three bays: a service door and
    beer crates, a dark kitchen window over two AC units, a roller shutter by
    a steaming vent. Variant b has the bays in another order on grey render."""
    im, d = canvas(3, 3)                 # 96 x 96
    arcade_roof(d, posts=False)
    wall = T_CREAM[1:] if variant == 'a' else T_STEEL[1:5]        # boards (a) or render (b), darker toward the ground
    hl.shade(im, (0, 44, 95, 91), t_mat(wall, 1))
    for y in range(49, 91, 5):
        d.line([(0, y), (95, y)], fill=wall[3] if y > 75 else wall[2])
    d.rectangle([0, 44, 95, 45], fill=wall[3]); d.line([(0, 46), (95, 46)], fill=wall[2])   # the eaves' shadow
    for x in (31, 63):                                            # downpipes between the three backs
        d.line([(x, 44), (x, 91)], fill=T_STEEL[4]); d.line([(x + 1, 44), (x + 1, 91)], fill=T_STEEL[5])
        d.point((x, 60), fill=T_STEEL[2]); d.point((x, 78), fill=T_STEEL[2])
    layer, p = canvas(3, 3)              # what stands against the wall, edged in ink as the pack's objects are

    def door(o):
        d.rectangle([o + 6, 56, o + 20, 91], fill=T_STEEL[5])
        hl.shade(im, (o + 7, 57, o + 19, 91), t_mat(T_STEEL, 3))
        d.line([(o + 7, 57), (o + 7, 91)], fill=T_STEEL[1]); d.line([(o + 19, 57), (o + 19, 91)], fill=T_STEEL[4])
        d.rectangle([o + 9, 60, o + 17, 69], fill=T_STEEL[5]); dark_pane(d, o + 10, 61, o + 16, 68, step=5)
        d.point((o + 17, 76), fill=INK)
        d.line([(o + 4, 53), (o + 22, 53)], fill=T_RED[0]); d.line([(o + 4, 54), (o + 22, 54)], fill=T_RED[1])
        d.line([(o + 4, 55), (o + 22, 55)], fill=T_RED[2]); t_snow(d, o + 4, o + 22, 51, 2, seed=1)
        d.line([(o + 6, 56), (o + 20, 56)], fill=T_STEEL[6])      # the awning's shadow
        for i, cy_ in enumerate((82, 73, 64)):                    # beer crates
            base, hi, lo = (T_RED[1], T_RED[0], T_RED[2]) if i == 1 else (O_GOLD[1], O_GOLD[0], O_GOLD[2])
            t_box(p, o + 23, cy_, o + 29, cy_ + 8, base, hi, lo)
            p.line([(o + 23, cy_ + 3), (o + 29, cy_ + 3)], fill=lo); p.line([(o + 23, cy_ + 8), (o + 29, cy_ + 8)], fill=INK)

    def window(o):
        lit, frame = (T_WOOD[2], T_WOOD[3]) if variant == 'a' else (T_STEEL[4], T_STEEL[5])
        t_window(d, o + 5, 52, o + 26, 66, lit, frame)
        for x in range(o + 9, o + 25, 4):
            d.line([(x, 53), (x, 65)], fill=frame)
        d.line([(o + 4, 67), (o + 27, 67)], fill=O_SNOW[0]); d.line([(o + 5, 68), (o + 26, 68)], fill=O_SNOW[3])
        for x in (o + 4, o + 17):                                 # AC units, snow on them
            t_box(p, x, 76, x + 10, 86, T_STEEL[2 if variant == 'a' else 1], T_STEEL[0], T_STEEL[4])
            p.rectangle([x + 2, 79, x + 8, 84], fill=T_STEEL[5])
            for y in (80, 82, 84):
                p.line([(x + 2, y), (x + 8, y)], fill=T_STEEL[4])
            p.line([(x + 1, 87), (x + 2, 87)], fill=T_STEEL[5]); p.line([(x + 8, 87), (x + 9, 87)], fill=T_STEEL[5])
            p.line([(x, 75), (x + 10, 75)], fill=O_SNOW[0])

    def shutter(o):
        for y in range(58, 92):                                   # a roller shutter: each slat lit on top
            d.line([(o + 4, y), (o + 22, y)], fill=T_STEEL[(2, 3, 4)[y % 3]])
            d.point((o + 22, y), fill=T_STEEL[5])
        d.rectangle([o + 3, 55, o + 23, 57], fill=T_STEEL[5]); d.line([(o + 3, 55), (o + 23, 55)], fill=T_STEEL[4])
        t_snow(d, o + 3, o + 23, 53, 2, seed=5)
        d.rectangle([o + 25, 48, o + 27, 62], fill=T_STEEL[3]); d.rectangle([o + 22, 47, o + 27, 49], fill=T_STEEL[3])
        d.line([(o + 22, 47), (o + 27, 47)], fill=T_STEEL[1]); d.line([(o + 25, 50), (o + 25, 62)], fill=T_STEEL[1])
        d.line([(o + 27, 48), (o + 27, 62)], fill=T_STEEL[4])
        for sx, sy in ((20, 44), (18, 41), (21, 38), (17, 36)):   # the vent's steam
            d.rectangle([o + sx, sy, o + sx + 1, sy + 1], fill=T_STEEL[0])
        for x in (o + 25, o + 28):                                # gas bottles
            p.rectangle([x, 78, x + 2, 91], fill=T_STEEL[3]); p.point((x + 1, 77), fill=T_RED[1])
            p.line([(x, 78), (x, 91)], fill=T_STEEL[1]); p.line([(x + 2, 78), (x + 2, 91)], fill=T_STEEL[4])

    bays = (door, window, shutter) if variant == 'a' else (shutter, door, window)
    for i, bay in enumerate(bays):
        bay(i * 32 + (1 if i else 0))
    outline(layer)
    im.alpha_composite(layer)
    d.line([(0, 94), (95, 94)], fill=T_STEEL[4]); d.line([(0, 95), (95, 95)], fill=T_STEEL[5])
    for x in range(0, 96):                                        # snow blown against the wall
        h = 2 + ((x * 5) % 7 in (0, 2, 3)) + (2 if 26 < (x + (0 if variant == 'a' else 30)) % 48 < 40 else 0)
        d.line([(x, 92 - h), (x, 92)], fill=O_SNOW[1]); d.point((x, 92 - h), fill=O_SNOW[0])
        d.point((x, 93), fill=O_SNOW[3])
    outline(im)
    return im
```

**6. `PIECES` descriptions** (used only by `--manifest`), wording only; `door` / `solid` untouched:

- souvenir: `lit windows of gift boxes` becomes `dark windows of gift boxes`;
- crab: `a pair of lamplit timber sliding doors` becomes `a pair of timber sliding doors with paper panes`;
- drug: `yellow kusuri board` becomes `gold kusuri board`, `bright glazed shelves` becomes `shelves seen
  through dark glass`, `wire bins of tissue boxes` becomes `wire baskets of tissue boxes`.

Nothing else in the file changes: not `arcade_roof` or #364's `T_*` block, `pane`, `snow_cap`, the shared
colour constants, master's `S_*` block and station code, the scenes or `register()`.

### Generated files

From `gamev2/`, after the edits:

```bash
python3 tools/generate_sapporo_art.py      # prints the same keys and sizes as before; rewrites five PNGs
python3 tools/make_worldmap.py --pil       # 30 seconds
```

- `assets/sprites/`: against `origin/master`, exactly the five PNGs differ (`git diff --stat origin/master`).
  On `fc576b8e` with the pinned Pillow their blobs (`git hash-object`) begin `6a78a88a3f` (souvenir),
  `c0486b084f` (crab), `988ed98d52` (drug), `c857d88a2c` (south-row-a), `61665e43d4` (south-row-b); a newer
  master that changed `arcade_roof` or the snow gives others.
- `assets/map/world-map.png`: rebuilt, in its own commit after the art (`check_generators.py` fails on a
  stale map).
- `config.json`, `tiled/`, `devhouse.world`: the same as `origin/master`'s.

### `gamev2/tools/tests/sapporo.test.js`

The branch's test (it sits directly before the "Odori Park: its pieces are in the pack's colours" test, and
merges there) with two changes now that the roof over the shops is #364's and in sheet colours too: `444679`
(the roof's crown glass) joins the list, and every pixel of the sprite is held to the list, not only those
below the eaves. It must end as:

```js
    test('Tanukikoji: the shop modules and the south row are in the pack\'s colours below the eaves - dark glass, nothing lit, the red crab - at the sizes the map places them by (#289)', () => {
        const png = require(path.join(GV2, 'tools', 'png'));
        const cells = {
            'tanukikoji-shop-souvenir_0_0': [3, 4], 'tanukikoji-shop-crab_0_0': [3, 4], 'tanukikoji-shop-drug_0_0': [3, 4],
            'tanukikoji-south-row-a_0_0': [3, 3], 'tanukikoji-south-row-b_0_0': [3, 3],
        };
        // every colour they are drawn in, arcade_roof's band included: all of the GuttyKreum sheets
        const pack = new Set(('0a1627 172459 191c2a 2a2636 2a3151 2c2d51 314b8e 425faa 444679 47485d 4b6396 506b6b 594b45 6c8e7f 76cae3 '
            + '848295 86624f 8689a6 8a3a22 8e7366 94a2a8 a68777 a7843b aa4d31 b7c3e3 bb8971 bcc7cc be9e8c c6a663 d16b56 d1e2eb e4cecc '
            + 'e78d7b ecfaff f3d890 fafcfd ff9b92').split(' '));
        const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
        for (const [key, [cw, ch]] of Object.entries(cells)) {
            const { width, height, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
            assert.deepStrictEqual([width, height], [cw * 64, ch * 64], `${key}: the map places it by ${cw}x${ch} cells`);
            const count = {};
            let n = 0;
            for (let y = 0; y < height; y++) {
                for (let x = 0; x < width; x++) {
                    const i = (y * width + x) * 4, j = ((y & ~1) * width + (x & ~1)) * 4;
                    assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: (${x},${y}) is half clear`);
                    assert.ok(data[i + 3] === data[j + 3] && hex(data, i) === hex(data, j), `${key}: (${x},${y}) is not pixel-doubled`);
                    if (data[i + 3] === 0) continue;
                    const c = hex(data, i);
                    assert.ok(c !== 'f6dc8c' && c !== 'f9c22e', `${key}: (${x},${y}) is lit yellow`);
                    assert.ok(pack.has(c), `${key}: ${c} at (${x},${y}) is not one of the pack's colours it is drawn in`);
                    if (y < 88) continue;            // above: arcade_roof's band (#364), the crab's claws, the vent's steam
                    count[c] = (count[c] || 0) + 1;
                    n++;
                }
            }
            assert.ok(Object.keys(count).length <= 24, `${key}: ${Object.keys(count).length} colours below the eaves`);
            assert.ok(Math.max(...Object.values(count)) * 2 < n, `${key}: one colour covers half of it`);
            for (const c of ['0a1627', '2c2d51', '4b6396', '2a3151']) assert.ok(count[c], `${key} has no ${c} (ink, dark glass, its glare, its shaded head)`);
            if (key === 'tanukikoji-shop-crab_0_0') assert.ok(count['d16b56'] >= 1500 && count['e78d7b'] && count['aa4d31'], 'the crab is the pack\'s red, lit and shaded');
        }
    });
```

The prototype measures, below the eaves: 24, 23, 23, 24 and 19 colours; the commonest colour 13% to 23%;
`d16b56` on the crab shop 2576 px. If a count differs, the code was not copied exactly: fix the code, not the
test. It fails on `origin/master`'s sprites (lit yellow).

### `gamev2/docs/landmarks-and-towns.md`

In "Sapporo's own art", in the branch's sentence about the shop modules (after the `--sheet`, `--scenes` and
`--manifest` sentence), "the `S_*` tones" becomes "the arcade's `T_*` tones (#364's, plus `T_WOOD`, `T_CREAM`
and the goods' colours)"; re-wrap those lines to the file's width. The rest of the sentence stands.

## Data and interfaces

None. Sprite keys, sizes, anchors (`spriteMetadata`), `tileNames`, `PIECES` `door` / `solid`, prefabs,
`Glows.SPRITES` (the three shops' night glow at the door) and the maps are unchanged. New module-level names
in `generate_sapporo_art.py`, imported by nothing: `T_WOOD`, `T_CREAM`, `T_SHELF`, `T_PINK`, `T_GREEN`,
`T_CYAN`, `T_GOODS`, `T_BEAR`, `T_KUMA`, `t_mat`, `t_box`, `t_snow`, `t_window`, `shop_frame`. `crab()` gains
`legs=True, shell=True` and loses `body`, `lo`, `hi` (its only caller is `shop_crab`). Rooms touched: none (Sapporo's
sprites and the world map picture only).

## Tests

From `gamev2/`, on the merged branch:

```bash
node tools/play.js render Sapporo /work/media/365-after.png   # the arcade is cells x15-46, y31-44
node tools/test_game.js                  # about 11 minutes in a Workshop container; 680 passed in the prototype
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py        # after make_worldmap.py --pil; every line ok
python3 tools/sync_cities.py --check
```

- The "before" is `origin/master`'s Sapporo (`git stash` or a worktree of `origin/master`, same `render`
  command): the shops already under #364's dark roof, lit yellow below it. Look at before and after and name in
  the summary any sprite that still reads as flat. In the prototype none of the five does.
- Browser: run `tools/browser/regress.js` (`tools/browser/README.md`; `REGRESS_TIME_SCALE=2` in a container)
  or say it was not run. Then play it: walk onto the arcade's brick (`Sapporo` 22,40 and 38,40) by day and with
  `?tod=night`, on desktop and a phone size, and look at the screenshots: the three door glows sit on the
  doors over dark windows, and the south row fades when the player walks behind it. The prototype did this on
  desktop by day (22,40) and night (38,40) with no console errors.
- Commits, each `gamev2: ... (#289)`: the merge; then the tool, the five PNGs, the test and the doc; then the
  world map. In the summary say that master was merged in, that Sapporo's five sprites and the world map
  picture changed, and that #298 should skip these five keys.

## Risks and open questions

- **Master keeps moving.** Four changes to this tool landed between the first design and this one. The merge
  is the implementer's first step, on whatever `origin/master` is then; the bound-twice check and
  `check_generators.py` are what show a new clash. Whoever merges the pull request after a further change to `generate_sapporo_art.py`,
  `generate_sendai_art.pane` or `house_look` re-runs the two commands under "Generated files".
- **Shared tones.** The shops now move with #364's `T_STEEL`, `T_RED`, `T_NAVY`, `T_GLASS`, `T_GLARE` and
  `T_DEEP`: a later change to the arcade's steel or red changes the shop fronts too. They are one street, so
  that is wanted; `check_generators.py` shows it as drift in these five keys.
- **The approved look** (the comment on #278) cannot be read from the container; the prototype follows the
  written recipe and the landed redraws (the 7-Eleven next door, the arcade roof). The owner can judge it from
  the media pictures.
- **Colours per sprite.** The recipe's "up to 24" holds for the body (the test) and for the roof band
  separately; the whole PNG has 21 to 29. A shop module is a roof and a front, two objects in one sprite;
  pruning further cost the goods their variety.
- **`crab()`'s shell** still uses Pillow's ellipse, arc and slanted lines (as the old one did), which
  `house_look` avoids so that every Pillow paints alike. The pinned Pillow 11.3.0 is what the check and CI use;
  another Pillow could move a pixel of the shell.
- **The drugstore's board** is dim gold, quieter than the yellow it was; the kana on the crab's board sit 4px
  further out; the "wire bins" are display baskets of tissue boxes, not rubbish bins, and the description now
  says baskets.
- #298 would redraw these keys again at 2x2; this work is then a reference for it, not kept.
