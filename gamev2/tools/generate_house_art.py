#!/usr/bin/env python3
"""generate_house_art.py — draw the furniture of a Japanese home (issue #208)
and of a tower's lobby (issue #216, the `lobby-*` sprites at the end).

None of the GuttyKreum packs has a home interior (they are all
exteriors plus a train car; there is no Modern_Interiors), so everything the
house interiors of tools/generate_houses.py stand on, apart from the two
sprites tools/extract_house_interior.py does find, is drawn here the way
tools/generate_hokkaido.py draws Hokkaido, at half size and pixel-doubled, and
then put in the house look (docs/generators-and-checks.md): each sprite is
repainted to GuttyKreum sheet colours through SWAP as it is saved, everything
that stands has a 1px navy outline, the windows are the pack's dark glass and
nothing is lit yellow. Nothing here is a white line-art placeholder.

The colour constants and box / speckle / wall_frame / plaster are also
tools/generate_devhouse_art.py's, which draws its own sprites with them: change
a colour of this file's sprites in SWAP, not in the constant.

  floors (1x1, Floor layer)
    home-tatami-green_w / _e    the two halves of a tatami mat, fresh rush
    home-tatami-gold_w / _e     the same mat, sun-aged
    home-genkan_0_0             the entry's lowered stone floor
    home-agari_0_0              the board you step up onto from the genkan
  walls (1x2, the back wall; solid)
    home-wall-sand_0_0 / home-wall-moss_0_0    plaster under a beam (two colours)
    home-wall-shoji_0_0         a shoji screen
    home-wall-fusuma_0_0        a painted sliding door (the closet)
    home-wall-window-sand_0_0 / -moss_0_0      a window in that plaster
    home-tokonoma_0_0     2x2   the alcove: hanging scroll, a vase with a branch
  against the wall (1x2: the top half stands over the wall's lower half)
    home-tansu_0_0, home-bookshelf_0_0, home-tv_0_0, home-fridge_0_0
    home-kitchen_0_0      2x2   sink, hob and kettle under wall cupboards
  on the floor
    home-kotatsu-red_0_0 / -indigo_0_0   2x2   heated table under its quilt
    home-table_0_0        2x1   a low table (chabudai) with the tea things
    home-irori_0_0        2x2   the sunken hearth, an iron kettle on its hook
    home-futon-blue_0_0 / -rose_0_0      1x2   a futon laid out
    home-bed_0_0          1x2   a western bed
    home-stove_0_0        1x1   a paraffin stove with a kettle on it
    home-andon_0_0        1x1   a paper floor lamp
    home-getabako_0_0     1x1   the shoe cupboard by the door
    home-zabuton-red / -indigo / -green_0_0    1x1, flat: floor cushions
    home-shoes-a_0_0 / -b_0_0   1x1, flat: shoes left in the genkan
    home-doormat_0_0      1x1, flat: the mat you leave by

  a tower's lobby (issue #216)
    lobby-floor_a / _b          1x1  polished stone, laid as a chequer
    lobby-mat_0_0               1x1, flat: the entrance mat you leave by
    lobby-wall_0_0              1x2  panelled stone under a cornice (solid)
    lobby-lift_0_0              1x2  a lift: steel doors, the floor indicator, the call button
    lobby-directory_0_0         1x2  the building directory on the wall
    lobby-desk_0_0              3x1  the reception desk: a bell, a screen, the visitors' book
    lobby-sofa_0_0 / lobby-sofa-back_0_0   2x1  a sofa from the front, and from behind
    lobby-table_0_0             2x1  a glass coffee table with magazines
    lobby-plant_0_0             1x1  a potted palm
    office-desk-computer_0_0    1x1  an office desk, its screen and keyboard standing on the top half-cell
    office-chair_0_0            1x1  an office chair with its back to you, facing the desk (issue #462)

  the crab shop of Tanukikoji, Sapporo (issue #370), in the GuttyKreum house look (tools/house_look.py)
    crabshop-floor_0_0          1x1  pale steel tiles, laid as a chequer
    crabshop-wall_0_0           1x1  white tiles over a blue wave band and a steel skirting (solid)
    crabshop-noren_0_0          3x1  on the wall: the way to the back under a かに noren
    crabshop-tank_0_0           2x1  a crab tank on its cabinet
    crabshop-ice_0_0            2x1  crab, fish and squid on crushed ice, with price cards
    crabshop-counter_0_0        2x1  the seafood counter (the till): scales, bento, a till, a 蟹 card
    crabshop-crates_0_0         1x1  two styrofoam boxes

  the bookshop of Heiwa-dori, Asahikawa (issue #478; tools/generate_houses.py BOOKS), the house look again
    bookshop-in-floor_0_0       1x1  a sage carpet, a small weave
    bookshop-in-wall-a / -b_0_0 1x1  the back wall, which is the shelves: a cornice, three shelves of books (solid)
    bookshop-in-shelf_0_0       2x1  a free-standing stack of books, a genre card
    bookshop-in-table_0_0       2x1  the reading table: an open book, a pile of three, an unlit desk lamp
    bookshop-in-counter_0_0     2x1  the till counter: books to be priced, a bell, an old till, a 本 card
    bookshop-in-pile_0_0        1x1  the hundred-yen carton of paperbacks, a stack of five beside it
  the shooting gallery of Shinsekai, Osaka (issue #474; tools/generate_houses.py GALLERY), in the house look
    shateki-in-wall_0_0         1x1  a timber beam, mint boards in courses, a timber skirting (solid)
    shateki-in-targets_0_0      3x1  on the wall: three paper targets on a dark backboard, a cork in one
    shateki-in-prizes_0_0       2x1  on the wall: stepped shelves of boxed prizes and soft toys
    shateki-in-rack_0_0         2x1  on the wall: four cork rifles on a timber board
    shateki-in-counter_0_0      6x1  the counter (the till): rifles, corks, a price card, the cash tin
  the arts centre's foyer in San Franbourne, the spire (issue #502; tools/generate_houses.py FOYER), the house look
    foyer-in-wall_0_0               1x2  a timber cornice, plum wallpaper, an unlit brass rail, a timber dado (solid)
    foyer-in-wall-doors_0_0         3x2  that wall with the theatre's padded red doors, a porthole in each
    foyer-in-wall-boxoffice_0_0     2x2  that wall with the box office's arched window and brass grille
    foyer-in-wall-poster-a / -b_0_0 1x2  that wall with a framed show poster: an opera, a ballet of swans
    foyer-in-carpet_0_0             1x1  the red carpet up the middle of the foyer
    foyer-in-rope_0_0               2x1  two brass posts and a red rope: the queue's lane
    shateki-in-crate_0_0        1x1  a crate of spare prizes

  the okonomiyaki house of Osaka (issue #472; tools/generate_houses.py OKONOMIYAKI), in the house look in
  sheet colours that SWAP leaves alone; the sign's お好み焼 is PixelMplus12
    okonomiyaki-in-wall_0_0            1x1  a timber beam, charred boards, a copper skirting (tiles sideways)
    okonomiyaki-in-sign_0_0            2x1  お好み焼 on the front's green board in a timber frame
    okonomiyaki-in-hood_0_0            3x1  the copper hood over the range, a steel duct up the middle
    okonomiyaki-in-menu_0_0            2x1  seven menu plaques on a rail, the fourth red
    okonomiyaki-in-range_0_0           3x1  the back range: a stockpot, shredded cabbage, batter, eggs
    okonomiyaki-in-dresser_0_0         2x1  a dresser: plates and bowls, sauce tins and beer bottles
    okonomiyaki-in-counter-sauce_0_0   2x1  the counter: a sauce pot, mayonnaise, shakers, a menu card
    okonomiyaki-in-counter-teppan_0_0  3x1  the counter's iron teppan: one okonomiyaki done, one cooking
    okonomiyaki-in-counter-till_0_0    2x1  the counter: chopsticks, small plates, the till
    (the three counter pieces are one drawing, okonomi_counter, so they join with no outline between them)

  the shogi parlour of Shinsekai, Osaka (issue #473; tools/generate_houses.py SHOGI), in the house look in
  sheet colours that SWAP leaves alone; the frame's 王将 is PixelMplus12
    shogi-in-wall_0_0           1x1  a timber beam, sand plaster, a dark boarded wainscot, a post (tiles sideways)
    shogi-in-nameboard_0_0      3x1  on the wall: the club's wooden name tags on two rails, in order of rank
    shogi-in-frame_0_0          2x1  on the wall: 王将 on paper in a wide mount, a red seal
    shogi-in-board-a_0_0        1x1  a kaya board on its legs, the game at its start
    shogi-in-board-b_0_0        1x1  the same board, a middle game, pieces in hand on the stands
    shogi-in-desk_0_0           1x1  the keeper's desk (the till): a cash tin, a teapot, two cups, the ledger
    shogi-in-shelf_0_0          1x1  a low cabinet of folding boards and piece boxes, a chess clock on top
    (the two boards are one drawing, shogi_board, with a different game on each)
  the Higashi Chaya teahouses of Kanazawa (issue #475; tools/generate_houses.py CHAYA), drawn with
  tools/house_look.py in sheet colours (the walls' beam, rail and skirting are wall_frame's, through SWAP)
    chaya-in-wall-bengara_0_0   1x2  red earthen wall under the home kit's beam and rail (solid)
    chaya-in-wall-gunjo_0_0     1x2  the same wall in ultramarine
    chaya-in-byobu_0_0          2x2  a four-panel gold folding screen: a pine bough, a red sun
    chaya-in-shelf_0_0          1x2  the tea shelf: lacquer caddies, tea bowls, whisk and ladle, the water jar
    chaya-in-ro_0_0             1x1  the hearth cut into the tatami, the iron kettle on its coals
    chaya-in-table_0_0          2x1  a low black lacquer table: two bowls of matcha, a plate of sweets
    chaya-in-shamisen_0_0       1x2  a shamisen upright on its stand


  Shinsekai's gyoza izakaya, Osaka (issue #471), the same look; the kanji are PixelMplus12
    gyoza-in-wall_0_0           1x1  a beam, pink-cream plaster, a rail and dark boards (solid)
    gyoza-in-menu_0_0           3x1  on the wall: four menu strips between two red lanterns
    gyoza-in-noren_0_0          2x1  on the wall: the way to the kitchen under a 餃子 noren
    gyoza-in-grill_0_0          2x1  the small grill: a pan of gyoza frying, one under its lid
    gyoza-in-shelf_0_0          3x1  the back shelf: bottles, flasks, plates, a stack of steamers
    gyoza-in-counter-a_0_0      2x1  the counter's end: soy, vinegar, chili oil, chopsticks, saucers
    gyoza-in-counter-b_0_0      3x1  the counter: two plates of gyoza, two beers, a saucer

  Shinsekai's retro arcade (issue #470; tools/generate_houses.py ARCADE), drawn as the karaoke bar is, in
  the front's colours
    arcade-in-floor-a / -b_0_0           1x1  the carpet, confetti on dark violet, laid as a chequer
    arcade-in-mat_0_0                    1x1, flat: the mat you leave by
    arcade-in-wall_0_0                   1x2  violet cladding under a pink neon tube and chevrons (solid)
    arcade-in-wall-sign_0_0              3x2  the GAME marquee, unlit bulbs round it
    arcade-in-wall-prizes_0_0            2x2  shelves of plush toys and boxed figures
    arcade-in-counter_0_0                2x1  the prize counter: prizes under glass, a bear, tickets, a capsule jar
    arcade-in-cabinet-pink / -blue / -mint_0_0  1x2  an upright cabinet: an invader, a maze, falling blocks
    arcade-in-crane-pink / -mint_0_0     1x2  a crane machine, its claw over a heap of plush
    arcade-in-table_0_0                  1x1  a table cabinet, a game under its glass
    arcade-in-stool-w / -e_0_0           1x1  a red stool, west or east of a table

  the Nakamise stall halls of Asakusa (issue #479; tools/generate_houses.py NAKAMISE), in the crab shop's look
  (house_look.RAMPS tones and the ink); the sign's 仲見世 is PixelMplus12
    nakamise-door_0_0           1x1  the doorway in a hall's street wall of shrine-walls tiles: their beam and sill,
                                     timber jambs, three indigo noren panels over the dark, a stone threshold
    nakamise-in-floor_0_0       1x1  stone flags in two courses, the lower half a slab along
    nakamise-in-wall_0_0        1x1  a vermilion beam and post, cream plaster, a timber wainscot (solid, tiles sideways)
    nakamise-in-sign_0_0        3x1  on the wall: 仲見世 on a cream board in a red frame, a red lantern each end
    nakamise-in-stall-fans_0_0  2x1  a stall under a striped valance: folding fans, a fox mask, pinwheels
    nakamise-in-stall-cats_0_0  2x1  three steps under a red cloth: lucky cats, a paw up, and daruma
    nakamise-in-counter_0_0     2x1  the counter (the till): a ningyo-yaki mould of little cakes, a paper bag, a till
    nakamise-in-senbei_0_0      1x1  two glass jars of rice crackers on a low stand, a price card
  Zuihoden's worship room in Sendai (issue #515; tools/generate_houses.py ZUIHODEN), in the house look: black
  lacquer in two tones under a gilt beam and painted brackets, gold in the gold ramp
    zuihoden-in-wall_0_0        1x2  lacquer boards between the beam, the brackets, a gilt rail and the plinth (solid)
    zuihoden-in-wall-crest_0_0  1x2  the same wall with the Date nine-star crest
    zuihoden-in-shrine_0_0      3x2  the altar: the seated statue behind open gilt doors, vases and a burner
    zuihoden-in-saisen_0_0      1x1  the offering box, gilt slats on top
    zuihoden-in-shokudai_0_0    1x2  a candle on a tall lacquer stand
    zuihoden-in-case_0_0        2x1  a glass case of relics: a sword, a writing box, a pipe, a pencil
    zuihoden-in-armour_0_0      1x2  the armour with the crescent helmet, seated on its chest
  Sapporo's Akarenga and Clock Tower (issue #518; tools/generate_houses.py AKARENGA, TOKEIDAI), in the house look
    akarenga-in-wall_0_0             1x2  white plaster in moulded panels over a dado of red brick (solid)
    akarenga-in-wall-portrait-a_0_0  1x2  the same wall with a governor in oils in a gilt frame (and -b, the other)
    akarenga-in-wall-stair_0_0       3x2  the grand stair, the red runner up it, newels, rails and a cord across its foot
    akarenga-in-carpet_0_0           1x1  the runner on the floor, red with gold stripes
    akarenga-in-case_0_0             2x1  a glass case: an old map of Hokkaido, a compass and a pen
    akarenga-in-model_0_0            1x2  the hall in miniature under a glass box on a plinth
    tokeidai-in-wall_0_0             1x2  white weatherboards over a green wainscot (solid)
    tokeidai-in-wall-works_0_0       3x2  the clock's movement behind glass: wheels, pendulum, weights
    tokeidai-in-wall-window_0_0      1x2  a small window onto the swinging pendulum
    tokeidai-in-wall-board-a_0_0     1x2  an exhibit board, an old photograph of the hall (and -b, a drawing of the dial)
  Himeji Castle's keep (issues #520, #556; tools/generate_houses.py HIMEJI_KEEP), in the house look:
  dark timber under white plaster, the courses shared by the wall pieces (himeji_courses)
    himeji-keep-in-wall_0_0         1x2  a beam, white plaster, a peg rail, dark boards, a skirting, a post (solid)
    himeji-keep-in-wall-rack_0_0    2x2  the same wall hung with three spears and two matchlocks
    himeji-keep-in-stair-up_0_0     1x3  flat: the steep stair up through the lookout's floor, the wall either side
    himeji-keep-in-edge_0_0         1x1  the cut edge of the lookout's floor, over the hall's back wall
    himeji-keep-in-stair-down_0_0   1x1  the hatch in the lookout's floor, the stair going down
    himeji-keep-in-armour_0_0       1x2  a suit of armour laced in green on its box, a gold butterfly on it
    himeji-keep-in-model_0_0        1x2  the keep in miniature on a table
    himeji-keep-in-window-1.._4_0_0 2x2  the lookout's four windows: one view south, cut in four, east on the left

  the Great Buddha Hall of Todaiji in Nara (issue #522; tools/generate_houses.py DAIBUTSUDEN), in the house look:
  white plaster between timber posts under beams and brackets, bronze in the green ramp, gold in the gold ramp
    daibutsuden-in-wall_0_0         1x3  plaster between posts under the beams and brackets (solid)
    daibutsuden-in-buddha_0_0       5x4  the Great Buddha before his gilt halo, on his lotus dais and its stone
                                         platform (the last row lies on the floor); in game.lookUp.sprites (LOOK_UP)
    daibutsuden-in-pillar_0_0       1x3  a great pillar of timber staves in iron hoops
    daibutsuden-in-pillar-hole_0_0  1x3  the same pillar with the hole through its foot
    daibutsuden-in-saisen_0_0       1x1  the offering box, timber, iron straps, a gilt roundel
    daibutsuden-in-jokoro_0_0       1x1  the bronze incense burner, five sticks burning in its ash
    daibutsuden-in-floor_0_0        1x1  stone flags, darker than Nakamise's

  the open-plan office floor up every tower (issue #551; tools/generate_houses.py OFFICE), in the house look
    openplan-window-1.._5_0_0       2x2  the floor's five windows: one view of the towers across the avenue, cut in
                                         five, under the lobby wall's cornice and over its skirting
    openplan-beer-fridge_0_0        1x2  the konbini cooler (generate_cooler_art.draw) stocked with beer, a gold plate
    openplan-beanbag-w / -e_0_0     1x1  a beanbag, red west of the lounge's table, green east of it (its mirror)
    openplan-pingpong_0_0           3x2  a table-tennis table, its net, two bats and a ball
    openplan-rug_0_0                1x1  a woven rug in muted blue, tiling both ways


Deterministic and idempotent (no source image): rewrites the PNGs in
  the karaoke bar (issue #372): house_look.py's helpers and ink outline, sheet
  colours as drawn (nothing of it goes through SWAP)
    karaoke-in-floor-a / -b_0_0          1x1  the carpet, laid as a chequer
    karaoke-in-mat_0_0                   1x1, flat: the mat you leave by
    karaoke-in-wall_0_0                  1x2  padded wall under a neon tube (solid)
    karaoke-in-wall-bottles_0_0          3x2  the wall of bottles: shelves on a mirror, cupboards
    karaoke-in-wall-screen_0_0           2x2  the karaoke screen, its lyric, the machine under it
    karaoke-in-bar_0_0                   3x1  the bar: a beer tap, a highball and a beer, edamame, the till
    karaoke-in-stool_0_0                 1x1  a bar stool
    karaoke-in-mic_0_0                   1x2  a microphone on its stand
    karaoke-in-speaker_0_0               1x2  a speaker
    karaoke-in-sofa_0_0                  2x1  the sofa, from behind
    karaoke-in-table_0_0                 2x1  a low table: the song book, a tambourine, the remote, a glass

  Tanukikoji's souvenir shop and drugstore (issue #371; tools/generate_houses.py OMIYAGE, DRUGSTORE),
  drawn with tools/house_look.py in sheet colours that SWAP leaves alone
    omiyage-in-wall_0_0         1x1  a timber beam, pink-cream plaster, a timber wainscot (tiles sideways)
    omiyage-in-sign_0_0         3x1  北海道みやげ on a cream board, an unlit lantern at each end
    omiyage-in-rack_0_0         2x1  a stepped timber rack of boxed sweets, price cards
    omiyage-in-counter_0_0      2x1  the timber counter: a sample tray, a wrapped box, an old till
    omiyage-in-crates_0_0       1x1  two wooden crates, a star stamp, the top one open
    omiyage-in-boxes_0_0        1x1  cardboard cartons under two gift boxes
    drugstore-in-sign_0_0       3x1  クスリ on a dim gold panel, a green cross each side, a red band
    drugstore-in-cabinet_0_0    3x1  the dispensary: small drawers, dark-glass doors, a green cross
    drugstore-in-counter_0_0    3x1  the pharmacy counter: a green band, a cross plate, a till, a medicine bag
    drugstore-in-shelf-drinks_0_0 1x1  tonics, cans and bottles, a pink sale card
    drugstore-in-shelf-aid_0_0  1x1  boxed medicine, bandages, blue bottles, tissue packs
    drugstore-in-basket_0_0     1x1  a wire sale basket heaped with packs

Deterministic and idempotent (no source image; the karaoke screen's lyric is set in the game's own
fonts/PixelMplus12-Grid.ttf through house_look): rewrites the PNGs in
assets/sprites/ and registers them in config.json spriteMetadata + tileNames.
Needs Pillow; the crab shop's sprites also need fonts/PixelMplus12-Grid.ttf,
read from gamev2/. Run from gamev2/ BEFORE generate_houses.py:
    python3 tools/generate_house_art.py [--preview out.png]
"""
import json
import math
import sys
from PIL import Image, ImageDraw

import house_look as hl
from generate_hokkaido import (C, rgb, canvas, outline, INK, RED, RED_HI, RED_LO, CREAM, CREAM_LO,
                               CREAM_DK, WHITE, GLASS, GLASS_HI, GLASS_DK, WOOD, WOOD_LO, WOOD_DK,
                               STONE, STONE_LO, STONE_DK, GREEN, GREEN_LO, GREEN_HI, GOLD, AMBER, NAVY)
from generate_sendai_art import repaint, pane
import house_look as hl

# These keep their values: generate_devhouse_art.py draws with them too. This
# file's sprites reach the pack's colours through SWAP, at save.

WOOD_HI = rgb('d7a98c')
BEAM, BEAM_HI, BEAM_LO = rgb('5e4a42'), rgb('7c6455'), rgb('3d302e')
PAPER, PAPER_LO, PAPER_DK = rgb('f7f1e3'), rgb('e6dcc6'), rgb('cbbfa6')
RUSH = {'green': (rgb('c3c98c'), rgb('b2ba7d'), rgb('98a26b')),
        'gold': (rgb('dccb8e'), rgb('cdb97c'), rgb('b39d66'))}
HERI, HERI_HI = rgb('2f4a44'), rgb('46695c')
RUSH_END = rgb('6f7a52')
PLASTER = {'sand': (rgb('e7d8b9'), rgb('d6c4a0'), rgb('bfab86')),
           'moss': (rgb('c3cbab'), rgb('aeb894'), rgb('95a07c'))}
INDIGO, INDIGO_HI, INDIGO_LO = rgb('3c4f86'), rgb('6480bd'), rgb('26335c')
ROSE, ROSE_HI, ROSE_LO = rgb('d98f96'), rgb('efb9b7'), rgb('b4686f')
SKY, SKY_HI, SKY_LO = rgb('7fa6d6'), rgb('a9c8ec'), rgb('5c80b4')
STEEL, STEEL_HI, STEEL_LO = rgb('b9c4cf'), rgb('e2e9ef'), rgb('7f8ea0')
IRON, IRON_HI = rgb('2c2d3a'), rgb('4b4f63')
ASH, ASH_LO = rgb('a9a59c'), rgb('8a857d')
LIT, LIT_HI, EMBER = rgb('f2c66a'), rgb('fbe6a4'), rgb('e8623a')
ORANGE = rgb('f0943a')


def box(d, x0, y0, x1, y1, top, face, lo, th):
    """A piece of furniture seen from above and in front: `th` rows of top
    face, the front face under it, a lit top edge and a shaded foot."""
    d.rectangle([x0, y0, x1, y0 + th - 1], fill=top)
    d.rectangle([x0, y0 + th, x1, y1], fill=face)
    d.line([(x0, y0 + th), (x1, y0 + th)], fill=lo)
    d.line([(x0, y1), (x1, y1)], fill=lo)


def speckle(d, x0, y0, x1, y1, colour, seed, every=11):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x * 7 + y * 13 + seed * 5) % every == 0 and (x + y * 3 + seed) % 3 == 0:
                d.point((x, y), fill=colour)


# ---- floors --------------------------------------------------------------------
def tatami(colour, half):
    def draw():
        im, d = canvas(1, 1)
        base, mid, lo = RUSH[colour]
        d.rectangle([0, 0, 31, 31], fill=base)
        for y in range(0, 32, 2):                          # the rush, woven across the mat
            d.line([(0, y), (31, y)], fill=mid)
        speckle(d, 0, 3, 31, 28, lo, 3 if half == 'w' else 8, every=7)
        d.line([(0, 0), (31, 0)], fill=HERI)               # the cloth border (heri), both long sides
        d.line([(0, 31), (31, 31)], fill=HERI)
        d.line([(0, 1), (31, 1)], fill=lo); d.line([(0, 30), (31, 30)], fill=lo)
        for x in range(1, 32, 4):
            d.point((x, 0), fill=HERI_HI); d.point((x + 2, 31), fill=HERI_HI)
        x = 0 if half == 'w' else 31                       # where this mat ends and the next begins
        d.line([(x, 1), (x, 30)], fill=RUSH_END)
        d.line([(1 if half == 'w' else 30, 2), (1 if half == 'w' else 30, 29)], fill=lo)
        return im
    return draw


def genkan():
    im, d = canvas(1, 1)
    d.rectangle([0, 0, 31, 31], fill=STONE_LO)
    for y in range(0, 32, 16):
        for x in range(0, 32, 16):
            d.rectangle([x + 1, y + 1, x + 14, y + 14], fill=STONE if (x + y) % 32 == 0 else rgb('a9b2bb'))
            d.line([(x + 1, y + 14), (x + 14, y + 14)], fill=rgb('9099a6'))
    d.rectangle([0, 0, 31, 2], fill=STONE_DK)              # in the shadow of the step above it
    return im


def agari():
    im, d = canvas(1, 1)
    d.rectangle([0, 0, 31, 31], fill=WOOD)
    for y in (0, 13):
        d.line([(0, y), (31, y)], fill=WOOD_LO)
    for x, y in ((5, 5), (19, 8), (11, 19), (25, 21)):      # the grain of two long boards
        d.line([(x, y), (x + 5, y)], fill=rgb('c99a80'))
    d.line([(0, 26), (31, 26)], fill=WOOD_HI)              # the worn front edge of the step...
    d.rectangle([0, 27, 31, 30], fill=WOOD_LO)             # ...and its riser, down to the genkan
    d.line([(0, 31), (31, 31)], fill=WOOD_DK)
    return im


# ---- the back wall, 1x2 ----------------------------------------------------------
def wall_frame(d, w=32):
    """What every wall piece shares, so they join side by side: the ceiling
    beam, the picture rail (nageshi) and the skirting board."""
    d.rectangle([0, 0, w - 1, 5], fill=BEAM)
    d.line([(0, 0), (w - 1, 0)], fill=BEAM_LO)
    d.line([(0, 5), (w - 1, 5)], fill=BEAM_LO)
    d.line([(0, 1), (w - 1, 1)], fill=BEAM_HI)
    d.rectangle([0, 16, w - 1, 18], fill=BEAM)
    d.line([(0, 16), (w - 1, 16)], fill=BEAM_HI)
    d.rectangle([0, 58, w - 1, 63], fill=BEAM)
    d.line([(0, 58), (w - 1, 58)], fill=BEAM_HI)
    d.line([(0, 63), (w - 1, 63)], fill=BEAM_LO)


def plaster(colour):
    def draw():
        im, d = canvas(1, 2)
        base, mid, lo = PLASTER[colour]
        d.rectangle([0, 0, 31, 63], fill=base)
        speckle(d, 0, 6, 31, 57, mid, 1, every=5)
        d.line([(0, 6), (31, 6)], fill=lo); d.line([(0, 19), (31, 19)], fill=lo)
        wall_frame(d)
        return im
    return draw


def shoji():
    im, d = canvas(1, 2)
    d.rectangle([0, 0, 31, 63], fill=BEAM)                  # the screen's own frame: no plaster shows
    for x0 in (1, 17):                                      # two sliding leaves
        d.rectangle([x0, 20, x0 + 13, 56], fill=PAPER)
        for y in range(20, 57):                             # daylight through the paper
            if y > 46:
                d.line([(x0, y), (x0 + 13, y)], fill=PAPER_LO)
        for x in range(x0 + (46 + x0) % 2, x0 + 14, 2):      # the two bands dithered together
            d.point((x, 46), fill=PAPER_LO)
        for x in (x0 + 4, x0 + 9):
            d.line([(x, 20), (x, 56)], fill=WOOD_LO)
        for y in (26, 32, 38, 44, 50):
            d.line([(x0, y), (x0 + 13, y)], fill=WOOD_LO)
    d.rectangle([0, 7, 31, 15], fill=PAPER_LO)              # the transom (ranma) above the rail
    for x in range(3, 32, 4):
        d.line([(x, 7), (x, 15)], fill=WOOD_LO)
    wall_frame(d)
    return im


def fusuma():
    im, d = canvas(1, 2)
    d.rectangle([0, 0, 31, 63], fill=IRON)                  # black lacquer frame: no plaster shows
    for i, x0 in enumerate((1, 17)):
        d.rectangle([x0, 20, x0 + 13, 56], fill=PAPER)
        d.rectangle([x0, 44, x0 + 13, 56], fill=PAPER_LO)   # a band of mist low on the leaf
        for k, (px, py) in enumerate(((3, 40), (6, 36), (9, 39), (11, 34), (5, 31))):   # a pine bough in ink and green
            d.line([(x0 + px - 2, py + i), (x0 + px + 2, py + i)], fill=GREEN if k % 2 else GREEN_LO)
        d.line([(x0 + 2, 43), (x0 + 11, 33 + i)], fill=BEAM_HI)
        d.rectangle([x0 + (10 if i == 0 else 2), 38, x0 + (11 if i == 0 else 3), 40], fill=IRON)   # the pulls meet in the middle
        d.point((x0 + (10 if i == 0 else 2), 38), fill=GOLD)
    d.rectangle([0, 7, 31, 15], fill=PAPER_LO)              # a plain paper transom
    d.line([(15, 7), (15, 15)], fill=IRON); d.line([(16, 7), (16, 15)], fill=IRON)
    wall_frame(d)
    return im


def wall_window(colour):
    def draw():
        im, d = canvas(1, 2)
        base, mid, lo = PLASTER[colour]
        d.rectangle([0, 0, 31, 63], fill=base)
        speckle(d, 0, 6, 31, 57, mid, 4, every=5)
        wall_frame(d)
        d.rectangle([3, 22, 28, 48], fill=BEAM)
        pane(d, 5, 24, 26, 46)                                  # the pack's dark glass
        d.line([(15, 24), (15, 46)], fill=BEAM); d.line([(16, 24), (16, 46)], fill=BEAM_HI)
        d.line([(5, 35), (26, 35)], fill=BEAM)
        d.rectangle([2, 49, 29, 50], fill=WOOD); d.line([(2, 51), (29, 51)], fill=lo)   # the sill
        return im
    return draw


def tokonoma():
    im, d = canvas(2, 2)
    d.rectangle([0, 0, 63, 63], fill=WOOD_LO)               # framed in timber: no plaster shows
    d.rectangle([2, 7, 57, 57], fill=rgb('a89674'))         # the recess, in its own shade
    d.rectangle([2, 7, 57, 12], fill=rgb('7f6f58'))         # and darker under the lintel
    d.rectangle([2, 7, 4, 57], fill=rgb('8f7f64'))
    speckle(d, 5, 13, 57, 50, rgb('9c8a6a'), 6, every=5)
    # the hanging scroll: brocade, paper, an ink mountain, a red seal
    d.rectangle([17, 10, 34, 47], fill=INDIGO_LO)
    d.rectangle([18, 14, 33, 43], fill=PAPER)
    d.line([(16, 10), (35, 10)], fill=BEAM_LO); d.rectangle([15, 47, 36, 48], fill=BEAM_LO)
    d.line([(25, 7), (25, 9)], fill=BEAM_LO)
    for x, top in zip(range(20, 32), (36, 33, 30, 27, 25, 27, 29, 26, 24, 28, 32, 35)):
        d.line([(x, top), (x, 38)], fill=rgb('7c8088') if x % 3 else rgb('5a5e68'))
    d.line([(19, 39), (32, 39)], fill=PAPER_DK)
    d.ellipse([27, 17, 31, 21], fill=RED)                   # the sun
    d.rectangle([20, 40, 21, 41], fill=RED_LO)              # the seal
    # the raised floor board of the alcove, and a vase with a flowering branch
    d.rectangle([2, 51, 57, 57], fill=WOOD); d.line([(2, 51), (57, 51)], fill=WOOD_HI)
    d.line([(2, 57), (57, 57)], fill=WOOD_DK)
    d.rectangle([44, 42, 50, 50], fill=SKY_LO); d.rectangle([45, 40, 49, 42], fill=SKY)
    d.line([(44, 44), (44, 49)], fill=SKY_HI); d.line([(43, 51), (51, 51)], fill=WOOD_DK)
    for (x0, y0), (x1, y1) in (((47, 40), (46, 30)), ((46, 30), (50, 22)), ((46, 32), (41, 26)), ((48, 27), (53, 25))):
        d.line([(x0, y0), (x1, y1)], fill=BEAM_LO)
    for x, y in ((50, 22), (41, 26), (53, 25), (44, 29), (49, 25), (52, 21), (40, 24)):
        d.rectangle([x - 1, y - 1, x, y], fill=ROSE_HI); d.point((x, y), fill=ROSE)
    # the alcove post (tokobashira), a natural trunk, down its right side
    d.rectangle([58, 6, 62, 57], fill=WOOD_LO); d.line([(59, 6), (59, 57)], fill=WOOD)
    d.line([(62, 6), (62, 57)], fill=WOOD_DK)
    for y in (18, 33, 46):
        d.point((60, y), fill=WOOD_DK)
    wall_frame(d, 64)
    d.rectangle([2, 16, 57, 18], fill=rgb('a89674'))        # the rail stops at the alcove...
    d.rectangle([2, 16, 4, 18], fill=rgb('8f7f64'))
    d.rectangle([17, 16, 34, 18], fill=INDIGO_LO)           # ...and the scroll hangs across where it was
    d.line([(0, 6), (0, 57)], fill=WOOD); d.line([(1, 6), (1, 57)], fill=WOOD_DK)
    d.line([(63, 6), (63, 57)], fill=WOOD_DK)
    return im


# ---- against the wall, 1x2 (the top half stands over the wall) --------------------
def tansu():
    im, d = canvas(1, 2)
    box(d, 2, 20, 29, 61, WOOD_HI, WOOD, WOOD_LO, 5)
    for y0, y1, split in ((26, 33, True), (35, 42, False), (44, 51, False), (53, 60, False)):
        d.rectangle([4, y0, 27, y1], fill=rgb('a87861'))
        d.line([(4, y0), (27, y0)], fill=WOOD_HI); d.line([(4, y1), (27, y1)], fill=WOOD_DK)
        if split:
            d.line([(15, y0), (15, y1)], fill=WOOD_DK); d.line([(16, y0), (16, y1)], fill=WOOD_HI)
        for hx in ((9, 22) if split else (15,)):            # iron pulls and corner plates
            d.rectangle([hx - 2, y0 + 3, hx + 2, y0 + 4], fill=IRON); d.point((hx, y0 + 5), fill=IRON)
        for cx in (4, 27):
            d.point((cx, y0), fill=IRON); d.point((cx, y1), fill=IRON)
    d.rectangle([9, 14, 15, 20], fill=RED); d.rectangle([10, 12, 14, 14], fill=RED_HI)   # a daruma on top
    d.rectangle([11, 15, 13, 17], fill=CREAM); d.point((11, 16), fill=INK); d.point((13, 16), fill=INK)
    d.rectangle([19, 16, 25, 20], fill=PAPER); d.line([(19, 20), (25, 20)], fill=PAPER_DK)   # a folded cloth
    outline(im, NAVY)
    return im


def bookshelf():
    im, d = canvas(1, 2)
    box(d, 2, 10, 29, 61, WOOD_HI, WOOD_LO, WOOD_DK, 4)
    spines = (RED, INDIGO, GREEN_HI, GOLD, CREAM, SKY, ROSE, GREEN, RED_LO)
    for row, y0 in enumerate((16, 28, 40, 52)):
        d.rectangle([4, y0, 27, y0 + 9], fill=rgb('3d302e'))
        x, k = 5, row * 5
        while x < 26:
            w = 2 + (k * 7 + row) % 2
            h = 7 + (k * 3) % 3
            if (k + row) % 7 == 6:                          # a gap, or a book lying flat
                d.rectangle([x, y0 + 7, min(26, x + 5), y0 + 9], fill=spines[k % len(spines)])
                x += 7
            else:
                d.rectangle([x, y0 + 10 - h, min(26, x + w - 1), y0 + 9], fill=spines[k % len(spines)])
                d.point((x, y0 + 11 - h), fill=WHITE if k % 3 == 0 else spines[(k + 1) % len(spines)])
                x += w + (1 if k % 4 == 0 else 0)
            k += 1
        d.line([(3, y0 + 10), (28, y0 + 10)], fill=WOOD)
    outline(im, NAVY)
    return im


def souvenir_shelf():
    """2x2, against the wall: the open shelf at home the trip's souvenirs go on (#564). Two empty
    compartments; src/Souvenirs.js puts one thing per region on them in the game."""
    im, d = canvas(2, 2)
    box(d, 2, 4, 61, 61, WOOD_HI, WOOD, WOOD_LO, 4)
    for y0, y1 in ((10, 32), (36, 57)):
        d.rectangle([5, y0, 58, y1], fill=BEAM_LO)          # the dark back of a compartment
        d.line([(5, y0), (58, y0)], fill=BEAM)               # its top, in shadow
        d.rectangle([4, y1 + 1, 59, y1 + 2], fill=WOOD_HI)   # the shelf board it stands on
        d.line([(4, y1 + 3), (59, y1 + 3)], fill=WOOD_DK)
    d.rectangle([30, 10, 33, 57], fill=WOOD); d.line([(30, 10), (30, 57)], fill=WOOD_HI)   # the middle post
    d.line([(33, 10), (33, 57)], fill=WOOD_DK)
    outline(im, NAVY)
    return im


def tv():
    im, d = canvas(1, 2)
    box(d, 1, 40, 30, 61, WOOD_HI, WOOD, WOOD_LO, 5)        # the low stand
    d.rectangle([3, 47, 14, 59], fill=WOOD_LO); d.rectangle([17, 47, 28, 59], fill=GLASS_DK)
    d.line([(18, 53), (27, 53)], fill=IRON_HI); d.point((26, 50), fill=AMBER)   # a recorder behind glass
    d.point((12, 53), fill=WOOD_DK)
    d.rectangle([13, 37, 18, 40], fill=IRON); d.rectangle([9, 40, 22, 41], fill=IRON_HI)   # the foot
    d.rectangle([2, 14, 29, 37], fill=IRON)                 # the set
    d.rectangle([4, 16, 27, 35], fill=GLASS_DK)
    d.rectangle([4, 16, 27, 22], fill=SKY_LO); d.rectangle([4, 23, 27, 27], fill=SKY)   # the evening news: a weather map
    d.rectangle([4, 28, 27, 35], fill=INDIGO)
    for x, y in ((8, 20), (15, 18), (21, 21)):
        d.rectangle([x, y, x + 3, y + 1], fill=WHITE)
    d.rectangle([6, 30, 16, 31], fill=WHITE); d.rectangle([6, 33, 12, 33], fill=SKY_HI)
    d.rectangle([20, 29, 25, 34], fill=AMBER); d.point((22, 31), fill=RED)
    d.point((28, 36), fill=RED)
    outline(im, NAVY)
    return im


def fridge():
    im, d = canvas(1, 2)
    box(d, 3, 8, 28, 61, WHITE, rgb('e4ebf2'), STEEL, 5)
    d.line([(3, 31), (28, 31)], fill=STEEL_LO); d.line([(3, 32), (28, 32)], fill=WHITE)
    d.rectangle([24, 18, 25, 28], fill=STEEL_LO); d.rectangle([24, 35, 25, 47], fill=STEEL_LO)
    d.line([(27, 13), (27, 60)], fill=STEEL)
    d.rectangle([7, 17, 12, 23], fill=PAPER); d.line([(8, 19), (11, 19)], fill=STEEL_LO)   # a note, a magnet, a photo
    d.line([(8, 21), (10, 21)], fill=STEEL_LO); d.point((9, 17), fill=RED)
    d.rectangle([15, 20, 19, 25], fill=SKY); d.rectangle([15, 23, 19, 25], fill=GREEN_HI)
    d.rectangle([8, 37, 10, 39], fill=ORANGE); d.rectangle([13, 39, 15, 41], fill=INDIGO_HI)
    outline(im, NAVY)
    return im


def kitchen():
    im, d = canvas(2, 2)
    # wall cupboards and the extractor hood, over a tiled splashback
    box(d, 1, 2, 38, 19, WOOD_HI, WOOD, WOOD_LO, 3)
    for x0 in (3, 15, 27):
        d.rectangle([x0, 7, x0 + 9, 17], fill=rgb('c99a80')); d.line([(x0, 17), (x0 + 9, 17)], fill=WOOD_LO)
        d.point((x0 + 8, 12), fill=IRON)
    d.polygon([(42, 2), (61, 2), (63, 14), (40, 14)], fill=STEEL)
    d.line([(42, 2), (61, 2)], fill=STEEL_HI); d.rectangle([40, 14, 63, 17], fill=STEEL_LO)
    d.line([(44, 16), (59, 16)], fill=IRON_HI)
    d.rectangle([1, 20, 62, 33], fill=WHITE)
    for x in range(1, 63, 6):
        d.line([(x, 20), (x, 33)], fill=STEEL_HI)
    d.line([(1, 26), (62, 26)], fill=STEEL_HI)
    for i, x in enumerate((6, 10, 14)):                     # ladle, turner, whisk on a rail
        d.line([(x, 22), (x, 29)], fill=IRON_HI); d.rectangle([x - 1, 29, x + 1, 31], fill=(STEEL_LO, IRON, STEEL)[i])
    d.line([(4, 22), (17, 22)], fill=STEEL_LO)
    # the worktop: sink and tap on the left, a two-ring hob with the kettle on the right
    box(d, 1, 34, 62, 61, STEEL_HI, WOOD, WOOD_LO, 12)
    d.rectangle([1, 34, 62, 45], fill=rgb('d9dfe5')); d.line([(1, 45), (62, 45)], fill=STEEL_LO)
    d.rectangle([5, 36, 24, 43], fill=STEEL_LO); d.rectangle([6, 37, 23, 42], fill=STEEL)
    d.line([(6, 37), (23, 37)], fill=IRON_HI); d.point((14, 40), fill=IRON)
    d.rectangle([14, 31, 15, 36], fill=STEEL_LO); d.line([(14, 31), (18, 31)], fill=STEEL_LO); d.point((18, 32), fill=STEEL_LO)
    d.rectangle([27, 37, 33, 42], fill=PAPER); d.rectangle([28, 36, 32, 36], fill=PAPER_LO)   # the rice cooker
    d.rectangle([29, 39, 31, 40], fill=AMBER); d.line([(27, 42), (33, 42)], fill=PAPER_DK)
    d.rectangle([38, 35, 61, 44], fill=IRON)
    for cx in (44, 55):
        d.ellipse([cx - 4, 36, cx + 4, 43], outline=IRON_HI)
    d.ellipse([40, 33, 48, 41], fill=SKY_LO); d.ellipse([41, 33, 47, 38], fill=SKY)   # the kettle, on the boil
    d.line([(42, 34), (45, 34)], fill=SKY_HI); d.line([(48, 36), (50, 34)], fill=SKY_LO)
    d.rectangle([43, 31, 45, 32], fill=IRON)
    d.point((51, 31), fill=WHITE); d.point((52, 29), fill=WHITE); d.point((51, 27), fill=STEEL_HI)
    for x0 in (3, 18, 33, 48):                              # the doors under the worktop
        d.rectangle([x0, 48, x0 + 12, 59], fill=rgb('c99a80')); d.line([(x0, 59), (x0 + 12, 59)], fill=WOOD_DK)
        d.line([(x0, 48), (x0 + 12, 48)], fill=WOOD_HI); d.point((x0 + 10, 53), fill=IRON)
    outline(im, NAVY)
    return im


# ---- on the floor ------------------------------------------------------------------
def kotatsu(base, hi, lo):
    def draw():
        im, d = canvas(2, 2)
        d.rounded_rectangle([2, 8, 61, 61], radius=7, fill=base)          # the quilt, spread on the tatami
        for y in range(8, 62):                                            # a woven check
            for x in range(2, 62):
                if im.getpixel((x, y))[3] and ((x // 5 + y // 5) % 2 == 0):
                    d.point((x, y), fill=hi)
        for y in range(52, 62):                                           # the near edge falls in shadow
            for x in range(2, 62):
                if im.getpixel((x, y))[3] and (x + y) % 2:
                    d.point((x, y), fill=lo)
        d.rounded_rectangle([2, 8, 61, 61], radius=7, outline=lo)
        for (x0, y0), (x1, y1) in (((12, 20), (4, 12)), ((51, 20), (59, 12)), ((12, 46), (5, 58)), ((51, 46), (58, 58))):
            d.line([(x0, y0), (x1, y1)], fill=lo)                         # the folds at its corners
        box(d, 12, 14, 51, 47, WOOD_HI, WOOD, WOOD_LO, 28)                # the table top over it
        d.rectangle([12, 14, 51, 15], fill=rgb('e6bfa3')); d.line([(12, 41), (51, 41)], fill=WOOD)
        for x in (22, 32, 42):
            d.line([(x, 16), (x, 40)], fill=rgb('c99a80'))
        d.ellipse([17, 20, 30, 30], fill=BEAM); d.ellipse([18, 20, 29, 28], fill=BEAM_HI)   # a bowl of mikan
        for x, y in ((20, 22), (24, 20), (26, 24), (22, 25)):
            d.ellipse([x, y, x + 3, y + 3], fill=ORANGE); d.point((x + 1, y), fill=AMBER)
        d.point((25, 20), fill=GREEN_HI)
        d.rectangle([38, 27, 42, 32], fill=SKY_LO); d.rectangle([39, 27, 41, 28], fill=rgb('7a9a55'))   # a cup of tea
        d.rectangle([37, 19, 46, 24], fill=PAPER); d.line([(38, 21), (44, 21)], fill=STONE_LO)   # the paper, half read
        d.line([(38, 23), (42, 23)], fill=STONE_LO)
        outline(im, NAVY)
        return im
    return draw


def low_table():
    im, d = canvas(2, 1)
    d.rounded_rectangle([4, 5, 59, 24], radius=6, fill=WOOD_HI)
    d.rounded_rectangle([4, 20, 59, 26], radius=3, fill=WOOD_LO)
    d.rounded_rectangle([4, 5, 59, 22], radius=6, fill=WOOD_HI)
    d.line([(8, 22), (55, 22)], fill=WOOD)
    for x in (20, 33, 46):
        d.line([(x, 7), (x, 21)], fill=rgb('c99a80'))
    for x in (9, 51):                                       # the stub legs
        d.rectangle([x, 26, x + 3, 29], fill=WOOD_DK)
    d.ellipse([24, 8, 33, 17], fill=IRON); d.ellipse([25, 8, 32, 14], fill=IRON_HI)   # an iron teapot
    d.line([(33, 12), (36, 10)], fill=IRON); d.arc([25, 4, 32, 12], 180, 360, fill=IRON)
    for x in (14, 41):
        d.rectangle([x, 12, x + 4, 16], fill=PAPER); d.rectangle([x + 1, 12, x + 3, 13], fill=rgb('7a9a55'))
    d.rectangle([46, 10, 53, 15], fill=RED_LO); d.rectangle([47, 10, 52, 13], fill=ROSE_HI)   # a plate of sweets
    outline(im, NAVY)
    return im


def irori():
    im, d = canvas(2, 2)
    d.rectangle([3, 12, 60, 60], fill=WOOD); d.rectangle([3, 12, 60, 14], fill=WOOD_HI)     # the frame, flush with the boards
    d.rectangle([3, 56, 60, 60], fill=WOOD_LO)
    d.rectangle([10, 19, 53, 52], fill=ASH); d.rectangle([10, 19, 53, 22], fill=ASH_LO)     # the ash bed
    d.rectangle([10, 19, 12, 52], fill=ASH_LO)
    speckle(d, 13, 23, 52, 51, ASH_LO, 5, every=5)
    for x, y in ((17, 27), (45, 30), (20, 47), (42, 46), (48, 39)):
        d.point((x, y), fill=WHITE)
    for (x0, y0, x1, y1) in ((24, 36, 33, 39), (30, 33, 40, 36), (27, 40, 38, 43)):          # charcoal, glowing
        d.rectangle([x0, y0, x1, y1], fill=IRON)
        d.rectangle([x0 + 1, y0 + 1, x1 - 2, y1 - 1], fill=EMBER); d.point((x0 + 3, y0 + 1), fill=LIT)
    d.line([(31, 0), (31, 22)], fill=BEAM_LO); d.line([(32, 0), (32, 22)], fill=BEAM)        # the hook from the rafters
    d.rectangle([28, 10, 35, 12], fill=WOOD_LO)                                             # its wooden fish
    d.ellipse([24, 21, 39, 34], fill=IRON); d.ellipse([25, 21, 38, 29], fill=IRON_HI)        # the iron kettle
    d.arc([25, 15, 38, 29], 180, 360, fill=IRON); d.line([(39, 26), (43, 23)], fill=IRON)
    d.rectangle([30, 20, 33, 21], fill=IRON)
    for x, y in ((44, 20), (45, 17), (44, 14)):
        d.point((x, y), fill=WHITE)
    for x in (16, 46):                                                                      # tongs stuck in the ash
        d.line([(x, 44), (x + 1, 50)], fill=IRON_HI)
    outline(im, NAVY)
    return im


def futon(base, hi, lo):
    def draw():
        im, d = canvas(1, 2)
        d.rounded_rectangle([3, 4, 28, 60], radius=3, fill=PAPER)            # the mattress
        d.line([(4, 60), (27, 60)], fill=PAPER_DK)
        d.rounded_rectangle([7, 7, 24, 16], radius=3, fill=WHITE)             # the pillow
        d.line([(9, 15), (22, 15)], fill=PAPER_LO)
        d.rounded_rectangle([2, 21, 29, 61], radius=4, fill=base)             # the quilt
        d.rectangle([2, 21, 29, 25], fill=PAPER_LO); d.line([(2, 26), (29, 26)], fill=lo)   # turned back at the top
        for y in range(30, 60, 8):
            for x in range(6, 28, 8):
                ox = x + (4 if (y // 8) % 2 else 0)
                if ox < 27:
                    d.rectangle([ox, y, ox + 1, y + 1], fill=hi); d.point((ox + 2, y + 1), fill=hi); d.point((ox - 1, y + 1), fill=hi)
        d.line([(3, 60), (28, 60)], fill=lo); d.line([(28, 28), (28, 59)], fill=lo)
        outline(im, NAVY)
        return im
    return draw


def bed():
    im, d = canvas(1, 2)
    box(d, 2, 2, 29, 12, WOOD_HI, WOOD, WOOD_LO, 3)                          # the headboard
    d.rectangle([3, 13, 28, 55], fill=WHITE)
    d.rounded_rectangle([6, 14, 25, 22], radius=3, fill=PAPER); d.line([(8, 21), (23, 21)], fill=PAPER_DK)
    d.rectangle([3, 26, 28, 55], fill=GREEN); d.rectangle([3, 26, 28, 29], fill=PAPER_LO)
    d.line([(3, 30), (28, 30)], fill=GREEN_LO)
    for y in range(34, 55, 6):
        d.line([(3, y), (28, y)], fill=GREEN_HI)
    d.line([(27, 31), (27, 55)], fill=GREEN_LO)
    box(d, 2, 55, 29, 61, WOOD_HI, WOOD, WOOD_LO, 2)                         # the foot board
    outline(im, NAVY)
    return im


def stove():
    im, d = canvas(1, 1)
    box(d, 7, 12, 24, 29, STONE, CREAM, CREAM_DK, 3)
    d.rectangle([10, 17, 21, 24], fill=IRON); d.rectangle([11, 18, 20, 23], fill=EMBER)   # the glowing mantle
    for x in (12, 15, 18):
        d.line([(x, 18), (x, 23)], fill=LIT)
    d.line([(11, 18), (20, 18)], fill=ORANGE)
    d.rectangle([9, 26, 12, 27], fill=IRON); d.point((21, 27), fill=RED)
    d.ellipse([10, 3, 21, 13], fill=GOLD); d.ellipse([11, 3, 20, 9], fill=rgb('e2c98a'))   # a brass kettle on top
    d.arc([11, 0, 20, 9], 180, 360, fill=IRON); d.line([(21, 8), (24, 6)], fill=GOLD)
    d.point((25, 4), fill=WHITE); d.point((26, 2), fill=WHITE)
    outline(im, NAVY)
    return im


def andon():
    im, d = canvas(1, 1)
    d.rectangle([9, 5, 22, 25], fill=LAMP)                  # the paper, unlit
    d.rectangle([9, 15, 22, 25], fill=LAMP_LO)
    d.rectangle([10, 6, 14, 6], fill=LAMP_HI)
    for x in (9, 15, 16, 22):
        d.line([(x, 5), (x, 25)], fill=BEAM)
    for y in (5, 12, 19, 25):
        d.line([(9, y), (22, y)], fill=BEAM)
    d.rectangle([8, 3, 23, 4], fill=BEAM_LO); d.rectangle([8, 26, 23, 27], fill=BEAM_LO)
    d.rectangle([9, 28, 10, 30], fill=BEAM_LO); d.rectangle([21, 28, 22, 30], fill=BEAM_LO)
    outline(im, NAVY)
    return im


def getabako():
    im, d = canvas(1, 1)
    box(d, 2, 8, 29, 29, WOOD_HI, WOOD, WOOD_LO, 5)
    for x0 in (4, 17):
        d.rectangle([x0, 15, x0 + 10, 27], fill=rgb('a87861'))
        for y in range(17, 27, 3):
            d.line([(x0 + 1, y), (x0 + 9, y)], fill=WOOD_DK)
    d.rectangle([6, 4, 11, 8], fill=SKY_LO); d.line([(8, 1), (8, 4)], fill=GREEN_LO)     # a bud vase, and the keys
    d.rectangle([7, 0, 9, 1], fill=ROSE_HI)
    d.rectangle([19, 7, 24, 9], fill=PAPER_DK); d.point((21, 8), fill=GOLD); d.point((22, 8), fill=STEEL_LO)
    outline(im, NAVY)
    return im


def zabuton(base, hi, lo):
    def draw():
        im, d = canvas(1, 1)
        d.rounded_rectangle([5, 7, 26, 26], radius=3, fill=base)
        d.rounded_rectangle([5, 7, 26, 23], radius=3, fill=base)
        d.line([(7, 8), (24, 8)], fill=hi); d.line([(6, 10), (6, 22)], fill=hi)
        d.rectangle([6, 24, 25, 26], fill=lo)
        d.rectangle([15, 15, 16, 16], fill=lo)                               # the tuft in the middle
        for x, y in ((5, 7), (26, 7), (5, 26), (26, 26)):                    # and one at each corner
            d.point((x, y), fill=GOLD)
        for x, y in ((11, 12), (20, 12), (11, 20), (20, 20)):
            d.point((x, y), fill=hi)
        outline(im, NAVY)
        return im
    return draw


def shoes(pairs):
    def draw():
        im, d = canvas(1, 1)
        for x, y, upper, sole, geta in pairs:
            for dx in (0, 6):
                if geta:                                                     # wooden sandals, toes to the door
                    d.rectangle([x + dx, y, x + dx + 4, y + 9], fill=WOOD_HI)
                    d.line([(x + dx, y + 9), (x + dx + 4, y + 9)], fill=WOOD_LO)
                    d.line([(x + dx + 2, y + 5), (x + dx, y + 2)], fill=upper)
                    d.line([(x + dx + 2, y + 5), (x + dx + 4, y + 2)], fill=upper)
                else:
                    d.rounded_rectangle([x + dx, y, x + dx + 4, y + 9], radius=2, fill=sole)
                    d.rectangle([x + dx + 1, y + 3, x + dx + 3, y + 8], fill=upper)
                    d.point((x + dx + 2, y + 4), fill=WHITE)
        outline(im, NAVY)
        return im
    return draw


def doormat():
    im, d = canvas(1, 1)
    d.rectangle([4, 8, 27, 25], fill=GREEN)
    for y in range(9, 25, 2):
        d.line([(5, y), (26, y)], fill=GREEN_HI)
    d.rectangle([4, 8, 27, 25], outline=GREEN_LO)
    d.rectangle([9, 13, 22, 20], outline=CREAM)
    return im


# ---- a tower's lobby (issue #216) ---------------------------------------------------
MARBLE = {'a': (rgb('e6e3dc'), rgb('d5d1c8'), rgb('f4f2ee')), 'b': (rgb('c9c6c1'), rgb('b8b4ae'), rgb('dad7d2'))}
PANEL, PANEL_LO, PANEL_HI = rgb('d9d4c7'), rgb('bdb6a6'), rgb('ece8de')
SLATE, SLATE_HI, SLATE_LO = rgb('3f4658'), rgb('5c6680'), rgb('2a2f3e')


def lobby_floor(tone):
    def draw():
        im, d = canvas(1, 1)
        base, vein, hi = MARBLE[tone]
        d.rectangle([0, 0, 31, 31], fill=base)
        speckle(d, 1, 1, 30, 30, vein, 2 if tone == 'a' else 6, every=6)
        for x, y, n in ((4, 9, 6), (17, 21, 8), (22, 5, 4)) if tone == 'a' else ((6, 23, 7), (15, 7, 9)):
            d.line([(x, y), (x + n, y + n // 2)], fill=vein)                # a vein across the slab
        d.line([(1, 1), (30, 1)], fill=hi); d.line([(1, 1), (1, 30)], fill=hi)   # the polish, and the joint
        d.line([(0, 31), (31, 31)], fill=vein); d.line([(31, 0), (31, 31)], fill=vein)
        return im
    return draw


def lobby_mat():
    im, d = canvas(1, 1)
    d.rectangle([2, 7, 29, 26], fill=SLATE)
    for y in range(9, 26, 2):
        d.line([(4, y), (27, y)], fill=SLATE_HI)
    d.rectangle([2, 7, 29, 26], outline=SLATE_LO)
    d.rectangle([5, 10, 26, 23], outline=RED)
    return im


def lobby_wall_frame(d, w=32):
    """What every lobby wall piece shares, so they join side by side: the
    cornice, the stone panelling and the dark skirting."""
    d.rectangle([0, 0, w - 1, 63], fill=PANEL)
    d.rectangle([0, 0, w - 1, 4], fill=SLATE); d.line([(0, 4), (w - 1, 4)], fill=SLATE_LO)
    d.line([(0, 1), (w - 1, 1)], fill=SLATE_HI)
    d.line([(0, 5), (w - 1, 5)], fill=PANEL_HI); d.line([(0, 6), (w - 1, 6)], fill=PANEL_LO)
    d.rectangle([0, 58, w - 1, 63], fill=SLATE); d.line([(0, 58), (w - 1, 58)], fill=SLATE_HI)
    d.line([(0, 63), (w - 1, 63)], fill=SLATE_LO)


def lobby_wall():
    im, d = canvas(1, 2)
    lobby_wall_frame(d)
    for x in (0, 16):                                                       # two stone panels to a cell
        d.rectangle([x + 2, 10, x + 13, 54], outline=PANEL_LO)
        d.line([(x + 3, 11), (x + 12, 11)], fill=PANEL_HI); d.line([(x + 3, 11), (x + 3, 53)], fill=PANEL_HI)
    speckle(d, 4, 13, 28, 52, PANEL_LO, 4, every=9)
    return im


def lobby_lift():
    im, d = canvas(1, 2)
    lobby_wall_frame(d)
    d.rectangle([3, 16, 28, 57], fill=SLATE_LO)                            # frame and centre seam
    for x in (5, 17):
        d.rectangle([x, 18, x + 9, 57], fill=STEEL)
        d.line([(x, 19), (x, 56)], fill=STEEL_HI)
        d.line([(x + 9, 19), (x + 9, 56)], fill=STEEL_LO)
        for y in range(22, 56, 6):
            d.line([(x + 2, y), (x + 7, y)], fill=rgb('aab6c2'))
    d.rectangle([9, 8, 22, 14], fill=IRON)                                 # floor indicator
    for x, y in ((11, 10), (12, 10), (13, 10), (13, 11), (12, 12), (12, 13)):
        d.point((x, y), fill=AMBER)
    d.polygon([(16, 12), (18, 9), (20, 12)], fill=AMBER)
    d.rectangle([29, 30, 31, 40], fill=STEEL_LO)                           # call buttons
    d.line([(30, 32), (30, 33)], fill=AMBER)
    d.line([(30, 36), (30, 37)], fill=IRON_HI)
    return im


def tower_lift(rim):
    """A tower's lift up to its deck, on the lobby's wall: walked into, so its doors stand open, slid back into a
    surround in the ramp `rim` (its tones 1..3: shade, face, light), the lit cabin between them; the indicator
    points up. Tsutenkaku's is gold (issue #519), Tokyo Tower's red (issue #500)."""
    im, d = canvas(2, 2)
    lobby_wall_frame(d, 64)
    d.rectangle([7, 16, 50, 57], fill=rim[2])                              # the surround, lit top and left
    d.line([(7, 16), (50, 16)], fill=rim[3]); d.line([(7, 16), (7, 57)], fill=rim[3])
    d.line([(50, 17), (50, 57)], fill=rim[1]); d.line([(9, 18), (48, 18)], fill=rim[1])
    d.rectangle([10, 19, 47, 44], fill=ST[2])                               # the cabin: its back wall, panelled
    for x in (18, 28, 38):
        d.line([(x, 20), (x, 43)], fill=ST[1])
    d.rectangle([10, 19, 47, 20], fill=GD[3])                               # the light in its ceiling
    d.rectangle([10, 34, 47, 35], fill=rim[2]); d.line([(10, 36), (47, 36)], fill=rim[1])   # the handrail
    d.rectangle([10, 45, 47, 57], fill=ST[5])                               # its floor, lit
    for y in (48, 52):
        d.line([(10, y), (47, y)], fill=ST[4])
    d.line([(10, 45), (47, 45)], fill=ST[3])
    for x0 in (10, 44):                                                     # the two leaves, slid back
        d.rectangle([x0, 19, x0 + 3, 57], fill=STEEL)
        d.line([(x0, 19), (x0, 57)], fill=STEEL_HI); d.line([(x0 + 3, 19), (x0 + 3, 57)], fill=STEEL_LO)
    d.rectangle([7, 56, 50, 57], fill=ST[3])                                # the sill
    d.rectangle([20, 8, 37, 14], fill=IRON)                                 # the indicator: going up
    for i in range(4):
        d.line([(28 - i, 10 + i), (29 + i, 10 + i)], fill=AMBER)
    d.rectangle([54, 30, 59, 41], fill=STEEL_LO); d.rectangle([55, 31, 58, 40], fill=STEEL_HI)   # the call button
    d.rectangle([56, 33, 57, 34], fill=AMBER); d.rectangle([56, 37, 57, 38], fill=IRON_HI)
    return im


def tokyo_tower_gifts():
    """Tokyo Tower's wall of souvenirs in Foot Town (issue #500), 2x2 on the lobby's panelling: a white steel
    shelf unit of three shelves (small red-and-white tower models on top, plush toys and boxed sweets in the
    middle, tins and paper bags below) under a red pennant. Nothing lettered."""
    im, d = canvas(2, 2)
    lobby_wall_frame(d, 64)
    for i in range(7):                                                      # the pennant, its point down
        f(im, (25 + i, 7 + i, 38 - i, 7 + i), RD[2] if i else RD[3])
    f(im, (24, 7, 39, 7), RD[1])
    f(im, (31, 9, 32, 10), CR[3])
    lit(im, 5, 15, 58, 57, ST[4], ST[5], ST[3])                             # the unit: its frame, white steel
    f(im, (7, 17, 56, 56), ST[1])                                           # its back, in shadow
    for y in (28, 41, 54):                                                  # the three shelves
        f(im, (6, y, 57, y + 2), ST[5])
        f(im, (6, y + 2, 57, y + 2), ST[3])
    for n, x in enumerate(range(9, 55, 7)):                                 # on top: tower models, red and white
        h = 9 if n % 2 else 10
        for r in range(h):
            half = 2 - r * 3 // h
            c = CR[3] if r in (h // 3, 2 * h // 3) else RD[2]
            f(im, (x + 2 - half, 27 - r, x + 2 + half, 27 - r), c)
        dot(im, x + 2, 27 - h, RD[3])
        f(im, (x, 27, x + 4, 27), RD[1])
    for x0, c in ((8, PK[2]), (17, CR[2])):                                 # the middle: two plush toys
        lit(im, x0, 33, x0 + 7, 40, c, CR[3], PK[0] if c == PK[2] else CR[1])
        f(im, (x0, 31, x0 + 1, 32), c); f(im, (x0 + 6, 31, x0 + 7, 32), c)  # its ears
        dot(im, x0 + 2, 35, NT[1]); dot(im, x0 + 5, 35, NT[1])
    for n, x in enumerate(range(28, 54, 9)):                                # and boxed sweets, red, white and navy
        base, hi, lo, band = ((RD[2], RD[3], RD[1], CR[3]), (CR[3], CR[3], CR[2], RD[2]), (BL[1], BL[2], BL[0], CR[3]))[n % 3]
        gift(im, x, 41 - (6 if n % 2 else 7), x + 7, 40, base, hi, lo, band)
    for n, x in enumerate(range(8, 30, 7)):                                 # below: tins
        base, hi, lo = ((RD[2], RD[3], RD[1]), (BL[2], BL[3], BL[1]), (GD[2], GD[3], GD[1]))[n % 3]
        lit(im, x, 47, x + 5, 53, base, hi, lo)
        f(im, (x, 48, x + 5, 48), ST[5])
    for x0, c in ((36, CR[2]), (46, RD[2])):                                # and paper bags, with their handles
        lit(im, x0, 46, x0 + 8, 53, c, CR[3], CR[1] if c == CR[2] else RD[1])
        f(im, (x0 + 2, 44, x0 + 2, 45), NT[3]); f(im, (x0 + 6, 44, x0 + 6, 45), NT[3]); f(im, (x0 + 2, 44, x0 + 6, 44), NT[3])
        f(im, (x0 + 2, 49, x0 + 6, 50), RD[2] if c == CR[2] else CR[3])     # a little tower printed on it
    return im


def lobby_directory():
    im, d = canvas(1, 2)
    lobby_wall_frame(d)
    d.rectangle([3, 11, 28, 50], fill=IRON); d.rectangle([4, 12, 27, 49], fill=SLATE_LO)
    d.rectangle([6, 14, 25, 17], fill=GOLD)                                 # the building's name plate
    for i, y in enumerate(range(21, 48, 3)):                                # a floor number and a tenant to a row
        d.rectangle([6, y, 7, y + 1], fill=AMBER)
        d.line([(10, y), (10 + (9, 13, 7, 12, 14, 8, 11, 13, 6)[i], y)], fill=WHITE)
        if i % 3 == 1:
            d.line([(10, y + 1), (16, y + 1)], fill=STEEL_LO)
    d.line([(3, 51), (28, 51)], fill=PANEL_LO)
    return im


def lobby_desk():
    im, d = canvas(3, 1)
    box(d, 2, 6, 93, 29, rgb('eeeae2'), WOOD, WOOD_LO, 7)                    # a stone top on a timber front
    d.line([(2, 6), (93, 6)], fill=WHITE)
    for x in range(10, 90, 10):
        d.line([(x, 14), (x, 28)], fill=WOOD_LO); d.line([(x + 1, 14), (x + 1, 28)], fill=WOOD_HI)
    d.rectangle([38, 17, 57, 25], fill=SLATE); d.rectangle([40, 19, 55, 20], fill=GOLD)   # the plate: RECEPTION
    d.rectangle([42, 22, 53, 22], fill=PANEL_HI)
    d.rectangle([62, 1, 79, 10], fill=IRON); d.rectangle([63, 2, 78, 8], fill=SKY)       # a screen
    d.rectangle([65, 4, 72, 4], fill=WHITE); d.rectangle([65, 6, 69, 6], fill=SKY_HI)
    d.rectangle([69, 10, 72, 11], fill=IRON_HI)
    d.ellipse([14, 5, 21, 10], fill=GOLD); d.rectangle([17, 3, 18, 5], fill=GOLD)       # the bell
    d.line([(13, 11), (22, 11)], fill=WOOD_DK)
    d.rectangle([27, 7, 35, 11], fill=PAPER); d.line([(31, 7), (31, 11)], fill=PAPER_DK)  # the visitors' book
    d.line([(36, 6), (33, 10)], fill=INDIGO)
    outline(im, NAVY)
    return im


def lobby_sofa(back):
    def draw():
        im, d = canvas(2, 1)
        d.rounded_rectangle([3, 4, 60, 28], radius=4, fill=INDIGO_LO)
        if back:                                                            # seen from behind: the tall back, a seam
            d.rounded_rectangle([3, 4, 60, 26], radius=4, fill=INDIGO)
            d.line([(6, 6), (57, 6)], fill=INDIGO_HI); d.line([(31, 8), (31, 25)], fill=INDIGO_LO)
            d.line([(32, 8), (32, 25)], fill=INDIGO_HI)
        else:
            d.rounded_rectangle([3, 4, 60, 15], radius=4, fill=INDIGO)      # the back, then two seat cushions
            d.line([(6, 5), (57, 5)], fill=INDIGO_HI)
            for x0 in (9, 33):
                d.rounded_rectangle([x0, 14, x0 + 21, 25], radius=2, fill=INDIGO_HI)
                d.line([(x0 + 1, 24), (x0 + 20, 24)], fill=INDIGO)
            for x0 in (3, 55):                                              # the arms
                d.rounded_rectangle([x0, 11, x0 + 5, 27], radius=2, fill=INDIGO)
                d.line([(x0 + 1, 12), (x0 + 4, 12)], fill=INDIGO_HI)
        for x in (6, 54):
            d.rectangle([x, 28, x + 3, 30], fill=WOOD_DK)
        outline(im, NAVY)
        return im
    return draw


def lobby_table():
    im, d = canvas(2, 1)
    d.rounded_rectangle([6, 7, 57, 23], radius=3, fill=STEEL)
    d.rounded_rectangle([8, 8, 55, 20], radius=2, fill=rgb('cfe2ee'))        # the glass top
    d.line([(11, 10), (22, 10)], fill=WHITE); d.line([(40, 18), (51, 18)], fill=STEEL_HI)
    d.line([(8, 22), (55, 22)], fill=STEEL_LO)
    for x in (9, 51):
        d.rectangle([x, 24, x + 2, 28], fill=IRON)
    d.rectangle([16, 12, 26, 18], fill=RED); d.rectangle([17, 13, 25, 14], fill=WHITE)   # magazines
    d.rectangle([29, 11, 38, 17], fill=GREEN_HI); d.rectangle([30, 12, 34, 13], fill=CREAM)
    outline(im, NAVY)
    return im


def lobby_plant():
    im, d = canvas(1, 1)
    d.polygon([(10, 20), (21, 20), (19, 30), (12, 30)], fill=CREAM)          # a glazed pot
    d.line([(10, 20), (21, 20)], fill=WHITE); d.line([(12, 30), (19, 30)], fill=CREAM_DK)
    d.line([(19, 22), (18, 29)], fill=CREAM_LO)
    d.line([(15, 20), (15, 9)], fill=WOOD_LO); d.line([(16, 20), (16, 9)], fill=WOOD_DK)
    for (x0, y0), (x1, y1) in (((15, 10), (4, 6)), ((15, 10), (27, 6)), ((15, 12), (3, 14)), ((16, 12), (28, 14)),
                               ((15, 9), (10, 1)), ((16, 9), (21, 1)), ((15, 8), (15, 0))):
        d.line([(x0, y0), (x1, y1)], fill=GREEN, width=2)                   # the fronds
        d.line([(x0, y0 - 1), (x1, y1 - 1)], fill=GREEN_HI)
    for x, y in ((4, 6), (27, 6), (3, 14), (28, 14)):
        d.line([(x, y), (x, y + 3)], fill=GREEN_LO)
    outline(im, NAVY)
    return im


def office_desk_computer():
    im, d = canvas(1, 1)
    box(d, 1, 14, 30, 29, rgb('eeeae2'), WOOD, WOOD_LO, 5)                   # the desk, a pale top on a timber front
    d.line([(1, 14), (30, 14)], fill=WHITE)
    d.rectangle([17, 21, 28, 27], fill=WOOD_LO); d.line([(17, 21), (28, 21)], fill=WOOD_DK)   # the drawers
    d.line([(17, 24), (28, 24)], fill=WOOD_DK); d.rectangle([21, 22, 24, 22], fill=WOOD_HI)
    d.rectangle([21, 25, 24, 25], fill=WOOD_HI)
    d.rectangle([5, 1, 26, 13], fill=IRON); d.rectangle([7, 3, 24, 11], fill=SKY)       # the screen
    d.rectangle([9, 5, 18, 5], fill=WHITE); d.rectangle([9, 7, 21, 7], fill=SKY_HI)
    d.rectangle([9, 9, 15, 9], fill=SKY_HI)
    d.rectangle([14, 13, 17, 14], fill=IRON_HI)                                         # its stand
    d.rectangle([8, 16, 22, 17], fill=STEEL); d.line([(8, 17), (22, 17)], fill=STEEL_LO)   # the keyboard
    d.rectangle([24, 16, 26, 17], fill=SLATE)                                           # and the mouse
    outline(im, NAVY)
    return im


def office_chair():
    im, d = canvas(1, 1)
    d.rounded_rectangle([8, 3, 23, 17], radius=3, fill=SLATE)               # the back, seen from behind
    d.line([(10, 4), (21, 4)], fill=SLATE_HI); d.line([(9, 6), (9, 15)], fill=SLATE_HI)
    d.line([(22, 6), (22, 15)], fill=SLATE_LO)
    d.rectangle([7, 17, 24, 21], fill=SLATE_LO); d.line([(8, 17), (23, 17)], fill=SLATE)   # the seat under it
    d.rectangle([15, 22, 16, 25], fill=IRON_HI)                              # the column
    d.rectangle([7, 26, 24, 27], fill=IRON); d.line([(15, 26), (16, 26)], fill=IRON_HI)   # the star base
    for x in (6, 15, 24):
        d.rectangle([x, 28, x + 1, 29], fill=IRON)                           # its castors
    outline(im, NAVY)
    return im


LAMP, LAMP_HI, LAMP_LO = GOLD, rgb('f3d890'), rgb('a7843b')

# ---- shop floors (issue #371): Tanukikoji's souvenir shop and drugstore ---------------
# Drawn in the house look with tools/house_look.py's helpers, rectangles and single pixels only: every
# colour a tone of house_look.RAMPS or the Izakaya's timber (none of them a SWAP key, so the save leaves
# them as they are), lit from the upper left, nothing lit yellow, the dark glass with a slanted glare.
TIMBER = [hl.rgb(t) for t in '3f210f 5a3827 71412a 7f513b aa775f bb8971'.split()]
CR, PK, RD, OR, GD, GN, BL, PU, ST, NT = (hl.RAMPS[r] for r in (
    'cream', 'pink', 'red', 'orange', 'gold', 'green', 'blue', 'purple', 'steel', 'night'))
GLARE = hl.rgb('4b6396')
f = hl.fill


def dot(im, x, y, c):
    im.putpixel((x, y), c)


def lit(im, x0, y0, x1, y1, base, hi, lo):
    """A face lit from the upper left: `hi` along its top and left, `lo` along its bottom and right."""
    f(im, (x0, y0, x1, y1), base)
    f(im, (x0, y0, x1, y0), hi)
    f(im, (x0, y0, x0, y1), hi)
    f(im, (x0, y1, x1, y1), lo)
    f(im, (x1, y0, x1, y1), lo)


def glass(im, x0, y0, x1, y1):
    """The pack's dark glass, a slanted glare across it."""
    f(im, (x0, y0, x1, y1), NT[3])
    for i in range(0, min(x1 - x0, y1 - y0) + 1):
        for g in (0, 1):
            x, y = x0 + 2 + i + g, y1 - i
            if x0 <= x <= x1 and y0 <= y <= y1:
                dot(im, x, y, GLARE)


def cross(im, x, y, c, hi):
    """A 7x7 cross, lit on its upper left arms."""
    f(im, (x + 2, y, x + 4, y + 6), c)
    f(im, (x, y + 2, x + 6, y + 4), c)
    f(im, (x + 2, y, x + 3, y), hi)
    f(im, (x, y + 2, x + 1, y + 2), hi)


def gift(im, x0, y0, x1, y1, base, hi, lo, band):
    """A boxed sweet seen from the front, lit, a band of `band` round it."""
    lit(im, x0, y0, x1, y1, base, hi, lo)
    if band:
        f(im, (x0 + 1, y0 + (y1 - y0) // 2, x1 - 1, y0 + (y1 - y0) // 2), band)


# the three sweets' boxes: (base, hi, lo, band)
SWEETS = ((CR[3], CR[3], CR[2], BL[2]), (RD[2], RD[3], RD[1], GD[2]), (OR[2], OR[3], OR[1], GN[3]))


def omiyage_wall():
    """The souvenir shop's wall, as its front: a timber beam, pink-cream plaster, a timber wainscot.
    Tiles sideways and fills its cell."""
    im = hl.canvas(32, 32)
    W = TIMBER
    f(im, (0, 0, 31, 4), W[2])                  # the beam
    f(im, (0, 0, 31, 0), W[4])
    f(im, (0, 1, 31, 1), W[3])
    f(im, (0, 4, 31, 4), W[0])
    f(im, (0, 5, 31, 19), PK[3])                # the plaster, in the beam's shadow at the top
    f(im, (0, 5, 31, 6), CR[2])
    for x in range(0, 32, 2):
        dot(im, x + 1, 7, CR[2])
        dot(im, x, 18, CR[2])
    f(im, (0, 19, 31, 19), CR[2])
    for x, y in ((5, 11), (20, 14), (27, 9), (12, 16)):
        dot(im, x, y, CR[2])
    f(im, (0, 20, 31, 21), W[4])                # the rail
    f(im, (0, 20, 31, 20), W[5])
    f(im, (0, 21, 31, 21), W[3])
    f(im, (0, 22, 31, 31), W[2])                # the boards of the wainscot
    f(im, (0, 22, 31, 22), W[1])
    for x in range(0, 32, 8):
        f(im, (x, 23, x, 30), W[1])
        f(im, (x + 1, 23, x + 1, 30), W[3])
    f(im, (0, 30, 31, 31), W[0])
    f(im, (0, 0, 2, 19), W[2])                  # a post at the seam, and its shade on the plaster
    f(im, (0, 0, 0, 19), W[4])
    f(im, (2, 2, 2, 19), W[1])
    f(im, (3, 7, 3, 19), CR[2])
    return im


def omiyage_lantern(im, x):
    """An unlit dark-red lantern hung on the board's end, 8 wide."""
    f(im, (x + 3, 2, x + 4, 4), TIMBER[0])
    f(im, (x + 1, 5, x + 6, 5), TIMBER[1])
    f(im, (x, 6, x + 7, 21), RD[0])
    f(im, (x + 1, 6, x + 2, 21), RD[1])
    f(im, (x + 7, 6, x + 7, 21), PK[0])
    for y in (9, 13, 17):
        f(im, (x, y, x + 7, y), PK[0])
    f(im, (x + 1, 22, x + 6, 22), TIMBER[1])
    f(im, (x + 3, 23, x + 4, 25), GD[1])


def omiyage_sign():
    """3x1: a cream board in a timber frame, 北海道みやげ, a dark-red lantern at each end."""
    im = hl.canvas(96, 32)
    W = TIMBER
    f(im, (9, 5, 86, 24), W[2])                 # the frame
    f(im, (9, 5, 86, 5), W[4])
    f(im, (9, 5, 9, 24), W[4])
    f(im, (86, 5, 86, 24), W[0])
    f(im, (9, 24, 86, 24), W[0])
    f(im, (11, 7, 84, 22), CR[3])               # the board
    f(im, (83, 8, 84, 22), CR[2])
    f(im, (11, 21, 84, 22), CR[2])
    f(im, (11, 7, 84, 7), CR[1])                # in the frame's shadow
    hl.text(im, 12, 9, '北海道みやげ', RD[0])
    omiyage_lantern(im, 0)
    omiyage_lantern(im, 88)
    hl.outline(im, NAVY)
    return im


def omiyage_rack():
    """2x1: a stepped timber rack of boxed sweets, a cream price card on each step."""
    im = hl.canvas(64, 32)
    W = TIMBER
    f(im, (2, 1, 61, 29), W[0])                 # the back of the rack
    for x0 in (2, 58):                          # the uprights
        f(im, (x0, 1, x0 + 3, 30), W[3])
        f(im, (x0, 1, x0, 30), W[5])
        f(im, (x0 + 3, 1, x0 + 3, 30), W[1])
    steps = ((10, 6, 54), (19, 5, 56), (28, 4, 58))      # (board row, x0, x1): each step deeper than the last
    for i, (y, x0, x1) in enumerate(steps):
        f(im, (x0, y, x1, y + 2), W[4])
        f(im, (x0, y, x1, y), W[5])
        f(im, (x0, y + 2, x1, y + 2), W[2])
        f(im, (x0, y + 3, x1, y + 3), W[1])
        x = x0 + 2
        n = 0
        while x + 7 < x1 - 3:
            base, hi, lo, band = SWEETS[(n + i) % 3]
            h = 6 if (n + i) % 2 else 5
            gift(im, x, y - h - 1, x + 6, y - 1, base, hi, lo, band)
            x += 9
            n += 1
        cx = x0 + 18 + 8 * i                    # the price card, hung on the board's edge
        f(im, (cx, y + 1, cx + 5, y + 4), CR[3])
        f(im, (cx + 5, y + 1, cx + 5, y + 4), CR[1])
        f(im, (cx + 1, y + 2, cx + 3, y + 2), RD[0])
    hl.outline(im, NAVY)
    return im


def omiyage_counter():
    """2x1: the timber counter: a sample tray and a wrapped box on the left, an old till on the right."""
    im = hl.canvas(64, 32)
    W = TIMBER
    f(im, (1, 12, 62, 17), W[4])                # the top, and its grain
    f(im, (1, 12, 62, 12), W[5])
    for x, y, n in ((6, 14, 7), (30, 15, 9), (48, 14, 6)):
        f(im, (x, y, x + n, y), W[3])
    f(im, (1, 17, 62, 17), W[3])
    f(im, (1, 18, 62, 29), W[2])                # the front, in boards
    f(im, (1, 18, 62, 18), W[1])
    for x in range(1, 62, 10):
        f(im, (x, 19, x, 28), W[1])
        f(im, (x + 1, 19, x + 1, 28), W[3])
    f(im, (1, 28, 62, 29), W[0])
    f(im, (62, 18, 62, 29), W[0])
    f(im, (3, 9, 16, 13), CR[2])                # the sample tray, and the biscuits on it
    f(im, (3, 9, 16, 9), CR[3])
    f(im, (3, 13, 16, 13), CR[1])
    for x in (5, 9, 13):
        f(im, (x, 10, x + 1, 11), GD[2])
        dot(im, x + 1, 11, GD[1])
    lit(im, 19, 4, 28, 13, PK[2], PK[3], PK[1])    # a box wrapped in pink, its ribbon
    f(im, (23, 4, 24, 13), RD[1])
    f(im, (19, 8, 28, 8), RD[1])
    f(im, (22, 2, 25, 3), RD[2])
    lit(im, 38, 3, 59, 13, ST[2], ST[3], ST[1])    # the old till: a dark window, the keys
    glass(im, 41, 4, 51, 7)
    for kx in range(41, 57, 3):
        for ky in (9, 11):
            dot(im, kx, ky, CR[2])
    f(im, (53, 4, 57, 7), ST[4])
    dot(im, 53, 4, ST[5])
    hl.outline(im, NAVY)
    return im


def omiyage_crates():
    """1x1: two wooden crates, stacked, a red star stamp on the lower, the upper one open."""
    im = hl.canvas(32, 32)
    W = TIMBER
    lit(im, 2, 15, 29, 29, W[4], W[5], W[2])    # the lower crate, in planks
    for y in (19, 24):
        f(im, (3, y, 28, y), W[2])
        f(im, (3, y + 1, 28, y + 1), W[5])
    f(im, (5, 16, 6, 28), W[3])
    f(im, (25, 16, 26, 28), W[3])
    for x, y in ((15, 18), (14, 19), (15, 19), (16, 19), (12, 20), (13, 20), (14, 20), (15, 20), (16, 20),
                 (17, 20), (18, 20), (13, 21), (14, 21), (15, 21), (16, 21), (17, 21), (13, 22), (14, 22),
                 (16, 22), (17, 22), (12, 23), (18, 23)):
        dot(im, x, y, RD[1])                    # the star stamp
    lit(im, 5, 5, 26, 14, W[4], W[5], W[2])     # the upper crate, open: its inside, and boxes in it
    f(im, (6, 3, 25, 6), W[0])
    f(im, (6, 3, 25, 3), W[1])
    lit(im, 8, 1, 13, 5, CR[3], CR[3], CR[1])
    f(im, (9, 3, 12, 3), BL[2])
    lit(im, 15, 2, 22, 5, OR[2], OR[3], OR[1])
    f(im, (16, 2, 21, 2), GN[3])
    f(im, (6, 10, 25, 10), W[2])
    f(im, (6, 11, 25, 11), W[5])
    hl.outline(im, NAVY)
    return im


def omiyage_boxes():
    """1x1: cardboard cartons, a blue-and-white and a pink gift box on top, as by the front's door."""
    im = hl.canvas(32, 32)
    W = TIMBER
    lit(im, 2, 18, 17, 29, W[5], CR[1], W[3])  # two cartons, taped
    f(im, (9, 18, 10, 29), CR[2])
    lit(im, 18, 14, 29, 29, W[4], W[5], W[2])
    f(im, (18, 20, 29, 21), CR[2])
    f(im, (18, 21, 29, 21), CR[1])
    lit(im, 4, 9, 15, 17, CR[3], CR[3], CR[1])  # the blue-and-white gift box
    f(im, (4, 9, 15, 10), BL[2])
    f(im, (4, 10, 15, 10), BL[1])
    f(im, (9, 11, 10, 17), BL[3])
    f(im, (10, 11, 10, 17), BL[1])
    lit(im, 19, 5, 28, 13, PK[2], PK[3], PK[1])  # the pink one, its ribbon
    f(im, (23, 5, 24, 13), RD[1])
    f(im, (21, 3, 22, 4), RD[2])
    f(im, (25, 3, 26, 4), RD[2])
    hl.outline(im, NAVY)
    return im


def drugstore_sign():
    """3x1: the front's sign: a dim gold panel, クスリ, a green cross each side, a red band under, in steel."""
    im = hl.canvas(96, 32)
    lit(im, 1, 3, 94, 28, ST[2], ST[3], ST[1])   # the housing
    lit(im, 3, 5, 92, 19, GD[1], GD[2], GD[0])   # the panel
    f(im, (4, 6, 91, 6), GD[2])
    hl.text(im, 33, 7, 'クスリ', RD[0])
    for x in (12, 77):
        f(im, (x - 1, 8, x + 7, 16), GN[1])
        cross(im, x, 8, GN[3], GN[4])
    lit(im, 3, 20, 92, 26, RD[2], RD[3], RD[1])  # the red band
    hl.outline(im, NAVY)
    return im


def drugstore_cabinet():
    """3x1: the dispensary cabinet: rows of small drawers, dark-glass doors, a green cross."""
    im = hl.canvas(96, 32)
    lit(im, 1, 1, 94, 29, ST[5], CR[3], ST[3])   # the carcass
    f(im, (1, 2, 94, 2), ST[4])
    for x0 in (4, 64):                          # a wall of drawers either side, each with its pull
        for row in range(4):
            for col in range(4):
                x, y = x0 + 7 * col, 5 + 6 * row
                lit(im, x, y, x + 5, y + 4, ST[4], ST[5], ST[3])
                dot(im, x + 2, y + 2, ST[1])
                dot(im, x + 3, y + 2, ST[1])
    lit(im, 34, 9, 61, 28, ST[4], ST[5], ST[3])  # the dark-glass doors
    glass(im, 36, 11, 47, 27)
    glass(im, 49, 11, 59, 27)
    f(im, (46, 18, 46, 21), ST[5])
    f(im, (49, 18, 49, 21), ST[5])
    f(im, (44, 3, 52, 8), CR[3])                # the cross plate
    f(im, (52, 3, 52, 8), ST[3])
    f(im, (47, 3, 49, 8), GN[3])
    f(im, (45, 5, 51, 6), GN[3])
    dot(im, 47, 3, GN[4])
    hl.outline(im, NAVY)
    return im


def drugstore_counter():
    """3x1: the white counter, a green band and a cross plate on its front, a till on the right,
    a tray and a paper medicine bag on the left."""
    im = hl.canvas(96, 32)
    f(im, (1, 13, 94, 17), ST[5])               # the top
    f(im, (1, 13, 94, 13), CR[3])
    f(im, (1, 17, 94, 17), ST[4])
    lit(im, 1, 18, 94, 29, ST[5], CR[3], ST[3])  # the front, its green band
    f(im, (2, 21, 93, 23), GN[3])
    f(im, (2, 21, 93, 21), GN[4])
    f(im, (2, 23, 93, 23), GN[2])
    f(im, (2, 28, 93, 28), ST[4])
    f(im, (42, 19, 53, 27), CR[3])              # the cross plate
    f(im, (53, 19, 53, 27), ST[3])
    f(im, (42, 27, 53, 27), ST[3])
    cross(im, 44, 20, RD[2], RD[3])
    f(im, (6, 11, 21, 14), ST[4])               # the tray
    f(im, (6, 11, 21, 11), ST[5])
    f(im, (7, 12, 9, 12), PK[2])
    f(im, (12, 12, 14, 12), BL[3])
    f(im, (17, 12, 19, 12), GN[4])
    lit(im, 25, 3, 34, 14, CR[3], CR[3], CR[1])  # the paper medicine bag, folded over, a green cross on it
    f(im, (25, 3, 34, 5), CR[2])
    f(im, (28, 8, 30, 12), GN[3])
    f(im, (27, 9, 31, 11), GN[3])
    lit(im, 70, 3, 91, 14, ST[2], ST[3], ST[1])  # the till
    glass(im, 73, 4, 83, 8)
    for kx in range(73, 89, 3):
        dot(im, kx, 11, ST[5])
    f(im, (85, 4, 89, 8), ST[4])
    hl.outline(im, NAVY)
    return im


def shelf_frame(im):
    """A white shop shelf, 1x1: its sides, its back, three boards. Returns the boards' rows."""
    lit(im, 2, 1, 29, 30, ST[5], CR[3], ST[3])
    f(im, (4, 3, 27, 28), ST[4])
    boards = (11, 19, 27)
    for y in boards:
        f(im, (4, y, 27, y + 1), ST[5])
        f(im, (4, y, 27, y), CR[3])
    return boards


def drugstore_drinks():
    """1x1: white shelves of drinks: brown tonic bottles, purple cans, brown cans, green bottles, a pink sale card."""
    im = hl.canvas(32, 32)
    W = TIMBER
    a, b, c = shelf_frame(im)
    for x in range(5, 26, 4):                   # the tonics: small brown bottles
        f(im, (x + 1, a - 7, x + 1, a - 6), W[4])
        lit(im, x, a - 5, x + 2, a - 1, W[2], W[4], W[1])
    for x in range(5, 16, 4):                   # purple cans, then brown ones
        lit(im, x, b - 6, x + 2, b - 1, PU[3], PU[4], PU[2])
    for x in range(17, 26, 4):
        lit(im, x, b - 5, x + 2, b - 1, W[1], W[2], NAVY)
    for x in range(5, 26, 4):                   # green bottles
        f(im, (x + 1, c - 7, x + 1, c - 6), GN[2])
        lit(im, x, c - 5, x + 2, c - 1, GN[3], GN[4], GN[2])
    lit(im, 17, 13, 26, 18, PK[2], PK[3], ST[3])  # the sale card
    f(im, (19, 15, 24, 15), CR[3])
    hl.outline(im, NAVY)
    return im


def drugstore_aid():
    """1x1: white shelves of first aid: boxes with red and green crosses, bandage rolls, blue bottles,
    tissue packs, a dim-gold price card."""
    im = hl.canvas(32, 32)
    a, b, c = shelf_frame(im)
    for x, colour in ((5, RD[2]), (12, GN[3]), (19, RD[2])):     # boxed medicine
        lit(im, x, a - 7, x + 5, a - 1, CR[3], CR[3], ST[3])
        f(im, (x + 2, a - 6, x + 3, a - 2), colour)
        f(im, (x + 1, a - 5, x + 4, a - 4), colour)
    for x in (5, 10):                           # bandage rolls
        lit(im, x, b - 4, x + 3, b - 1, OR[3], CR[3], ST[3])
    for x in (16, 20, 24):                      # blue bottles
        f(im, (x, b - 7, x + 1, b - 6), CR[3])
        lit(im, x - 1, b - 5, x + 2, b - 1, BL[2], BL[3], BL[1])
    for x in (5, 13):                           # tissue packs
        lit(im, x, c - 4, x + 6, c - 1, BL[4], BL[5], BL[3])
        f(im, (x + 2, c - 3, x + 4, c - 3), CR[3])
    lit(im, 21, c - 6, 26, c - 1, CR[3], CR[3], ST[3])
    f(im, (23, c - 5, 24, c - 2), GN[3])
    f(im, (9, a + 2, 14, a + 5), GD[2])         # the price card on the board's edge
    f(im, (14, a + 2, 14, a + 5), GD[1])
    f(im, (10, a + 3, 12, a + 3), RD[0])
    hl.outline(im, NAVY)
    return im


def drugstore_basket():
    """1x1: the front's wire basket heaped with pink, cyan and green packs, a pink sale card."""
    im = hl.canvas(32, 32)
    packs = ((5, 12, PK[2], PK[3], PK[1]), (12, 10, BL[4], BL[5], BL[3]), (19, 12, GN[4], GN[4], GN[3]),
             (8, 7, BL[4], BL[5], BL[3]), (15, 6, PK[2], PK[3], PK[1]))
    for x, y, base, hi, lo in packs:            # the heap, back to front
        lit(im, x, y, x + 7, y + 8, base, hi, lo)
    f(im, (3, 16, 28, 29), ST[2])               # the wire basket
    for x in range(3, 29, 3):
        f(im, (x, 16, x, 29), ST[4])
    for y in range(16, 30, 4):
        f(im, (3, y, 28, y), ST[4])
    f(im, (3, 16, 28, 16), ST[5])
    f(im, (3, 29, 28, 29), ST[1])
    f(im, (28, 17, 28, 29), ST[3])
    f(im, (23, 1, 23, 9), ST[3])                # the sale card on its stick
    lit(im, 19, 1, 29, 7, PK[2], PK[3], PK[1])
    f(im, (21, 3, 26, 3), CR[3])
    f(im, (21, 5, 24, 5), CR[3])
    hl.outline(im, NAVY)
    return im


# this file's own colours, and the sheet colour each becomes as a sprite is saved
SWAP = {rgb(a): rgb(b) for a, b in (pair.split('>') for pair in """
    d7a98c>ebbca2 c99a80>c18e75 a87861>aa775f e6bfa3>ebbca2
    5e4a42>594b45 7c6455>7c5d56 3d302e>493938
    f7f1e3>fafcfd e6dcc6>e4cecc cbbfa6>d2bab0
    c3c98c>b0c276 b2ba7d>b2ad73 98a26b>83af6f dccb8e>e3c587 cdb97c>c6aa71 b39d66>b2a168
    2f4a44>2e4040 46695c>506b6b 6f7a52>718a45
    e7d8b9>e4cecc d6c4a0>d2bab0 bfab86>be9e8c c3cbab>bec2c1 aeb894>97acaa 95a07c>6c8e7f
    3c4f86>314b8e 6480bd>425faa 26335c>232449
    d98f96>ff9b92 efb9b7>ffe2e0 b4686f>bb6479
    7fa6d6>5a86de a9c8ec>7db9fa 5c80b4>425faa
    b9c4cf>bcc7cc e2e9ef>dae2e4 7f8ea0>848295 e4ebf2>dae2e4 d9dfe5>dae2e4 a9b2bb>a4b0b5 9099a6>919ea4
    aab6c2>a4b0b5 cfe2ee>d1e2eb
    2c2d3a>2a2636 4b4f63>47485d a9a59c>b3aaa0 8a857d>8d8883
    e6e3dc>dae2e4 d5d1c8>bcc7cc f4f2ee>fafcfd c9c6c1>bcc7cc b8b4ae>a4b0b5 dad7d2>dae2e4
    d9d4c7>e4cecc bdb6a6>d2bab0 ece8de>fafcfd 3f4658>47485d 5c6680>575f79 2a2f3e>2a2636
    eeeae2>dae2e4 a89674>a68777 7f6f58>826f60 8f7f64>8e7366 9c8a6a>967f79
    7c8088>848295 5a5e68>575f79 7a9a55>83af6f e2c98a>f3d890
    f2c66a>e78d7b e8623a>aa4d31 f0943a>ce6a42 f9c22e>c6a663
""".split())}


# night / walls
K_N0, K_N1, K_N2, K_N3 = hl.rgb('080d16'), hl.rgb('0a1627'), hl.rgb('191c2a'), hl.rgb('2c2d51')
K_P0, K_P1, K_P2, K_P3, K_P4 = hl.rgb('2a233b'), hl.rgb('3c396d'), hl.rgb('444679'), hl.rgb('8f72b6'), hl.rgb('bfabd7')
K_CLAD = hl.rgb('5c527d')
K_S0, K_S1, K_S2, K_S3, K_S4, K_S5 = hl.rgb('2a2636'), hl.rgb('47485d'), hl.rgb('575f79'), hl.rgb('848295'), hl.rgb('a4b0b5'), hl.rgb('dae2e4')
K_MESH = hl.rgb('bcc7cc')
K_NEON, K_NEON_HI, K_NEON_LO, K_NEON_DK = hl.rgb('d78bc1'), hl.rgb('ffe2e0'), hl.rgb('bb6479'), hl.rgb('83374f')
K_CYAN, K_CYAN_HI = hl.rgb('76cae3'), hl.rgb('bbe9ff')
K_GOLD, K_GOLD_LO = hl.rgb('c6a663'), hl.rgb('a7843b')
K_WOOD, K_WOOD_HI, K_WOOD_LO, K_WOOD_DK = hl.rgb('86624f'), hl.rgb('bb8971'), hl.rgb('7f513b'), hl.rgb('594b45')
K_GLARE = hl.rgb('4b6396')
K_RED, K_GREEN, K_GREEN_HI, K_BLUE, K_CREAM, K_WHITE = hl.rgb('d16b56'), hl.rgb('6c8e7f'), hl.rgb('93c297'), hl.rgb('5a86de'), hl.rgb('e4cecc'), hl.rgb('fafcfd')

K_PAD = (K_P0, K_P1, K_N2, K_N1)          # the padded wall: base, hi, lo, line
K_FRONT = (K_CLAD, K_P3, K_P2, K_P1)      # the bar's front, the sofa


def karaoke_floor(which):
    def build():
        im = hl.canvas(32, 32)
        ground, fleck, dot = (K_P1, K_P2, K_P0) if which == 'a' else (K_N3, K_P1, K_N2)
        hl.fill(im, (0, 0, 31, 31), ground)
        px = im.load()
        for y in range(32):
            for x in range(32):
                if (x + y) % 8 == 0 and (x - y) % 8 == 0:
                    px[x, y] = fleck                      # a lattice of points, 8 apart
                elif (x + y) % 8 == 4 and (x - y) % 8 == 4:
                    px[x, y] = dot
        return im
    return build


def karaoke_ground(w):
    """The bar's back wall, `w` px wide and 64 high: cornice, the neon tube under it,
    padded panels 16 wide, a brass rail, the wainscot, the skirting."""
    im = hl.canvas(w, 64)
    hl.fill(im, (0, 0, w - 1, 0), K_S1)
    hl.fill(im, (0, 1, w - 1, 1), K_S0)
    hl.fill(im, (0, 2, w - 1, 2), K_N2)
    hl.fill(im, (0, 3, w - 1, 3), K_NEON)
    hl.fill(im, (0, 4, w - 1, 4), K_NEON_DK)
    px = im.load()
    for x in range(1, w, 4):
        px[x, 3] = K_NEON_HI
    for x0 in range(0, w, 16):
        hl.shade(im, (x0, 5, x0 + 15, 43), K_PAD, part=5)
        hl.fill(im, (x0, 5, x0, 43), K_P1)
        hl.fill(im, (x0 + 15, 5, x0 + 15, 43), K_N2)
        for y in (13, 25):
            px[x0 + 4, y] = px[x0 + 11, y] = K_P2            # the buttons of the padding
        px[x0 + 8, 19] = K_P2
    hl.fill(im, (0, 44, w - 1, 44), K_GOLD)
    hl.fill(im, (0, 45, w - 1, 45), K_GOLD_LO)
    hl.fill(im, (0, 46, w - 1, 46), K_N2)
    for x0 in range(0, w, 16):
        hl.fill(im, (x0, 47, x0 + 15, 60), K_S1)
        hl.bevel(im, (x0 + 2, 49, x0 + 13, 58), (K_S1, K_S2, K_S0, K_N2))
    hl.fill(im, (0, 61, w - 1, 61), K_S0)
    hl.fill(im, (0, 62, w - 1, 62), K_N2)
    hl.fill(im, (0, 63, w - 1, 63), K_N1)
    return im


def karaoke_wall():
    return karaoke_ground(32)


K_BOTTLES = [K_RED, K_GOLD, K_GREEN, K_BLUE, K_CREAM]


def karaoke_bottles():
    im = karaoke_ground(96)
    # the back bar: a dark wood frame round a mirror, two shelves, the cupboards under them
    hl.fill(im, (0, 6, 95, 62), K_WOOD_DK)
    hl.bevel(im, (0, 6, 95, 62), (K_WOOD_DK, K_WOOD, K_N2, K_N1))
    for x0 in (3, 33, 63):
        hl.scanlines(im, (x0, 8, x0 + 28, 45), K_N3, K_N2)                    # the mirror, dark
        px = im.load()
        for i in range(7):                                                # its glare
            px[x0 + 20 + i, 15 - i] = K_GLARE
            px[x0 + 3 + i, 40 - i] = K_GLARE
        for shelf, y in enumerate((20, 33, 45)):                          # bottles stand on each board
            for n in range(5):
                x = x0 + 2 + n * 5 + (shelf % 2)
                c = K_BOTTLES[(n * 2 + shelf * 3 + x0) % 5]
                tall = 8 + (n + shelf + x0) % 3
                hl.fill(im, (x, y - tall + 3, x + 2, y - 1), c)
                hl.fill(im, (x + 1, y - tall, x + 1, y - tall + 2), c)
                px[x + 1, y - tall] = K_S5                                  # the cap
                px[x, y - tall + 3] = K_NEON_HI                             # light on the shoulder
                hl.fill(im, (x, y - 4, x + 2, y - 3), K_S5 if c != K_CREAM else K_NEON_LO)   # the label
        for y in (20, 33):
            hl.fill(im, (x0, y, x0 + 28, y), K_WOOD_HI)
            hl.fill(im, (x0, y + 1, x0 + 28, y + 1), K_WOOD)
        hl.fill(im, (x0, 46, x0 + 28, 46), K_GOLD)                          # the counter's edge
        hl.fill(im, (x0, 47, x0 + 28, 47), K_N2)
        hl.fill(im, (x0, 48, x0 + 28, 60), K_WOOD)
        hl.bevel(im, (x0 + 1, 49, x0 + 13, 59), (K_WOOD, K_WOOD_HI, K_WOOD_DK, K_N2))
        hl.bevel(im, (x0 + 15, 49, x0 + 27, 59), (K_WOOD, K_WOOD_HI, K_WOOD_DK, K_N2))
        px[x0 + 12, 54] = px[x0 + 16, 54] = K_GOLD
    return im


def karaoke_screen():
    im = karaoke_ground(64)
    hl.fill(im, (5, 8, 58, 41), hl.INK)
    hl.fill(im, (6, 9, 57, 40), K_S2)
    hl.bevel(im, (6, 9, 57, 40), (K_S2, K_S3, K_S1, K_S0))
    hl.scanlines(im, (7, 10, 56, 39), K_N2, K_N3)
    px = im.load()
    for i in range(5):
        px[50 + i, 15 - i] = K_GLARE
    # the lyric: the part already sung in cyan
    line = hl.text_mask('すすきの')
    x = 7 + (50 - line.width) // 2
    im.paste(K_S5, (x, 13), line)
    im.paste(K_CYAN, (x, 13), line.crop((0, 0, 23, line.height)))
    hl.text(im, x, 27, 'のよるに', K_S3)
    # the machine under it
    hl.fill(im, (19, 47, 44, 59), hl.INK)
    hl.fill(im, (20, 48, 43, 58), K_S0)
    hl.fill(im, (20, 48, 43, 48), K_S2)
    hl.fill(im, (22, 51, 35, 52), K_N0)
    px[38, 51] = K_CYAN
    px[41, 51] = K_NEON
    hl.fill(im, (22, 55, 41, 55), K_S1)
    return im


def karaoke_bar():
    im = hl.canvas(96, 32)
    hl.scanlines(im, (1, 9, 94, 15), K_WOOD, K_WOOD_LO)
    hl.fill(im, (1, 9, 94, 9), K_WOOD_HI)
    hl.fill(im, (1, 16, 94, 16), K_GOLD)
    hl.fill(im, (1, 17, 94, 17), K_P0)
    hl.shade(im, (1, 18, 94, 28), K_FRONT)
    for x in (24, 48, 72):
        hl.fill(im, (x, 19, x, 28), K_P1)
    hl.fill(im, (1, 29, 94, 30), K_S0)
    # the beer tap
    hl.fill(im, (14, 12, 20, 13), K_S2)
    hl.fill(im, (16, 3, 18, 12), K_S4)
    hl.fill(im, (16, 3, 16, 12), K_S5)
    hl.fill(im, (18, 3, 18, 12), K_S2)
    hl.fill(im, (19, 5, 21, 5), K_S3)
    hl.fill(im, (21, 6, 21, 7), K_S3)
    hl.fill(im, (16, 1, 18, 2), K_RED)
    # a highball and a beer
    hl.fill(im, (30, 7, 33, 12), K_GOLD)
    hl.fill(im, (30, 7, 33, 7), K_CYAN_HI)
    hl.fill(im, (30, 8, 30, 12), K_S5)
    hl.fill(im, (32, 9, 32, 9), K_WHITE)
    hl.fill(im, (38, 6, 42, 12), K_GOLD)
    hl.fill(im, (38, 6, 42, 7), K_WHITE)
    hl.fill(im, (43, 8, 43, 10), K_S5)
    # edamame
    hl.fill(im, (50, 12, 59, 13), K_S5)
    hl.fill(im, (51, 13, 58, 13), K_S4)
    px = im.load()
    for x in range(51, 59):
        px[x, 11] = K_GREEN_HI if x % 2 else K_GREEN
    for x in range(52, 58):
        px[x, 10] = K_GREEN if x % 2 else K_GREEN_HI
    # the till
    hl.fill(im, (70, 3, 84, 13), K_S1)
    hl.fill(im, (70, 3, 84, 3), K_S2)
    hl.fill(im, (72, 5, 82, 7), K_N2)
    hl.fill(im, (74, 6, 80, 6), K_CYAN)
    for x in range(72, 83, 2):
        px[x, 9] = px[x, 11] = K_S4
    hl.outline(im)
    return im


K_STOOL = ['....hhhhhhhh....',
         '..hhpppppppppl..',
         '.hpppppppppppll.',
         '.pppppppppppppl.',
         '.lpppppppppppll.',
         '..llllllllllll..',
         '....sdddddds....',
         '.......gd.......',
         '.......gd.......',
         '.......gd.......',
         '.....sgggdds....',
         '.......gd.......',
         '.......gd.......',
         '.......gd.......',
         '....ssssssss....',
         '...dddddddddd...']


def karaoke_stool():
    im = hl.canvas(32, 32)
    art = hl.pixmap(K_STOOL, {'h': hl.rgb('ff9b92'), 'p': K_NEON_LO, 'l': K_NEON_DK, 's': K_S3, 'd': K_S2, 'g': K_S4})
    hl.fill(im, (10, 28, 21, 28), K_P0)                       # its shadow on the carpet
    hl.stamp(im, art, 8, 11)
    hl.outline(im)
    return im


K_MIC = ['..hmhm...',
       '.hmgmgm..',
       '.mgmgmd..',
       '.gmgmdd..',
       '..mdddk..',
       '...dkkc..',
       '....kcck.',
       '.....kkk.',
       '......kk.']


def karaoke_mic():
    im = hl.canvas(32, 64)
    hl.fill(im, (15, 14, 16, 55), K_S4)                       # the pole
    hl.fill(im, (16, 14, 16, 55), K_S2)
    hl.fill(im, (14, 32, 17, 34), K_S1)                       # its clutch
    hl.fill(im, (14, 12, 17, 13), K_S1)                       # the clip
    hl.stamp(im, hl.pixmap(K_MIC, {'h': K_S5, 'm': K_MESH, 'g': K_S3, 'd': K_S2, 'k': K_S0, 'c': K_CYAN}), 9, 3)
    hl.fill(im, (9, 56, 22, 57), K_S3)                        # the round base
    hl.fill(im, (8, 58, 23, 59), K_S2)
    hl.fill(im, (9, 60, 22, 60), K_S1)
    px = im.load()
    for x, y in [(18, 12), (19, 13), (20, 14), (20, 15), (21, 16)]:
        px[x, y] = K_N2                                       # the lead, off down the pole
    hl.outline(im)
    return im


K_WOOFER = ['....rrrrrr....',
          '..rrccccccrr..',
          '.rcccccccccdr.',
          '.rccccccccccr.',
          'rcccchhhcccccr',
          'rccchppphccccr',
          'rccchppphccccr',
          'rccchppphccccr',
          'rcccchhhcccccr',
          'rccccccccccccr',
          '.rccccccccccr.',
          '.rdcccccccccr.',
          '..rrccccccrr..',
          '....rrrrrr....']


def karaoke_speaker():
    im = hl.canvas(32, 64)
    hl.scanlines(im, (6, 8, 25, 57), K_S0, K_N2)
    hl.bevel(im, (6, 8, 25, 57), (K_S0, K_S1, K_N0, K_N0))
    hl.fill(im, (13, 12, 18, 17), K_S2)                       # the tweeter
    hl.fill(im, (14, 13, 17, 16), K_N2)
    hl.fill(im, (15, 14, 16, 15), K_S3)
    cone = {'r': K_S2, 'c': K_N2, 'd': K_S1, 'h': K_S1, 'p': K_S3}
    hl.stamp(im, hl.pixmap(K_WOOFER, cone), 9, 22)
    hl.stamp(im, hl.pixmap(K_WOOFER, cone), 9, 39)
    px = im.load()
    px[22, 55] = K_NEON                                       # it is on
    hl.fill(im, (8, 58, 10, 59), K_S1)
    hl.fill(im, (21, 58, 23, 59), K_S1)
    hl.outline(im)
    return im


def karaoke_sofa():
    im = hl.canvas(64, 32)
    hl.shade(im, (2, 5, 61, 25), K_FRONT)
    hl.fill(im, (2, 5, 61, 5), K_P4)
    for x in (16, 31, 46):
        hl.fill(im, (x, 7, x, 25), K_P1)
    hl.fill(im, (2, 9, 5, 25), K_P2)                          # the arms, from behind
    hl.fill(im, (58, 9, 61, 25), K_P2)
    hl.fill(im, (2, 9, 5, 9), K_P3)
    hl.fill(im, (58, 9, 61, 9), K_P3)
    hl.fill(im, (5, 26, 8, 28), K_S0)
    hl.fill(im, (55, 26, 58, 28), K_S0)
    hl.fill(im, (9, 26, 54, 26), K_N2)
    hl.outline(im)
    return im


K_TAMBOURINE = ['..gggggg..',
              '.gwwwwwwg.',
              'jwwwwwwwwj',
              'gwwwwwwwwg',
              'gwwwwwwwwg',
              'jwwwwwwwwj',
              '.gwwwwwwg.',
              '..gggggg..']


def karaoke_table():
    im = hl.canvas(64, 32)
    hl.scanlines(im, (3, 7, 60, 17), K_S1, K_S0)
    hl.fill(im, (3, 7, 60, 7), K_S2)
    hl.fill(im, (3, 18, 60, 18), K_GOLD_LO)
    hl.fill(im, (3, 19, 60, 20), K_S0)
    hl.fill(im, (5, 21, 7, 27), K_S0)
    hl.fill(im, (56, 21, 58, 27), K_S0)
    hl.fill(im, (5, 21, 5, 27), K_S1)
    hl.fill(im, (56, 21, 56, 27), K_S1)
    # the song book
    hl.fill(im, (7, 9, 19, 15), K_CREAM)
    hl.fill(im, (7, 9, 19, 10), K_NEON)
    hl.fill(im, (9, 12, 17, 12), hl.rgb('be9e8c'))
    hl.fill(im, (9, 14, 15, 14), hl.rgb('be9e8c'))
    hl.stamp(im, hl.pixmap(K_TAMBOURINE, {'g': K_GOLD, 'w': K_WHITE, 'j': K_S5}), 24, 8)
    # the remote, its screen lit
    hl.fill(im, (39, 9, 50, 15), K_N2)
    hl.fill(im, (40, 10, 46, 14), K_CYAN)
    hl.fill(im, (41, 11, 45, 11), K_CYAN_HI)
    hl.fill(im, (48, 11, 49, 11), K_NEON)
    hl.fill(im, (48, 13, 49, 13), K_S4)
    # a glass
    hl.fill(im, (54, 10, 56, 14), K_GOLD)
    hl.fill(im, (54, 10, 56, 10), K_CYAN_HI)
    hl.outline(im)
    return im


def karaoke_mat():
    im = hl.canvas(32, 32)
    hl.scanlines(im, (4, 8, 27, 24), K_NEON_DK, hl.rgb('8a3a22'))
    hl.bevel(im, (4, 8, 27, 24), (K_NEON_DK, K_NEON_LO, K_P0, K_P0))
    hl.bevel(im, (6, 10, 25, 22), (K_NEON_DK, K_NEON_LO, K_NEON_LO, K_P0))
    hl.outline(im)
    return im


# ---- the crab shop of Tanukikoji (issue #370): the house look, tools/house_look.py ----
# Ramp tones and the ink only, rectangles, pixel access and 1-bit PixelMplus12 (the noren's かに, the card's 蟹).
import house_look as hl

_T = lambda ramp, i: hl.tone(ramp, i)
CRAB = ['r.r.....r.r',
        '.rr.rrr.rr.',
        '..rhrrrhr..',
        '.rrrrrrrrr.',
        'r.rdrrrdr.r',
        '..d.d.d.d..']
FISH = ['..bbbbbb..b',
        'bkbbbbbbbbb',
        '.wwwwwwb..b']
SQUID = ['..pp....',
         '.pppppp.',
         'ppppqppq',
         '.pppppp.',
         '..pp....']


def _crab():
    return hl.pixmap(CRAB, {'r': _T('red', 2), 'h': _T('red', 3), 'd': _T('red', 0)})


def crab_floor():
    im = hl.canvas(32, 32)
    for ty in range(2):
        for tx in range(2):
            a, b = (_T('steel', 4), _T('steel', 5)) if (tx + ty) % 2 == 0 else (_T('steel', 5), _T('cream', 3))
            x, y = tx * 16, ty * 16
            hl.fill(im, (x, y, x + 15, y + 15), a)
            hl.fill(im, (x, y, x + 15, y), b)
            hl.fill(im, (x, y, x, y + 15), b)
            hl.fill(im, (x, y + 15, x + 15, y + 15), _T('steel', 3))
            hl.fill(im, (x + 15, y, x + 15, y + 15), _T('steel', 3))
    return im


def crab_wall():
    im = hl.canvas(32, 32)
    hl.fill(im, (0, 0, 31, 31), _T('cream', 3))
    for y in range(0, 28, 8):
        hl.fill(im, (0, y + 7, 31, y + 7), _T('steel', 5))
    for x in range(0, 32, 8):
        hl.fill(im, (x + 7, 0, x + 7, 27), _T('steel', 5))
    hl.fill(im, (0, 0, 31, 0), _T('steel', 3))
    hl.fill(im, (0, 1, 31, 1), _T('steel', 4))
    hl.fill(im, (0, 8, 31, 8), _T('blue', 4))
    hl.fill(im, (0, 9, 31, 11), _T('blue', 2))
    for x in range(0, 32, 8):      # a wave along the band
        hl.fill(im, (x + 1, 10, x + 3, 10), _T('blue', 4))
        hl.fill(im, (x + 4, 9, x + 6, 9), _T('blue', 4))
    hl.fill(im, (0, 12, 31, 12), _T('blue', 1))
    hl.fill(im, (0, 26, 31, 26), _T('steel', 4))
    hl.scanlines(im, (0, 27, 31, 31), _T('steel', 2), _T('steel', 1))
    hl.fill(im, (0, 27, 31, 27), _T('steel', 3))
    return im


def crab_noren():
    im = hl.canvas(96, 32)
    hl.scanlines(im, (16, 2, 79, 31), _T('night', 2), _T('night', 3))          # the way through to the back
    hl.fill(im, (14, 0, 81, 1), _T('gold', 1)); hl.fill(im, (14, 0, 81, 0), _T('gold', 2))
    hl.fill(im, (14, 2, 15, 31), _T('gold', 1)); hl.fill(im, (80, 2, 81, 31), _T('gold', 0))
    hl.fill(im, (12, 4, 83, 5), _T('gold', 2)); hl.fill(im, (12, 4, 83, 4), _T('gold', 3))   # the pole
    hl.fill(im, (12, 6, 83, 6), _T('night', 1))
    for i in range(4):
        x = 17 + i * 16
        hl.shade(im, (x, 6, x + 13, 23), hl.material('blue', 1))
        hl.fill(im, (x + 13, 6, x + 13, 23), _T('blue', 0))
        hl.fill(im, (x, 6, x + 13, 6), _T('blue', 2))
    hl.stamp(im, _crab(), 18, 11)
    hl.text(im, 34, 9, 'か', _T('cream', 3), _T('blue', 0))
    hl.text(im, 50, 9, 'に', _T('cream', 3), _T('blue', 0))
    hl.stamp(im, _crab(), 66, 11)
    return im


def crab_tank():
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 1, 62, 23), _T('steel', 4))                      # the frame
    hl.fill(im, (1, 1, 62, 1), _T('steel', 5)); hl.fill(im, (62, 1, 62, 23), _T('steel', 2))
    hl.shade(im, (3, 3, 60, 21), hl.material('blue', 1))
    hl.fill(im, (3, 3, 60, 3), _T('blue', 4)); hl.fill(im, (3, 4, 60, 4), _T('blue', 3))
    hl.fill(im, (31, 1, 32, 23), _T('steel', 3))                     # a mullion
    for x in range(3, 61):
        if x not in (31, 32):
            im.putpixel((x, 21), _T('cream', 1) if x % 2 else _T('cream', 0))
    for x in (6, 19, 36, 48):
        hl.stamp(im, _crab(), x, 15)
    for x, y in ((10, 9), (11, 7), (25, 11), (40, 8), (41, 6), (55, 10)):
        im.putpixel((x, y), _T('blue', 5))
    for i in range(5):                                               # glare
        im.putpixel((8 + i, 12 - i), _T('blue', 3)); im.putpixel((44 + i, 13 - i), _T('blue', 3))
    hl.shade(im, (1, 24, 62, 30), hl.material('steel', 2))
    hl.fill(im, (1, 24, 62, 24), _T('steel', 1))
    hl.fill(im, (30, 26, 33, 27), _T('steel', 4))
    hl.outline(im)
    return im


def crab_ice():
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 2, 62, 3), _T('steel', 4)); hl.fill(im, (1, 2, 62, 2), _T('steel', 5))
    hl.fill(im, (1, 4, 62, 17), _T('cream', 3))
    px = im.load()
    for y in range(4, 18):
        for x in range(1, 63):
            k = (x * 7 + y * 13) % 11
            if k == 0: px[x, y] = _T('blue', 5)
            elif k in (3, 8): px[x, y] = _T('steel', 5)
    hl.fill(im, (1, 17, 62, 17), _T('steel', 4))
    hl.stamp(im, _crab(), 4, 6); hl.stamp(im, _crab(), 18, 9)
    fish = hl.pixmap(FISH, {'b': _T('blue', 3), 'w': _T('steel', 5), 'k': hl.INK})
    for x, y in ((33, 5), (36, 9), (34, 13)):
        hl.stamp(im, fish, x, y)
    hl.stamp(im, hl.pixmap(SQUID, {'p': _T('pink', 2), 'q': _T('pink', 1)}), 49, 6)
    hl.stamp(im, hl.pixmap(SQUID, {'p': _T('pink', 2), 'q': _T('pink', 1)}), 51, 12)
    hl.fill(im, (1, 18, 62, 19), _T('gold', 2)); hl.fill(im, (1, 18, 62, 18), _T('gold', 3))
    hl.scanlines(im, (1, 20, 62, 30), _T('gold', 1), _T('gold', 0))
    hl.fill(im, (1, 20, 62, 20), _T('gold', 0))
    for x in (12, 44):                                               # price cards
        hl.fill(im, (x, 21, x + 8, 27), _T('cream', 3)); hl.fill(im, (x, 27, x + 8, 27), _T('steel', 4))
        hl.fill(im, (x + 2, 23, x + 6, 23), _T('red', 1)); hl.fill(im, (x + 2, 25, x + 5, 25), _T('blue', 3))
    hl.outline(im)
    return im


def crab_counter():
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 8, 62, 13), _T('gold', 2)); hl.fill(im, (1, 8, 62, 8), _T('gold', 3))
    hl.fill(im, (1, 13, 62, 13), _T('gold', 1))
    hl.scanlines(im, (2, 14, 61, 30), _T('gold', 1), _T('gold', 0))
    hl.fill(im, (2, 14, 61, 14), _T('gold', 0))
    for x in range(9, 61, 10):
        hl.fill(im, (x, 15, x, 30), _T('gold', 0))
    # the scales
    hl.fill(im, (5, 2, 19, 2), _T('steel', 5)); hl.fill(im, (6, 3, 18, 3), _T('steel', 4))
    hl.fill(im, (11, 4, 13, 4), _T('steel', 2))
    hl.fill(im, (7, 5, 17, 9), _T('steel', 2)); hl.fill(im, (7, 5, 17, 5), _T('steel', 3))
    hl.fill(im, (10, 6, 14, 8), _T('cream', 3)); hl.fill(im, (12, 6, 12, 7), _T('red', 0))
    # bento boxes
    for y in (2, 5):
        hl.fill(im, (24, y, 35, y + 2), _T('red', 1)); hl.fill(im, (24, y, 35, y), _T('red', 2)); hl.fill(im, (29, y, 30, y + 2), _T('gold', 3))
    hl.fill(im, (24, 8, 35, 9), _T('red', 0))
    # the till
    hl.fill(im, (42, 1, 56, 9), _T('steel', 2)); hl.fill(im, (42, 1, 56, 1), _T('steel', 4)); hl.fill(im, (56, 1, 56, 9), _T('night', 3))
    hl.fill(im, (44, 3, 50, 5), _T('night', 3)); im.putpixel((45, 4), _T('cream', 3)); im.putpixel((47, 4), _T('cream', 3))
    for x in (52, 54):
        for y in (3, 5, 7):
            im.putpixel((x, y), _T('steel', 5))
    hl.fill(im, (44, 7, 50, 8), _T('steel', 3))
    # the card on the front
    hl.fill(im, (25, 16, 39, 30), _T('cream', 3)); hl.fill(im, (25, 30, 39, 30), _T('cream', 2)); hl.fill(im, (39, 16, 39, 30), _T('cream', 2))
    hl.text(im, 27, 18, '蟹', _T('red', 0))
    hl.outline(im)
    return im


def crab_crates():
    im = hl.canvas(32, 32)
    for (x0, y0, x1, y1) in ((3, 17, 28, 30), (5, 6, 26, 16)):
        hl.shade(im, (x0, y0, x1, y1), (_T('cream', 3), _T('cream', 3), _T('steel', 5), _T('steel', 4)))
        hl.fill(im, (x0, y0, x1, y0 + 1), _T('steel', 5)); hl.fill(im, (x0, y0 + 2, x1, y0 + 2), _T('steel', 4))
        hl.fill(im, (x1, y0, x1, y1), _T('steel', 4))
        hl.fill(im, (x0, y0 + 6, x1, y0 + 7), _T('blue', 2)); hl.fill(im, (x0, y0 + 6, x1, y0 + 6), _T('blue', 3))
    hl.stamp(im, _crab(), 10, 24)
    hl.outline(im)
    return im


# ---- the bookshop of Heiwa-dori, Asahikawa (issue #478) ----
# The house look again: house_look.RAMPS tones, the Izakaya's TIMBER and the ink only, rectangles and single
# pixels; nothing lit yellow. Every book is spines(): its colour, width and height from its place on the shelf,
# no random numbers.
SPINE = (RD[1], BL[2], GN[2], GD[2], CR[2], PU[3])
CAP = {RD[1]: RD[2], BL[2]: BL[3]}           # a lighter head on some of them
BAND = {RD[1]: GD[2], BL[2]: CR[2], GN[2]: GD[2], PU[3]: CR[2]}     # a title band on the dark ones


def spines(im, x0, x1, foot, row, tall=(5, 8), run=1, gap=(), lean=(), wide=0):
    """Books standing on row `foot` from x0 to x1, the shelf's back (W0) behind them: spines 2-3px wide and
    tall[0]..tall[1] rows, colour every `run` books, a gap of 3px before the books numbered in `gap`, and a
    book leaning on its neighbour at the ones in `lean`."""
    lo, hi = tall
    x, i = x0, 0
    while x <= x1:
        if i in gap:
            x += 3
            i += 1
            continue
        w = 2 + (i * 3 + row + wide) % 2 + (1 if wide and i % 3 == 0 else 0)
        w = min(w, x1 - x + 1)
        if w < 2:
            break
        h = lo + (i * 5 + row * 3) % (hi - lo + 1)
        c = SPINE[((i // run) * 4 + row * 3 + i // (run * 6)) % len(SPINE)]
        if i in lean and x + w + 2 <= x1:      # it leans to the right, its head over the gap it leaves
            for k in range(h):
                f(im, (x + k * 3 // h, foot - k, x + k * 3 // h + w - 1, foot - k), c)
            x += w + 3
            i += 1
            continue
        f(im, (x, foot - h + 1, x + w - 1, foot), c)
        if c in CAP and i % 2 == 0:
            f(im, (x, foot - h + 1, x + w - 1, foot - h + 1), CAP[c])
        if c in BAND and h >= 6 and (i + row) % 3 == 0:
            f(im, (x, foot - h + 3, x + w - 1, foot - h + 3), BAND[c])
        x += w + (1 if (i + row) % 4 == 3 else 0)
        i += 1


def bookshop_floor():
    """1x1: the sage carpet, a small weave of two greens, its threads' shadow, worn flecks. Tiles every way."""
    im = hl.canvas(32, 32)
    for y in range(32):
        for x in range(32):
            c = GN[3] if (x // 2 + y // 2) % 2 else GN[2]
            if x % 4 == 1 and y % 4 == 3:
                c = GN[1]
            if (x * 7 + y * 13) % 41 == 0:
                c = GN[4]
            dot(im, x, y, c)
    return im


def bookshop_wall(which):
    """1x1: the back wall, which is the shelves: a timber cornice, an upright at the left seam, three shelves of
    books on boards, a skirting. `a` is novels, one leaning and a gap; `b` runs of one colour, a flat pile of
    three on the middle shelf and tall wide volumes below. Tiles sideways and fills its cell."""
    def build():
        im = hl.canvas(32, 32)
        W = TIMBER
        f(im, (0, 0, 31, 3), W[2])                  # the cornice
        f(im, (0, 0, 31, 0), W[4])
        f(im, (0, 1, 31, 1), W[5])
        f(im, (0, 3, 31, 3), W[0])
        f(im, (0, 4, 31, 27), W[0])                 # the shelves' back
        for y in (11, 20):                          # the boards
            f(im, (0, y, 31, y), W[4])
            f(im, (0, y + 1, 31, y + 1), W[1])
        f(im, (0, 28, 31, 31), W[2])                # the skirting
        f(im, (0, 28, 31, 28), W[4])
        f(im, (0, 31, 31, 31), W[1])
        if which == 'a':
            spines(im, 3, 30, 10, 0, tall=(5, 7), lean=(4,))
            spines(im, 3, 30, 19, 1, tall=(5, 7), gap=(6,))
            spines(im, 3, 30, 27, 2, tall=(5, 6))
        else:
            spines(im, 3, 30, 10, 3, tall=(6, 7), run=4)
            spines(im, 3, 18, 19, 4, tall=(6, 7), run=3)
            for k, c in enumerate((BL[2], RD[1], GD[2])):     # a flat pile of three beside them
                f(im, (21 - k % 2, 19 - 2 * k - 1, 30 - k % 2, 19 - 2 * k), c)
                f(im, (21 - k % 2, 19 - 2 * k - 1, 30 - k % 2, 19 - 2 * k - 1), CR[2] if k != 1 else RD[2])
            spines(im, 3, 30, 27, 5, tall=(6, 6), run=2, wide=1)
        f(im, (0, 0, 1, 27), W[2])                  # the upright at the seam
        f(im, (0, 0, 0, 27), W[4])
        f(im, (2, 4, 2, 27), W[1])
        return im
    return build


def bookshop_shelf():
    """2x1: a free-standing stack from the front: a lit top board, sides and a centre upright, two shelves of
    taller books, a base, a cream genre card on the top shelf's edge."""
    im = hl.canvas(64, 32)
    W = TIMBER
    f(im, (2, 4, 61, 28), W[0])                 # the back
    for x0 in (2, 30, 58):                      # the sides and the upright
        f(im, (x0, 4, x0 + 3, 28), W[3])
        f(im, (x0, 4, x0, 28), W[5])
        f(im, (x0 + 3, 4, x0 + 3, 28), W[1])
    f(im, (1, 1, 62, 3), W[4])                  # the top board
    f(im, (1, 1, 62, 1), W[5])
    f(im, (1, 3, 62, 3), W[2])
    f(im, (3, 16, 60, 17), W[4])                # the middle board
    f(im, (3, 17, 60, 17), W[2])
    f(im, (1, 28, 62, 30), W[2])                # the base
    f(im, (1, 28, 62, 28), W[4])
    f(im, (1, 30, 62, 30), W[1])
    for row, (y, x0, x1) in enumerate(((15, 6, 29), (15, 34, 57), (27, 6, 29), (27, 34, 57))):
        spines(im, x0, x1, y, row + 6, tall=(8, 10), lean=(5,) if row == 1 else (), gap=(3,) if row == 2 else ())
    f(im, (13, 15, 22, 19), CR[3])              # the genre card, hung on the board
    f(im, (22, 15, 22, 19), CR[1])
    f(im, (15, 17, 20, 17), W[1])
    hl.outline(im)
    return im


def bookshop_table():
    """2x1: the reading table: a timber top and apron on four legs; on it a pile of three books, a book lying
    open (cream pages, lines of print) and a desk lamp with a green shade, unlit."""
    im = hl.canvas(64, 32)
    W = TIMBER
    for x in (4, 57):                           # the legs
        f(im, (x, 20, x + 2, 30), W[2])
        f(im, (x, 20, x, 30), W[4])
        f(im, (x + 2, 20, x + 2, 30), W[0])
    f(im, (1, 12, 62, 17), W[4])                # the top, its grain, its edge
    f(im, (1, 12, 62, 12), W[5])
    for x, y, n in ((10, 14, 6), (38, 16, 8), (50, 13, 5)):
        f(im, (x, y, x + n, y), W[3])
    f(im, (1, 18, 62, 19), W[2])
    f(im, (1, 19, 62, 19), W[1])
    f(im, (3, 20, 60, 22), W[1])                # the apron
    f(im, (3, 22, 60, 22), W[0])
    # a book lying open: two pages, the gutter, lines of print
    f(im, (7, 9, 15, 15), CR[3])
    f(im, (17, 9, 25, 15), CR[2])
    f(im, (16, 10, 16, 15), CR[1])
    f(im, (7, 15, 25, 15), CR[1])
    for y in (10, 12, 14):
        f(im, (8, y, 14, y), CR[1] if y != 14 else CR[2])
        f(im, (18, y, 24 - (y == 14) * 3, y), CR[1])
    # three books, piled
    for k, (c, hi) in enumerate(((BL[2], BL[3]), (RD[1], RD[2]), (GN[2], GN[3]))):
        y = 14 - 3 * k
        f(im, (31 + k, y - 2, 43 - k, y), c)
        f(im, (31 + k, y - 2, 43 - k, y - 2), hi)
        f(im, (43 - k, y - 1, 43 - k, y), CR[2])
    # the desk lamp: its foot, stem and green shade
    f(im, (49, 14, 56, 15), ST[2])
    f(im, (49, 14, 56, 14), ST[3])
    f(im, (52, 6, 53, 13), ST[1])
    f(im, (48, 2, 57, 6), GN[2])
    f(im, (49, 1, 56, 1), GN[3])
    f(im, (48, 2, 52, 2), GN[3])
    f(im, (48, 6, 57, 6), GN[1])
    hl.outline(im)
    return im


def bookshop_counter():
    """2x1: the till counter: a timber top over a panelled front with a cream 本 card; on it books waiting to
    be priced, a brass bell and the old till of the souvenir shop on the right."""
    im = hl.canvas(64, 32)
    W = TIMBER
    f(im, (1, 12, 62, 17), W[4])                # the top
    f(im, (1, 12, 62, 12), W[5])
    f(im, (1, 17, 62, 17), W[3])
    f(im, (1, 18, 62, 30), W[2])                # the front, in panels
    f(im, (1, 18, 62, 18), W[1])
    for x0 in (4, 44):
        f(im, (x0, 20, x0 + 15, 27), W[3])
        f(im, (x0, 20, x0 + 15, 20), W[1])
        f(im, (x0, 20, x0, 27), W[1])
        f(im, (x0 + 15, 21, x0 + 15, 27), W[4])
        f(im, (x0 + 1, 27, x0 + 15, 27), W[4])
    f(im, (1, 29, 62, 30), W[0])
    f(im, (62, 18, 62, 30), W[0])
    f(im, (24, 17, 38, 30), CR[3])              # the card on the front
    f(im, (38, 17, 38, 30), CR[2])
    f(im, (24, 30, 38, 30), CR[2])
    hl.text(im, 26, 18, '本', RD[0])
    spines(im, 3, 16, 14, 11, tall=(8, 10))     # books waiting for a price, a slip in one
    f(im, (9, 3, 10, 6), CR[3])
    f(im, (24, 11, 29, 13), GD[1])              # the brass bell
    f(im, (25, 8, 28, 10), GD[2])
    f(im, (25, 8, 26, 8), GD[3])
    f(im, (26, 6, 27, 7), GD[1])
    lit(im, 38, 3, 59, 13, ST[2], ST[3], ST[1])  # the old till: a dark window, the keys
    f(im, (41, 4, 51, 7), NT[3])
    for i in range(3):
        dot(im, 44 + i, 7 - i, ST[3])
    for kx in range(41, 57, 3):
        for ky in (9, 11):
            dot(im, kx, ky, CR[2])
    f(im, (53, 4, 57, 7), ST[4])
    dot(im, 53, 4, ST[5])
    hl.outline(im)
    return im


def bookshop_pile():
    """1x1: a carton of paperbacks, spines up, a price card on its front, beside a stack of five lying flat."""
    im = hl.canvas(32, 32)
    W = TIMBER
    spines(im, 4, 18, 14, 13, tall=(7, 9))      # the paperbacks, over the carton's lip
    lit(im, 2, 12, 20, 29, W[4], W[5], W[2])    # the carton
    f(im, (3, 13, 19, 14), W[1])
    f(im, (3, 15, 19, 15), W[5])
    f(im, (5, 18, 17, 26), CR[3])               # its card: 100
    f(im, (17, 18, 17, 26), CR[1])
    f(im, (7, 20, 7, 24), RD[0])
    for x in (9, 13):
        f(im, (x, 20, x + 2, 24), RD[0])
        f(im, (x + 1, 21, x + 1, 23), CR[3])
    for k, (c, hi) in enumerate(((RD[1], RD[2]), (GD[2], CR[3]), (BL[2], BL[3]), (CR[2], CR[3]), (PU[3], CR[2]))):
        y = 29 - 3 * k                          # five books lying flat, a little askew
        x0 = 22 + (k % 2)
        f(im, (x0, y - 2, x0 + 7, y), c)
        f(im, (x0, y - 2, x0 + 7, y - 2), hi)
        f(im, (x0 + 7, y - 1, x0 + 7, y), CR[3] if c != CR[2] else CR[1])
    hl.outline(im)
    return im


# ---- the shooting gallery of Shinsekai, Osaka (issue #474; tools/generate_houses.py GALLERY) ----
# As the souvenir shop's: rectangles and single pixels, tones of house_look.RAMPS and TIMBER, lit from the upper
# left, every piece but the wall edged in ink. The front's colours: mint boards, red and cream, timber, steel.
STAR = hl.pixmap(['...#...', '...#...', '#######', '.#####.', '..###..', '.##.##.', '.#...#.'], {'#': CR[3]})
TOY = hl.pixmap(['.#...#.', '#######', '##k#k##', '###n###', '.#####.', '#######', '#######', '.#...#.'],
                {'#': CR[3], 'k': ST[0], 'n': RD[0]})


def shateki_toy(im, x, y, c, hi):
    """A 7x8 soft toy sat facing you, in `c`, its left side lit."""
    hl.stamp(im, TOY, x, y)
    px = im.load()
    for yy in range(y, y + 8):
        for xx in range(x, x + 7):
            if px[xx, yy] == CR[3]:
                px[xx, yy] = hi if xx == x or (xx == x + 1 and yy in (y, y + 7)) else c


def shateki_rifle(im, x, y, n=36):
    """A cork rifle lying left to right, `n` long: a timber stock, a steel barrel, 3 rows deep."""
    W = TIMBER
    f(im, (x, y, x + 11, y + 2), W[2])
    f(im, (x, y, x + 11, y), W[4])
    f(im, (x, y + 2, x + 4, y + 2), W[1])
    f(im, (x + 12, y + 1, x + n - 1, y + 1), ST[4])
    f(im, (x + 12, y + 2, x + n - 3, y + 2), ST[2])
    f(im, (x + 14, y + 2, x + 15, y + 3), ST[2])          # the trigger guard


def shateki_wall():
    """The gallery's wall, as its front: a dark timber beam, mint boards in courses, a timber skirting.
    Tiles sideways and fills its cell."""
    im = hl.canvas(32, 32)
    W = TIMBER
    f(im, (0, 0, 31, 2), W[1])                  # the beam
    f(im, (0, 0, 31, 0), W[2])
    for y in range(3, 26):                      # the boards, lit along the top of each course, a joint under
        r = (y - 3) % 5
        f(im, (0, y, 31, y), GN[2] if r == 4 else (GN[4] if r == 0 else GN[3]))
    f(im, (0, 3, 31, 3), GN[1])                 # in the beam's shadow
    for x, y in ((6, 6), (7, 6), (21, 11), (22, 11), (13, 16), (27, 21), (28, 21), (3, 21)):
        dot(im, x, y, GN[2])                    # the grain
    f(im, (0, 26, 31, 31), W[3])                # the skirting
    f(im, (0, 26, 31, 26), W[4])
    f(im, (0, 31, 31, 31), W[0])
    for x in range(0, 32, 8):
        dot(im, x + 4, 28, W[2])
    return im


def shateki_targets():
    """3x1, hung on the wall: three paper targets on a dark backboard in a timber frame, peppered with
    cork dents round their edges, a cork stuck in the middle one."""
    im = hl.canvas(96, 32)
    W = TIMBER
    lit(im, 2, 2, 93, 29, W[2], W[4], W[0])     # the frame
    f(im, (5, 5, 90, 26), ST[1])                # the backboard, in the frame's shadow at the top
    f(im, (5, 5, 90, 5), ST[0])
    px = im.load()
    rings = (2, 4, 6, 8, 10)
    for cx in (16, 48, 80):
        cy = 15
        for y in range(cy - 10, cy + 11):
            for x in range(cx - 10, cx + 11):
                q = (x - cx) * (x - cx) + (y - cy) * (y - cy)
                if q > 10 * 10 + 10:
                    continue
                r = 0
                while q > rings[r] * rings[r] + rings[r]:
                    r += 1
                c = (GD[2], CR[3], RD[2], CR[3], RD[2])[r]
                lean = (x - cx) + (y - cy)
                if r == 0 and lean < 0:
                    c = GD[3]
                elif r == 4 and lean < -8:
                    c = RD[3]
                elif r == 4 and lean > 8:
                    c = RD[1]
                elif c == CR[3] and lean > 4:
                    c = CR[2]
                px[x, y] = c
    for x, y in ((9, 8), (24, 21), (12, 23), (43, 6), (57, 18), (39, 22), (73, 9), (86, 19), (84, 7), (70, 21)):
        dot(im, x, y, ST[0])                    # cork dents
    f(im, (53, 10, 55, 12), CR[1])              # a cork, stuck
    dot(im, 53, 10, CR[2])
    dot(im, 55, 12, CR[0])
    hl.outline(im)
    return im


def shateki_prizes():
    """2x1, hung on the wall: two stepped timber shelves of boxed prizes and soft toys on a dark ground,
    a cream number tag under each shelf."""
    im = hl.canvas(64, 32)
    W = TIMBER
    f(im, (2, 1, 61, 30), W[0])                 # the ground
    f(im, (2, 1, 61, 1), W[1])
    for i, (y, x0, x1) in enumerate(((12, 3, 60), (26, 2, 61))):     # the shelves, the lower one deeper
        f(im, (x0, y, x1, y + 1), W[4])
        f(im, (x0, y, x1, y), W[5])
        f(im, (x0, y + 2, x1, y + 2), W[2])
        top = y - 8
        x = x0 + 3
        n = 0
        while x + 7 < x1:
            k = (n + i * 2) % 4
            if k == 1:
                shateki_toy(im, x, top, (RD[2], GN[3], GD[2], CR[2])[(n + i) % 4], (RD[3], GN[4], GD[3], CR[3])[(n + i) % 4])
                x += 9
            else:
                base, hi, lo, band = ((RD[2], RD[3], RD[1], GD[2]), (GN[3], GN[4], GN[2], CR[3]),
                                      (CR[3], CR[3], CR[1], RD[1]), (GD[2], GD[3], GD[1], RD[1]))[(n + i) % 4]
                h = 5 + (n + i) % 3
                gift(im, x, y - h, x + 6, y - 1, base, hi, lo, band)
                x += 9
            n += 1
        tx = 20 + i * 20                        # the number tag, hung on the shelf's edge
        f(im, (tx, y + 2, tx + 6, y + 4), CR[3])
        f(im, (tx + 6, y + 2, tx + 6, y + 4), CR[1])
        f(im, (tx + 2, y + 3, tx + 4, y + 3), RD[0])
    hl.outline(im)
    return im


def shateki_rack():
    """2x1, hung on the wall: a timber board on pegs, four cork rifles lying across it, a cork in one muzzle."""
    im = hl.canvas(64, 32)
    W = TIMBER
    lit(im, 2, 2, 61, 29, W[1], W[2], W[0])     # the board, its planks
    for y in (9, 16, 23):
        f(im, (3, y, 60, y), W[0])
        f(im, (3, y + 1, 60, y + 1), W[2])
    for x, y, n in ((5, 6, 14), (30, 7, 20), (12, 13, 18), (40, 14, 16), (4, 20, 12), (26, 19, 22), (10, 26, 24), (44, 27, 12)):
        f(im, (x, y, x + n, y), W[2])           # the grain
    for i, y in enumerate((4, 10, 16, 22)):
        x = 6 + (i % 2) * 4
        shateki_rifle(im, x, y, 48)
        for px_ in (x + 8, x + 40):             # the pegs it rests on
            f(im, (px_, y + 3, px_ + 1, y + 3), W[4])
    f(im, (58, 11, 59, 12), CR[1])              # a cork in its muzzle
    dot(im, 58, 11, CR[2])
    hl.outline(im)
    return im


def shateki_counter():
    """6x1: the counter from the customers' side: three rifles laid ready, a dish of corks, a price card
    and the cash tin (the till) on a timber top, mint upright boards under it with three red stars."""
    im = hl.canvas(192, 32)
    W = TIMBER
    f(im, (1, 9, 190, 14), W[4])                # the top, and its grain
    f(im, (1, 9, 190, 9), W[5])
    f(im, (1, 14, 190, 14), W[3])
    for x, y, n in ((20, 11, 9), (66, 12, 7), (118, 11, 10), (160, 12, 8)):
        f(im, (x, y, x + n, y), W[3])
    for x in range(1, 191):                     # the boards under it
        k = (x - 1) % 6
        f(im, (x, 15, x, 29), GN[2] if k == 5 else (GN[4] if k == 0 else GN[3]))
    f(im, (1, 15, 190, 15), GN[1])              # in the top's shadow
    f(im, (1, 29, 190, 29), GN[1])
    for x in (30, 92, 154):                     # the stars
        hl.stamp(im, STAR, x + 1, 19, RD[0])
        hl.stamp(im, STAR, x, 18, RD[2])
    for x in (8, 50, 92):                       # rifles laid ready
        shateki_rifle(im, x, 8, 34)
    f(im, (132, 9, 144, 12), CR[3])             # a dish of corks
    f(im, (132, 12, 144, 12), CR[1])
    for x in (134, 137, 139, 142):
        f(im, (x, 8, x + 1, 9), CR[1])
        dot(im, x, 8, CR[2])
    lit(im, 150, 2, 159, 10, CR[3], CR[3], CR[1])   # the price card, on a stand
    for y in (4, 6, 8):
        f(im, (152, y, 156, y), RD[1])
    lit(im, 166, 3, 184, 12, ST[3], ST[4], ST[1])   # the cash tin, its lid and slot
    f(im, (166, 6, 184, 6), ST[2])
    f(im, (171, 4, 179, 4), NT[2])
    hl.outline(im)
    return im


def shateki_crate():
    """1x1: a timber crate of spare prizes: a soft toy's head and two boxes over its rim, a red star on it."""
    im = hl.canvas(32, 32)
    W = TIMBER
    f(im, (4, 10, 27, 14), W[0])                # inside the crate
    shateki_toy(im, 6, 5, RD[2], RD[3])
    gift(im, 15, 6, 20, 13, GN[3], GN[4], GN[2], CR[3])
    gift(im, 21, 8, 26, 13, CR[3], CR[3], CR[1], RD[1])
    lit(im, 2, 14, 29, 29, W[4], W[5], W[2])    # the crate, in planks
    for y in (19, 24):
        f(im, (3, y, 28, y), W[2])
        f(im, (3, y + 1, 28, y + 1), W[5])
    f(im, (5, 15, 6, 28), W[3])
    f(im, (25, 15, 26, 28), W[3])
    hl.stamp(im, STAR, 12, 18, RD[1])
    hl.outline(im)
    return im


# ---- the arts centre's foyer, San Franbourne's spire (issue #502; tools/generate_houses.py FOYER) ----
# As the shooting gallery's: rectangles and single pixels, tones of house_look.RAMPS and TIMBER, lit from the upper
# left, every piece but the wall and the carpet edged in ink. The spire's colours: plum, red velvet, brass.
def foyer_wall_on(im, w):
    """The foyer's wall across a canvas `w` px wide, 64 tall: a timber cornice, plum wallpaper with a small
    diamond figure, an unlit brass rail, a timber dado in panels, the skirting."""
    W = TIMBER
    f(im, (0, 0, w - 1, 3), W[1])               # the cornice
    f(im, (0, 0, w - 1, 0), W[3])
    f(im, (0, 3, w - 1, 3), W[0])
    f(im, (0, 4, w - 1, 37), PU[2])             # the paper
    f(im, (0, 4, w - 1, 4), PU[1])              # in the cornice's shadow
    for y in range(8, 36, 8):                   # the figure
        for x in range((y // 8) % 2 * 4 + 2, w, 8):
            dot(im, x, y, PU[3])
            dot(im, x - 1, y + 1, PU[1])
            dot(im, x + 1, y + 1, PU[1])
            dot(im, x, y + 2, PU[3])
    f(im, (0, 38, w - 1, 38), GD[1])            # the brass rail, unlit
    f(im, (0, 39, w - 1, 39), GD[0])
    f(im, (0, 40, w - 1, 60), W[2])             # the dado
    f(im, (0, 40, w - 1, 40), W[3])
    for x in range(0, w, 16):                   # its panels
        f(im, (x + 3, 44, x + 12, 56), W[1])
        f(im, (x + 3, 44, x + 12, 44), W[0])
        f(im, (x + 3, 56, x + 12, 56), W[3])
    f(im, (0, 61, w - 1, 61), W[1])             # the skirting
    f(im, (0, 62, w - 1, 63), W[0])


def foyer_wall():
    """1x2, the back wall; tiles sideways and fills its cells."""
    im = hl.canvas(32, 64)
    foyer_wall_on(im, 32)
    return im


def foyer_doors():
    """3x2: the wall with a pair of padded red doors in a timber frame, brass push plates, a dark porthole in each,
    and a small brass plate over them."""
    im = hl.canvas(96, 64)
    foyer_wall_on(im, 96)
    W = TIMBER
    f(im, (34, 4, 61, 8), GD[2])                # the plate over the doors
    f(im, (34, 4, 61, 4), GD[3])
    f(im, (34, 8, 61, 8), GD[0])
    for x in (38, 44, 50, 56):
        f(im, (x, 6, x + 3, 6), GD[0])
    lit(im, 16, 10, 79, 61, W[3], W[4], W[1])   # the frame
    for x0 in (19, 48):                         # the two leaves
        f(im, (x0, 13, x0 + 28, 61), RD[1])
        f(im, (x0, 13, x0 + 28, 13), RD[2])
        f(im, (x0, 13, x0, 61), RD[2])
        for y in range(20, 60, 8):              # the buttons of the padding
            for x in range(x0 + 4, x0 + 27, 8):
                xx = x + (4 if (y // 8) % 2 else 0)
                if xx < x0 + 27:
                    dot(im, xx, y, RD[0])
                    dot(im, xx - 1, y - 1, RD[2])
        glass(im, x0 + 9, 18, x0 + 19, 27)      # the porthole, in a brass ring
        f(im, (x0 + 8, 17, x0 + 20, 17), GD[2])
        f(im, (x0 + 8, 28, x0 + 20, 28), GD[0])
        f(im, (x0 + 8, 17, x0 + 8, 28), GD[2])
        f(im, (x0 + 20, 17, x0 + 20, 28), GD[0])
    f(im, (47, 13, 47, 61), W[0])               # where the leaves meet
    f(im, (42, 36, 45, 44), GD[2])              # the push plates
    f(im, (50, 36, 53, 44), GD[2])
    f(im, (42, 36, 45, 36), GD[3])
    f(im, (50, 36, 53, 36), GD[3])
    return im


def foyer_boxoffice():
    """2x2: the wall with the box office: an arched window of dark glass in a timber surround, a brass grille,
    the sill and its slot, and BOX OFFICE on a small brass plate."""
    im = hl.canvas(64, 64)
    foyer_wall_on(im, 64)
    W = TIMBER
    lit(im, 8, 10, 55, 44, W[3], W[4], W[1])    # the surround
    f(im, (8, 10, 13, 12), PU[2])               # the arch: its shoulders are the wall's
    f(im, (50, 10, 55, 12), PU[2])
    f(im, (8, 13, 9, 14), PU[2])
    f(im, (54, 13, 55, 14), PU[2])
    f(im, (14, 10, 49, 10), W[4])
    glass(im, 12, 15, 51, 38)                   # the window
    f(im, (16, 13, 47, 14), NT[3])
    for x in range(16, 50, 5):                  # the grille
        f(im, (x, 15, x, 38), GD[1])
    f(im, (12, 26, 51, 26), GD[1])
    f(im, (6, 39, 57, 42), W[4])                # the sill
    f(im, (6, 39, 57, 39), W[5])
    f(im, (6, 42, 57, 42), W[2])
    f(im, (26, 38, 37, 38), NT[1])              # the slot under the glass
    f(im, (22, 48, 41, 53), GD[2])              # the plate
    f(im, (22, 48, 41, 48), GD[3])
    f(im, (22, 53, 41, 53), GD[0])
    for x in (25, 29, 33, 37):
        f(im, (x, 50, x + 1, 51), GD[0])
    return im


# the two show posters, 20x26: an opera (a singer in red under a moon), a ballet (a swan on dark water)
OPERA = hl.pixmap(['cccccccccccccccccccc',
                   'cccccccccccccccmmccc',
                   'ccccccccccccccmmmmcc',
                   'cccccccccccccccmmccc',
                   'ccccccckkccccccccccc',
                   'cccccckkkkcccccccccc',
                   'ccccccckkccccccccccc',
                   'cccccccrrccccccccccc',
                   'ccccccrrrrrcccccrccc',
                   'cccccrrrrrrrrrrrrccc',
                   'ccccrrrrrrcccccccccc',
                   'ccccrrrrrrcccccccccc',
                   'cccrrrrrrrrccccccccc',
                   'cccrrrrrrrrccccccccc',
                   'ccrrrrrrrrrrcccccccc',
                   'ccrrrrrrrrrrcccccccc',
                   'crrrrrrrrrrrrccccccc',
                   'rrrrrrrrrrrrrrcccccc',
                   'gggggggggggggggggggg',
                   'cccccccccccccccccccc',
                   'ccttttttttttttttttcc',
                   'cccccccccccccccccccc',
                   'ccccttttttttttttcccc',
                   'cccccccccccccccccccc',
                   'cccccccccccccccccccc',
                   'cccccccccccccccccccc'],
                  {'c': PU[1], 'm': CR[3], 'k': CR[2], 'r': RD[2], 'g': GD[2], 't': CR[2]})
SWAN = hl.pixmap(['bbbbbbbbbbbbbbbbbbbb',
                  'bbbbbbbbbbbbbbbbbbbb',
                  'bbbbbbbbbbbbbbbbbbbb',
                  'bbbbbbbbbbwwbbbbbbbb',
                  'bbbbbbbbbwwwwbbbbbbb',
                  'bbbbbbbbbwbbobbbbbbb',
                  'bbbbbbbbbwbbbbbbbbbb',
                  'bbbbbbbbbwbbbbbbbbbb',
                  'bbbbbbbbbbwbbbbbbbbb',
                  'bbbbbbbbbbwbbbbbbbbb',
                  'bbbbbbwbbbwwbbbbbbbb',
                  'bbbbbwwwwwwwwbbbbbbb',
                  'bbbbwwwwwwwwwwbbbbbb',
                  'bbbwwwwwwwwwwwwbbbbb',
                  'bbbbwwwwwwwwwwbbbbbb',
                  'llllllllllllllllllll',
                  'bblllllbbbbllllllbbb',
                  'bbbbbbbbbbbbbbbbbbbb',
                  'gggggggggggggggggggg',
                  'bbbbbbbbbbbbbbbbbbbb',
                  'bbttttttttttttttttbb',
                  'bbbbbbbbbbbbbbbbbbbb',
                  'bbbbttttttttttttbbbb',
                  'bbbbbbbbbbbbbbbbbbbb',
                  'bbbbbbbbbbbbbbbbbbbb',
                  'bbbbbbbbbbbbbbbbbbbb'],
                 {'b': BL[0], 'w': CR[3], 'o': OR[2], 'l': BL[2], 'g': GD[2], 't': CR[2]})


def foyer_poster(picture):
    def draw():
        """1x2: the wall with a show poster in a gilt frame."""
        im = hl.canvas(32, 64)
        foyer_wall_on(im, 32)
        lit(im, 4, 6, 27, 35, GD[2], GD[3], GD[0])  # the frame
        hl.stamp(im, picture, 6, 8)
        f(im, (6, 8, 25, 8), GD[1])             # the frame's shadow on the paper
        return im
    return draw


def foyer_carpet():
    """1x1 floor: red carpet with a faint figure; fills its cell and runs on in every direction."""
    im = hl.canvas(32, 32)
    f(im, (0, 0, 31, 31), RD[1])
    for y in range(0, 32, 8):
        for x in range((y // 8) % 2 * 8, 32, 16):
            dot(im, x + 3, y + 3, RD[0])
            dot(im, x + 4, y + 4, RD[2])
            dot(im, x + 2, y + 4, RD[0])
            dot(im, x + 3, y + 5, RD[0])
    return im


def foyer_rope():
    """2x1: a red rope sagging between two brass posts on round feet."""
    im = hl.canvas(64, 32)
    for x in (6, 54):
        f(im, (x - 3, 26, x + 6, 29), GD[1])    # the foot
        f(im, (x - 3, 26, x + 6, 26), GD[2])
        f(im, (x, 8, x + 3, 25), GD[2])         # the post, lit on its left
        f(im, (x, 8, x, 25), GD[3])
        f(im, (x + 3, 8, x + 3, 25), GD[0])
        f(im, (x - 1, 5, x + 4, 8), GD[3])      # its knob
        f(im, (x + 4, 6, x + 4, 8), GD[1])
    for x in range(10, 54):                     # the rope
        sag = (x - 10) * (53 - x) // 160
        f(im, (x, 11 + sag, x, 13 + sag), RD[2])
        dot(im, x, 11 + sag, RD[3])
        dot(im, x, 13 + sag, RD[0])
    hl.outline(im)
    return im


# ---- the okonomiyaki house of Osaka (issue #472) ----------------------------------------
# The #371 section's helpers and TIMBER, sheet colours only, rectangles and single pixels, the sign's
# お好み焼 in PixelMplus12; the ink outline (hl.INK) on every piece but the wall tile.
def okonomi_wall():
    """1x1, the back wall: a timber beam, charred upright boards, a copper skirting. Tiles sideways."""
    im = hl.canvas(32, 32)
    W = TIMBER
    f(im, (0, 0, 31, 0), W[3])                  # the beam
    f(im, (0, 1, 31, 2), W[2])
    f(im, (0, 3, 31, 3), W[0])
    for x in range(0, 32, 4):                   # the boards, 4px wide, each lit on its left
        f(im, (x, 4, x, 27), ST[1])
        f(im, (x + 1, 4, x + 2, 27), ST[0])
        f(im, (x + 3, 4, x + 3, 27), NT[1])
    f(im, (0, 4, 31, 4), NT[1])                 # in the beam's shadow
    for x, y in ((1, 9), (6, 15), (10, 21), (13, 7), (17, 18), (22, 11), (25, 24), (29, 14)):
        dot(im, x, y, ST[1])                    # the char's grain
    f(im, (0, 28, 31, 28), OR[2])               # the copper skirting
    f(im, (0, 29, 31, 30), OR[1])
    f(im, (0, 31, 31, 31), OR[0])
    for x in range(3, 32, 8):
        dot(im, x, 29, OR[3])
    return im


def okonomi_sign():
    """2x1: the front's green board in a timber frame, お好み焼."""
    im = hl.canvas(64, 32)
    lit(im, 2, 4, 61, 27, TIMBER[2], TIMBER[4], TIMBER[0])      # the frame
    hl.scanlines(im, (4, 6, 59, 25), GN[1], GN[2])              # the board
    f(im, (4, 6, 59, 6), GN[0])                 # in the frame's shadow
    f(im, (4, 25, 59, 25), GN[3])
    hl.text(im, 9, 10, 'お好み焼', CR[3], GN[0])
    hl.outline(im)
    return im


def okonomi_hood():
    """3x1: the copper hood over the back range, widening downward, a steel duct up the middle."""
    im = hl.canvas(96, 32)
    lit(im, 42, 0, 53, 9, ST[3], ST[4], ST[2])  # the duct
    f(im, (42, 4, 53, 4), ST[2])
    for y in range(8, 27):                      # the canopy, a step out every few rows
        x0 = 30 - (y - 8) * 26 // 18
        f(im, (x0, y, 95 - x0, y), OR[2])
        dot(im, x0, y, OR[3])
        dot(im, 95 - x0, y, OR[1])
    f(im, (30, 8, 65, 8), OR[3])
    for y in range(20, 27):                     # its lower third, through one dithered row
        x0 = 30 - (y - 8) * 26 // 18
        for x in range(x0 + 1, 95 - x0):
            if y > 20 or (x + y) % 2:
                dot(im, x, y, OR[1])
    f(im, (4, 27, 91, 28), OR[0])               # the lip
    f(im, (4, 27, 91, 27), OR[1])
    f(im, (24, 23, 71, 24), NT[3])              # the filter slot
    f(im, (24, 24, 71, 24), NT[2])
    for x in range(26, 70, 6):
        dot(im, x, 23, NT[2])
    for x in range(26, 70, 8):                  # rivets
        dot(im, x, 11, OR[0])
        dot(im, x + 1, 10, OR[3])
    for x, y in ((18, 17), (19, 18), (60, 14), (75, 19), (37, 16), (84, 25)):
        dot(im, x, y, GN[3])                    # verdigris
    for x, y in ((19, 17), (61, 14), (76, 19)):
        dot(im, x, y, GN[4])
    hl.outline(im)
    return im


def okonomi_menu():
    """2x1: seven plaques hung from a timber rail, the fourth red: the front's."""
    im = hl.canvas(64, 32)
    W = TIMBER
    f(im, (1, 2, 62, 4), W[2])                  # the rail
    f(im, (1, 2, 62, 2), W[4])
    f(im, (1, 4, 62, 4), W[0])
    for i in range(7):
        x = 4 + 8 * i
        red = i == 3
        base, hi, lo = (RD[1], RD[2], RD[0]) if red else (CR[2], CR[3], CR[1])
        ink, seal = (CR[3], CR[3]) if red else (W[1], RD[1])
        dot(im, x + 3, 5, W[0])                 # its cord
        lit(im, x, 6, x + 6, 26, base, hi, lo)
        for y in (10, 14, 18):
            f(im, (x + 2, y, x + 4, y), ink)
        dot(im, x + 3, 23, seal)
    hl.outline(im)
    return im


def okonomi_range():
    """3x1: the back range: a steel bench with doors; on it a stockpot on its ring, a heap of shredded
    cabbage, a bowl of batter and a tray of eggs."""
    im = hl.canvas(96, 32)
    f(im, (1, 13, 94, 16), ST[4])               # the bench top
    f(im, (1, 13, 94, 13), ST[5])
    f(im, (1, 16, 94, 16), ST[3])
    f(im, (1, 17, 94, 30), ST[2])               # its front: three doors
    f(im, (1, 17, 94, 17), ST[1])
    for x0 in (3, 34, 65):
        lit(im, x0, 19, x0 + 28, 28, ST[2], ST[3], ST[1])
        f(im, (x0 + 12, 22, x0 + 16, 22), ST[5])
    f(im, (1, 29, 94, 30), ST[1])
    f(im, (5, 11, 26, 12), NT[2])               # the gas ring, a blue flame
    for x in range(7, 26, 3):
        dot(im, x, 11, BL[4])
    lit(im, 7, 1, 24, 10, ST[3], ST[4], ST[1])  # the stockpot
    f(im, (6, 1, 25, 2), ST[5])
    f(im, (6, 2, 25, 2), ST[4])
    hl.scanlines(im, (8, 4, 23, 9), ST[3], ST[2])
    f(im, (4, 4, 5, 5), ST[1])
    f(im, (26, 4, 27, 5), ST[1])
    for y in range(5, 13):                      # the cabbage, heaped
        w = min(y - 4, 4) * 3
        f(im, (42 - w, y, 42 + w, y), GN[3])
    for x, y in ((40, 6), (37, 8), (44, 8), (41, 9), (34, 10), (47, 10), (38, 11), (44, 11), (31, 12)):
        dot(im, x, y, GN[4])
    for x, y in ((42, 7), (36, 9), (46, 9), (40, 11), (49, 12), (35, 12)):
        dot(im, x, y, CR[3])
    lit(im, 57, 7, 70, 12, BL[2], BL[3], BL[1])   # the bowl of batter
    f(im, (58, 6, 69, 7), CR[2])
    f(im, (59, 6, 64, 6), CR[3])
    f(im, (75, 10, 92, 12), TIMBER[4])          # the tray of eggs
    f(im, (75, 12, 92, 12), TIMBER[2])
    for x in range(76, 91, 4):
        f(im, (x, 8, x + 2, 10), CR[3])
        dot(im, x + 2, 10, CR[2])
    hl.outline(im)
    return im


def okonomi_dresser():
    """2x1: a timber dresser, two shelves: plates and blue bowls above, sauce tins and beer bottles below."""
    im = hl.canvas(64, 32)
    W = TIMBER
    lit(im, 2, 0, 61, 30, W[2], W[4], W[0])     # the carcass
    f(im, (4, 2, 59, 12), W[0])                 # the two shelves' backs, each under its board
    f(im, (4, 16, 59, 26), W[0])
    for y in (13, 27):
        f(im, (4, y, 59, y + 1), W[3])
        f(im, (4, y, 59, y), W[5])
    for y in range(4, 13, 2):                   # stacked plates
        f(im, (7, y, 20, y), CR[3])
        f(im, (7, y + 1, 20, y + 1), CR[1])
    for x in (25, 41):                          # blue bowls, two stacks
        for y in (6, 10):
            f(im, (x, y, x + 12, y + 2), BL[2])
            f(im, (x, y, x + 12, y), BL[3])
            f(im, (x + 2, y + 2, x + 10, y + 2), BL[1])
    for x in (7, 14):                           # sauce tins
        lit(im, x, 20, x + 5, 26, RD[1], RD[2], RD[0])
        f(im, (x + 1, 22, x + 4, 23), CR[2])
    for x in range(26, 58, 8):                  # brown beer bottles, cream labels
        f(im, (x + 1, 17, x + 2, 19), W[1])
        f(im, (x, 20, x + 3, 26), W[1])
        dot(im, x, 20, W[3])
        f(im, (x, 22, x + 3, 24), CR[3])
    hl.outline(im)
    return im


def okonomi_counter(w):
    """The counter, w px wide, edge to edge: the three lengths start from this, so they join with no ink
    between them. The top on rows 8-17, its shadow on 18, boards on 19-26 (a seam every 8px), a copper kick
    rail on 27-29."""
    im = hl.canvas(w, 32)
    W = TIMBER
    f(im, (0, 8, w - 1, 17), W[4])
    f(im, (0, 8, w - 1, 8), W[5])
    f(im, (0, 17, w - 1, 17), W[3])
    for x in range(6, w - 8, 19):               # grain
        f(im, (x, 10 + x % 3, x + 5, 10 + x % 3), W[3])
        f(im, (x + 9, 14 - x % 2, x + 12, 14 - x % 2), W[3])
    f(im, (0, 18, w - 1, 18), W[1])
    f(im, (0, 19, w - 1, 26), W[2])
    for x in range(0, w, 8):
        f(im, (x + 7, 19, x + 7, 26), W[1])
        f(im, (x, 19, x, 26), W[3])
    f(im, (0, 27, w - 1, 27), OR[2])
    f(im, (0, 28, w - 1, 28), OR[1])
    f(im, (0, 29, w - 1, 29), OR[0])
    return im


def okonomi_sauce():
    """2x1: the counter, on it a sauce pot and brush, a mayonnaise bottle, two shaker tins, a menu card."""
    im = okonomi_counter(64)
    lit(im, 4, 6, 14, 14, ST[2], ST[3], ST[1])  # the sauce pot, its brush
    f(im, (5, 6, 13, 7), TIMBER[1])
    f(im, (10, 1, 11, 6), TIMBER[4])
    dot(im, 10, 1, TIMBER[5])
    lit(im, 18, 3, 22, 14, CR[3], CR[3], CR[2])   # the mayonnaise, a red cap
    f(im, (19, 0, 21, 2), RD[1])
    dot(im, 19, 0, RD[2])
    f(im, (18, 8, 22, 9), RD[2])
    lit(im, 26, 7, 30, 14, GN[2], GN[3], GN[1])   # the shakers: laver and bonito
    f(im, (26, 6, 30, 6), ST[4])
    lit(im, 33, 7, 37, 14, GD[2], GD[2], GD[1])
    f(im, (33, 6, 37, 6), ST[4])
    lit(im, 43, 2, 56, 13, CR[3], CR[3], CR[1])   # the standing menu card
    for y in (4, 7, 10):
        f(im, (45, y, 52, y), TIMBER[1])
    dot(im, 54, 11, RD[1])
    f(im, (44, 14, 55, 14), TIMBER[3])
    hl.outline(im)
    return im


def okonomi_teppan():
    """3x1: the counter, its top an iron plate in a timber rim: one okonomiyaki done (sauce, mayonnaise,
    laver), one cooking (batter, cabbage, pork), two steel turners."""
    im = okonomi_counter(96)
    f(im, (6, 10, 89, 16), ST[0])               # the plate, its sheen and glints
    f(im, (6, 10, 89, 10), ST[1])
    f(im, (6, 10, 6, 16), ST[1])
    for x, y in ((40, 12), (44, 15), (74, 13), (86, 12), (9, 14)):
        dot(im, x, y, ST[2])
    f(im, (13, 7, 35, 14), OR[1])               # done: the crust, sauce on top, a lattice of mayonnaise
    f(im, (14, 7, 34, 13), TIMBER[1])
    f(im, (13, 15, 35, 15), OR[0])
    for x in range(14, 35):
        for y in range(7, 14):
            if (x + y) % 5 == 0 or (x - y) % 5 == 0:
                dot(im, x, y, CR[3])
    for x, y in ((17, 9), (23, 12), (28, 8), (31, 11), (20, 11)):
        dot(im, x, y, GN[3])
    dot(im, 13, 7, hl.CLEAR)                    # its corners rounded
    dot(im, 35, 7, hl.CLEAR)
    f(im, (53, 9, 75, 14), CR[2])               # cooking: pale batter, cabbage, pork
    f(im, (53, 9, 75, 9), CR[3])
    f(im, (53, 15, 75, 15), GD[2])
    for x, y in ((56, 11), (61, 13), (66, 10), (71, 12), (58, 14), (73, 10)):
        dot(im, x, y, GN[4])
    for x, y in ((59, 10), (68, 12)):
        f(im, (x, y, x + 3, y), PK[2])
        dot(im, x, y, PK[3])
    for x, y in ((40, 8), (80, 9)):             # the turners, steel blades on timber handles
        f(im, (x, y + 3, x + 5, y + 5), ST[4])
        f(im, (x, y + 3, x + 5, y + 3), ST[5])
        f(im, (x + 2, y, x + 3, y + 2), TIMBER[1])
        f(im, (x + 2, y - 4, x + 3, y - 1), TIMBER[4])
    hl.outline(im)
    return im


def okonomi_till():
    """2x1: the counter, on it a pot of chopsticks, a stack of small plates and the till."""
    im = okonomi_counter(64)
    for x in (6, 8, 10, 12):                    # the chopsticks, in their pot
        f(im, (x, 1 + x % 3, x, 7), TIMBER[5] if x % 4 else TIMBER[3])
    lit(im, 5, 7, 13, 14, BL[2], BL[3], BL[1])
    f(im, (5, 10, 13, 10), BL[4])
    for y in range(8, 15, 2):                   # small plates
        f(im, (17, y, 30, y), CR[3])
        f(im, (18, y + 1, 29, y + 1), CR[1])
    lit(im, 36, 2, 59, 14, ST[2], ST[3], ST[1])   # the till: a dark window, cream keys
    glass(im, 39, 4, 49, 7)
    for kx in range(39, 56, 3):
        for ky in (10, 12):
            dot(im, kx, ky, CR[2])
    f(im, (52, 4, 56, 7), ST[4])
    dot(im, 52, 4, ST[5])
    hl.outline(im)
    return im


# ---- the shogi parlour of Shinsekai, Osaka (issue #473; tools/generate_houses.py SHOGI) ----
# The #371 section's helpers and TIMBER, sheet colours only, rectangles and single pixels, the frame's 王将 in
# PixelMplus12; the ink outline (hl.INK) on every piece but the wall tile. The front's timber: dark boards, pale
# kaya for the boards and the name tags. The two boards are one drawing, shogi_board, with a game on each.
def shogi_wall():
    """1x1, the back wall: a timber beam, sand plaster, a dark boarded wainscot, a post at its west edge so
    the posts stand a cell apart. Tiles sideways and fills its cell."""
    im = hl.canvas(32, 32)
    W = TIMBER
    f(im, (0, 0, 31, 0), W[2])                  # the beam
    f(im, (0, 1, 31, 2), W[1])
    f(im, (0, 3, 31, 3), W[0])
    f(im, (0, 4, 31, 17), CR[2])                # the plaster, in the beam's shadow at the top
    f(im, (0, 4, 31, 4), CR[1])
    for x, y in ((7, 8), (19, 6), (26, 12), (12, 14), (22, 16)):
        dot(im, x, y, CR[1])
    for x, y in ((10, 9), (24, 7), (16, 11), (5, 15)):
        dot(im, x, y, CR[3])
    f(im, (0, 18, 31, 18), W[3])                # the wainscot: a rail, boards with a seam every 8px, a foot
    f(im, (0, 19, 31, 30), W[1])
    for x in range(7, 32, 8):
        f(im, (x, 19, x, 30), W[0])
    f(im, (0, 31, 31, 31), W[0])
    f(im, (0, 4, 0, 31), W[3])                  # the post, lit on its west face
    f(im, (1, 4, 1, 31), W[2])
    f(im, (2, 4, 2, 31), W[1])
    return im


def shogi_nameboard():
    """3x1, hung on the wall: the club's ranking board, two rails of upright wooden name tags in a lit timber
    frame, every sixth tag's name in red, one peg on the lower rail empty."""
    im = hl.canvas(96, 32)
    W = TIMBER
    lit(im, 2, 2, 93, 29, W[2], W[4], W[0])     # the frame
    f(im, (4, 4, 91, 27), W[1])                 # the board
    f(im, (4, 4, 91, 4), W[0])
    n = 0
    for top in (6, 17):                         # the two rails of tags
        f(im, (5, top - 1, 90, top - 1), W[0])
        for i, x in enumerate(range(6, 87, 5)):
            if top == 17 and i == 13:           # the empty peg
                dot(im, x + 1, top, W[3])
                continue
            f(im, (x, top, x + 3, top + 8), W[5])
            f(im, (x, top, x + 3, top), CR[2])
            f(im, (x, top, x, top + 8), CR[2])
            ink = RD[1] if n % 6 == 5 else NT[2]
            f(im, (x + 2, top + 2, x + 2, top + 3), ink)
            f(im, (x + 1 + n % 2, top + 5, x + 2, top + 5), ink)
            if n % 3:
                dot(im, x + 2, top + 7, ink)
            n += 1
    hl.outline(im)
    return im


def shogi_frame():
    """2x1, hung on the wall: 王将 on paper in a wide mount, a dark frame, a red seal at the paper's foot."""
    im = hl.canvas(64, 32)
    W = TIMBER
    lit(im, 6, 3, 57, 28, W[1], W[3], W[0])     # the frame
    f(im, (8, 5, 55, 26), CR[2])                # the mount
    f(im, (17, 9, 46, 22), CR[3])               # the paper
    hl.text(im, 19, 10, '王将', NT[2])
    f(im, (43, 18, 45, 20), RD[1])              # the seal
    dot(im, 43, 18, RD[2])
    hl.outline(im)
    return im


# the two games, a row of the board from the far side (gote's) to the near: o a piece, p a promoted one
SHOGI_GAMES = {
    'a': ['ooooooooo', '.o.....o.', 'ooooooooo', '.........', '.........', '.........',
          'ooooooooo', '.o.....o.', 'ooooooooo'],
    'b': ['o......oo', '..o....oo', 'o.o...ooo', '...o.p...', '....o....', '..o..o...',
          'ooo......', 'oo....p..', 'oo......o'],
}


def shogi_board(game):
    """1x1: a thick kaya board on stub legs, its top face (a 9x9 grid) then its front edge, a piece stand at
    its lower left and upper right. `game` names the position in SHOGI_GAMES; in b each stand holds three."""
    def draw():
        im = hl.canvas(32, 32)
        W = TIMBER
        f(im, (1, 20, 4, 23), W[3])             # the stands
        f(im, (26, 4, 29, 7), W[3])
        f(im, (6, 4, 24, 22), W[5])             # the top face, ruled every 2px
        for k in range(6, 25, 2):
            f(im, (k, 4, k, 22), W[4])
            f(im, (6, k - 2, 24, k - 2), W[4])
        f(im, (6, 23, 24, 24), W[3])            # the front edge, its foot
        f(im, (6, 25, 24, 25), W[2])
        f(im, (7, 26, 9, 28), W[1])             # the legs
        f(im, (21, 26, 23, 28), W[1])
        for r, row in enumerate(SHOGI_GAMES[game]):
            for c, ch in enumerate(row):
                if ch != '.':
                    dot(im, 7 + 2 * c, 5 + 2 * r, CR[3] if ch == 'o' else RD[2])
        if game == 'b':
            for x, y in ((1, 21), (3, 21), (2, 23), (26, 5), (28, 5), (27, 7)):
                dot(im, x, y, CR[3])
        hl.outline(im)
        return im
    return draw


def shogi_desk():
    """1x1: the keeper's desk from the customers' side: on its top a steel cash tin, an iron teapot, two cups
    of green tea and the open ledger; a cream fee card on the boards under it."""
    im = hl.canvas(32, 32)
    W = TIMBER
    f(im, (2, 9, 29, 14), W[4])                 # the top
    f(im, (2, 9, 29, 9), W[5])
    f(im, (2, 14, 29, 14), W[3])
    f(im, (2, 15, 29, 29), W[2])                # the boards under it
    f(im, (2, 15, 29, 15), W[1])
    for x in range(7, 29, 6):
        f(im, (x, 16, x, 29), W[1])
    f(im, (2, 29, 29, 29), W[1])
    lit(im, 12, 18, 19, 25, CR[3], CR[3], CR[1])    # the fee card
    for y in (20, 22, 24):
        f(im, (14, y, 17, y), RD[1])
    lit(im, 3, 4, 9, 10, ST[3], ST[4], ST[1])   # the cash tin, its slot
    f(im, (5, 6, 7, 6), ST[0])
    f(im, (12, 5, 17, 10), NT[3])               # the teapot: an iron pot, a lid, a handle, a spout
    f(im, (12, 5, 12, 10), ST[1])
    f(im, (13, 4, 16, 4), ST[1])
    f(im, (14, 2, 15, 3), NT[3])
    f(im, (18, 7, 19, 7), NT[3])
    dot(im, 19, 6, NT[3])
    for x in (20, 24):                          # two cups of tea
        f(im, (x, 8, x + 2, 11), CR[3])
        f(im, (x, 8, x + 2, 8), GN[3])
        dot(im, x + 2, 11, CR[1])
    lit(im, 23, 11, 28, 13, CR[3], CR[3], CR[1])    # the ledger, open
    dot(im, 25, 12, ST[2])
    dot(im, 27, 12, ST[2])
    hl.outline(im)
    return im


def shogi_shelf():
    """1x1: a low open timber cabinet: folding boards stood on edge above, piece boxes stacked below, a chess
    clock on its top."""
    im = hl.canvas(32, 32)
    W = TIMBER
    lit(im, 2, 7, 29, 29, W[2], W[3], W[0])     # the cabinet
    f(im, (4, 9, 27, 17), W[0])                 # the upper shelf: folding boards on edge
    for x in range(5, 26, 4):
        f(im, (x, 10, x + 2, 17), W[5])
        f(im, (x + 2, 10, x + 2, 17), W[4])
        dot(im, x + 1, 13, W[3])                # the hinge
    f(im, (4, 18, 27, 19), W[4])                # the shelf
    f(im, (4, 19, 27, 19), W[3])
    f(im, (4, 20, 27, 27), W[0])                # the lower shelf: piece boxes, cream labels
    for x, y in ((5, 23), (13, 23), (20, 23), (8, 20), (16, 20)):
        f(im, (x, y, x + 6, y + 2), W[1])
        f(im, (x, y, x + 6, y), W[2])
        f(im, (x + 2, y + 1, x + 4, y + 1), CR[3])
    f(im, (5, 26, 26, 27), W[1])
    lit(im, 9, 2, 22, 6, ST[2], ST[3], ST[1])   # the clock: its case, two dials, two buttons
    f(im, (11, 3, 13, 5), CR[3])
    f(im, (18, 3, 20, 5), CR[3])
    dot(im, 12, 4, NT[2])
    dot(im, 19, 4, NT[2])
    f(im, (11, 1, 12, 1), ST[4])
    f(im, (19, 1, 20, 1), ST[4])
    hl.outline(im)
    return im


# ---- the Higashi Chaya teahouses of Kanazawa (issue #475): the house look, tools/house_look.py ----
# The earthen walls take the home kit's wall_frame (its beam colours go through SWAP), so they join the
# tokonoma and the shoji; everything else is ramp tones and TIMBER, none a SWAP key. Rectangles and pixels.
EARTH = {'bengara': (RD[1], OR[0], RD[0]),      # the face, its neighbouring tone, the shadow under beam and rail
         'gunjo': (BL[1], BL[2], BL[0])}
LACQUER = (ST[0], ST[1])                       # black lacquer, and its sheen


def chaya_wall(colour):
    def draw():
        im, d = canvas(1, 2)
        face, grain, lo = EARTH[colour]
        hl.scanlines(im, (0, 6, 31, 57), face, grain)
        px = im.load()
        for y in range(6, 58):                    # the trowel's marks, a few to a row
            for x in range(32):
                if (x * 5 + y * 3) % 23 == 0:
                    px[x, y] = grain if px[x, y] == face else face
        f(im, (0, 6, 31, 6), lo)
        f(im, (0, 19, 31, 19), lo)
        wall_frame(d)
        return im
    return draw


def chaya_byobu():
    """A four-panel gold screen standing in a zigzag: the panels' near edges come forward (lower),
    the far ones go back, the lit panels face the light."""
    im = hl.canvas(64, 64)
    joints = [(2, 10, 57), (17, 13, 54), (32, 10, 57), (47, 13, 54), (61, 10, 57)]   # x, top, bottom
    px = im.load()
    for p in range(4):
        (xa, ta, ba), (xb, tb, bb) = joints[p], joints[p + 1]
        face, leaf = (GD[2], GD[1]) if p % 2 == 0 else (GD[1], GD[0])
        for x in range(xa, xb + 1):
            t = round(ta + (tb - ta) * (x - xa) / (xb - xa))
            b = round(ba + (bb - ba) * (x - xa) / (xb - xa))
            f(im, (x, t, x, b), LACQUER[0])
            f(im, (x, t + 2, x, b - 2), face)
            for y in range(t + 2, b - 1):         # the squares of gold leaf
                if (y - t) % 7 == 1 or (x - xa) % 7 == 4:
                    if (x + y) % 2:
                        px[x, y] = leaf
            px[x, t] = LACQUER[1] if p % 2 == 0 else LACQUER[0]
        f(im, (xa, ta, xa, ba), LACQUER[1] if p % 2 == 0 else LACQUER[0])
    f(im, (61, 10, 61, 57), LACQUER[0])
    gold = lambda x, y: px[x, y] in (GD[2], GD[1], GD[0])
    paint = lambda x, y, c: gold(x, y) and px.__setitem__((x, y), c)
    # the red sun, high on the third panel
    for y in range(-4, 5):
        for x in range(-4, 5):
            if x * x + y * y <= 18:
                paint(40 + x, 21 + y, RD[2] if x + y > 2 else RD[3])
    # a pine bough across the first two panels: the branch, then the needles in clumps
    for x in range(5, 30):
        y = 44 - (x - 5) // 3 + (1 if x > 20 else 0)
        paint(x, y, TIMBER[2]); paint(x, y + 1, TIMBER[1])
    for cx, cy in ((9, 39), (17, 35), (25, 34), (14, 44), (28, 39)):
        for y in range(-2, 3):
            for x in range(-4, 5):
                if abs(x) + abs(y) * 2 <= 5:
                    paint(cx + x, cy + y, GN[3] if y < 0 else GN[2])
        paint(cx - 1, cy - 2, GN[4])
    for x in (4, 59):                             # its feet
        f(im, (x, 58, x + 1, 59), LACQUER[0])
    hl.outline(im)
    return im


def chaya_shelf():
    """The tea shelf (tana): lacquer caddies on top, tea bowls, the whisk and ladle, the water jar."""
    im = hl.canvas(32, 64)
    f(im, (4, 14, 27, 57), TIMBER[1])             # the back, in shadow
    for x in (3, 27):                             # the posts
        f(im, (x, 10, x + 1, 59), TIMBER[3]); f(im, (x, 10, x, 59), TIMBER[4])
    for y in (12, 30, 45, 57):                    # the boards
        f(im, (2, y, 29, y + 1), TIMBER[3]); f(im, (2, y, 29, y), TIMBER[5])
    # on top: two caddies, black lacquer with a gold line
    for x in (7, 17):
        f(im, (x, 6, x + 6, 11), LACQUER[0]); f(im, (x + 1, 6, x + 5, 6), LACQUER[1])
        f(im, (x, 8, x + 6, 8), GD[2])
    # the upper shelf: two tea bowls
    for x in (6, 16):
        f(im, (x, 24, x + 7, 29), CR[1]); f(im, (x, 24, x + 7, 24), CR[2]); f(im, (x + 7, 25, x + 7, 29), CR[0])
        f(im, (x + 1, 26, x + 5, 27), GN[3])
    f(im, (25, 22, 25, 29), GD[1])                # a chashaku leaning on the post
    # the middle shelf: the whisk, and the ladle on its rest
    f(im, (7, 39, 11, 44), GD[2]); f(im, (8, 36, 10, 38), GD[1]); f(im, (7, 44, 11, 44), GD[1])
    for x in (7, 9, 11):
        dot(im, x, 40, GD[1])
    f(im, (14, 41, 25, 41), GD[2]); f(im, (14, 42, 25, 42), GD[1])
    f(im, (14, 38, 17, 41), GD[1]); f(im, (14, 38, 17, 38), GD[2])
    # at its foot: the water jar, glazed blue
    f(im, (9, 48, 22, 56), BL[2]); f(im, (9, 48, 22, 48), BL[3]); f(im, (9, 49, 9, 56), BL[3])
    f(im, (22, 49, 22, 56), BL[1]); f(im, (8, 47, 23, 47), LACQUER[0])
    f(im, (12, 51, 13, 54), BL[3])
    hl.outline(im)
    return im


def chaya_ro():
    """The hearth cut into the tatami: a lacquer frame, ash, glowing charcoal, the iron kettle on it."""
    im = hl.canvas(32, 32)
    f(im, (2, 14, 29, 29), LACQUER[0])
    f(im, (2, 14, 29, 14), LACQUER[1]); f(im, (2, 14, 2, 29), LACQUER[1])
    f(im, (5, 17, 26, 27), ST[4])                 # the ash, raked
    f(im, (5, 17, 26, 17), ST[3])
    for y in (20, 23, 26):
        for x in range(6, 26, 2):
            dot(im, x, y, ST[3])
    for x0, y0 in ((6, 23), (21, 23)):            # charcoal, glowing
        f(im, (x0, y0, x0 + 3, y0 + 2), ST[0]); f(im, (x0 + 1, y0, x0 + 2, y0), RD[2]); dot(im, x0 + 3, y0 + 1, OR[2])
    # the iron kettle, round-bellied, sitting in the coals
    rows = ((12, 19), (10, 21), (9, 22), (8, 23), (8, 23), (8, 23), (8, 23), (9, 22), (10, 21), (11, 20), (12, 19))
    for i, (x0, x1) in enumerate(rows):
        f(im, (x0, 9 + i, x1, 9 + i), ST[1] if i > 6 else ST[2])
    f(im, (10, 11, 12, 13), ST[3]); dot(im, 13, 11, ST[3])   # light on its shoulder
    for x in range(9, 23, 3):                     # the cast pattern round its belly
        dot(im, x, 15, ST[1])
    f(im, (13, 7, 18, 8), ST[1]); f(im, (15, 5, 16, 6), ST[2])   # the lid and its knob
    f(im, (6, 11, 7, 13), ST[2]); f(im, (24, 11, 25, 13), ST[2])   # the lugs
    f(im, (11, 20, 20, 20), RD[1])                # the glow under it
    for x, y in ((21, 4), (22, 2), (21, 1)):      # a wisp of steam
        dot(im, x, y, ST[5])
    hl.outline(im)
    return im


# ---- Shinsekai's gyoza izakaya (issue #471) ----
# The house look again, as the crab shop's: ramp tones, the Izakaya's timber and the ink, rectangles, pixel
# access and 1-bit PixelMplus12 (the strips' 餃子 炒飯 麦酒 枝豆, the noren's 餃子). Both counter lengths start
# from one drawing, gyoza_counter, so they join edge to edge.
GYOZA = ['..bgbgb..',
         '.bpbpbpb.',
         'ppppppppp',
         'pppppppps',
         '.sssssss.']
GYOZA_S = ['.bgbg.',          # the same dumpling at a plate's or a pan's size
           'pppppp',
           '.ssss.']


def _gyoza(rows=GYOZA):
    return hl.pixmap(rows, {'b': _T('orange', 2), 'g': _T('gold', 1), 'p': _T('cream', 3), 's': _T('cream', 2)})


def gyoza_wall():
    """The front's ground floor under its plaster storey: a beam, pink-cream plaster, a rail, dark boards.
    Tiles sideways and fills its cell."""
    im = hl.canvas(32, 32)
    W = TIMBER
    for y, c in ((0, W[4]), (1, W[3]), (2, W[3]), (3, W[0])):
        f(im, (0, y, 31, y), c)
    f(im, (0, 4, 31, 12), PK[3])
    f(im, (0, 4, 31, 4), CR[2])
    f(im, (0, 12, 31, 12), CR[2])
    for x, y in ((5, 7), (13, 9), (22, 6), (27, 10), (18, 11)):
        dot(im, x, y, CR[2])
    f(im, (0, 13, 31, 13), W[4])
    f(im, (0, 14, 31, 14), W[2])
    f(im, (0, 15, 31, 31), W[1])
    for x in range(0, 32, 8):
        f(im, (x, 15, x, 30), W[2])
        f(im, (x + 7, 15, x + 7, 30), W[0])
    f(im, (0, 31, 31, 31), W[0])
    return im


def gyoza_menu():
    """3x1, hung on the wall: four paper strips of the menu on a rail between two red lanterns."""
    im = hl.canvas(96, 32)
    W = TIMBER
    f(im, (8, 1, 87, 2), W[2])                  # the rail
    f(im, (8, 1, 87, 1), W[4])
    for i, (s, ink) in enumerate((('餃子', RD[1]), ('炒飯', NT[2]), ('麦酒', NT[2]), ('枝豆', NT[2]))):
        x = 11 + 20 * i
        f(im, (x, 3, x + 13, 30), CR[3])
        f(im, (x + 13, 3, x + 13, 30), CR[2])
        f(im, (x, 30, x + 13, 30), CR[2])
        f(im, (x, 3, x + 12, 3), CR[1])          # in the rail's shadow
        hl.text(im, x + 1, 5, s, ink, vertical=True)
    omiyage_lantern(im, 0)
    omiyage_lantern(im, 88)
    hl.outline(im)
    return im


def chaya_table():
    """A low lacquer table, black with a vermilion edge: two bowls of matcha, a plate of sweets."""
    im = hl.canvas(64, 32)
    f(im, (3, 8, 60, 18), LACQUER[0])
    f(im, (3, 8, 60, 8), LACQUER[1]); f(im, (3, 9, 3, 18), LACQUER[1])
    for x in range(8, 56, 9):                     # the sheen across the top
        dot(im, x, 10, LACQUER[1]); dot(im, x + 1, 10, LACQUER[1])
    f(im, (3, 19, 60, 20), RD[2]); f(im, (3, 21, 60, 21), RD[1])
    for x in (6, 54):                             # the legs
        f(im, (x, 22, x + 3, 27), LACQUER[0]); f(im, (x, 22, x, 27), LACQUER[1])
    for x in (9, 45):                             # the tea bowls, matcha in them
        f(im, (x, 9, x + 8, 15), CR[1]); f(im, (x + 8, 10, x + 8, 15), CR[0]); f(im, (x, 15, x + 8, 15), CR[0])
        f(im, (x + 1, 10, x + 7, 11), GN[4]); f(im, (x + 2, 12, x + 6, 12), GN[3])
    f(im, (25, 11, 38, 15), CR[3]); f(im, (25, 15, 38, 15), CR[2])   # the plate of sweets
    for x, c in ((27, PK[2]), (31, CR[2]), (35, GN[4])):
        f(im, (x, 10, x + 2, 13), c); dot(im, x, 10, PK[3] if c == PK[2] else CR[3])
    hl.outline(im)
    return im


def gyoza_noren():
    """2x1, hung on the wall: the way to the kitchen under a blue 餃子 noren."""
    im = hl.canvas(64, 32)
    hl.scanlines(im, (6, 2, 57, 31), _T('night', 2), _T('night', 3))          # the way through to the back
    W = TIMBER
    f(im, (4, 0, 59, 1), W[2]); f(im, (4, 0, 59, 0), W[4])
    f(im, (4, 2, 5, 31), W[3]); f(im, (4, 2, 4, 31), W[4])
    f(im, (58, 2, 59, 31), W[1]); f(im, (59, 2, 59, 31), W[0])
    f(im, (2, 4, 61, 5), _T('gold', 1)); f(im, (2, 4, 61, 4), _T('gold', 2))   # the pole
    f(im, (2, 6, 61, 6), _T('night', 1))
    for x in (5, 19, 33, 47):
        hl.shade(im, (x, 6, x + 12, 23), hl.material('blue', 1))
        f(im, (x + 12, 6, x + 12, 23), _T('blue', 0))
        f(im, (x, 6, x + 12, 6), _T('blue', 2))
    hl.text(im, 20, 9, '餃', _T('cream', 3), _T('blue', 0))
    hl.text(im, 34, 9, '子', _T('cream', 3), _T('blue', 0))
    hl.stamp(im, _gyoza(), 6, 13)
    hl.stamp(im, _gyoza(), 48, 13)
    hl.outline(im)
    return im


def chaya_shamisen():
    """A shamisen upright on its stand: pegs and neck above, the skin-covered body and the plectrum below."""
    im = hl.canvas(32, 64)
    f(im, (15, 4, 16, 44), TIMBER[2]); f(im, (15, 4, 15, 44), TIMBER[4])   # the neck
    f(im, (14, 3, 17, 13), TIMBER[1]); f(im, (14, 3, 17, 3), TIMBER[3])    # the head (tenjin)
    for y, side in ((5, -1), (8, 1), (11, -1)):   # the three pegs, ivory
        x = 11 if side < 0 else 18
        f(im, (x, y, x + 2, y), CR[3]); f(im, (x, y + 1, x + 2, y + 1), CR[1])
    f(im, (16, 14, 16, 41), CR[2])                # the strings catch the light
    # the body: a rounded square of wood, cat-skin drum on its face
    f(im, (8, 38, 23, 53), TIMBER[2])
    f(im, (9, 39, 22, 52), CR[3]); f(im, (9, 47, 22, 52), CR[2]); f(im, (22, 39, 22, 52), CR[2])
    f(im, (8, 38, 23, 38), TIMBER[4])
    f(im, (14, 49, 17, 50), TIMBER[1])            # the bridge
    # the plectrum, leaning against the body
    f(im, (21, 46, 25, 47), CR[2]); f(im, (23, 48, 24, 54), CR[1])
    f(im, (21, 46, 25, 46), CR[3])
    # the stand
    f(im, (6, 54, 25, 55), TIMBER[3]); f(im, (6, 54, 25, 54), TIMBER[5])
    f(im, (7, 56, 9, 59), TIMBER[2]); f(im, (22, 56, 24, 59), TIMBER[2])
    f(im, (15, 54, 16, 56), TIMBER[1])
    hl.outline(im)
    return im


def _pan(im, x, y):
    """A round iron pan seen from the front, 22x9, its handle off the left: (x, y) its top left."""
    hl.fill(im, (x + 2, y, x + 19, y + 8), _T('night', 2))
    hl.fill(im, (x, y + 2, x + 21, y + 6), _T('night', 2))
    hl.fill(im, (x + 3, y + 1, x + 18, y + 6), _T('steel', 0))
    hl.fill(im, (x + 1, y + 3, x + 20, y + 5), _T('steel', 0))
    hl.fill(im, (x + 3, y + 1, x + 18, y + 1), _T('steel', 1))
    hl.fill(im, (x + 3, y + 8, x + 18, y + 8), _T('night', 1))


def gyoza_grill():
    """2x1: the small gyoza grill: a steel range, a pan of gyoza frying open on the left and one under its
    lid on the right, blue flames under them, steam over the lid."""
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 10, 62, 13), _T('steel', 4)); hl.fill(im, (1, 10, 62, 10), _T('steel', 5))
    hl.fill(im, (1, 13, 62, 13), _T('steel', 3))
    hl.shade(im, (1, 14, 62, 30), hl.material('steel', 2))
    hl.fill(im, (1, 14, 62, 14), _T('steel', 1))
    hl.fill(im, (62, 14, 62, 30), _T('steel', 1))
    hl.fill(im, (6, 18, 57, 25), _T('night', 3)); hl.fill(im, (6, 18, 57, 18), _T('night', 2))   # the oven door
    hl.fill(im, (8, 20, 55, 20), _T('steel', 4))
    for x in (14, 46):                                              # the knobs
        hl.fill(im, (x, 27, x + 3, 29), _T('steel', 5)); hl.fill(im, (x + 3, 28, x + 3, 29), _T('steel', 3))
    for x0 in (8, 38):                                              # the flames, under each pan
        for x in range(x0, x0 + 18, 2):
            dot(im, x, 13, _T('blue', 4) if x % 4 else _T('blue', 3))
    _pan(im, 5, 4)
    s = _gyoza(GYOZA_S)
    for x, y in ((8, 4), (14, 4), (20, 4), (8, 7), (14, 7), (20, 7)):
        hl.stamp(im, s, x - 1, y)
    _pan(im, 36, 4)
    hl.fill(im, (39, 3, 54, 6), TIMBER[3]); hl.fill(im, (39, 3, 54, 3), TIMBER[4])   # the lid
    hl.fill(im, (37, 6, 56, 7), TIMBER[2]); hl.fill(im, (37, 7, 56, 7), TIMBER[1])
    hl.fill(im, (45, 2, 48, 2), TIMBER[0])
    for x, y in ((41, 2), (42, 1), (51, 2), (52, 1)):              # steam off the lid
        dot(im, x, y, _T('steel', 5) if y == 2 else _T('cream', 3))
    hl.outline(im)
    return im


def gyoza_shelf():
    """3x1: the back shelf: beer bottles and sake flasks on the top board, plates and bowls below, and a
    stack of bamboo steamers on its right third."""
    im = hl.canvas(96, 32)
    W = TIMBER
    f(im, (1, 1, 94, 30), W[0])                  # the back
    for x0 in (1, 91):                           # the uprights
        f(im, (x0, 1, x0 + 3, 30), W[3]); f(im, (x0, 1, x0, 30), W[5]); f(im, (x0 + 3, 1, x0 + 3, 30), W[1])
    f(im, (1, 1, 94, 2), W[4]); f(im, (1, 1, 94, 1), W[5])          # the top
    for y in (14, 27):                          # the boards
        f(im, (5, y, 90, y + 2), W[4]); f(im, (5, y, 90, y), W[5]); f(im, (5, y + 2, 90, y + 2), W[2])
        f(im, (5, y + 3, 90, y + 3), W[1])
    f(im, (1, 29, 94, 30), W[2])
    for i, x in enumerate(range(7, 60, 6)):     # bottles and flasks, on the top board
        if i % 3 == 2:
            f(im, (x + 1, 6, x + 2, 7), CR[3])
            f(im, (x, 8, x + 3, 13), CR[3]); f(im, (x + 3, 8, x + 3, 13), CR[2])
            f(im, (x, 10, x + 3, 10), BL[2])
        else:
            f(im, (x + 1, 4, x + 2, 7), OR[0])
            f(im, (x, 8, x + 3, 13), OR[0]); f(im, (x, 8, x, 13), W[3])
            f(im, (x, 10, x + 3, 11), CR[2])
    for x in (7, 23, 39):                       # plates stacked, and a bowl on each
        for y in (25, 23, 21):
            f(im, (x, y, x + 10, y + 1), CR[3]); f(im, (x, y + 1, x + 10, y + 1), CR[2])
        f(im, (x + 2, 18, x + 8, 20), RD[1]); f(im, (x + 3, 18, x + 7, 18), RD[2])
    f(im, (55, 22, 62, 26), BL[2]); f(im, (55, 22, 62, 22), BL[3]); f(im, (56, 26, 61, 26), BL[1])   # a bowl
    for y in (8, 14, 20):                       # the steamers, on the right third, over both boards
        f(im, (67, y, 86, y + 5), GD[2])
        f(im, (67, y + 1, 86, y + 1), GD[1]); f(im, (67, y + 5, 86, y + 5), GD[1])
        f(im, (86, y, 86, y + 5), GD[0])
    f(im, (69, 5, 84, 7), GD[1]); f(im, (69, 5, 84, 5), GD[2]); f(im, (75, 3, 78, 4), GD[0])   # the lid
    f(im, (67, 26, 86, 26), GD[0])
    hl.outline(im)
    return im


def gyoza_counter(w):
    """The counter, `w` wide, drawn edge to edge so lengths join: a timber top, its shadow, a boarded
    front with a seam every 8px (on x % 8 == 4, so no seam is an end column), a foot. What stands on it is
    the caller's, within x 3..w-4."""
    im = hl.canvas(w, 32)
    W = TIMBER
    f(im, (0, 8, w - 1, 17), W[4])
    f(im, (0, 8, w - 1, 8), W[5])
    f(im, (0, 17, w - 1, 17), W[3])
    for x in range(6, w - 8, 13):
        f(im, (x, 11 + x % 3, x + 4, 11 + x % 3), W[3])
    f(im, (0, 18, w - 1, 18), W[1])
    f(im, (0, 19, w - 1, 28), W[2])
    f(im, (0, 19, w - 1, 19), W[3])
    for x in range(4, w, 8):
        f(im, (x, 20, x, 28), W[1])
        f(im, (x + 1, 20, x + 1, 28), W[3])
    f(im, (0, 29, w - 1, 30), W[0])
    return im


def gyoza_counter_a():
    """2x1: the counter's end: a tray of soy, vinegar and chili oil, a pot of chopsticks, dipping saucers."""
    im = gyoza_counter(64)
    f(im, (6, 9, 27, 11), TIMBER[1]); f(im, (6, 9, 27, 9), TIMBER[2])          # the tray
    f(im, (9, 1, 12, 2), RD[1])                                                # soy, its red cap
    f(im, (8, 3, 13, 9), NT[2]); f(im, (8, 3, 8, 9), NT[4])
    f(im, (16, 2, 17, 3), CR[1])                                               # vinegar
    f(im, (15, 4, 18, 9), CR[3]); f(im, (18, 4, 18, 9), CR[2])
    f(im, (21, 5, 26, 9), RD[1]); f(im, (21, 5, 26, 5), RD[2]); f(im, (22, 4, 25, 4), CR[2])   # chili oil
    f(im, (33, 5, 40, 12), BL[2]); f(im, (33, 5, 33, 12), BL[3]); f(im, (40, 5, 40, 12), BL[1])   # the pot
    for x in (34, 36, 38):
        f(im, (x, 0, x, 4), TIMBER[5] if x % 4 else TIMBER[3])
    for y in (12, 10, 8):                                                      # the saucers
        f(im, (45, y, 56, y + 1), CR[3]); f(im, (45, y + 1, 56, y + 1), CR[2])
    f(im, (47, 8, 54, 8), BL[2])
    hl.outline(im)
    return im


def _plate(im, x):
    """A white plate with a blue rim, five browned gyoza in a row on it: 28 wide from x."""
    f(im, (x, 11, x + 27, 13), CR[3]); f(im, (x + 1, 14, x + 26, 14), CR[2])
    f(im, (x, 11, x + 27, 11), BL[2])
    s = _gyoza(GYOZA_S)
    for i in range(5):
        hl.stamp(im, s, x + 1 + 5 * i, 9)


def _mug(im, x):
    """A mug of beer, its handle on the right: 9 wide from x."""
    f(im, (x, 3, x + 6, 12), GD[2]); f(im, (x + 1, 4, x + 1, 11), CR[2])
    f(im, (x + 6, 3, x + 6, 12), GD[1])
    f(im, (x, 1, x + 6, 3), CR[3]); f(im, (x + 1, 0, x + 5, 0), CR[3])
    f(im, (x + 7, 5, x + 8, 5), ST[5]); f(im, (x + 8, 5, x + 8, 10), ST[5]); f(im, (x + 7, 10, x + 8, 10), ST[5])


def gyoza_counter_b():
    """3x1: the counter, on it two plates of gyoza, two mugs of beer and a dipping saucer."""
    im = gyoza_counter(96)
    _plate(im, 4)
    _mug(im, 33)
    f(im, (43, 11, 49, 12), CR[3]); f(im, (44, 10, 48, 10), NT[3]); f(im, (43, 12, 49, 12), CR[2])   # a saucer of soy
    _mug(im, 51)
    _plate(im, 62)
    hl.outline(im)
    return im


# ---- Kanazawa's whisky bar (issue #477; tools/generate_houses.py WHISKY) ----------------
# The #371 section's helpers and TIMBER, sheet colours only, rectangles and single pixels, lit from the upper
# left; the ink outline on every piece but the wall tile. Dark timber, oxblood leather and brass, the bottles in
# amber, gold, orange, green and brown glass; the mirror is the night ramp (the pack's dark glass), the bulb cream.
WHISKY_GLASS = (GD[1], GD[2], OR[2], GN[3], OR[0])      # amber, gold, orange, green, brown
WHISKY_LIGHT = {GD[1]: GD[2], GD[2]: CR[2], OR[2]: OR[3], GN[3]: GN[4], OR[0]: OR[1]}    # the light down a bottle's side


def whisky_wall():
    """1x2, the back wall: a timber beam, dark green plaster in its shadow, a brass rail, a timber wainscot
    with a seam every 8px, the skirting. Tiles sideways and fills its cells."""
    im = hl.canvas(32, 64)
    W = TIMBER
    f(im, (0, 0, 31, 3), W[1])                  # the beam
    f(im, (0, 0, 31, 0), W[2])
    f(im, (0, 3, 31, 3), W[0])
    hl.scanlines(im, (0, 5, 31, 37), GN[0], GN[1])  # the plaster
    f(im, (0, 4, 31, 4), NT[2])                 # in the beam's shadow
    for x, y in ((6, 10), (21, 16), (12, 24), (27, 30), (3, 34)):
        dot(im, x, y, GN[2])
    f(im, (0, 38, 31, 38), GD[1])               # the brass rail
    f(im, (0, 39, 31, 39), GD[0])
    f(im, (0, 40, 31, 60), W[2])                # the wainscot
    f(im, (0, 40, 31, 40), W[3])
    for x in range(7, 32, 8):
        f(im, (x, 41, x, 60), W[1])
    f(im, (0, 61, 31, 61), W[1])                # the skirting
    f(im, (0, 62, 31, 63), W[0])
    return im


def whisky_bottle(im, x, y, c, tall):
    """A whisky bottle standing on y (its foot on y - 1), 4 wide: a body, a neck, a dark cap, a cream label."""
    f(im, (x, y - tall + 4, x + 3, y - 1), c)
    f(im, (x + 1, y - tall + 1, x + 2, y - tall + 3), c)
    f(im, (x + 1, y - tall, x + 2, y - tall), hl.INK)       # the cap
    f(im, (x, y - tall + 4, x, y - 2), WHISKY_LIGHT.get(c, c))     # light down its left side
    f(im, (x + 1, y - 5, x + 3, y - 4), CR[2])              # the label


def whisky_backbar():
    """6x2: the back-bar. Upper cell: a dark timber frame of three bays, a dark mirror in each with two shelves
    of whisky bottles; lower cell: the worktop with decanters, upturned tumblers and an ice bucket, cupboards
    with brass knobs under it, a kick board."""
    im = hl.canvas(192, 64)
    W = TIMBER
    lit(im, 1, 1, 190, 62, W[1], W[2], W[0])    # the frame
    f(im, (1, 1, 190, 2), W[2])
    f(im, (1, 1, 190, 1), W[3])
    for b in range(3):
        x0 = 4 + b * 62
        x1 = x0 + 59
        f(im, (x0, 4, x1, 29), NT[3])           # the mirror
        for i in range(10):                     # its glare, slanted
            dot(im, x0 + 44 + i, 13 - i, NT[4])
            dot(im, x0 + 45 + i, 13 - i, NT[4])
        for shelf, y in enumerate((16, 28)):    # bottles stand on each board
            for n in range(9):
                x = x0 + 2 + n * 6 + shelf % 2 * 2
                if x + 3 > x1 - 1:
                    continue
                k = (n * 3 + shelf * 2 + b) % 5
                whisky_bottle(im, x, y, WHISKY_GLASS[k], 9 + (n + shelf + b) % 3)
            f(im, (x0, y, x1, y), W[4])
            f(im, (x0, y + 1, x1, y + 1), W[2])
    for x in (63, 125):                         # the posts between the bays
        f(im, (x, 3, x + 2, 30), W[2])
        f(im, (x, 3, x, 30), W[3])
    f(im, (2, 30, 189, 31), W[1])
    # the worktop and what stands on it
    f(im, (2, 38, 189, 40), W[4])
    f(im, (2, 38, 189, 38), W[5])
    f(im, (2, 41, 189, 41), W[0])
    f(im, (2, 32, 189, 37), W[0])               # the back of the worktop, in shadow
    for x in (14, 90, 150):                     # decanters, cut glass with whisky in them
        f(im, (x, 31, x + 1, 33), ST[4])
        f(im, (x - 2, 34, x + 3, 37), GD[1])
        f(im, (x - 2, 34, x - 2, 37), GD[2])
        f(im, (x - 2, 34, x + 3, 34), ST[5])
    for x in (30, 35, 40, 106, 111, 166, 171):  # tumblers, upturned
        f(im, (x, 34, x + 3, 37), ST[4])
        f(im, (x, 34, x, 37), ST[5])
        f(im, (x, 37, x + 3, 37), ST[3])
    f(im, (54, 32, 61, 37), ST[3])              # the ice bucket, ice in it
    f(im, (54, 32, 54, 37), ST[4])
    f(im, (55, 32, 60, 32), ST[5])
    f(im, (54, 34, 61, 34), ST[2])
    # the cupboards
    f(im, (2, 42, 189, 58), W[1])
    for b in range(6):
        x0 = 4 + b * 31
        lit(im, x0, 43, x0 + 28, 57, W[2], W[3], W[0])
        f(im, (x0 + 3, 46, x0 + 25, 54), W[1])
        dot(im, x0 + (24 if b % 2 == 0 else 4), 50, GD[2])     # the knobs meet in the middle of a pair
    f(im, (2, 59, 189, 61), W[0])               # the kick board
    f(im, (2, 59, 189, 59), W[1])
    hl.outline(im)
    return im


def whisky_counter():
    """6x1: the counter from the customers' side, the till: a top of dark timber, a panelled front, a brass foot
    rail; on it a bottle and two glasses of whisky on coasters, an ice bucket and tongs, a dish of nuts and a
    small brass till at the east end."""
    im = hl.canvas(192, 32)
    W = TIMBER
    f(im, (1, 8, 190, 17), W[3])                # the top, and its grain
    f(im, (1, 8, 190, 8), W[4])
    f(im, (1, 17, 190, 17), W[2])
    for x in range(8, 180, 21):
        f(im, (x, 10 + x % 3, x + 6, 10 + x % 3), W[2])
        f(im, (x + 10, 14 - x % 2, x + 13, 14 - x % 2), W[2])
    f(im, (1, 18, 190, 18), W[0])               # its shadow
    f(im, (1, 19, 190, 26), W[1])               # the panelled front
    for x in range(1, 190, 16):
        lit(im, x + 2, 20, x + 13, 25, W[1], W[2], W[0])
    f(im, (1, 27, 190, 27), GD[2])              # the brass foot rail
    f(im, (1, 28, 190, 28), GD[1])
    f(im, (1, 29, 190, 29), GD[0])
    whisky_bottle(im, 22, 13, GD[1], 12)        # a bottle, two glasses on coasters
    for x in (34, 74):
        f(im, (x - 1, 12, x + 5, 13), CR[1])
        f(im, (x, 7, x + 3, 11), ST[4])
        f(im, (x, 9, x + 3, 11), GD[2])
        f(im, (x, 7, x, 11), ST[5])
    f(im, (110, 5, 118, 12), ST[3])             # the ice bucket, the tongs beside it
    f(im, (110, 5, 110, 12), ST[4])
    f(im, (111, 5, 117, 6), ST[5])
    f(im, (110, 8, 118, 8), ST[2])
    f(im, (121, 11, 128, 11), ST[4])
    f(im, (121, 12, 127, 12), ST[2])
    f(im, (138, 10, 148, 12), CR[3])            # a dish of nuts
    f(im, (138, 12, 148, 12), CR[1])
    for x in range(140, 147, 2):
        dot(im, x, 9, OR[2])
        dot(im, x + 1, 10, OR[1])
    lit(im, 164, 2, 184, 13, GD[2], GD[2], GD[0])   # the till: brass, its keys, a dark window
    f(im, (167, 4, 181, 6), NT[3])
    f(im, (169, 5, 174, 5), CR[2])
    for x in range(167, 182, 3):
        dot(im, x, 9, CR[3])
        dot(im, x, 11, GD[1])
    hl.outline(im)
    return im


def whisky_stool():
    """1x1: the karaoke bar's stool (K_STOOL) in oxblood leather and brass."""
    im = hl.canvas(32, 32)
    art = hl.pixmap(K_STOOL, {'h': RD[2], 'p': RD[1], 'l': RD[0], 'g': GD[2], 'd': GD[1], 's': GD[0]})
    f(im, (10, 28, 21, 28), NT[2])              # its shadow on the boards
    hl.stamp(im, art, 8, 11)
    hl.outline(im)
    return im


def whisky_cask():
    """1x1: a cask stood on end: its head seen from above in stepped rows, a bung in it; staves, three hoops."""
    im = hl.canvas(32, 32)
    W = TIMBER
    rows = ((5, 10, 21), (6, 7, 24), (7, 5, 26), (8, 4, 27), (9, 4, 27), (10, 5, 26), (11, 7, 24), (12, 10, 21))
    for y, x0, x1 in rows:                      # the head, the hoop round it
        f(im, (x0, y, x1, y), W[4])
        dot(im, x0, y, ST[3])
        dot(im, x1, y, ST[2])
    f(im, (10, 5, 21, 5), ST[4])
    f(im, (10, 12, 21, 12), ST[2])
    for y in (7, 9, 11):                        # the boards of the head
        f(im, (8, y, 23, y), W[3])
    f(im, (17, 8, 19, 9), W[0])                 # the bung
    dot(im, 17, 8, W[2])
    for y in range(13, 29):                     # the staves, bellied in the middle
        w = 1 if 16 <= y <= 25 else 0
        x0, x1 = 4 - w, 27 + w
        f(im, (x0, y, x1, y), W[2])
        for x in range(x0 + 4, x1, 5):
            dot(im, x, y, W[1])
        f(im, (x0, y, x0 + 1, y), W[3])
        f(im, (x1 - 1, y, x1, y), W[0])
    for y in (14, 20, 26):                      # three steel hoops
        f(im, (3, y, 28, y + 1), ST[2])
        f(im, (3, y, 28, y), ST[3])
        dot(im, 4, y, ST[4])
    hl.outline(im)
    return im


def whisky_lamp():
    """1x2, hung (on Tops): a cord down the middle, a brass cap, a brass shade widening, a dim bulb under it."""
    im = hl.canvas(32, 64)
    f(im, (15, 1, 16, 37), NT[2])               # the cord
    f(im, (15, 1, 15, 37), ST[1])
    f(im, (13, 38, 18, 39), GD[1])              # the cap
    f(im, (13, 38, 18, 38), GD[2])
    for y in range(40, 50):                     # the shade, lit on its left
        w = 3 + (y - 40)
        x0, x1 = 15 - w // 2 - 1, 16 + w // 2 + 1
        f(im, (x0, y, x1, y), GD[1])
        f(im, (x0, y, x0 + 1, y), GD[2])
        f(im, (x1 - 1, y, x1, y), GD[0])
    f(im, (7, 49, 24, 49), GD[0])               # its rim
    f(im, (13, 50, 18, 52), CR[2])              # the bulb, dim
    f(im, (14, 50, 15, 50), CR[3])
    hl.outline(im)
    return im



# ---- Shinsekai's retro arcade (issue #470): the house look, tools/house_look.py ----
# Drawn as the karaoke bar is, at half size, in the K_* tones and the sheet colours the front
# (generate_osaka_art.retro_arcade) is drawn in; none of them a SWAP key, nothing lit yellow.
A_PINK, A_PINK_MID, A_PINK_DK = hl.rgb('ff9b92'), hl.rgb('bb6479'), hl.rgb('83374f')
A_MINT_HI, A_MINT, A_MINT_MID, A_MINT_LO, A_MINT_DK = (hl.rgb(c) for c in 'b1dfdc 93c297 6c8e7f 508582 395050'.split())
A_BLUE, A_BLUE_MID, A_BLUE_DK = hl.rgb('7db9fa'), hl.rgb('425faa'), hl.rgb('314b8e')
A_RED_HI, A_RED, A_RED_LO = hl.rgb('e78d7b'), hl.rgb('d16b56'), hl.rgb('aa4d31')
A_VIOLET = hl.rgb('5c527d')
A_TONES = {'pink': (A_PINK, A_PINK_MID, A_PINK_DK), 'blue': (A_BLUE, A_BLUE_MID, A_BLUE_DK),
           'mint': (A_MINT, A_MINT_MID, A_MINT_DK)}        # light, mid, dark: the front's three cabinets
A_HEART = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...']
A_BOT = ['#.....#', '##...##', '#######', '#.###.#', '#######', '.#####.', '.#...#.']
A_PLUSH = ['..ppp..', '.ppppp.', 'pkpppkp', 'ppppppp', 'pphhhpp', '.ppppp.', '..p.p..']
A_INVADER = ['.#...#.', '..###..', '.#####.', '##.#.##', '#######', '#.#.#.#']


def arcade_floor(which):
    def build():
        im = hl.canvas(32, 32)
        hl.fill(im, (0, 0, 31, 31), K_P0 if which == 'a' else K_N2)
        px = im.load()
        if which == 'a':                                   # a squiggle, a triangle, a dot
            for x, y in ((4, 6), (5, 5), (6, 6), (7, 5)):
                px[x, y] = A_PINK
            for x, y in ((21, 20), (20, 21), (21, 21), (22, 21)):
                px[x, y] = A_MINT
            px[26, 7] = px[27, 7] = A_BLUE
            px[9, 25] = A_BLUE
        else:
            for x, y in ((22, 4), (23, 5), (24, 4), (25, 5)):
                px[x, y] = A_MINT
            for x, y in ((7, 17), (6, 18), (7, 18), (8, 18)):
                px[x, y] = A_PINK
            px[17, 27] = px[18, 27] = A_BLUE
            px[28, 22] = A_PINK
        return im
    return build


def arcade_mat():
    im = hl.canvas(32, 32)
    hl.scanlines(im, (4, 8, 27, 24), K_P2, K_P1)
    hl.bevel(im, (4, 8, 27, 24), (K_P2, K_P3, K_P0, K_P0))
    hl.bevel(im, (6, 10, 25, 22), (A_PINK_MID, A_PINK_MID, A_PINK_DK, A_PINK_DK))
    hl.outline(im)
    return im


def arcade_ground(w):
    """The arcade's back wall, `w` px wide and 64 high: a steel cornice, a pink neon tube,
    the front's band of chevrons, violet cladding in panels 16 wide, a pink rail, a dark
    wainscot, the skirting."""
    im = hl.canvas(w, 64)
    hl.fill(im, (0, 0, w - 1, 0), K_S1)
    hl.fill(im, (0, 1, w - 1, 1), K_S0)
    hl.fill(im, (0, 2, w - 1, 2), K_N2)
    hl.fill(im, (0, 3, w - 1, 3), A_PINK)
    hl.fill(im, (0, 4, w - 1, 4), A_PINK_DK)
    px = im.load()
    for x in range(1, w, 4):
        px[x, 3] = K_NEON_HI
    hl.fill(im, (0, 5, w - 1, 11), K_P1)
    for x0 in range(0, w, 8):
        col = A_MINT if (x0 // 8) % 2 else A_PINK
        for k in range(4):
            px[x0 + k, 9 - k] = col
            if x0 + 6 - k < w:
                px[x0 + 6 - k, 9 - k] = col
    for x0 in range(0, w, 16):
        hl.fill(im, (x0, 12, x0 + 15, 43), A_VIOLET)
        hl.fill(im, (x0, 12, x0, 43), K_P3)
        hl.fill(im, (x0 + 15, 12, x0 + 15, 43), K_P1)
        for y in range(19, 43, 8):
            hl.fill(im, (x0 + 1, y, x0 + 14, y), K_P2)
    hl.fill(im, (0, 44, w - 1, 44), A_PINK_MID)
    hl.fill(im, (0, 45, w - 1, 45), A_PINK_DK)
    hl.fill(im, (0, 46, w - 1, 60), K_P0)
    for x0 in range(0, w, 16):
        hl.fill(im, (x0 + 15, 46, x0 + 15, 60), K_P1)
        hl.fill(im, (x0 + 2, 52, x0 + 13, 52), K_P1)
    hl.fill(im, (0, 61, w - 1, 61), K_S0)
    hl.fill(im, (0, 62, w - 1, 62), K_N2)
    hl.fill(im, (0, 63, w - 1, 63), K_N1)
    return im


def arcade_wall():
    return arcade_ground(32)


def arcade_wall_sign():
    im = arcade_ground(96)
    hl.fill(im, (6, 7, 89, 29), hl.INK)
    hl.fill(im, (7, 8, 88, 28), K_S2)
    hl.bevel(im, (7, 8, 88, 28), (K_S2, K_S3, K_S1, K_S0))
    hl.scanlines(im, (9, 10, 86, 26), K_N2, K_S0)
    px = im.load()
    for x in range(10, 87, 4):                                 # the bulbs, unlit
        px[x, 9] = px[x, 27] = K_GOLD
    w, _ = hl.text_size('GAME')
    hl.text(im, 48 - w // 2, 13, 'GAME', A_PINK, A_PINK_DK)
    hl.stamp(im, hl.pixmap(A_HEART, {'#': A_PINK}), 16, 15)
    hl.stamp(im, hl.pixmap(A_BOT, {'#': A_BLUE}), 73, 14)
    px[75, 17] = px[77, 17] = K_N2
    return im


def plush(im, x, y, c, belly):
    hl.stamp(im, hl.pixmap(A_PLUSH, {'p': c, 'k': hl.INK, 'h': belly}), x, y)


def arcade_wall_prizes():
    im = arcade_ground(64)
    hl.fill(im, (3, 7, 60, 60), K_S0)
    hl.fill(im, (5, 9, 58, 58), K_N3)
    px = im.load()
    for i in range(6):
        px[48 + i, 22 - i] = K_GLARE
        px[10 + i, 50 - i] = K_GLARE
    colours = [A_PINK, A_MINT, A_BLUE, K_GOLD, K_CREAM]
    for shelf, y in enumerate((24, 41, 58)):
        hl.fill(im, (5, y - 1, 58, y - 1), K_S3)
        hl.fill(im, (5, y, 58, y), K_S2)
        for n in range(6):
            x = 7 + n * 9 + (shelf % 2) * 2
            c = colours[(n + shelf * 2) % 5]
            if (n + shelf) % 3 == 2:                            # a boxed figure
                hl.fill(im, (x, y - 11, x + 6, y - 2), c)
                hl.fill(im, (x + 1, y - 9, x + 5, y - 4), K_CREAM if c != K_CREAM else K_S4)
                hl.fill(im, (x + 6, y - 11, x + 6, y - 2), K_S0)
            else:
                plush(im, x, y - 8, c, K_CREAM if c != K_CREAM else K_GOLD)
    return im


def arcade_counter():
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 8, 62, 13), K_S3)
    hl.fill(im, (1, 8, 62, 8), K_S4)
    hl.fill(im, (1, 13, 62, 13), K_S1)
    hl.shade(im, (1, 14, 62, 28), (A_VIOLET, K_P3, K_P1, K_P0))
    for x0 in (4, 33):
        glass(im, x0, 16, x0 + 26, 24)
        for i, c in enumerate((A_PINK, A_MINT, K_GOLD, A_BLUE)):
            hl.fill(im, (x0 + 3 + i * 6, 21, x0 + 6 + i * 6, 24), c)
    hl.fill(im, (1, 29, 62, 30), K_S0)
    # the bear
    hl.fill(im, (6, 1, 8, 3), K_CREAM); hl.fill(im, (14, 1, 16, 3), K_CREAM)
    hl.fill(im, (7, 2, 15, 7), K_CREAM)
    hl.fill(im, (15, 2, 15, 7), K_S4)
    im.putpixel((9, 4), hl.INK); im.putpixel((13, 4), hl.INK)
    hl.fill(im, (10, 6, 12, 6), A_PINK_DK)
    # the roll of tickets
    hl.fill(im, (26, 3, 33, 7), A_PINK)
    hl.fill(im, (26, 7, 33, 7), A_PINK_DK)
    hl.fill(im, (29, 4, 30, 5), A_PINK_DK)
    hl.fill(im, (34, 6, 40, 7), A_PINK)
    # the capsule jar
    hl.fill(im, (47, 1, 56, 1), K_S1)
    glass(im, 46, 2, 57, 7)
    for x, c in ((47, A_PINK), (50, A_MINT), (53, A_BLUE), (49, K_GOLD)):
        hl.fill(im, (x, 5 if x != 49 else 3, x + 1, 6 if x != 49 else 4), c)
    hl.outline(im)
    return im


def arcade_cabinet(tone):
    light, mid, dark = A_TONES[tone]
    def build():
        im = hl.canvas(32, 64)
        hl.fill(im, (6, 6, 25, 13), mid)                       # the marquee head
        hl.fill(im, (6, 6, 25, 6), light)
        hl.fill(im, (6, 13, 25, 13), dark)
        hl.fill(im, (12, 8, 19, 11), K_CREAM)
        hl.fill(im, (13, 9, 18, 10), dark)
        hl.fill(im, (6, 14, 25, 33), K_S0)                     # the screen and its surround
        hl.fill(im, (9, 16, 22, 30), K_N2)
        px = im.load()
        if tone == 'pink':                                     # an invader
            hl.stamp(im, hl.pixmap(A_INVADER, {'#': light}), 12, 18)
            hl.fill(im, (15, 28, 16, 29), K_CREAM)
            px[15, 25] = light
        elif tone == 'blue':                                   # a maze and dots
            for y in (17, 23, 29):
                hl.fill(im, (10, y, 21, y), light)
            hl.fill(im, (10, 17, 10, 29), light); hl.fill(im, (21, 17, 21, 29), light)
            hl.fill(im, (15, 17, 15, 22), light)
            for x in range(12, 21, 2):
                px[x, 20] = px[x, 26] = K_CREAM
            hl.fill(im, (12, 25, 13, 27), K_GOLD)
        else:                                                  # falling blocks
            for x, y, w in ((10, 27, 4), (14, 25, 4), (16, 27, 6), (10, 29, 12), (17, 18, 3)):
                hl.fill(im, (x, y, x + w - 1, y + 1), light if (x + y) % 3 else K_CREAM)
        px[20, 17] = px[19, 18] = K_GLARE
        hl.fill(im, (4, 34, 27, 39), K_S3)                     # the control panel
        hl.fill(im, (4, 34, 27, 34), K_S4)
        hl.fill(im, (4, 39, 27, 39), K_S1)
        hl.fill(im, (10, 34, 10, 36), K_S1)
        hl.fill(im, (9, 32, 11, 33), A_RED)
        px[9, 32] = A_RED_HI
        hl.fill(im, (17, 36, 18, 37), K_GOLD)
        hl.fill(im, (21, 36, 22, 37), A_MINT)
        hl.fill(im, (6, 40, 25, 59), K_S0)                     # the lower body
        hl.fill(im, (23, 40, 25, 59), K_N2)
        hl.fill(im, (7, 40, 22, 40), K_S1)
        hl.fill(im, (11, 45, 19, 53), K_S1)                    # the coin door
        hl.fill(im, (12, 46, 18, 52), K_S2)
        hl.fill(im, (14, 48, 14, 50), A_RED)
        hl.fill(im, (16, 48, 16, 50), K_GOLD)
        hl.fill(im, (6, 60, 9, 61), K_N2)
        hl.fill(im, (22, 60, 25, 61), K_N2)
        hl.outline(im)
        return im
    return build


def arcade_crane(tone):
    light, mid, dark = A_TONES[tone]
    def build():
        im = hl.canvas(32, 64)
        hl.fill(im, (4, 4, 27, 9), mid)                        # the cap
        hl.fill(im, (4, 4, 27, 4), light)
        hl.fill(im, (4, 9, 27, 9), dark)
        hl.fill(im, (10, 6, 21, 7), K_CREAM)
        hl.fill(im, (4, 10, 4, 37), K_S4)                      # the posts
        hl.fill(im, (27, 10, 27, 37), K_S2)
        glass(im, 5, 10, 26, 37)
        hl.fill(im, (5, 11, 26, 11), K_S3)                     # the rail
        hl.fill(im, (15, 12, 16, 19), K_S4)                    # the claw
        hl.fill(im, (13, 20, 18, 21), K_S4)
        hl.fill(im, (12, 22, 12, 24), K_S4); hl.fill(im, (19, 22, 19, 24), K_S4)
        for i, (x, y) in enumerate(((6, 33), (10, 31), (14, 33), (18, 30), (22, 33), (8, 28), (16, 27))):
            c = (A_PINK, K_GOLD, A_MINT, A_BLUE, K_CREAM, light, A_PINK)[i]
            hl.fill(im, (x, y, x + 3, y + 3), c)
            hl.fill(im, (x + 3, y + 1, x + 3, y + 3), K_S0)
        hl.fill(im, (4, 38, 27, 43), K_S3)                     # the control deck
        hl.fill(im, (4, 38, 27, 38), K_S4)
        hl.fill(im, (9, 39, 9, 41), K_S1)
        hl.fill(im, (8, 38, 10, 39), A_RED)
        hl.fill(im, (19, 40, 21, 41), K_GOLD)
        hl.shade(im, (4, 44, 27, 59), (mid, light, dark, dark))   # the base
        hl.fill(im, (8, 48, 15, 55), K_N3)                     # the prize chute
        hl.fill(im, (8, 48, 15, 48), K_S0)
        hl.fill(im, (20, 49, 23, 52), K_S0)
        hl.outline(im)
        return im
    return build


def arcade_table():
    im = hl.canvas(32, 32)
    hl.fill(im, (3, 6, 28, 17), K_S0)                          # the top
    hl.fill(im, (3, 6, 28, 6), K_S1)
    hl.fill(im, (6, 8, 25, 15), K_N2)                          # the game under the glass
    for x in range(8, 24, 4):
        hl.fill(im, (x, 9, x + 2, 10), A_MINT)
        im.putpixel((x + 1, 11), A_MINT_LO)
    hl.fill(im, (15, 12, 15, 13), A_PINK)
    hl.fill(im, (14, 14, 16, 14), K_CREAM)
    for i in range(4):
        im.putpixel((20 + i, 15 - i), K_GLARE)
    hl.fill(im, (3, 18, 28, 20), K_S3)                         # the control strip
    hl.fill(im, (3, 18, 28, 18), K_S4)
    hl.fill(im, (5, 17, 6, 18), A_RED); hl.fill(im, (25, 17, 26, 18), A_RED)
    hl.scanlines(im, (4, 21, 27, 27), K_WOOD, K_WOOD_LO)      # the body
    hl.fill(im, (5, 28, 8, 29), K_N2); hl.fill(im, (23, 28, 26, 29), K_N2)
    hl.outline(im)
    return im


def arcade_stool():
    im = hl.canvas(32, 32)
    art = hl.pixmap(K_STOOL, {'h': A_RED_HI, 'p': A_RED, 'l': A_RED_LO, 's': K_S3, 'd': K_S2, 'g': K_S4})
    hl.fill(im, (10, 28, 21, 28), K_P0)
    hl.stamp(im, art, 8, 11)
    hl.outline(im)
    return im


# ---- the Nakamise stalls of Asakusa (issue #479; tools/generate_houses.py NAKAMISE) ----
# The crab shop's look: house_look.RAMPS tones and the ink only, rectangles and single pixels, lit from the upper
# left, the ink outline on every piece that stands. The street's vermilion and cream, timber in the gold ramp. The
# door alone is the street's: it stands in a wall of shrine-walls tiles, so its beam and sill are shrine-walls_6_1's.
SW_BEAM = [hl.rgb(c) for c in '080d16 3c3f79 86624f 1f1f3b 4b6396'.split()]    # shrine-walls_6_1's rows 0-4
SW_SILL = [hl.rgb(c) for c in '86624f 86624f 080d16'.split()]                  # and its rows 29-31
SW_TIMBER, SW_LINE = hl.rgb('86624f'), hl.rgb('1f1f3b')
LUCKY_CAT = ['w.....w.',
             'ww...ww.',
             'wwwwwwwp',
             'wkwwwkwp',
             'wwwnwwwp',
             'rrgrrrr.',
             'wwwwwww.',
             'sssssss.']
DARUMA = ['.rrrr.',
          'rccccr',
          'rkcccr',          # one eye painted in, the other still blank
          'rccccr',
          'rrrrrr',
          'rgrrgr',
          '.rrrr.']
FOLDING_FAN = ['...###...',
               '.#######.',
               '#########',
               '.#######.',
               '...#h#...',
               '....h....']
FOX_MASK = ['r.....r',
            'rr...rr',
            'ccccccc',
            'ckcccck',
            '.ccrcc.',
            '..ccc..']
PINWHEEL = ['aa..b',
            '.a.bb',
            '..y..',
            'dd.c.',
            'd..cc']


def nakamise_door():
    """1x1: the doorway in a hall's street wall, between shrine-walls_4_1 and _7_1: their beam and sill run
    through it, a timber jamb each side, the opening dark behind three indigo noren panels, a stone threshold.
    Fills its cell (no outline: it is a piece of the wall)."""
    im = hl.canvas(32, 32)
    for y, c in enumerate(SW_BEAM):
        f(im, (0, y, 31, y), c)
    for y, c in zip((29, 30, 31), SW_SILL):
        f(im, (0, y, 31, y), c)
    hl.scanlines(im, (3, 5, 28, 26), NT[0], NT[2])     # the opening
    f(im, (3, 27, 28, 27), ST[3])                       # the threshold
    f(im, (3, 28, 28, 28), ST[2])
    for x0, x1, line in ((0, 2, 2), (29, 31, 29)):      # the jambs
        f(im, (x0, 5, x1, 28), SW_TIMBER)
        f(im, (line, 5, line, 28), SW_LINE)
    for x in (3, 12, 21):                               # the noren: three panels, a pixel apart
        f(im, (x, 5, x + 7, 16), BL[1])
        f(im, (x + 7, 5, x + 7, 16), BL[0])
        f(im, (x, 5, x + 7, 5), BL[2])
    hl.stamp(im, hl.pixmap(['.##.', '####', '####', '.##.'], {'#': CR[3]}), 14, 9)    # a roundel on the middle one
    return im


def nakamise_floor():
    """1x1: stone flags, two courses of 16px slabs, the lower half a slab along. Tiles both ways."""
    im = hl.canvas(32, 32)
    px = im.load()
    for y in range(32):
        off = 8 if y >= 16 else 0
        for x in range(32):
            lx, ly = (x - off) % 16, y % 16
            px[x, y] = ST[3] if lx == 15 or ly == 15 else ST[5] if lx == 0 or ly == 0 else ST[4]
    return im


def nakamise_wall():
    """1x1, solid: a vermilion beam, cream plaster, a vermilion post at the seam, a timber wainscot. Tiles sideways."""
    im = hl.canvas(32, 32)
    for y, c in enumerate((RD[2], RD[1], RD[1], RD[0])):
        f(im, (0, y, 31, y), c)
    f(im, (0, 4, 31, 23), CR[3])
    f(im, (0, 4, 31, 4), CR[2])                         # in the beam's shadow
    f(im, (0, 24, 31, 24), GD[2])                       # the rail, the wainscot
    hl.scanlines(im, (0, 25, 31, 31), GD[1], GD[0])
    f(im, (0, 0, 0, 31), RD[2])                         # the post
    f(im, (1, 0, 1, 31), RD[1])
    f(im, (2, 0, 2, 31), RD[0])
    return im


def nakamise_lantern(im, x):
    """A round red paper lantern, unlit, 8 wide, with black bands top and bottom, hung from the frame."""
    f(im, (x + 3, 2, x + 4, 4), hl.INK)
    f(im, (x + 1, 5, x + 6, 6), hl.INK)
    f(im, (x + 1, 7, x + 6, 20), RD[2])
    f(im, (x, 9, x + 7, 18), RD[2])
    f(im, (x + 1, 8, x + 2, 18), RD[3])
    f(im, (x + 6, 8, x + 7, 18), RD[1])
    for y in (11, 15):
        f(im, (x, y, x + 7, y), RD[1])
    f(im, (x + 1, 21, x + 6, 22), hl.INK)


def nakamise_sign():
    """3x1, on the wall: 仲見世 in ink on a cream board in a red frame, a red paper lantern at each end."""
    im = hl.canvas(96, 32)
    f(im, (10, 5, 85, 24), RD[1])                       # the frame
    f(im, (10, 5, 85, 5), RD[2])
    f(im, (10, 5, 10, 24), RD[2])
    f(im, (85, 5, 85, 24), RD[0])
    f(im, (10, 24, 85, 24), RD[0])
    f(im, (12, 7, 83, 22), CR[3])                       # the board
    f(im, (12, 7, 83, 7), CR[2])
    f(im, (83, 8, 83, 22), CR[2])
    w, h = hl.text_size('仲見世')
    hl.text(im, 48 - w // 2, 15 - h // 2, '仲見世', hl.INK)
    nakamise_lantern(im, 1)
    nakamise_lantern(im, 87)
    hl.outline(im)
    return im


def nakamise_stall(im):
    """The timber stall the two stalls share: uprights, a red-and-white striped valance, a dark back."""
    f(im, (3, 7, 60, 29), GD[0])                        # the back
    for x0 in (1, 59):                                  # the uprights
        f(im, (x0, 1, x0 + 3, 30), GD[1])
        f(im, (x0, 1, x0, 30), GD[2])
        f(im, (x0 + 3, 1, x0 + 3, 30), GD[0])
    for x in range(1, 63):                              # the valance, scalloped at its foot
        c = RD[2] if (x // 6) % 2 == 0 else CR[3]
        f(im, (x, 1, x, 5 + (1 if x % 6 in (2, 3) else 0)), c)
    f(im, (1, 1, 62, 1), RD[3])


def nakamise_stall_fans():
    """2x1: a stepped timber stall: open folding fans and a fox mask above, pinwheels on sticks below."""
    im = hl.canvas(64, 32)
    nakamise_stall(im)
    for y in (18, 28):                                  # two shelves
        f(im, (4, y, 58, y + 1), GD[2])
        f(im, (4, y, 58, y), GD[3])
    for x, c in ((6, GD[2]), (17, BL[3]), (28, RD[2])):
        hl.stamp(im, hl.pixmap(FOLDING_FAN, {'#': c, 'h': GD[0]}), x, 11)
        f(im, (x + 3, 11, x + 5, 11), CR[3])            # the paper lit along its top
    hl.stamp(im, hl.pixmap(FOX_MASK, {'r': RD[2], 'c': CR[3], 'k': hl.INK}), 44, 10)
    colours = ((RD[2], CR[3]), (BL[3], GD[3]), (GN[4], PK[2]), (GD[2], RD[2]), (PK[2], BL[4]))
    for i, (a, b) in enumerate(colours):
        x = 6 + i * 10
        f(im, (x + 2, 25, x + 2, 27), GD[1])            # the stick
        hl.stamp(im, hl.pixmap(PINWHEEL, {'a': a, 'b': b, 'c': a, 'd': b, 'y': GD[3]}), x, 20)
    hl.outline(im)
    return im


def nakamise_stall_cats():
    """2x1: three steps under a red cloth: lucky cats with a paw up on the upper two, daruma on the lowest."""
    im = hl.canvas(64, 32)
    cat = hl.pixmap(LUCKY_CAT, {'w': CR[3], 'k': hl.INK, 'n': PK[2], 'r': RD[2], 'g': GD[3], 'p': CR[3], 's': CR[1]})
    daruma = hl.pixmap(DARUMA, {'r': RD[2], 'c': CR[3], 'k': hl.INK, 'g': GD[2]})
    steps = ((12, 10, 53, (13, 28, 43)), (20, 5, 58, (8, 20, 32, 44)), (28, 2, 61, ()))
    for i, (y, x0, x1, cats) in enumerate(steps):
        f(im, (x0, y, x1, y + 3 - (i == 2)), RD[1])     # the step, under its cloth
        f(im, (x0, y, x1, y), RD[3])
        f(im, (x0, y + 1, x0, y + 3 - (i == 2)), RD[2])
        f(im, (x1, y + 1, x1, y + 3 - (i == 2)), RD[0])
        for x in cats:
            hl.stamp(im, cat, x, y - 8)
    edge = hl.pixmap(DARUMA, {'r': hl.INK, 'c': hl.INK, 'k': hl.INK, 'g': hl.INK})
    for x in (8, 21, 34, 47):                           # the daruma stand on the lowest, edged in ink
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            hl.stamp(im, edge, x + dx, 21 + dy)
        hl.stamp(im, daruma, x, 21)
    hl.outline(im)
    return im


def nakamise_counter():
    """2x1, the till: a timber counter; on it an iron ningyo-yaki mould with a row of little cakes, a paper
    bag, an old till."""
    im = hl.canvas(64, 32)
    f(im, (1, 8, 62, 13), GD[2])                        # the counter, as the crab shop's
    f(im, (1, 8, 62, 8), GD[3])
    f(im, (1, 13, 62, 13), GD[1])
    hl.scanlines(im, (2, 14, 61, 30), GD[1], GD[0])
    f(im, (2, 14, 61, 14), GD[0])
    for x in range(9, 61, 10):
        f(im, (x, 15, x, 30), GD[0])
    lit(im, 3, 3, 25, 10, ST[1], ST[2], ST[0])          # the mould, and the cakes in it
    for x in (5, 10, 15, 20):
        f(im, (x, 5, x + 3, 7), GD[1])
        f(im, (x, 5, x + 2, 5), GD[2])
    f(im, (28, 1, 35, 10), CR[2])                       # a paper bag, folded over
    f(im, (28, 1, 35, 2), CR[3])
    f(im, (28, 1, 28, 10), CR[3])
    f(im, (30, 5, 33, 5), RD[1])
    lit(im, 41, 1, 58, 10, ST[2], ST[3], ST[1])         # the old till
    f(im, (43, 3, 49, 5), NT[3])
    dot(im, 44, 4, CR[3])
    dot(im, 46, 4, CR[3])
    for x in (52, 55):
        for y in (3, 5, 7):
            dot(im, x, y, ST[5])
    f(im, (43, 7, 49, 8), ST[3])
    hl.outline(im)
    return im


def nakamise_senbei():
    """1x1: two glass jars of round rice crackers on a low timber stand, a price card on its front."""
    im = hl.canvas(32, 32)
    for x0 in (3, 17):
        f(im, (x0 + 1, 4, x0 + 10, 5), RD[1])          # the lid
        f(im, (x0 + 1, 4, x0 + 10, 4), RD[2])
        f(im, (x0 + 2, 6, x0 + 9, 6), ST[4])            # the neck
        f(im, (x0, 7, x0 + 11, 20), ST[5])              # the glass
        for y in range(9, 20, 3):                       # the crackers, stacked
            f(im, (x0 + 2, y, x0 + 9, y + 1), GD[2])
            f(im, (x0 + 2, y + 1, x0 + 9, y + 1), GD[1])
            dot(im, x0 + 4 + y % 4, y, GD[0])
        f(im, (x0 + 1, 8, x0 + 1, 18), BL[5])           # the glare
        f(im, (x0 + 11, 7, x0 + 11, 20), ST[3])
    f(im, (1, 21, 30, 22), GD[3])                       # the stand
    f(im, (1, 23, 30, 26), GD[1])
    f(im, (2, 27, 4, 29), GD[0])
    f(im, (27, 27, 29, 29), GD[0])
    f(im, (12, 22, 19, 27), CR[3])                      # the price card
    f(im, (19, 22, 19, 27), CR[1])
    f(im, (13, 24, 17, 24), RD[0])
    hl.outline(im)
    return im


# ---- Zuihoden's worship room, Sendai (issue #515; tools/generate_houses.py ZUIHODEN) ----
# The house look: ramp tones, TIMBER and the ink, rectangles and single pixels, lit from the upper left. Black
# lacquer is always two tones in alternate rows (ST[0] and NT[3]) with an ST[1] sheen, gold is GD[0..2] with
# CR[2] / CR[3] glints, the glass glare NT[4]. The three wall pieces share their courses (zui_courses), so they join.
BRACKETS = (RD[2], GN[4], BL[3], CR[2])
BRACKET_HI = {RD[2]: RD[3], GN[4]: CR[2], BL[3]: BL[4], CR[2]: CR[3]}


def zui_lacquer(im, box):
    hl.scanlines(im, box, ST[0], NT[3])


def zui_courses(im):
    """The courses every wall piece shares: a gilt beam, the band of painted brackets, a gilt rail, the plinth."""
    w = im.width
    f(im, (0, 0, w - 1, 0), GD[2])              # the beam
    f(im, (0, 1, w - 1, 2), GD[1])
    f(im, (0, 3, w - 1, 3), GD[0])
    f(im, (0, 4, w - 1, 11), NT[2])             # the brackets, painted
    for i, x in enumerate(range(0, w, 4)):
        c = BRACKETS[i % 4]
        f(im, (x, 6, x + 2, 10), c)
        f(im, (x, 6, x + 2, 6), BRACKET_HI[c])
    f(im, (0, 12, w - 1, 12), GD[2])            # the rail
    f(im, (0, 13, w - 1, 13), GD[0])
    f(im, (0, 58, w - 1, 58), GD[0])            # the plinth
    f(im, (0, 59, w - 1, 63), NT[2])
    f(im, (0, 63, w - 1, 63), NT[1])


def kuyo(im, cx, cy):
    """The Date nine-star crest: a 3x3 gold disc ringed by eight 2x2 dots, 11px across."""
    f(im, (cx - 1, cy - 1, cx + 1, cy + 1), GD[2])
    f(im, (cx, cy, cx + 1, cy + 1), GD[1])
    dot(im, cx - 1, cy - 1, CR[2])
    for dx, dy in ((-5, -1), (4, -1), (-1, -5), (-1, 4), (-4, -4), (3, -4), (-4, 3), (3, 3)):
        f(im, (cx + dx, cy + dy, cx + dx + 1, cy + dy + 1), GD[2])
        dot(im, cx + dx + 1, cy + dy + 1, GD[1])


def zui_boards(im, x0, x1):
    """Lacquer boards 8px wide between the courses: seam, sheen, gilt nail heads, a gilt strap."""
    zui_lacquer(im, (x0, 14, x1, 57))
    for x in range(x0, x1 + 1):
        if x % 8 == 7:
            f(im, (x, 14, x, 57), NT[2])
        elif x % 8 == 1:
            f(im, (x, 15, x, 35), ST[1])
    for x in range(x0, x1 + 1):
        if x % 8 == 3:
            dot(im, x, 17, GD[2])
            dot(im, x, 54, GD[2])
    f(im, (x0, 36, x1, 36), GD[2])
    f(im, (x0, 37, x1, 37), GD[0])


def zuihoden_wall(crest=False):
    def build():
        im = hl.canvas(32, 64)
        zui_courses(im)
        zui_boards(im, 0, 31)
        if crest:
            f(im, (10, 23, 22, 35), NT[3])      # the crest on its dark roundel
            kuyo(im, 16, 29)
        return im
    return build


def zuihoden_shrine():
    """3x2: the altar on the back wall. The seated statue in a dark recess behind open gilt doors, under a red
    brocade valance; a green mat under him; the altar across the foot with vases and a burner."""
    im = hl.canvas(96, 64)
    zui_courses(im)
    zui_boards(im, 0, 95)
    f(im, (20, 14, 75, 48), NT[2])              # the recess
    f(im, (20, 14, 75, 14), NT[1])
    for x0 in (4, 76):                          # the door leaves folded back, a lacquer frame round each
        f(im, (x0, 14, x0 + 15, 57), ST[0])
        f(im, (x0 + 1, 15, x0 + 14, 55), GD[1])
        f(im, (x0 + 1, 15, x0 + 14, 15), GD[2])
        f(im, (x0 + 1, 15, x0 + 1, 55), GD[2])
        f(im, (x0 + 14, 16, x0 + 14, 55), GD[0])
        for y in range(19, 55, 6):              # the lattice
            f(im, (x0 + 3, y, x0 + 12, y), GD[2])
        for x in range(x0 + 4, x0 + 13, 4):
            f(im, (x, 17, x, 53), GD[2])
        dot(im, x0 + 7, 35, CR[3])
    f(im, (20, 14, 75, 17), RD[1])              # the valance, brocade, a gold fringe
    for x in range(20, 76, 3):
        dot(im, x, 15, GD[2])
    f(im, (20, 18, 75, 18), GD[1])
    for x in range(21, 76, 2):
        dot(im, x, 19, GD[0])
    for x0, x1 in ((20, 24), (71, 75)):         # the curtains, tied back
        f(im, (x0, 19, x1, 45), RD[1])
        f(im, (x0 + 1, 19, x0 + 1, 45), RD[2])
        f(im, (x0, 32, x1, 33), GD[2])
    # the statue: seated, court cap and its tail, a pale face, dark robes with a white collar
    f(im, (45, 20, 50, 24), ST[0])              # the cap
    f(im, (47, 20, 48, 20), ST[1])
    f(im, (50, 18, 51, 23), ST[0])              # its upright tail
    f(im, (44, 25, 51, 30), CR[2])              # the face
    f(im, (44, 25, 44, 30), CR[3])
    f(im, (51, 26, 51, 30), CR[1])
    dot(im, 46, 27, hl.INK); dot(im, 49, 27, hl.INK)     # two eyes
    f(im, (46, 29, 49, 29), CR[1])
    for y in range(31, 46):                     # the robes, widening to the hem
        w = 6 + (y - 31) // 2 + (3 if y > 40 else 0)
        f(im, (47 - w, y, 48 + w, y), ST[0] if y % 2 else NT[3])
        dot(im, 47 - w, y, ST[1])
    f(im, (45, 31, 50, 32), CR[3])              # the white collar
    f(im, (47, 33, 48, 34), CR[3])
    dot(im, 40, 37, GD[2]); dot(im, 55, 37, GD[2])       # a crest on each sleeve
    f(im, (47, 34, 48, 40), GD[1])              # the sceptre, held in both hands
    dot(im, 47, 34, GD[2])
    f(im, (45, 38, 50, 39), CR[2])              # the hands
    f(im, (31, 46, 64, 48), GN[3])              # the mat, red and gold border
    f(im, (31, 46, 64, 46), GD[2])
    f(im, (31, 48, 64, 48), RD[1])
    # the altar
    f(im, (26, 49, 69, 57), ST[0])
    zui_lacquer(im, (27, 51, 68, 56))
    f(im, (26, 49, 69, 49), GD[2])
    f(im, (26, 50, 69, 50), GD[0])
    f(im, (26, 57, 69, 57), GD[0])
    for x in (29, 62):                          # vases of flowers
        f(im, (x, 44, x + 4, 50), GD[1])
        f(im, (x, 44, x, 50), GD[2])
        f(im, (x - 1, 39, x + 5, 43), GN[3])
        dot(im, x, 40, RD[3]); dot(im, x + 3, 39, CR[3]); dot(im, x + 4, 41, RD[2])
    f(im, (45, 45, 50, 49), GD[1])              # the burner
    f(im, (45, 45, 50, 45), GD[2])
    f(im, (44, 44, 51, 44), GD[0])
    dot(im, 47, 42, ST[4]); dot(im, 48, 40, ST[3])       # a thread of smoke
    return im


def zuihoden_saisen():
    """1x1: the offering box: a slatted top seen from above, a lacquer front, gilt corners and a roundel, feet."""
    im = hl.canvas(32, 32)
    f(im, (3, 7, 28, 15), ST[0])                # the top's rim
    f(im, (3, 7, 28, 7), ST[1])
    for y in range(9, 15, 2):                   # gilt slats over the dark
        f(im, (5, y, 26, y), GD[2])
        f(im, (5, y + 1, 26, y + 1), NT[1])
        dot(im, 5, y, CR[2])
    zui_lacquer(im, (3, 16, 28, 27))
    f(im, (3, 16, 28, 16), GD[2])
    f(im, (3, 17, 3, 27), ST[1])
    for x in (3, 26):                           # the corner plates
        f(im, (x, 17, x + 2, 19), GD[1])
        f(im, (x, 25, x + 2, 27), GD[1])
    f(im, (14, 20, 17, 23), GD[1])              # the roundel
    f(im, (14, 20, 16, 20), GD[2])
    dot(im, 15, 21, NT[1])
    for x in (4, 25):                           # the feet
        f(im, (x, 28, x + 2, 29), ST[0])
    hl.outline(im)
    return im


def zuihoden_shokudai():
    """1x2: a candle on a tall lacquer stand: a round base, a stem with two gilt rings, the drip pan, the candle,
    the flame at a quarter of the way down."""
    im = hl.canvas(32, 64)
    f(im, (14, 5, 17, 11), OR[3])               # the flame
    f(im, (15, 4, 16, 4), OR[3])
    f(im, (14, 9, 17, 11), GD[2])
    dot(im, 15, 8, CR[3])
    f(im, (13, 12, 18, 22), CR[3])              # the candle
    f(im, (17, 12, 18, 22), CR[2])
    f(im, (9, 23, 22, 23), GD[2])               # the drip pan
    f(im, (9, 24, 22, 24), GD[1])
    f(im, (11, 25, 20, 25), GD[0])
    f(im, (15, 26, 16, 55), ST[0])              # the stem
    f(im, (15, 26, 15, 55), ST[1])
    for y in (33, 46):
        f(im, (13, y, 18, y + 1), GD[1])
        f(im, (13, y, 18, y), GD[2])
    f(im, (9, 56, 22, 56), GD[2])               # the base, gilt rim
    zui_lacquer(im, (8, 57, 23, 60))
    f(im, (8, 57, 8, 60), ST[1])
    hl.outline(im)
    return im


def zuihoden_case():
    """2x1: a glass case seen from above and in front: under glass, a sword, a writing box, a pipe, a pencil;
    a steel frame, a lacquer body with a gilt edge and a label card."""
    im = hl.canvas(64, 32)
    f(im, (3, 4, 60, 17), ST[3])                # the frame
    f(im, (3, 4, 60, 4), ST[4])
    f(im, (4, 5, 59, 16), CR[2])                # the lining
    f(im, (4, 5, 59, 5), CR[1])
    f(im, (7, 8, 29, 9), ST[0])                 # the sword in its scabbard
    f(im, (7, 8, 29, 8), ST[1])
    f(im, (30, 7, 31, 10), GD[2])               # its guard
    f(im, (32, 8, 37, 9), RD[0])                # the hilt
    dot(im, 12, 9, GD[2]); dot(im, 22, 9, GD[2])
    f(im, (41, 7, 50, 13), ST[0])               # the writing box
    f(im, (41, 7, 50, 7), ST[1])
    f(im, (43, 9, 48, 9), GD[2]); dot(im, 45, 11, GD[1])
    f(im, (8, 13, 21, 13), TIMBER[2])           # the pipe
    f(im, (20, 12, 22, 13), GD[1])
    dot(im, 8, 13, GD[2])
    f(im, (26, 13, 35, 13), OR[1])              # the pencil
    dot(im, 36, 13, CR[0])
    for i in range(5):                          # the glare, slanted
        dot(im, 52 + i, 15 - i, NT[4]); dot(im, 55 + i, 15 - i, NT[4])
    f(im, (3, 17, 60, 17), ST[2])
    zui_lacquer(im, (3, 18, 60, 27))
    f(im, (3, 18, 60, 18), GD[2])
    f(im, (3, 19, 3, 27), ST[1])
    f(im, (26, 21, 37, 24), CR[2])              # the label card
    f(im, (28, 22, 35, 22), CR[0])
    f(im, (28, 23, 33, 23), CR[1])
    for x in (5, 56):                           # the legs
        f(im, (x, 28, x + 2, 29), ST[0])
    hl.outline(im)
    return im


def zuihoden_armour():
    """1x2: Masamune's armour seated on its chest: the crescent, a ribbed helmet and neck guard, the mask, a
    cuirass of five plates, shoulder guards and a skirt of lames laced in gold; the chest with the crest."""
    im = hl.canvas(32, 64)
    for x in range(3, 29):                      # the crescent, lopsided, the right horn higher
        t = abs(x - 15.5) / 12.5
        y = round(14 - 9 * t * t - (3 * t * t if x > 15 else 0))
        f(im, (x, y, x, y + (2 if t < 0.5 else 1)), GD[2] if x < 16 else GD[1])
        dot(im, x, y + (2 if t < 0.5 else 1), GD[0])
    dot(im, 9, 12, CR[2])
    f(im, (14, 13, 17, 15), GD[1])              # its socket
    f(im, (10, 16, 21, 22), ST[0])              # the bowl, ribbed
    f(im, (11, 15, 20, 15), ST[0])
    for x in range(11, 21, 2):
        f(im, (x, 16, x, 21), NT[3] if x > 15 else ST[1])
    f(im, (10, 22, 21, 22), GD[2])              # the peak
    for i, y in enumerate(range(23, 27)):       # the neck guard, flared
        f(im, (8 - i // 2, y, 23 + i // 2, y), ST[0] if y % 2 else NT[3])
    f(im, (13, 23, 18, 27), ST[1])              # the mask
    dot(im, 14, 24, hl.INK); dot(im, 17, 24, hl.INK)
    f(im, (14, 27, 17, 27), RD[1])              # its cord
    f(im, (10, 28, 21, 37), ST[0])              # the cuirass, five plates
    for y in range(29, 38, 2):
        f(im, (10, y, 21, y), NT[3])
    for y in (30, 34):
        for x in range(11, 21, 3):
            dot(im, x, y, GD[2])
    f(im, (10, 28, 10, 37), ST[1])
    for x0 in (5, 22):                          # the shoulder guards
        zui_lacquer(im, (x0, 28, x0 + 4, 37))
        for y in (30, 33, 36):
            f(im, (x0, y, x0 + 4, y), GD[1])
    for i, x0 in enumerate((9, 13, 17)):        # the skirt of lames
        zui_lacquer(im, (x0, 38, x0 + 3, 43))
        f(im, (x0, 40, x0 + 3, 40), GD[1])
        f(im, (x0, 42, x0 + 3, 42), RD[1])
    zui_lacquer(im, (4, 44, 27, 59))            # the chest
    f(im, (4, 44, 27, 44), ST[1])
    f(im, (4, 45, 4, 59), ST[1])
    f(im, (4, 46, 27, 46), GD[1])
    for x, y in ((4, 47), (25, 47), (4, 57), (25, 57)):
        f(im, (x, y, x + 2, y + 2), GD[1])
    kuyo(im, 15, 52)
    hl.outline(im)
    return im


# ---- inside Okayama Castle's keep (issues #521, #556; tools/generate_houses.py KEEP) ----
# Zuihoden's rules: ramp tones, TIMBER and the ink, rectangles and single pixels, lit from the upper left, gold
# GD[0..2] with CR[3] glints. The keep's black boards inside are its outside's: ST[0] and NT[2] in alternate rows,
# an ST[1] lip every fourth. The wall, the rack and the stair share their courses (keep_courses), so they join.
def keep_boards(im, x0, x1, y0=20, y1=57):
    for y in range(y0, y1 + 1):
        f(im, (x0, y, x1, y), ST[1] if (y - y0) % 4 == 0 else ST[0] if y % 2 else NT[2])


def keep_courses(im):
    """What every wall piece shares: a timber beam, a band of white plaster, black boards, a skirting, and a
    post every 32px."""
    w = im.width
    f(im, (0, 0, w - 1, 0), TIMBER[1])          # the beam
    f(im, (0, 1, w - 1, 2), TIMBER[2])
    f(im, (0, 3, w - 1, 3), TIMBER[0])
    f(im, (0, 4, w - 1, 19), CR[3])             # the plaster
    f(im, (0, 4, w - 1, 4), CR[2])
    f(im, (0, 19, w - 1, 19), CR[2])
    keep_boards(im, 0, w - 1)
    f(im, (0, 58, w - 1, 60), TIMBER[2])        # the skirting
    f(im, (0, 61, w - 1, 62), TIMBER[1])
    f(im, (0, 63, w - 1, 63), TIMBER[0])
    for x in range(0, w, 32):                   # the posts
        f(im, (x, 4, x + 1, 57), TIMBER[3])
        f(im, (x + 2, 4, x + 3, 57), TIMBER[2])


def keep_wall():
    """1x2: the hall's wall. Fills, tiles sideways."""
    im = hl.canvas(32, 64)
    keep_courses(im)
    return im


def keep_rack():
    """2x2: the wall with a rack on its boards: two rails holding three spears upright and two matchlocks
    slanted across."""
    im = hl.canvas(64, 64)
    keep_courses(im)
    for y in (26, 46):                          # the rails, pegged to the posts
        f(im, (6, y, 61, y + 1), TIMBER[2])
        f(im, (6, y, 61, y), TIMBER[4])
        f(im, (6, y + 2, 61, y + 2), NT[0])
    for x in (12, 22, 52):                      # the spears: a blade, a red tassel, the shaft to the skirting
        f(im, (x, 21, x, 27), ST[5])
        f(im, (x + 1, 22, x + 1, 27), ST[4])
        dot(im, x, 21, CR[3])
        f(im, (x - 1, 28, x + 2, 29), GD[1])
        f(im, (x - 1, 30, x + 2, 32), RD[1])
        dot(im, x - 1, 30, RD[2])
        f(im, (x, 33, x + 1, 56), TIMBER[4])
        f(im, (x + 1, 33, x + 1, 56), TIMBER[3])
        f(im, (x, 57, x + 1, 57), ST[3])        # the butt
    for i, (x0, y0) in enumerate(((27, 31), (31, 37))):    # the two matchlocks, slanted down to the east
        for j in range(18):
            x, y = x0 + j, y0 + j // 3
            f(im, (x, y, x, y), ST[4] if j < 11 else TIMBER[4])          # the barrel, then the stock
            dot(im, x, y + 1, ST[2] if j < 11 else TIMBER[2])
            dot(im, x, y + 2, NT[0])
        f(im, (x0 + 10, y0 + 3, x0 + 11, y0 + 4), GD[1])                 # the brass lock
        dot(im, x0, y0, ST[4])
    return im


def _on(im, y0, courses):
    """Draw `courses` (a function drawing on a 64-row image) onto `im` from row `y0`."""
    part = hl.canvas(im.width, 64)
    courses(part)
    im.alpha_composite(part, (0, y0))


def floor_cut(im, lip, board):
    """The cut edge of a keep's lookout floor seen from the front (#556), on the whole width of `im` (32 rows):
    the lit lip of the boards, a timber band with a joist end every 8px, the shadow where it meets the hall
    wall's head beam under it. Tiles sideways."""
    w = im.width
    f(im, (0, 0, w - 1, 0), lip)                # the boards, cut
    f(im, (0, 1, w - 1, 3), board)
    f(im, (0, 4, w - 1, 4), TIMBER[0])
    f(im, (0, 5, w - 1, 6), TIMBER[4])          # the band, lit along its top
    f(im, (0, 7, w - 1, 25), TIMBER[2])
    for x in range(2, w, 8):                    # the joist ends
        f(im, (x, 10, x + 4, 20), TIMBER[3])
        f(im, (x, 10, x + 4, 10), TIMBER[4])
        f(im, (x + 4, 11, x + 4, 20), TIMBER[1])
        f(im, (x, 21, x + 4, 21), TIMBER[1])
    f(im, (0, 26, w - 1, 27), TIMBER[3])
    f(im, (0, 28, w - 1, 29), TIMBER[1])
    f(im, (0, 30, w - 1, 31), TIMBER[0])        # its shadow on the wall's beam


def keep_edge():
    """1x1: the cut edge of the lookout's floor of black boards (#556). Fills, tiles sideways."""
    im = hl.canvas(32, 32)
    floor_cut(im, ST[1], ST[0])
    return im


def keep_stair_up():
    """1x3, flat (#556): the stair walked up from the hall through the lookout's floor. Its top cell is the
    floor's cut edge with the stairwell through it; below, the wall's courses either side of a dark opening and
    the steep timber stair running the whole height, its treads lit at the foot and darker as they climb."""
    im = hl.canvas(32, 96)
    floor_cut(im, ST[1], ST[0])
    _on(im, 32, keep_courses)                   # the wall's two rows
    f(im, (4, 0, 27, 95), NT[2])                # the stairwell and the opening under it
    f(im, (4, 0, 27, 1), NT[1])
    f(im, (28, 52, 29, 95), TIMBER[3])          # the opening's east post
    f(im, (30, 52, 31, 95), TIMBER[2])
    f(im, (0, 90, 3, 95), TIMBER[2])            # the west post down to the floor
    f(im, (6, 2, 7, 95), TIMBER[1])             # the stringers
    f(im, (24, 2, 25, 95), TIMBER[1])
    for i, y in enumerate(range(95, 4, -5)):    # the treads, lit lip, tread, riser; darker going up
        lip, tread, riser = ((TIMBER[5], TIMBER[4], TIMBER[2]) if i < 6 else
                             (TIMBER[4], TIMBER[3], TIMBER[1]) if i < 12 else (TIMBER[3], TIMBER[1], TIMBER[0]))
        f(im, (8, y - 4, 23, y - 4), lip)
        f(im, (8, y - 3, 23, y - 2), tread)
        f(im, (8, y - 1, 23, y), riser)
    return im


def keep_stair_down():
    """1x1: the hatch in the lookout's floor from above: a timber frame, treads going down to the south."""
    im = hl.canvas(32, 32)
    f(im, (0, 0, 31, 31), TIMBER[2])            # the frame
    f(im, (0, 0, 31, 1), TIMBER[4])
    f(im, (0, 0, 1, 31), TIMBER[4])
    f(im, (30, 2, 31, 31), TIMBER[1])
    for i, (tread, riser) in enumerate(((TIMBER[4], TIMBER[3]), (TIMBER[3], TIMBER[2]), (TIMBER[2], TIMBER[1]),
                                        (TIMBER[1], TIMBER[0]), (NT[2], NT[1]))):
        y = 3 + 6 * i
        f(im, (3, y, 28, y + 3), tread)
        f(im, (3, y + 4, 28, y + 5), riser)
        dot(im, 3, y, TIMBER[5] if i < 2 else tread)
    f(im, (3, 3, 4, 31), TIMBER[0])             # the stringers
    f(im, (27, 3, 28, 31), TIMBER[0])
    return im


def keep_armour():
    """1x2: a suit of armour seated on its box: gold horns on a ribbed black helmet, a dark mask, a cuirass and
    a skirt laced in dark blue, shoulder guards; a plain timber box with iron corners."""
    im = hl.canvas(32, 64)
    for i in range(7):                          # the horns, a V of gold
        f(im, (9 + i // 2, 4 + i, 10 + i // 2, 4 + i), GD[2])
        f(im, (21 - i // 2, 4 + i, 22 - i // 2, 4 + i), GD[1])
    f(im, (13, 10, 18, 12), GD[0])              # the crest plate
    dot(im, 14, 10, CR[3])
    f(im, (10, 13, 21, 19), ST[0])              # the bowl, ribbed
    f(im, (11, 12, 20, 12), ST[0])
    for x in range(11, 21, 2):
        f(im, (x, 13, x, 18), ST[1] if x < 16 else NT[2])
    for i, y in enumerate(range(20, 24)):       # the neck guard, laced
        f(im, (8 - i // 2, y, 23 + i // 2, y), BL[1] if y % 2 else ST[0])
    f(im, (13, 20, 18, 24), NT[3])              # the mask
    dot(im, 14, 21, RD[2]); dot(im, 17, 21, RD[2])
    f(im, (14, 23, 17, 23), ST[2])
    f(im, (10, 25, 21, 35), ST[0])              # the cuirass, laced in rows
    for y in range(26, 36, 2):
        f(im, (11, y, 20, y), BL[1])
    for x in range(12, 20, 3):
        f(im, (x, 26, x, 35), BL[0])
    f(im, (10, 25, 10, 35), ST[1])
    for x0 in (5, 22):                          # the shoulder guards
        f(im, (x0, 25, x0 + 4, 35), ST[0])
        for y in (27, 30, 33):
            f(im, (x0, y, x0 + 4, y), BL[1])
        f(im, (x0, 25, x0 + 4, 25), ST[1])
    for x0 in (8, 13, 18):                      # the skirt of lames
        f(im, (x0, 36, x0 + 4, 42), ST[0])
        for y in (37, 39, 41):
            f(im, (x0, y, x0 + 4, y), BL[1])
        dot(im, x0, 36, ST[1])
    f(im, (4, 43, 27, 59), TIMBER[3])           # the box
    f(im, (4, 43, 27, 44), TIMBER[4])
    f(im, (4, 45, 4, 59), TIMBER[4])
    f(im, (27, 45, 27, 59), TIMBER[2])
    f(im, (5, 52, 26, 52), TIMBER[2])
    for x, y in ((4, 43), (25, 43), (4, 57), (25, 57)):     # iron corners
        f(im, (x, y, x + 2, y + 2), ST[2])
    f(im, (14, 49, 17, 50), ST[2])              # the hasp
    hl.outline(im)
    return im


def keep_shachi():
    """1x2: a gilded roof fish on a stone plinth: head down, body arched, the tail fin spread at the top."""
    im = hl.canvas(32, 64)
    f(im, (6, 40, 25, 61), ST[3])               # the plinth
    f(im, (6, 40, 25, 43), ST[4])
    f(im, (6, 44, 6, 61), ST[4])
    f(im, (25, 44, 25, 61), ST[2])
    f(im, (11, 50, 20, 54), CR[2])              # its label card
    f(im, (12, 51, 19, 51), CR[1])
    f(im, (12, 53, 17, 53), CR[1])
    for x0, x1 in ((8, 13), (18, 23)):          # the tail fin, spread
        f(im, (x0, 6, x1, 9), GD[2])
        f(im, (x0, 10, x1, 12), GD[1])
        f(im, (x0, 6, x1, 6), GD[1])
    f(im, (13, 9, 18, 13), GD[1])
    body = [(12, 19, 13), (11, 19, 16), (10, 19, 20), (10, 20, 24), (10, 21, 28), (11, 22, 32), (12, 21, 36), (12, 20, 39)]
    y = 13
    for x0, x1, y1 in body:                     # the body, arched, lit down its west side
        f(im, (x0, y, x1, y1), GD[1])
        f(im, (x0, y, x0 + 1, y1), GD[2])
        f(im, (x1 - 1, y, x1, y1), GD[0])
        y = y1 + 1
    for yy in range(16, 37, 3):                 # the scales
        for xx in range(13 + (yy // 3) % 2, 19, 3):
            dot(im, xx, yy, GD[0])
    for x0, y0 in ((8, 22), (22, 26)):          # the fins
        f(im, (x0, y0, x0 + 2, y0 + 4), GD[2])
    f(im, (13, 37, 19, 39), GD[2])              # the head on the plinth, its mouth open
    dot(im, 14, 34, NT[1]); dot(im, 18, 34, NT[1])
    dot(im, 12, 17, CR[3])                      # the glint
    hl.outline(im)
    return im


def keep_palanquin():
    """3x2: a lord's palanquin on a low dais: the carrying pole across the top, the black lacquer cabin hung
    under it, a curved roof edged in gold, its door slid half open on a red cushion, a bamboo blind."""
    im = hl.canvas(96, 64)
    f(im, (2, 50, 93, 61), TIMBER[2])           # the dais
    f(im, (2, 50, 93, 51), TIMBER[4])
    f(im, (2, 52, 2, 61), TIMBER[4])
    f(im, (2, 58, 93, 61), TIMBER[1])
    for x in range(12, 90, 16):
        f(im, (x, 52, x, 57), TIMBER[1])
    f(im, (2, 12, 93, 15), ST[0])               # the pole
    f(im, (2, 12, 93, 12), ST[1])
    f(im, (2, 15, 93, 15), NT[2])
    for x0 in (2, 89):                          # its gilt caps
        f(im, (x0, 12, x0 + 4, 15), GD[1])
        f(im, (x0, 12, x0 + 4, 12), GD[2])
    for x in (36, 59):                          # the hangers
        f(im, (x, 16, x + 1, 19), GD[0])
    # the roof, curved, edged in gold
    f(im, (28, 17, 67, 18), ST[0])
    f(im, (24, 19, 71, 21), ST[1])
    f(im, (22, 22, 73, 23), GD[1])
    f(im, (22, 22, 73, 22), GD[2])
    dot(im, 22, 21, GD[2]); dot(im, 73, 21, GD[0])
    f(im, (46, 15, 49, 16), GD[2])              # the finial
    # the cabin, black lacquer in two tones
    hl.scanlines(im, (26, 24, 69, 49), ST[0], NT[2])
    f(im, (26, 24, 26, 49), ST[1])
    f(im, (27, 25, 27, 48), ST[1])
    f(im, (26, 24, 69, 24), NT[1])
    for x, y in ((26, 24), (66, 24), (26, 46), (66, 46)):   # gilt corner fittings
        f(im, (x, y, x + 3, y + 3), GD[1])
        dot(im, x, y, GD[2])
    f(im, (30, 28, 41, 37), TIMBER[4])          # the window's bamboo blind
    for y in range(29, 38, 2):
        f(im, (30, y, 41, y), GD[0])
    f(im, (30, 28, 41, 28), TIMBER[5])
    f(im, (34, 40, 37, 43), GD[1])              # a gold roundel
    dot(im, 34, 40, GD[2]); dot(im, 36, 42, GD[0])
    f(im, (46, 27, 65, 47), RD[1])              # the doorway, slid half open: a red cushion inside
    f(im, (46, 27, 65, 30), NT[2])
    f(im, (48, 38, 65, 45), RD[2])
    f(im, (48, 38, 65, 38), RD[3])
    f(im, (57, 27, 65, 47), ST[0])              # the sliding door
    f(im, (57, 27, 57, 47), ST[1])
    f(im, (60, 36, 61, 38), GD[2])              # its pull
    f(im, (26, 48, 69, 49), GD[0])              # the sill
    for x in (30, 63):                          # its feet on the dais
        f(im, (x, 50, x + 3, 51), ST[0])
    hl.outline(im)
    return im


def keep_view():
    """256x64: the four windows' view, south over the river to Korakuen (east on the left), drawn once."""
    im = hl.canvas(256, 64)
    f(im, (0, 4, 255, 9), BL[5])                # the sky
    f(im, (0, 10, 255, 13), BL[4])
    f(im, (150, 6, 181, 7), CR[3]); f(im, (158, 5, 173, 5), CR[3]); f(im, (146, 8, 175, 8), BL[4])   # a cloud
    f(im, (0, 14, 255, 19), GN[1])              # the far wood, in autumn
    for x in range(0, 256, 7):
        f(im, (x, 14, x + 3, 15), GN[2])
    for x in range(3, 256, 19):
        f(im, (x, 15, x + 5, 18), RD[1] if (x // 19) % 2 else OR[2])
    f(im, (0, 20, 255, 43), GN[3])              # the lawn
    for x0, y0, x1, y1 in ((10, 22, 30, 27), (70, 30, 100, 35), (130, 22, 150, 25), (200, 36, 230, 40),
                           (180, 24, 196, 28), (40, 38, 60, 41)):
        f(im, (x0, y0, x1, y1), GN[4])
    f(im, (0, 44, 255, 53), BL[2])              # the river, the bank's white stones along it
    f(im, (0, 44, 255, 44), CR[3])
    for x in range(2, 256, 6):
        dot(im, x, 44, ST[4])
    for x in range(5, 256, 13):
        f(im, (x, 48 + (x // 13) % 4, x + 3, 48 + (x // 13) % 4), BL[3])
    # pane 1: the Tsukimi bridge over the river, the river's bend running away south
    f(im, (10, 20, 17, 43), BL[2]); f(im, (12, 20, 15, 20), BL[3])
    f(im, (10, 21, 10, 43), CR[3]); f(im, (17, 21, 17, 43), CR[3])
    f(im, (40, 43, 49, 53), ST[4])
    f(im, (40, 43, 40, 53), ST[3]); f(im, (49, 43, 49, 53), ST[3])
    for y in range(45, 53, 3):
        f(im, (41, y, 48, y), ST[3])
    # panes 2-3: the cranked gravel path from the bridge, two cranes, maples
    for x0, y0, x1, y1 in ((42, 38, 47, 42), (42, 38, 100, 40), (96, 30, 100, 40), (96, 30, 150, 32), (146, 26, 150, 32)):
        f(im, (x0, y0, x1, y1), CR[1])
    for x0, y0, x1, y1 in ((42, 38, 100, 38), (96, 30, 150, 30)):
        f(im, (x0, y0, x1, y1), CR[2])
    for x, y in ((80, 28), (120, 36)):          # the cranes
        f(im, (x, y, x + 3, y + 2), CR[3])
        f(im, (x + 3, y - 3, x + 3, y), CR[3])
        dot(im, x + 3, y - 3, RD[2])
        dot(im, x, y + 3, ST[1]); dot(im, x + 2, y + 3, ST[1])
    for x, y in ((66, 22), (112, 24), (160, 34)):    # maples
        f(im, (x, y, x + 6, y + 4), RD[1])
        f(im, (x + 1, y, x + 4, y), RD[2])
        dot(im, x + 3, y + 5, TIMBER[1])
    # panes 3-4: the garden's pond far off
    f(im, (170, 37, 199, 41), BL[2])
    f(im, (170, 36, 199, 36), BL[4]); f(im, (170, 42, 199, 42), BL[4])
    dot(im, 180, 39, BL[3])
    # pane 4: Yuishinzan, a bell of turf with a pale path up it
    for i, y in enumerate(range(24, 36)):
        half = 4 + i * 1 + (i // 3)
        f(im, (226 - half, y, 226 + half, y), GN[4] if i < 4 else GN[2] if y % 3 == 0 else GN[4])
    for i in range(9):
        dot(im, 226 + (i % 3) - 1, 27 + i, CR[2])
    f(im, (225, 23, 227, 23), ST[4])            # the stone on top
    return im


def keep_window(n):
    """2x2: pane `n` of four: keep_view's quarter between the beam, a sill and half a post each side."""
    def build():
        im = hl.canvas(64, 64)
        im.paste(keep_view().crop((64 * (n - 1), 0, 64 * n, 64)), (0, 0))
        f(im, (0, 0, 63, 0), TIMBER[1])         # the beam
        f(im, (0, 1, 63, 2), TIMBER[2])
        f(im, (0, 3, 63, 3), TIMBER[0])
        f(im, (0, 54, 63, 54), TIMBER[4])       # the sill over the boards
        f(im, (0, 55, 63, 56), TIMBER[2])
        f(im, (0, 57, 63, 57), TIMBER[1])
        keep_boards(im, 0, 63, 58, 63)
        f(im, (0, 4, 2, 57), TIMBER[3])         # half a post either side
        f(im, (61, 4, 63, 57), TIMBER[2])
        return im
    return build


# ---- inside Sapporo's Akarenga and Clock Tower (issue #518; tools/generate_houses.py AKARENGA, TOKEIDAI) ----
# As the foyer's: rectangles and single pixels, tones of house_look.RAMPS, TIMBER and GLARE, lit from the upper
# left, the case and the model edged in ink, the wall pieces and the carpet filling their cells. The Akarenga's
# wall is white plaster over a dado of red brick; the Clock Tower's white weatherboards over a green wainscot.
def akarenga_wall_on(im, w):
    """The Akarenga's wall across a canvas `w` px wide, 64 tall: the foyer's cornice, white plaster in moulded
    panels, a timber rail, a dado of red brick, the skirting."""
    W = TIMBER
    f(im, (0, 0, w - 1, 3), W[1])               # the cornice
    f(im, (0, 0, w - 1, 0), W[3])
    f(im, (0, 3, w - 1, 3), W[0])
    f(im, (0, 4, w - 1, 37), CR[3])             # the plaster
    f(im, (0, 4, w - 1, 4), CR[2])              # in the cornice's shadow
    for x in range(0, w, 16):                   # its moulded panels
        f(im, (x + 2, 8, x + 13, 8), CR[2])
        f(im, (x + 2, 33, x + 13, 33), CR[2])
        f(im, (x + 2, 8, x + 2, 33), CR[2])
        f(im, (x + 13, 8, x + 13, 33), CR[2])
    f(im, (0, 38, w - 1, 38), W[3])             # the rail
    f(im, (0, 39, w - 1, 39), W[1])
    for i, y in enumerate(range(40, 61, 4)):    # the brick, in courses of four rows
        f(im, (0, y, w - 1, min(y + 2, 60)), RD[1])
        f(im, (0, y, w - 1, y), RD[2])
        if y + 3 <= 60:
            f(im, (0, y + 3, w - 1, y + 3), OR[0])
        for x in range(i % 2 * 4, w, 8):        # the upright joints, shifted on alternate courses
            f(im, (x, y, x, min(y + 2, 60)), OR[0])
    f(im, (0, 61, w - 1, 61), W[1])             # the skirting
    f(im, (0, 62, w - 1, 63), W[0])


def akarenga_wall():
    """1x2, the back wall; tiles sideways and fills its cells."""
    im = hl.canvas(32, 64)
    akarenga_wall_on(im, 32)
    return im


# the two governors in oils, 20x26: an official in a navy uniform with gold epaulettes on dark brown; a
# white-bearded man in a black frock coat on dark green
OFFICIAL = hl.pixmap(['bbbbbbbbbbbbbbbbbbbb',
                      'bbbbbbbbbbbbbbbbbbbb',
                      'bbbbbbbhhhhhhbbbbbbb',
                      'bbbbbbhhhhhhhhbbbbbb',
                      'bbbbbbhffffffhbbbbbb',
                      'bbbbbbffffffffbbbbbb',
                      'bbbbbbfkffffkfbbbbbb',
                      'bbbbbbffffffssbbbbbb',
                      'bbbbbmmmmffmmmmbbbbb',
                      'bbbbbbbfmmmmfsbbbbbb',
                      'bbbbbbbffffffsbbbbbb',
                      'bbbbbbbbffffsbbbbbbb',
                      'bbbbbbbbbsssbbbbbbbb',
                      'bbbbbbbnggggnbbbbbbb',
                      'bbbbgggnllllnngggbbb',
                      'bbbggggllllllnnggggb',
                      'bbbnnllllgllnnnnnnnb',
                      'bbnnllllllnnnnnnnnnb',
                      'bnnlllllllgnnnnnnnnn',
                      'bnnllllllllnnnnnnnnn',
                      'nnllllllllgnnnnnnnnn',
                      'nnllllllllnnnnnnnnnn',
                      'nllllllllllgnnnnnnnn',
                      'nlllllllllnnnnnnnnnn',
                      'nlllllllllnnnnnnnnnn',
                      'llllllllllgnnnnnnnnn'],
                     {'b': TIMBER[1], 'h': NT[2], 'f': CR[2], 's': CR[1], 'k': NT[1], 'm': NT[2],
                      'n': BL[0], 'l': BL[1], 'g': GD[2]})
ELDER = hl.pixmap(['gggggggggggggggggggg',
                   'gggggggggggggggggggg',
                   'gggggggwwwwwwggggggg',
                   'ggggggwwwwwwwwgggggg',
                   'ggggggwffffffvgggggg',
                   'ggggggffffffffgggggg',
                   'ggggggfkffffkfgggggg',
                   'ggggggffffffssgggggg',
                   'ggggggwffffffvgggggg',
                   'gggggwwwwffwwwvggggg',
                   'gggggwwwwwwwwwvggggg',
                   'gggggwwwwwwwwvvggggg',
                   'ggggggwwwwwwwvgggggg',
                   'gggggggwwwwwvggggggg',
                   'ggggeeeewwwvoooogggg',
                   'gggeeeeeewvooooooggg',
                   'ggeeeeeeccoooooooogg',
                   'ggeeeeeeccoooooooogg',
                   'geeeeeeeccooooooooog',
                   'geeeeeeeccooooooooog',
                   'eeeeeeeecoooooooooog',
                   'eeeeeeeecoooooooooog',
                   'eeeeeeeeeoooooooooog',
                   'eeeeeeeeeooooooooooo',
                   'eeeeeeeeeooooooooooo',
                   'eeeeeeeeeooooooooooo'],
                  {'g': GN[1], 'w': CR[3], 'v': CR[2], 'f': CR[2], 's': CR[1], 'k': NT[1],
                   'e': ST[1], 'o': ST[0], 'c': CR[3]})


def akarenga_portrait(picture):
    def draw():
        """1x2: the wall with a portrait in oils in a gilt frame."""
        im = hl.canvas(32, 64)
        akarenga_wall_on(im, 32)
        lit(im, 4, 6, 27, 35, GD[2], GD[3], GD[0])  # the frame
        hl.stamp(im, picture, 6, 8)
        f(im, (6, 8, 25, 8), GD[1])             # the frame's shadow on the canvas
        f(im, (5, 36, 26, 36), CR[2])           # and on the plaster under it
        return im
    return draw


def akarenga_stair():
    """3x2: the wall with the grand stair: a timber surround, treads going up into the dark, the red runner up
    the middle, a newel post and handrail each side, and a cream cord across its foot with a card on it."""
    im = hl.canvas(96, 64)
    akarenga_wall_on(im, 96)
    W = TIMBER
    lit(im, 10, 6, 85, 63, W[3], W[4], W[1])    # the surround
    f(im, (14, 10, 81, 63), NT[2])              # the stairwell, the landing in the dark at its top
    f(im, (14, 10, 81, 11), NT[1])
    for i in range(8):                          # the treads: lit lip, tread, riser; darker going up
        y = 63 - 5 * i
        lip, tread, riser = (W[5], W[4], W[2]) if i < 4 else (W[4], W[3], W[1])
        x0, x1 = 18 + i, 77 - i
        f(im, (x0, y - 4, x1, y - 4), lip)
        f(im, (x0, y - 3, x1, y - 2), tread)
        f(im, (x0, y - 1, x1, y), riser)
        r0, r1 = 33 + i, 62 - i                 # the runner, on the middle cell
        rl, rt, rr = (RD[2], RD[1], RD[0]) if i < 4 else (RD[1], RD[0], RD[0])
        f(im, (r0, y - 4, r1, y - 4), rl)
        f(im, (r0, y - 3, r1, y - 2), rt)
        f(im, (r0, y - 1, r1, y), rr)
        f(im, (r0 + 2, y - 4, r0 + 2, y), GD[1])    # its gold stripes, as on the carpet below
        f(im, (r1 - 2, y - 4, r1 - 2, y), GD[1])
    for y in range(14, 34):                     # the handrails, stepping up and in from the newels
        s = (34 - y) // 5
        for x0, d in ((14, s), (78, -s)):
            f(im, (x0 + d, y, x0 + 3 + d, y), W[4])
            dot(im, x0 + 3 + d if d >= 0 else x0 + d, y, W[1])
        if y % 4 == 0:                          # balusters, hinted under the rail
            f(im, (18 + s, y, 18 + s, y + 2), W[2])
            f(im, (77 - s, y, 77 - s, y + 2), W[2])
    for x0 in (12, 78):                         # the newel posts and their ball caps
        lit(im, x0, 34, x0 + 5, 63, W[3], W[4], W[1])
        f(im, (x0 + 1, 30, x0 + 4, 33), W[3])
        f(im, (x0 + 1, 30, x0 + 3, 30), W[4])
        dot(im, x0 + 4, 33, W[1])
    for x in range(18, 78):                     # the cord, sagging
        sag = (x - 18) * (77 - x) // 220
        dot(im, x, 40 + sag, CR[2])
        dot(im, x, 41 + sag, CR[1])
    f(im, (44, 45, 51, 50), CR[3])              # the card on it
    f(im, (47, 44, 48, 44), CR[1])
    f(im, (45, 47, 50, 47), ST[2])
    f(im, (45, 49, 49, 49), ST[2])
    f(im, (44, 50, 51, 50), CR[1])
    return im


def akarenga_carpet():
    """1x1 floor: the runner, red with the foyer carpet's figure, a dark border and a gold stripe each side;
    fills its cell and runs on up and down."""
    im = hl.canvas(32, 32)
    f(im, (0, 0, 31, 31), RD[1])
    for y in range(0, 32, 8):
        for x in range((y // 8) % 2 * 8, 32, 16):
            dot(im, x + 3, y + 3, RD[0])
            dot(im, x + 4, y + 4, RD[2])
            dot(im, x + 2, y + 4, RD[0])
            dot(im, x + 3, y + 5, RD[0])
    f(im, (0, 0, 1, 31), RD[0])
    f(im, (30, 0, 31, 31), RD[0])
    f(im, (3, 0, 3, 31), GD[1])
    f(im, (28, 0, 28, 31), GD[1])
    return im


# Hokkaido on the old map, 14x10: the northern tip, Shiretoko and Nemuro to the east, the peninsula to the
# south-west; Sapporo a red dot at the peninsula's root
HOKKAIDO = hl.pixmap(['...g..........',
                      '...gg.........',
                      '...ggg......g.',
                      '..ggggg...ggg.',
                      '..gggggggggggd',
                      '.ggggggggggdd.',
                      '..grgggggd....',
                      '..gg..gdd.....',
                      '.gd...........',
                      'gd............'],
                     {'g': GN[3], 'd': GN[2], 'r': RD[2]})


def akarenga_case():
    """2x1: a glass case seen from above and in front: under glass an old map of Hokkaido, a brass compass and a
    pen on a cream lining; a steel frame, a timber body with a brass edge and a label card, short legs."""
    im = hl.canvas(64, 32)
    f(im, (3, 4, 60, 17), ST[3])                # the frame
    f(im, (3, 4, 60, 4), ST[4])
    f(im, (4, 5, 59, 16), CR[2])                # the lining
    f(im, (4, 5, 59, 5), CR[1])
    f(im, (7, 6, 26, 16), CR[3])                # the map's sheet
    f(im, (26, 7, 26, 16), CR[1])
    hl.stamp(im, HOKKAIDO, 10, 6)
    for y in range(7, 16):                      # the compass
        for x in range(34, 45):
            d = (x - 39) ** 2 + (y - 11) ** 2
            if d <= 20:
                dot(im, x, y, GD[2] if d > 9 else CR[3])
                if d > 9 and x + y > 50:
                    dot(im, x, y, GD[1])
    f(im, (39, 8, 39, 11), RD[2])
    f(im, (39, 12, 39, 14), hl.INK)
    f(im, (47, 14, 55, 14), TIMBER[0])          # the pen
    f(im, (56, 14, 57, 14), GD[2])
    for i in range(5):                          # the glare, slanted
        dot(im, 48 + i, 12 - i, NT[4]); dot(im, 51 + i, 12 - i, NT[4])
    f(im, (3, 17, 60, 17), ST[2])
    lit(im, 3, 18, 60, 27, TIMBER[2], TIMBER[4], TIMBER[0])     # the body
    f(im, (3, 18, 60, 18), GD[2])               # its brass edge
    f(im, (26, 21, 37, 24), CR[2])              # the label card
    f(im, (28, 22, 35, 22), CR[0])
    f(im, (28, 23, 33, 23), CR[1])
    for x in (5, 56):                           # the legs
        f(im, (x, 28, x + 2, 29), TIMBER[0])
    hl.outline(im)
    return im


# ---- the Great Buddha Hall of Todaiji, Nara (issue #522; tools/generate_houses.py DAIBUTSUDEN) ----
# The house look: ramp tones, TIMBER and the ink, rectangles and single pixels, lit from the upper left. The
# outside's white plaster between brown posts seen from inside, under a head beam, a band of bracket blocks and a
# lintel that the wall and the Buddha share (daibutsu_courses), so they join. Bronze is the green ramp (as the
# hall's roof and Senso-ji's burner), its deepest shade NT[3]; gold is GD[0..2] with CR[2] / CR[3] glints.
def daibutsu_courses(im):
    """The courses across the top of every wall piece: a head beam, bracket blocks on the dark, a lintel. Period 8."""
    w = im.width
    for y, c in enumerate((TIMBER[3], TIMBER[2], TIMBER[2], TIMBER[0])):    # the head beam
        f(im, (0, y, w - 1, y), c)
    f(im, (0, 4, w - 1, 11), NT[2])                                         # the bracket blocks
    for x in range(0, w, 8):
        f(im, (x + 1, 5, x + 5, 10), TIMBER[2])
        f(im, (x + 1, 5, x + 5, 5), TIMBER[4])
        f(im, (x + 5, 6, x + 5, 10), TIMBER[1])
    for y, c in enumerate((TIMBER[4], TIMBER[2], TIMBER[2], TIMBER[0])):    # the lintel
        f(im, (0, 12 + y, w - 1, 12 + y), c)


def daibutsu_post(im, x, y0, y1):
    """A timber post 4px wide, lit on its left."""
    for dx, c in enumerate((TIMBER[4], TIMBER[2], TIMBER[2], TIMBER[1])):
        f(im, (x + dx, y0, x + dx, y1), c)


def daibutsuden_wall():
    """1x3: white plaster between timber posts under the courses: the upper panel, a tie beam, the lower panel in
    shade, the sill. A post at its left edge, so they stand a cell apart."""
    im = hl.canvas(32, 96)
    daibutsu_courses(im)
    f(im, (4, 16, 31, 51), CR[3])               # the upper panel
    f(im, (4, 16, 31, 16), CR[2])               # under the lintel
    f(im, (4, 17, 4, 51), CR[2])                # beside the post
    for y, c in enumerate((TIMBER[4], TIMBER[2], TIMBER[2], TIMBER[0])):    # the tie beam
        f(im, (0, 52 + y, 31, 52 + y), c)
    f(im, (4, 56, 31, 87), CR[2])               # the lower panel, in shade
    f(im, (4, 56, 31, 56), CR[1])
    f(im, (4, 57, 4, 87), CR[1])
    for x, y in ((9, 62), (21, 67), (14, 75), (26, 80), (8, 83)):
        dot(im, x, y, CR[3])
    f(im, (0, 88, 31, 93), TIMBER[3])           # the sill
    f(im, (0, 94, 31, 94), TIMBER[1])
    f(im, (0, 95, 31, 95), TIMBER[0])
    daibutsu_post(im, 0, 16, 87)
    return im


BUDDHA_FACE = ['llffffffffffffffffss',
               'llffffffffffffffffss',
               'llfffffffggfffffffss',          # the gold dot between the brows
               'llfmmmmffffffmmmmfss',          # the brows
               'llffffffffffffffffss',
               'llfeeeeffffffeeeefss',          # the eyes, downcast
               'llffffffffffffffffss',
               'llfffffffmffffffffss',          # the nose
               'llfffffffmffffffffss',
               'llffffffmmmfffffffss',
               'llffffffffffffffffss',
               'llfffffmmmmmmfffffss',          # the mouth, closed
               'llffffffffffffffffss',
               '.llffffffffffffffss.',
               '.llffffffffffffffss.',
               '..lfffffffffffffss..',
               '...lffffffffffffs...',
               '....ssssssssssss....']
SEATED = ['.ggg.',                              # a small seated buddha on the halo's rim
          '.gcg.',
          'ggggg',
          'ggggg',
          'ggggg',
          '.ggg.']


def daibutsu_halo_hw(y):
    """The halo's half width on row y: a pointed aureole, its tip on row 6, widest from row 56, its foot row 86."""
    if y < 56:
        return 37.5 * ((y - 6) / 50) ** 0.55
    return 37.5 - (y - 56) * 0.15


def daibutsuden_buddha():
    """5x4: the Great Buddha against the back wall, on his lotus dais. Rows 0-95 are over the wall (the courses,
    a dark recess between the posts, the gilt halo, the figure); rows 96-127 the floor row: the stone platform he
    sits on, a gilt-lotus vase at each end."""
    im = hl.canvas(160, 128)
    daibutsu_courses(im)
    f(im, (4, 16, 155, 95), NT[2])              # the recess
    for x in range(12, 152, 8):
        f(im, (x, 16, x, 95), NT[3])
    daibutsu_post(im, 0, 16, 95)
    daibutsu_post(im, 156, 16, 95)
    # the halo: rectangles row by row, its gilt line inside the edge, shade down its lower right
    cx = 79.5
    for y in range(6, 87):
        hw = daibutsu_halo_hw(y)
        x0, x1 = round(cx - hw), round(cx + hw)
        f(im, (x0, y, x1, y), GD[1])
        if y > 8 and x1 - x0 > 8:
            dot(im, x0 + 2, y, GD[2]); dot(im, x1 - 2, y, GD[2])
        if y > 40:
            f(im, (x1 - 1, y, x1, y), GD[0])
    f(im, (round(cx - 37.5) + 2, 86, round(cx + 37.5) - 2, 86), GD[0])
    seated = hl.pixmap(SEATED, {'g': GD[2], 'c': CR[2]})
    for y in (18, 30, 42, 54):
        hw = daibutsu_halo_hw(y + 3)
        hl.stamp(im, seated, round(cx - hw) + 4, y)
        hl.stamp(im, seated, round(cx + hw) - 8, y)
    # the body: broad shoulders, the robe off his right shoulder, folds falling from his left
    for y in range(49, 77):
        hw = min(29.5, 14 + (y - 49) * 4)
        x0, x1 = round(cx - hw), round(cx + hw)
        f(im, (x0, y, x1, y), GN[1])
        dot(im, x0, y, GN[2])
    for y in range(49, 70):                     # the bare chest, the robe's edge crossing it
        f(im, (66, y, 66 + (y - 49) // 2 + 12, y), GN[2])
        dot(im, 66, y, GN[3])
    for i in range(6):                          # the folds from his left shoulder
        for y in range(52 + i * 4, 77):
            x = 100 - i * 3 - (y - 52 - i * 4) // 2
            if 52 <= x <= 108:
                dot(im, x, y, GN[0])
    for y, c in ((46, GN[1]), (47, GN[2]), (48, GN[1])):  # the neck and its three folds
        f(im, (73, y, 86, y), c)
    f(im, (73, 45, 86, 45), GN[2])
    # the head: the hair a cap of curls with the bump on top, long ears, the face
    f(im, (75, 16, 84, 20), NT[3])
    f(im, (70, 21, 89, 27), NT[3])
    f(im, (71, 20, 88, 20), NT[3])
    for y in range(17, 28, 2):
        for x in range(71 + (y % 4), 89, 4):
            if im.getpixel((x, y)) == NT[3]:
                dot(im, x, y, ST[1])
    for x0, lit_c in ((67, GN[3]), (90, GN[1])):            # the ears, their lobes long
        f(im, (x0, 29, x0 + 2, 44), GN[2])
        f(im, (x0 + (0 if x0 < 80 else 2), 29, x0 + (0 if x0 < 80 else 2), 44), lit_c)
        f(im, (x0 + 1, 32, x0 + 1, 40), GN[0])
    hl.stamp(im, hl.pixmap(BUDDHA_FACE, {'f': GN[2], 'l': GN[3], 's': GN[1], 'e': NT[1], 'g': GD[2], 'm': GN[0]}), 70, 28)
    # his right hand raised, palm out (the viewer's left), the wide sleeve under it
    f(im, (46, 64, 60, 76), GN[1])
    for y in range(66, 77, 3):
        f(im, (47, y, 59, y), GN[0])
    f(im, (49, 50, 58, 65), GN[3])
    for x in (51, 54, 57):
        f(im, (x, 50, x, 55), GN[1])
    f(im, (59, 57, 60, 61), GN[3])              # the thumb
    f(im, (58, 56, 58, 65), GN[2])
    # crossed legs, lit along their tops
    for y in range(74, 91):                     # rounded at the knees
        inset = max(0, 3 - (y - 74), y - 87)
        f(im, (34 + inset, y, 125 - inset, y), GN[1])
    f(im, (37, 74, 122, 74), GN[3])
    f(im, (36, 75, 123, 75), GN[2])
    f(im, (35, 76, 124, 76), GN[2])
    for y in (80, 85):
        f(im, (40, y, 70, y), GN[0])
        f(im, (90, y, 120, y), GN[0])
    f(im, (34, 77, 34, 87), GN[2])
    f(im, (125, 77, 125, 87), GN[0])
    # his left hand open on his knee (the viewer's right), palm up
    f(im, (98, 76, 110, 82), GN[3])
    for x in (101, 104, 107):
        f(im, (x, 79, x, 82), GN[2])
    # the lotus dais: the upper tier's petals point up, the lower tier's down
    for x in range(28, 132, 10):
        for i, y in enumerate(range(88, 96)):
            w = min(4, 1 + i)
            f(im, (x + 5 - w, y, x + 4 + w, y), GN[1])
            dot(im, x + 5 - w, y, GN[3]); dot(im, x + 4 + w, y, GN[0])
        dot(im, x + 4, 88, GN[3])
    # the stone platform under him, the floor row
    f(im, (0, 96, 159, 103), ST[4])
    for y in range(104, 126):
        f(im, (0, y, 159, y), ST[2] if (y - 104) % 7 == 6 else ST[3])
    for y0 in range(104, 125, 7):
        for x in range((y0 // 7 % 2) * 8 + 4, 160, 16):
            f(im, (x, y0, x, min(y0 + 5, 125)), ST[2])
    f(im, (0, 126, 159, 127), ST[1])
    for x in range(28, 132, 10):
        for i, y in enumerate(range(96, 104)):
            w = max(1, 4 - i // 2)
            f(im, (x + 5 - w, y, x + 4 + w, y), GN[1])
            dot(im, x + 5 - w, y, GN[3]); dot(im, x + 4 + w, y, GN[0])
    f(im, (28, 96, 131, 96), GN[3])
    # a tall bronze vase of gilt lotus at each end of the platform
    for x0 in (6, 136):
        f(im, (x0 + 8, 54, x0 + 9, 66), GD[1])               # the stalks
        f(im, (x0 + 3, 60, x0 + 4, 66), GD[1])
        f(im, (x0 + 13, 58, x0 + 14, 66), GD[1])
        f(im, (x0 + 6, 52, x0 + 11, 57), GD[2])              # the flower, its buds and a leaf
        dot(im, x0 + 7, 52, CR[3])
        f(im, (x0 + 1, 57, x0 + 5, 60), GD[2])
        f(im, (x0 + 12, 55, x0 + 17, 58), GD[1])
        dot(im, x0 + 12, 55, GD[2])
        f(im, (x0 + 4, 67, x0 + 13, 67), GN[3])              # the rim
        f(im, (x0 + 6, 68, x0 + 11, 75), GN[1])              # the neck
        dot(im, x0 + 6, 68, GN[2])
        f(im, (x0 + 2, 76, x0 + 15, 96), GN[1])              # the body
        f(im, (x0 + 2, 76, x0 + 3, 96), GN[3])
        f(im, (x0 + 14, 76, x0 + 15, 96), GN[0])
        f(im, (x0 + 4, 84, x0 + 13, 85), GD[1])              # a gilt band
        f(im, (x0, 97, x0 + 17, 100), GN[0])                 # the foot
        f(im, (x0, 97, x0 + 17, 97), GN[2])
    return im


def daibutsu_pillar(hole=False):
    def build():
        im = hl.canvas(32, 96)
        f(im, (6, 2, 25, 5), TIMBER[2])         # the capital block
        f(im, (6, 2, 25, 2), TIMBER[4])
        f(im, (25, 3, 25, 5), TIMBER[1])
        for x0, x1, c in ((8, 10, TIMBER[4]), (11, 16, TIMBER[3]), (17, 21, TIMBER[2]), (22, 23, TIMBER[1])):
            f(im, (x0, 6, x1, 88), c)           # the shaft, round, lit from the left
        for x in (13, 19):                      # the stave seams
            f(im, (x, 6, x, 88), TIMBER[1])
        for y in (18, 42, 64):                  # the iron hoops
            f(im, (8, y, 23, y + 2), ST[1])
            dot(im, 9, y, ST[3])
        f(im, (5, 89, 26, 94), ST[3])           # the stone base
        f(im, (5, 89, 26, 89), ST[4])
        f(im, (26, 90, 26, 94), ST[2])
        f(im, (5, 94, 26, 94), ST[2])
        if hole:                                # the hole through its foot, worn pale round the edge
            f(im, (10, 71, 21, 87), TIMBER[5])
            f(im, (11, 72, 20, 87), NT[2])
            f(im, (13, 74, 19, 84), NT[3])
            f(im, (11, 72, 11, 87), TIMBER[1])
            f(im, (12, 85, 20, 87), ST[2])
        hl.outline(im)
        return im
    return build


def daibutsuden_saisen():
    """1x1: the offering box: a slatted top seen from above, a boarded front, iron corner straps, a gilt roundel."""
    im = hl.canvas(32, 32)
    f(im, (3, 7, 28, 15), TIMBER[1])            # the top's rim
    f(im, (3, 7, 28, 7), TIMBER[2])
    for y in range(9, 15, 2):                   # slats over the dark
        f(im, (5, y, 26, y), TIMBER[4])
        f(im, (5, y + 1, 26, y + 1), NT[2])
    f(im, (3, 16, 28, 27), TIMBER[2])           # the boarded front
    for y in (19, 23):
        f(im, (3, y, 28, y), TIMBER[1])
    f(im, (3, 16, 28, 16), TIMBER[4])
    for x in (3, 26):                           # the iron straps
        f(im, (x, 16, x + 2, 27), ST[1])
    f(im, (14, 20, 17, 23), GD[1])              # the roundel
    f(im, (14, 20, 16, 20), GD[2])
    for x in (4, 25):                           # the feet
        f(im, (x, 28, x + 2, 29), TIMBER[1])
    hl.outline(im)
    return im


def akarenga_model():
    """1x2: the hall in miniature under a glass box on a timber plinth: a stone base, the red-brick body with two
    rows of windows, a slate roof, the centre gable and the green dome on its drum."""
    im = hl.canvas(32, 64)
    f(im, (4, 14, 27, 43), BL[5])               # the glass box
    f(im, (4, 14, 27, 14), ST[4])
    f(im, (4, 14, 4, 43), ST[4])
    f(im, (27, 14, 27, 43), ST[4])
    f(im, (4, 43, 27, 43), ST[3])
    f(im, (7, 39, 24, 42), ST[3])               # the stone base
    f(im, (7, 39, 24, 39), ST[4])
    f(im, (8, 29, 23, 38), RD[1])               # the brick body, lit on its left
    f(im, (8, 29, 9, 38), RD[2])
    for y in (31, 35):                          # two rows of windows
        for x in range(10, 23, 3):
            f(im, (x, y, x, y + 1), CR[3])
    f(im, (7, 26, 24, 28), ST[1])               # the slate roof
    f(im, (7, 26, 24, 26), ST[2])
    for i in range(4):                          # the centre gable
        f(im, (13 + i // 2, 25 - i, 18 - i // 2, 25 - i), RD[1])
        dot(im, 13 + i // 2, 25 - i, RD[2])
    f(im, (14, 19, 17, 21), ST[2])              # the drum
    f(im, (13, 17, 18, 18), GN[2])              # the dome
    f(im, (14, 16, 17, 16), GN[3])
    f(im, (13, 17, 14, 17), GN[3])
    dot(im, 15, 15, GD[2])                      # its finial
    for x, y0 in ((6, 20), (21, 16)):           # the glare on the glass
        for i in range(4):
            dot(im, x + i, y0 + 6 - 2 * i, CR[3])
    lit(im, 5, 44, 26, 61, TIMBER[2], TIMBER[4], TIMBER[0])     # the plinth
    f(im, (11, 50, 20, 54), CR[2])              # its label card
    f(im, (12, 52, 19, 52), CR[0])
    hl.outline(im)
    return im


def daibutsuden_jokoro():
    """1x1: the incense burner: a bronze bowl on three legs, ash across its top, five sticks burning in it."""
    im = hl.canvas(32, 32)
    for x, top in ((10, 4), (13, 2), (16, 3), (19, 5), (22, 3)):    # the sticks, their tips glowing
        f(im, (x, top + 1, x, 11), RD[1])
        dot(im, x, top, OR[3])
    f(im, (7, 10, 24, 12), ST[3])               # the ash
    f(im, (5, 12, 26, 13), GN[3])               # the rim
    f(im, (5, 14, 26, 22), GN[1])               # the bowl
    f(im, (5, 14, 6, 21), GN[2])
    f(im, (25, 14, 26, 22), GN[0])
    f(im, (7, 22, 24, 22), GN[0])
    f(im, (14, 16, 17, 19), GD[1])              # the gilt boss
    dot(im, 14, 16, GD[2])
    for x in (7, 15, 23):                       # three legs
        f(im, (x, 23, x + 1, 29), GN[0])
        dot(im, x, 23, GN[2])
    hl.outline(im)
    return im


def tokeidai_wall_on(im, w):
    """The Clock Tower's wall across a canvas `w` px wide, 64 tall: the foyer's cornice, white weatherboards, a
    green rail, a painted green wainscot of upright boards, the skirting."""
    W = TIMBER
    f(im, (0, 0, w - 1, 3), W[1])               # the cornice
    f(im, (0, 0, w - 1, 0), W[3])
    f(im, (0, 3, w - 1, 3), W[0])
    f(im, (0, 4, w - 1, 39), CR[3])             # the weatherboards
    f(im, (0, 4, w - 1, 4), CR[2])
    for y in range(10, 40, 6):                  # the lap under each board
        f(im, (0, y, w - 1, y), CR[2])
    f(im, (0, 40, w - 1, 40), GN[2])            # the rail
    f(im, (0, 41, w - 1, 41), GN[0])
    f(im, (0, 42, w - 1, 60), GN[2])            # the wainscot
    for x in range(0, w, 4):
        f(im, (x, 42, x, 60), GN[1])
        f(im, (x + 1, 42, x + 1, 60), GN[3])
    f(im, (0, 61, w - 1, 61), W[1])             # the skirting
    f(im, (0, 62, w - 1, 63), W[0])


def tokeidai_wall():
    """1x2, the back wall; tiles sideways and fills its cells."""
    im = hl.canvas(32, 64)
    tokeidai_wall_on(im, 32)
    return im


def wheel(im, cx, cy, r):
    """A brass wheel of the movement: a 2 px rim shaded to the lower right, teeth, a cross of spokes, a hub."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if (r - 2) ** 2 < d <= r * r:
                if d > (r - 1) ** 2 and (x + y) % 2:
                    continue                    # the teeth
                dot(im, x, y, GD[1] if (x - cx) + (y - cy) > 0 else GD[2])
    f(im, (cx - r + 2, cy, cx + r - 2, cy), GD[1])
    f(im, (cx, cy - r + 2, cx, cy + r - 2), GD[1])
    f(im, (cx - 1, cy - 1, cx, cy), GD[2])


def tokeidai_works():
    """3x2: the wall with the clock's movement in a glazed bay: an iron bed on A-legs, three brass wheels, the
    escape wheel and a setting dial, the pendulum below, two weights on their cables, glazing bars and glare."""
    im = hl.canvas(96, 64)
    tokeidai_wall_on(im, 96)
    lit(im, 6, 5, 89, 60, TIMBER[3], TIMBER[4], TIMBER[1])      # the frame
    f(im, (9, 8, 86, 31), NT[3])                # the bay, in two tones of dark
    f(im, (9, 32, 86, 57), NT[2])
    for cx in (28, 67):                         # the A-legs
        for y in range(33, 57):
            s = (y - 33) // 3
            dot(im, cx - s, y, ST[2]); dot(im, cx - s - 1, y, ST[2])
            dot(im, cx + s, y, ST[1]); dot(im, cx + s + 1, y, ST[1])
    f(im, (20, 30, 75, 32), ST[3])              # the bed plate
    f(im, (20, 30, 75, 30), ST[4])
    f(im, (20, 32, 75, 32), ST[2])
    wheel(im, 30, 22, 8)
    wheel(im, 47, 20, 10)
    wheel(im, 64, 23, 7)
    wheel(im, 56, 11, 3)                        # the escape wheel
    for y in range(10, 19):                     # the setting dial
        for x in range(14, 23):
            if (x - 18) ** 2 + (y - 14) ** 2 <= 16:
                dot(im, x, y, CR[3])
    f(im, (18, 11, 18, 14), hl.INK)
    f(im, (18, 14, 20, 14), hl.INK)
    f(im, (47, 33, 48, 50), GD[1])              # the pendulum
    for y in range(48, 57):
        for x in range(43, 53):
            d = (x - 47.5) ** 2 + (y - 52) ** 2
            if d <= 16:
                dot(im, x, y, GD[1] if x + y > 101 else GD[2])
    dot(im, 46, 50, CR[3])
    for x, y1 in ((78, 40), (82, 46)):          # the weights on their cables
        f(im, (x, 9, x, y1), ST[3])
        f(im, (x - 1, y1 + 1, x + 1, y1 + 8), ST[2])
        dot(im, x - 1, y1 + 1, ST[3])
    for x in (34, 60):                          # the glazing bars
        f(im, (x, 8, x + 1, 57), TIMBER[3])
    for x0, y0 in ((12, 30), (64, 56)):         # the glare, slanted
        for i in range(14):
            for g in (0, 1):
                x, y = x0 + i + g, y0 - i
                if 9 <= x <= 86 and 8 <= y <= 57:
                    dot(im, x, y, GLARE)
    return im


def tokeidai_window():
    """1x2: the wall with a small window onto the pendulum's shaft, the pendulum in mid-swing, a timber sill."""
    im = hl.canvas(32, 64)
    tokeidai_wall_on(im, 32)
    lit(im, 5, 9, 26, 37, TIMBER[3], TIMBER[4], TIMBER[1])      # the frame
    f(im, (8, 12, 23, 34), NT[2])               # the shaft
    for y in range(12, 28):                     # the rod, swung east
        x = 15 + (y - 12) // 4
        f(im, (x, y, x + 1, y), GD[1])
    for y in range(27, 34):                     # the bob
        for x in range(17, 24):
            d = (x - 20) ** 2 + (y - 30) ** 2
            if d <= 9:
                dot(im, x, y, GD[1] if x + y > 50 else GD[2])
    dot(im, 19, 29, CR[3])
    for i in range(5):                          # the glare
        dot(im, 9 + i, 17 - i, GLARE); dot(im, 10 + i, 17 - i, GLARE)
    f(im, (3, 38, 28, 38), TIMBER[4])           # the sill
    f(im, (3, 39, 28, 39), TIMBER[1])
    return im


# the two notices' pictures, 18x14: an old photograph of the hall and its tower; a drawing of the dial
PHOTO = hl.pixmap(['ssssssssssssssssss',
                   'sssssssssssssdssss',
                   'ssssssssssssdddsss',
                   'sssssssssssdddddss',
                   'ssssssssssssdwdsss',
                   'sssssssssssdwwwdss',
                   'ssssssssssssdwdsss',
                   'ssssdssssssdddddss',
                   'sssdddsssssdcdcdss',
                   'ssdddddddddddddddd',
                   'sddddddddddddddddd',
                   'sdcdcdcdcdcdcdcdcd',
                   'sddddddddddddddddd',
                   'pppppppppppppppppp'],
                  {'s': CR[1], 'd': CR[0], 'w': CR[3], 'c': TIMBER[1], 'p': TIMBER[1]})


def tokeidai_dial(im, x0, y0):
    """The drawing of the dial into the 18x14 box at (x0, y0): a ring, twelve ticks, the hands at ten past ten."""
    cx, cy = x0 + 9, y0 + 7
    for y in range(y0, y0 + 14):
        for x in range(x0, x0 + 18):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= 36:
                dot(im, x, y, hl.INK if d > 25 else CR[3])
    for dx, dy in ((0, -4), (2, -4), (4, -2), (4, 0), (4, 2), (2, 4), (0, 4), (-2, 4), (-4, 2), (-4, 0),
                   (-4, -2), (-2, -4)):
        dot(im, cx + dx, cy + dy, hl.INK)
    for i in range(4):                          # the minute hand, to two
        dot(im, cx + i, cy - i // 2, hl.INK)
    for i in range(3):                          # the hour hand, to ten
        dot(im, cx - i, cy - i // 2, hl.INK)


def tokeidai_board(picture):
    def draw():
        """1x2: the wall with an exhibit board in a thin timber frame: a picture, a red heading, three lines."""
        im = hl.canvas(32, 64)
        tokeidai_wall_on(im, 32)
        f(im, (4, 7, 27, 37), TIMBER[2])        # the frame
        f(im, (5, 8, 26, 36), CR[2])            # the sheet
        if picture is None:
            tokeidai_dial(im, 7, 10)
        else:
            hl.stamp(im, picture, 7, 10)
        f(im, (7, 26, 20, 26), RD[1])           # the heading
        for y, x1 in ((29, 24), (31, 22), (33, 18)):
            f(im, (7, y, x1, y), ST[2])
        return im
    return draw


def daibutsuden_floor():
    """1x1: nakamise_floor's flags two tones darker. Tiles both ways."""
    im = hl.canvas(32, 32)
    px = im.load()
    for y in range(32):
        off = 8 if y >= 16 else 0
        for x in range(32):
            lx, ly = (x - off) % 16, y % 16
            px[x, y] = ST[1] if lx == 15 or ly == 15 else ST[3] if lx == 0 or ly == 0 else ST[2]
    return im


# ---- inside Himeji Castle's keep (issues #520, #556; tools/generate_houses.py HIMEJI_KEEP) ----
# The house look, as Zuihoden's: ramp tones, TIMBER and the ink, rectangles and single pixels, lit from the upper
# left; gold is GD[0..2], a glint CR[3]. The wall, the rack and the stair share their courses (himeji_courses), so
# they join: a beam, white plaster, a peg rail, dark boards in alternate rows, a skirting, a post every cell.
def himeji_courses(im):
    """The courses every wall piece of the keep shares, on the whole width of `im` (64 rows tall)."""
    w = im.width
    f(im, (0, 0, w - 1, 0), TIMBER[4])          # the beam
    f(im, (0, 1, w - 1, 3), TIMBER[3])
    f(im, (0, 4, w - 1, 5), TIMBER[1])
    f(im, (0, 6, w - 1, 23), CR[3])             # white plaster
    f(im, (0, 6, w - 1, 6), CR[2])
    f(im, (0, 23, w - 1, 23), CR[2])
    f(im, (0, 24, w - 1, 24), TIMBER[4])        # the peg rail
    f(im, (0, 25, w - 1, 25), TIMBER[3])
    f(im, (0, 26, w - 1, 26), TIMBER[1])
    hl.scanlines(im, (0, 27, w - 1, 57), TIMBER[0], TIMBER[1])     # dark boards
    for x in range(7, w, 8):
        f(im, (x, 27, x, 57), NT[2])
    f(im, (0, 58, w - 1, 62), TIMBER[2])        # the skirting
    f(im, (0, 63, w - 1, 63), TIMBER[0])
    for x in range(0, w, 32):                   # a post every cell
        f(im, (x, 6, x + 3, 57), TIMBER[3])
        f(im, (x, 6, x, 57), TIMBER[4])
        f(im, (x + 3, 6, x + 3, 57), TIMBER[1])


def himeji_keep_wall():
    im = hl.canvas(32, 64)
    himeji_courses(im)
    return im


def himeji_keep_rack():
    """2x2: the keep's own rack on the wall: two forked brackets hung from the rail, three spears across them,
    blades east and a red tassel each, and two matchlocks under them, stocks west."""
    im = hl.canvas(64, 64)
    himeji_courses(im)
    for x in (10, 52):                          # the brackets, forked at each spear
        f(im, (x, 27, x + 2, 50), TIMBER[3])
        f(im, (x, 27, x, 50), TIMBER[4])
        for y in (29, 35, 41, 47):
            f(im, (x - 2, y, x - 1, y + 2), TIMBER[3])
            f(im, (x + 3, y, x + 4, y + 2), TIMBER[2])
    for y in (30, 36, 42):                      # three spears, blades east
        f(im, (3, y, 53, y), TIMBER[5])
        f(im, (3, y + 1, 53, y + 1), TIMBER[3])
        f(im, (54, y - 1, 55, y + 2), ST[1])    # the collar
        f(im, (56, y, 61, y + 1), ST[4])        # the blade
        f(im, (56, y, 61, y), ST[5])
        dot(im, 62, y, ST[4])
        f(im, (51, y + 2, 52, y + 4), RD[2])    # the tassel
        dot(im, 51, y + 2, RD[3])
    for y in (48, 53):                          # two matchlocks, stocks west
        f(im, (4, y, 17, y + 2), TIMBER[2])     # the stock
        f(im, (4, y, 17, y), TIMBER[4])
        f(im, (4, y + 2, 7, y + 3), TIMBER[2])  # its butt
        f(im, (18, y, 58, y + 1), TIMBER[3])    # the fore-stock
        f(im, (18, y, 60, y), ST[2])            # the barrel
        f(im, (59, y, 60, y + 1), ST[2])
        for x in (22, 36, 50):
            dot(im, x, y + 1, GD[1])            # brass bands
        f(im, (15, y + 2, 16, y + 3), GD[1])    # the lock
        dot(im, 15, y + 2, CR[3])
    return im


def himeji_keep_edge():
    """1x1: the cut edge of the lookout's floor (#556). Fills, tiles sideways."""
    im = hl.canvas(32, 32)
    floor_cut(im, TIMBER[5], TIMBER[4])
    return im


def himeji_keep_stair_up():
    """1x3, flat (#556): the steep stair up through the lookout's floor. Its top cell is the floor's cut edge
    with the stairwell through it; below, the wall's courses either side of a dark opening, the stair running
    the whole height in it: treads every five rows, lit at the lip, darker as they climb."""
    im = hl.canvas(32, 96)
    floor_cut(im, TIMBER[5], TIMBER[4])
    _on(im, 32, himeji_courses)                 # the wall's two rows
    f(im, (4, 0, 27, 95), NT[2])                # the stairwell and the opening under it
    f(im, (4, 0, 27, 1), NT[1])
    f(im, (28, 56, 31, 95), TIMBER[3])          # its east post
    f(im, (31, 56, 31, 95), TIMBER[1])
    f(im, (0, 56, 3, 95), TIMBER[3])            # and its west, lit
    f(im, (0, 56, 0, 95), TIMBER[4])
    for i, y in enumerate(range(95, 4, -5)):    # the treads, from the floor up into the dark
        lip, face = ((TIMBER[5], TIMBER[4]), (TIMBER[4], TIMBER[3]), (TIMBER[3], TIMBER[1]))[min(2, i // 6)]
        f(im, (6, y - 4, 25, y - 4), lip)
        f(im, (6, y - 3, 25, y - 3), face)
        f(im, (6, y - 2, 25, y - 1), TIMBER[2] if i < 12 else TIMBER[1])
    for x in (5, 26):                           # the strings
        f(im, (x, 2, x, 95), TIMBER[1])
    return im


def himeji_keep_stair_down():
    """1x1: the hatch in the lookout's floor, from above: a timber frame, the stair going down to the south."""
    im = hl.canvas(32, 32)
    f(im, (0, 0, 31, 31), TIMBER[2])            # the frame
    f(im, (0, 0, 31, 1), TIMBER[4])
    f(im, (0, 0, 1, 31), TIMBER[4])
    f(im, (30, 2, 31, 31), TIMBER[1])
    f(im, (2, 30, 31, 31), TIMBER[1])
    f(im, (4, 4, 27, 27), NT[2])                # the well
    tones = ((TIMBER[5], TIMBER[4]), (TIMBER[4], TIMBER[3]), (TIMBER[3], TIMBER[2]), (TIMBER[2], TIMBER[1]),
             (TIMBER[1], NT[2]))
    for i, (lip, tread) in enumerate(tones):    # the treads, lower to the south
        y = 5 + i * 5
        f(im, (6, y, 25, y), lip)
        f(im, (6, y + 1, 25, y + 2), tread)
    f(im, (4, 4, 5, 27), TIMBER[1])             # the strings
    f(im, (26, 4, 27, 27), TIMBER[1])
    return im


def himeji_keep_armour():
    """1x2: a suit of armour seated on its box: a gold disc crest on a ribbed black helmet, a dark mask, a
    cuirass and a skirt of black plates laced in green, gilt fittings; the box with a gold butterfly."""
    im = hl.canvas(32, 64)
    f(im, (13, 4, 18, 9), GD[1])                # the crest, a disc on a stem
    f(im, (14, 3, 17, 3), GD[1])
    f(im, (13, 4, 14, 6), GD[2])
    dot(im, 14, 5, CR[3])
    f(im, (18, 5, 18, 8), GD[0])
    f(im, (15, 10, 16, 11), GD[0])
    for y in range(12, 19):                     # the bowl, ribbed
        f(im, (10, y, 21, y), ST[0] if y % 2 else NT[3])
    f(im, (11, 11, 20, 11), ST[0])
    f(im, (11, 12, 13, 13), ST[1])              # its sheen
    f(im, (9, 19, 22, 19), GD[1])               # the peak
    for i, y in enumerate(range(20, 25)):       # the neck guard, flared, laced
        f(im, (8 - i // 2, y, 23 + i // 2, y), ST[0] if y % 2 else NT[3])
    for x in range(8, 24, 3):
        dot(im, x, 22, GN[3])
    f(im, (13, 20, 18, 25), NT[2])              # the mask
    dot(im, 14, 21, CR[2]); dot(im, 17, 21, CR[2])
    f(im, (14, 24, 17, 24), ST[1])
    f(im, (10, 26, 21, 35), ST[0])              # the cuirass
    for y in range(27, 36, 2):
        f(im, (10, y, 21, y), NT[3])
    for y in (28, 32):
        for x in range(11, 21, 3):
            dot(im, x, y, GN[4])
    f(im, (10, 26, 10, 35), ST[1])
    f(im, (15, 26, 16, 27), GD[1])
    for x0 in (5, 22):                          # the shoulder guards, laced in green
        hl.scanlines(im, (x0, 26, x0 + 4, 35), ST[0], NT[3])
        for y in (28, 31, 34):
            f(im, (x0, y, x0 + 4, y), GN[3])
        dot(im, x0, 26, ST[1])
    for x0 in (9, 13, 17):                      # the skirt of plates
        hl.scanlines(im, (x0, 36, x0 + 3, 43), ST[0], NT[3])
        f(im, (x0, 38, x0 + 3, 38), GN[3])
        f(im, (x0, 41, x0 + 3, 41), GN[4])
    f(im, (4, 44, 27, 59), TIMBER[3])           # the box
    f(im, (4, 44, 27, 44), TIMBER[4])
    f(im, (4, 45, 4, 59), TIMBER[4])
    f(im, (27, 45, 27, 59), TIMBER[2])
    f(im, (4, 59, 27, 59), TIMBER[2])
    f(im, (4, 46, 27, 46), TIMBER[2])
    for x, y in ((4, 47), (25, 47), (4, 57), (25, 57)):
        f(im, (x, y, x + 2, y + 1), ST[1])      # iron corners
    f(im, (12, 50, 14, 52), GD[2])              # the butterfly: two wings, a body
    f(im, (17, 50, 19, 52), GD[2])
    f(im, (13, 53, 14, 54), GD[1]); f(im, (17, 53, 18, 54), GD[1])
    f(im, (15, 50, 16, 54), GD[0])
    hl.outline(im)
    return im


def himeji_keep_model():
    """1x2: the keep in miniature on a table: a stone base, four white storeys stepping in, each under a grey
    roof, window dots, a gable on the second roof, the ridge's two gold dots; the table with a label card."""
    im = hl.canvas(32, 64)
    f(im, (4, 44, 27, 47), TIMBER[4])           # the table
    f(im, (4, 47, 27, 47), TIMBER[3])
    f(im, (4, 48, 27, 51), TIMBER[2])
    f(im, (4, 48, 4, 51), TIMBER[3])
    for x in (5, 25):                           # its legs
        f(im, (x, 52, x + 1, 61), TIMBER[2])
        dot(im, x + 1, 61, TIMBER[1])
    f(im, (11, 49, 20, 50), CR[2])              # the label card
    f(im, (12, 49, 17, 49), CR[1])
    f(im, (6, 37, 25, 43), ST[4])               # the stone base, battered
    f(im, (6, 37, 25, 37), ST[5])
    f(im, (23, 38, 25, 43), ST[3])
    for x in range(8, 24, 4):
        dot(im, x, 40, ST[3])
    # four storeys from the bottom: (wall y0, y1, half), each under its roof
    cx = 16
    for i, (y0, y1, half) in enumerate(((30, 36, 8), (23, 29, 7), (16, 22, 5), (10, 15, 4))):
        f(im, (cx - half, y0 + 2, cx + half - 1, y1), CR[3])
        f(im, (cx + half - 2, y0 + 2, cx + half - 1, y1), CR[2])
        for x in range(cx - half + 2, cx + half - 2, 3):
            dot(im, x, y0 + 4, NT[3])
        f(im, (cx - half - 2, y0, cx + half + 1, y0 + 1), ST[2])      # the roof
        f(im, (cx - half - 2, y0 + 1, cx + half + 1, y0 + 1), ST[1])  # its eave
        f(im, (cx - half + 1, y0 - 1, cx + half - 2, y0 - 1), ST[2])
    f(im, (cx - 2, 21, cx + 1, 22), ST[2])      # the gable on the second roof
    dot(im, cx - 1, 20, ST[2]); dot(im, cx, 20, ST[2])
    f(im, (cx - 1, 22, cx, 22), CR[3])
    f(im, (cx - 3, 8, cx + 2, 8), ST[2])        # the top ridge
    dot(im, cx - 3, 7, GD[2]); dot(im, cx + 2, 7, GD[2])
    hl.outline(im)
    return im


def himeji_view():
    """The lookout's view south, 256 x 50 (rows 4..53 of the four panes): east on the left. Sky, far hills and
    woods, Koko-en behind its earthen wall, the avenue, the moat, and the castle's white wall from above."""
    im = hl.canvas(256, 64)
    f(im, (0, 4, 255, 11), BL[5])               # the sky
    f(im, (0, 9, 255, 11), BL[4])
    f(im, (150, 6, 186, 7), CR[3]); f(im, (156, 5, 176, 5), CR[3])       # one flat cloud
    f(im, (0, 12, 255, 19), GN[1])              # the far hills and the wood
    for x in range(0, 256):
        top = 12 + int(2 + 2 * math.sin(x / 13.0) + math.sin(x / 5.0))
        f(im, (x, top, x, 15), GN[2])
        if top > 12:
            f(im, (x, 12, x, top - 1), BL[4])
    f(im, (0, 20, 255, 31), GN[3])              # Koko-en: lawn
    for x in range(0, 256, 11):
        f(im, (x, 22 + (x // 11) % 4 * 2, x + 4, 23 + (x // 11) % 4 * 2), GN[4])
    f(im, (0, 31, 255, 31), CR[2])              # its earthen wall
    f(im, (0, 32, 255, 37), ST[3])              # the avenue
    f(im, (0, 32, 255, 32), ST[4])
    for x in range(2, 256, 10):
        f(im, (x, 35, x + 4, 35), CR[3])
    f(im, (0, 38, 255, 45), BL[2])              # the moat
    f(im, (0, 38, 255, 38), CR[2])
    for x in range(3, 254, 9):
        dot(im, x, 40 + (x // 9) % 4, BL[3])
        dot(im, x + 1, 40 + (x // 9) % 4, BL[3])
    f(im, (0, 46, 255, 53), CR[3])              # the castle's white wall from above
    f(im, (0, 46, 255, 48), ST[2])              # its tiled coping
    for x in range(0, 256, 4):
        dot(im, x, 48, ST[3])
    # pane 1 (east): the gatehouse roof over the coping, the bridge across the moat, maples
    f(im, (14, 42, 46, 45), ST[2]); f(im, (18, 40, 42, 41), ST[2]); f(im, (22, 39, 38, 39), ST[1])
    f(im, (14, 45, 46, 45), ST[1])
    f(im, (48, 37, 55, 45), TIMBER[3]); f(im, (48, 37, 48, 45), TIMBER[4])
    for x0, y0 in ((6, 22), (26, 21), (52, 24)):
        f(im, (x0, y0, x0 + 6, y0 + 4), RD[1]); f(im, (x0 + 1, y0, x0 + 4, y0), OR[2])
        dot(im, x0 + 3, y0 + 5, TIMBER[1])
    # pane 2: the koi pond and its little bridge
    f(im, (78, 23, 114, 29), BL[2]); f(im, (80, 22, 112, 22), CR[2]); f(im, (80, 30, 112, 30), CR[2])
    f(im, (93, 24, 100, 27), TIMBER[3]); f(im, (93, 24, 100, 24), TIMBER[4])
    dot(im, 84, 26, OR[2]); dot(im, 107, 25, OR[2])
    # pane 3: pines and a stone lantern
    for x0 in (134, 160, 176):
        f(im, (x0, 21, x0 + 9, 24), GN[0]); f(im, (x0 + 2, 20, x0 + 7, 20), GN[1])
        f(im, (x0 + 1, 25, x0 + 8, 27), GN[1])
        f(im, (x0 + 4, 28, x0 + 5, 30), TIMBER[1])
    f(im, (149, 24, 153, 24), ST[4]); f(im, (150, 25, 152, 28), ST[4]); f(im, (149, 29, 153, 30), ST[3])
    dot(im, 151, 26, NT[3])
    # pane 4 (west): the garden's roofed gate in its wall, the moat ending at its bank, woods
    f(im, (206, 24, 224, 26), ST[2]); f(im, (204, 26, 226, 26), ST[1])
    f(im, (208, 27, 222, 31), TIMBER[2]); f(im, (212, 28, 218, 31), NT[2])
    f(im, (236, 38, 255, 45), GN[2]); f(im, (234, 38, 236, 45), CR[2])
    f(im, (232, 20, 255, 30), GN[1])
    for x in range(232, 256, 5):
        dot(im, x, 21, GN[2])
    return im


def himeji_window(n):
    """The builder of pane n (1..4) of the lookout: its quarter of the view under the beam, over the sill."""
    def build():
        im = hl.canvas(64, 64)
        im.paste(himeji_view().crop((64 * (n - 1), 0, 64 * n, 64)), (0, 0))
        f(im, (0, 0, 63, 0), TIMBER[4])         # the beam
        f(im, (0, 1, 63, 2), TIMBER[3])
        f(im, (0, 3, 63, 3), TIMBER[1])
        f(im, (0, 54, 63, 54), TIMBER[5])       # the sill
        f(im, (0, 55, 63, 56), TIMBER[3])
        hl.scanlines(im, (0, 57, 63, 62), TIMBER[0], TIMBER[1])
        f(im, (0, 63, 63, 63), TIMBER[0])
        f(im, (0, 0, 2, 63), TIMBER[3])         # half a post either side
        f(im, (0, 0, 0, 63), TIMBER[4])
        f(im, (61, 0, 63, 63), TIMBER[3])
        f(im, (63, 0, 63, 63), TIMBER[1])
        return im
    return build


# ---- the open-plan office floor up every tower (issue #551; tools/generate_houses.py OFFICE) ----------------
# The house look: house_look.RAMPS tones, the Izakaya's TIMBER and the ink, rectangles and single pixels, lit from
# the upper left, nothing lit yellow. The panes and the rug fill their cells; the rest is edged in ink. The beer
# fridge is the konbini cooler (tools/generate_cooler_art.py draw) restocked.
# The towers across the avenue: (left x, top y, width, front ramp, its tones (shade, face, light), window dot tone)
OP_TOWERS = [(4, -2, 30, ST, (2, 3, 4), BL[5]), (40, 14, 18, ST, (1, 2, 3), BL[4]), (66, 4, 26, BL, (2, 3, 4), BL[5]),
             (100, 22, 22, ST, (3, 4, 5), ST[2]), (128, -2, 34, BL, (1, 2, 3), BL[4]), (170, 10, 20, ST, (2, 3, 4), BL[5]),
             (196, 26, 16, CR, (1, 2, 3), ST[2]), (218, 2, 28, ST, (1, 2, 3), BL[4]), (254, 16, 22, BL, (2, 3, 4), BL[5]),
             (284, -2, 32, ST, (2, 3, 4), BL[5])]
# the lower roofs between them: (left x, top y, right x)
OP_ROOFS = [(30, 34, 46), (56, 38, 70), (88, 32, 104), (120, 36, 132), (160, 30, 174), (186, 38, 222), (244, 34, 258), (274, 38, 290)]


def openplan_view():
    """320x64: the five panes' view, the towers across the avenue from the second floor, drawn once. Rows 7..57 show;
    the rest is under the cornice and the skirting."""
    im = hl.canvas(320, 64)
    f(im, (0, 0, 319, 22), BL[4])               # the sky, paler down to the roofs
    f(im, (0, 23, 319, 63), BL[5])
    for x0, y0, n in ((50, 11, 22), (176, 16, 16), (262, 9, 18)):    # a cloud or two
        f(im, (x0, y0, x0 + n, y0 + 2), CR[3])
        f(im, (x0 + 4, y0 - 2, x0 + n - 6, y0 - 1), CR[3])
        f(im, (x0 + 1, y0 + 3, x0 + n - 1, y0 + 3), BL[5])
    for x0, y0, x1 in OP_ROOFS:                 # the low blocks behind
        lit(im, x0, y0, x1, 51, ST[3], ST[4], ST[2])
        f(im, (x0, y0, x1, y0 + 1), ST[1])      # a parapet
        for y in range(y0 + 5, 50, 5):
            for x in range(x0 + 3, x1 - 1, 4):
                f(im, (x, y, x + 1, y + 1), NT[3])
    for x0, y0, w, ramp, (lo, mid, hi), lights in OP_TOWERS:
        x1 = x0 + w - 1
        lit(im, x0, max(y0, 0), x1, 51, ramp[mid], ramp[hi], ramp[lo])
        if y0 > 0:                              # its crown: a dark band, a mast on the tallest
            f(im, (x0, y0, x1, y0 + 1), ramp[lo])
        for y in range(max(y0, 0) + 4, 50, 4):  # rows of window dots, the glass catching the sky
            for x in range(x0 + 3, x1 - 2, 3):
                dot(im, x, y, lights)
                dot(im, x, y + 1, ramp[lo])
        f(im, (x1 - 1, max(y0, 0), x1, 51), ramp[lo])    # its shaded side
    f(im, (0, 50, 319, 51), ST[2])              # the far kerb
    for x in range(0, 320, 8):                  # the crowns of the street trees along the avenue
        h = 4 + (x * 7) % 3
        f(im, (x, 57 - h, x + 7, 57), GN[3])
        f(im, (x + 1, 56 - h, x + 6, 56 - h), GN[3])
        f(im, (x + 1, 57 - h, x + 4, 57 - h), GN[4])
        f(im, (x + 1, 58 - h, x + 2, 59 - h), GN[4])
        f(im, (x + 7, 57 - h, x + 7, 57), GN[2])
        dot(im, x + 5, 59 - h, GN[2])
    return im


def openplan_window(n):
    """2x2: pane `n` of five, openplan_view's fifth under the lobby wall's cornice, over its skirting, so a pane joins
    lobby-wall with no step, half a steel mullion each side and the glare slanting across the glass."""
    def build():
        im, d = canvas(2, 2)
        lobby_wall_frame(d, 64)
        im.paste(openplan_view().crop((64 * (n - 1), 7, 64 * n, 58)), (0, 7))
        for i in range(8, 44):                  # the glare: a slant across the glass, broken where it fades
            if i % 9 < 6:
                dot(im, 16 + i, 57 - i, BL[5])
                dot(im, 17 + i, 57 - i, BL[5])
        f(im, (0, 7, 63, 7), ST[1])             # the head of the frame, the sill
        f(im, (0, 56, 63, 57), ST[3]); f(im, (0, 56, 63, 56), ST[4])
        f(im, (0, 7, 1, 57), ST[1]); f(im, (0, 7, 0, 57), ST[2])    # half a mullion either side, lit on the left
        f(im, (62, 7, 63, 57), ST[1]); f(im, (63, 7, 63, 57), ST[0])
        return im
    return build


# the beer fridge's shelves, as generate_cooler_art.SHELVES: brown and green bottles, gold cans, a few colas
_BROWN, _GREENB, _CAN = (TIMBER[3], TIMBER[1]), (GN[3], GN[2]), (GD[2], GD[1])
OP_BEER = [
    (7, [(_BROWN, GD[1], (CR[3], CR[2]))] * 4 + [(_GREENB, GD[1], (GD[2], GD[1]))] * 4),
    (5, [(_CAN, None, (RD[2], RD[1]))] * 5 + [(_CAN, None, (CR[3], CR[2]))] * 3),
    (7, [(_GREENB, GD[1], (CR[3], CR[2]))] * 3 + [(_BROWN, GD[1], (RD[2], RD[1]))] * 5),
    (5, [(_CAN, None, (BL[3], BL[2]))] * 3 + [(_BROWN, None, (CR[3], CR[2]))] * 2 + [(_CAN, None, (RD[2], RD[1]))] * 3),
]


def openplan_plate(d):
    """The fridge's plate: gold, a white wordmark of dashes."""
    d.rectangle([3, 9, 28, 11], fill=GD[2])
    d.line([(3, 9), (28, 9)], fill=hl.rgb('e3c587')); d.line([(3, 11), (28, 11)], fill=GD[1])   # the cooler's gold, not lit yellow
    for x in (7, 8, 10, 11, 12, 14, 15, 17, 18, 19, 21, 22, 24):
        d.point((x, 10), CR[3])


def openplan_beer_fridge():
    """1x2: the konbini cooler's cabinet stocked with beer under a gold plate."""
    import generate_cooler_art
    return generate_cooler_art.draw(OP_BEER, openplan_plate)


def openplan_beanbag(ramp, east):
    """1x1: a beanbag slumped on the floor, its back humped up on the west side and the dent where you sit to the
    east of it, lit from the upper left; east=True draws its mirror, the one east of the table."""
    def build():
        im = hl.canvas(32, 32)
        # (centre x, centre y, half width, half height): the heap, the hump of its back, the dent
        heap, hump, dent = (16, 20, 13.5, 9.5), (10, 13, 7.5, 8), (19, 17, 6, 4)
        inside = lambda e, x, y: ((x - e[0]) / e[2]) ** 2 + ((y - e[1]) / e[3]) ** 2 <= 1
        for y in range(32):
            for x in range(32):
                on = [e for e in (hump, heap) if inside(e, x + 0.5, y + 0.5)]
                if not on:
                    continue
                e = on[0]                       # the hump stands in front of the heap's back
                slope = (x + 0.5 - e[0]) / e[2] + (y + 0.5 - e[1]) / e[3]
                c = ramp[3] if slope < -1.0 else ramp[1] if slope > 0.9 else ramp[2]
                if e is heap and inside(dent, x + 0.5, y + 0.5):
                    lip = (x + 0.5 - dent[0]) / dent[2] + (y + 0.5 - dent[1]) / dent[3]
                    c = ramp[0] if lip < -0.6 else ramp[1] if lip < 0.9 else ramp[2]
                dot(im, x, y, c)
        for x, y in ((8, 8), (9, 8), (7, 9)):   # a shine on the hump
            dot(im, x, y, CR[3] if ramp is not RD else PK[3])
        hl.outline(im)
        return im.transpose(Image.FLIP_LEFT_RIGHT) if east else im
    return build


def openplan_pingpong():
    """3x2: a table-tennis table seen from the front: a blue top with its white edge and centre lines, the net across
    its middle, two bats and a ball on it, the end of the top in shade, steel legs."""
    im = hl.canvas(96, 64)
    lit(im, 4, 14, 91, 45, BL[2], BL[3], BL[1])  # the top
    f(im, (4, 14, 91, 14), ST[5]); f(im, (4, 45, 91, 45), ST[5])            # the white edge lines
    f(im, (4, 14, 4, 45), ST[5]); f(im, (91, 14, 91, 45), ST[5])
    f(im, (5, 29, 90, 29), ST[5])                # the centre line, end to end
    f(im, (4, 46, 91, 49), BL[1]); f(im, (4, 49, 91, 49), BL[0])             # the end of the top
    f(im, (47, 8, 48, 45), ST[5])                # the net: its tape, its mesh, a post at each end
    f(im, (46, 9, 46, 45), ST[2])
    for y in range(11, 46, 3):
        dot(im, 47, y, ST[3])
    f(im, (45, 8, 46, 14), ST[1]); f(im, (45, 44, 46, 50), ST[1])
    for x0, y0 in ((16, 20), (70, 33)):          # two bats, a red face and a timber handle
        f(im, (x0 + 1, y0, x0 + 6, y0 + 7), RD[2]); f(im, (x0, y0 + 1, x0 + 7, y0 + 6), RD[2])
        f(im, (x0 + 1, y0 + 1, x0 + 3, y0 + 1), RD[3]); f(im, (x0 + 1, y0 + 1, x0 + 1, y0 + 3), RD[3])
        f(im, (x0 + 7, y0 + 4, x0 + 7, y0 + 6), RD[1]); f(im, (x0 + 4, y0 + 7, x0 + 6, y0 + 7), RD[1])
        f(im, (x0 + 3, y0 + 8, x0 + 4, y0 + 11), TIMBER[3]); f(im, (x0 + 4, y0 + 9, x0 + 4, y0 + 11), TIMBER[1])
    f(im, (60, 21, 61, 22), CR[3]); dot(im, 61, 22, OR[3])                   # the ball
    for x in (10, 84):                           # the legs and their braces
        f(im, (x, 50, x + 2, 61), ST[2]); f(im, (x, 50, x, 61), ST[3])
        f(im, (x - 1, 61, x + 3, 61), ST[1])
    f(im, (13, 55, 83, 56), ST[1]); f(im, (13, 55, 83, 55), ST[2])
    hl.outline(im)
    return im


def openplan_rug():
    """1x1: a woven rug in muted blue, a twill that repeats both ways with no border."""
    im = hl.canvas(32, 32)
    f(im, (0, 0, 31, 31), ST[2])
    for y in range(32):
        for x in range(32):
            if (x + 2 * y) % 8 == 0:
                dot(im, x, y, ST[3])
            elif (x + 2 * y) % 8 == 4 and y % 2:
                dot(im, x, y, BL[1])
    for y in (7, 23):                            # two bands of a darker weft
        f(im, (0, y, 31, y), NT[3])
    return im

SPRITES = {      # key: (builder, tileNames label)
    'home-tatami-green_w': (tatami('green', 'w'), 'home-tatami'),
    'home-tatami-green_e': (tatami('green', 'e'), 'home-tatami'),
    'home-tatami-gold_w': (tatami('gold', 'w'), 'home-tatami'),
    'home-tatami-gold_e': (tatami('gold', 'e'), 'home-tatami'),
    'home-genkan_0_0': (genkan, 'home-genkan'),
    'home-agari_0_0': (agari, 'home-agari'),
    'home-wall-sand_0_0': (plaster('sand'), 'home-wall'),
    'home-wall-moss_0_0': (plaster('moss'), 'home-wall'),
    'home-wall-shoji_0_0': (shoji, 'home-wall-shoji'),
    'home-wall-fusuma_0_0': (fusuma, 'home-wall-fusuma'),
    'home-wall-window-sand_0_0': (wall_window('sand'), 'home-wall-window'),
    'home-wall-window-moss_0_0': (wall_window('moss'), 'home-wall-window'),
    'home-tokonoma_0_0': (tokonoma, 'home-tokonoma'),
    'home-tansu_0_0': (tansu, 'home-tansu'),
    'home-bookshelf_0_0': (bookshelf, 'home-bookshelf'),
    'home-souvenir-shelf_0_0': (souvenir_shelf, 'home-souvenir-shelf'),
    'home-tv_0_0': (tv, 'home-tv'),
    'home-fridge_0_0': (fridge, 'home-fridge'),
    'home-kitchen_0_0': (kitchen, 'home-kitchen'),
    'home-kotatsu-red_0_0': (kotatsu(RED, RED_HI, RED_LO), 'home-kotatsu'),
    'home-kotatsu-indigo_0_0': (kotatsu(INDIGO, INDIGO_HI, INDIGO_LO), 'home-kotatsu'),
    'home-table_0_0': (low_table, 'home-table'),
    'home-irori_0_0': (irori, 'home-irori'),
    'home-futon-blue_0_0': (futon(SKY, SKY_HI, SKY_LO), 'home-futon'),
    'home-futon-rose_0_0': (futon(ROSE, ROSE_HI, ROSE_LO), 'home-futon'),
    'home-bed_0_0': (bed, 'home-bed'),
    'home-stove_0_0': (stove, 'home-stove'),
    'home-andon_0_0': (andon, 'home-andon'),
    'home-getabako_0_0': (getabako, 'home-getabako'),
    'home-zabuton-red_0_0': (zabuton(RED, RED_HI, RED_LO), 'home-zabuton'),
    'home-zabuton-indigo_0_0': (zabuton(INDIGO, INDIGO_HI, INDIGO_LO), 'home-zabuton'),
    'home-zabuton-green_0_0': (zabuton(GREEN, GREEN_HI, GREEN_LO), 'home-zabuton'),
    'home-shoes-a_0_0': (shoes([(4, 5, INDIGO, WHITE, False), (18, 16, RED, WOOD, True)]), 'home-shoes'),
    'home-shoes-b_0_0': (shoes([(17, 4, RED_LO, STONE_DK, False), (3, 17, GREEN, WHITE, False)]), 'home-shoes'),
    'home-doormat_0_0': (doormat, 'home-doormat'),
    'lobby-floor_a': (lobby_floor('a'), 'lobby-floor'),
    'lobby-floor_b': (lobby_floor('b'), 'lobby-floor'),
    'lobby-mat_0_0': (lobby_mat, 'lobby-mat'),
    'lobby-wall_0_0': (lobby_wall, 'lobby-wall'),
    'lobby-lift_0_0': (lobby_lift, 'lobby-lift'),
    'tsutenkaku-in-lift_0_0': (lambda: tower_lift(GD), 'tsutenkaku-in-lift'),
    'tokyo-tower-in-lift_0_0': (lambda: tower_lift(RD), 'tokyo-tower-in-lift'),
    'tokyo-tower-in-wall-gifts_0_0': (tokyo_tower_gifts, 'tokyo-tower-in-wall-gifts'),
    'lobby-directory_0_0': (lobby_directory, 'lobby-directory'),
    'lobby-desk_0_0': (lobby_desk, 'lobby-desk'),
    'lobby-sofa_0_0': (lobby_sofa(False), 'lobby-sofa'),
    'lobby-sofa-back_0_0': (lobby_sofa(True), 'lobby-sofa'),
    'lobby-table_0_0': (lobby_table, 'lobby-table'),
    'lobby-plant_0_0': (lobby_plant, 'lobby-plant'),
    'office-desk-computer_0_0': (office_desk_computer, 'office-desk-computer'),
    'office-chair_0_0': (office_chair, 'office-chair'),
    'karaoke-in-floor-a_0_0': (karaoke_floor('a'), 'karaoke-in-floor'),
    'karaoke-in-floor-b_0_0': (karaoke_floor('b'), 'karaoke-in-floor'),
    'karaoke-in-mat_0_0': (karaoke_mat, 'karaoke-in-mat'),
    'karaoke-in-wall_0_0': (karaoke_wall, 'karaoke-in-wall'),
    'karaoke-in-wall-bottles_0_0': (karaoke_bottles, 'karaoke-in-wall-bottles'),
    'karaoke-in-wall-screen_0_0': (karaoke_screen, 'karaoke-in-wall-screen'),
    'karaoke-in-bar_0_0': (karaoke_bar, 'karaoke-in-bar'),
    'karaoke-in-stool_0_0': (karaoke_stool, 'karaoke-in-stool'),
    'karaoke-in-mic_0_0': (karaoke_mic, 'karaoke-in-mic'),
    'karaoke-in-speaker_0_0': (karaoke_speaker, 'karaoke-in-speaker'),
    'karaoke-in-sofa_0_0': (karaoke_sofa, 'karaoke-in-sofa'),
    'karaoke-in-table_0_0': (karaoke_table, 'karaoke-in-table'),
    'omiyage-in-wall_0_0': (omiyage_wall, 'omiyage-in-wall'),
    'omiyage-in-sign_0_0': (omiyage_sign, 'omiyage-in-sign'),
    'omiyage-in-rack_0_0': (omiyage_rack, 'omiyage-in-rack'),
    'omiyage-in-counter_0_0': (omiyage_counter, 'omiyage-in-counter'),
    'omiyage-in-crates_0_0': (omiyage_crates, 'omiyage-in-crates'),
    'omiyage-in-boxes_0_0': (omiyage_boxes, 'omiyage-in-boxes'),
    'drugstore-in-sign_0_0': (drugstore_sign, 'drugstore-in-sign'),
    'drugstore-in-cabinet_0_0': (drugstore_cabinet, 'drugstore-in-cabinet'),
    'drugstore-in-counter_0_0': (drugstore_counter, 'drugstore-in-counter'),
    'drugstore-in-shelf-drinks_0_0': (drugstore_drinks, 'drugstore-in-shelf-drinks'),
    'drugstore-in-shelf-aid_0_0': (drugstore_aid, 'drugstore-in-shelf-aid'),
    'drugstore-in-basket_0_0': (drugstore_basket, 'drugstore-in-basket'),
    'crabshop-floor_0_0': (crab_floor, 'crabshop-floor'),
    'crabshop-wall_0_0': (crab_wall, 'crabshop-wall'),
    'crabshop-noren_0_0': (crab_noren, 'crabshop-noren'),
    'crabshop-tank_0_0': (crab_tank, 'crabshop-tank'),
    'crabshop-ice_0_0': (crab_ice, 'crabshop-ice'),
    'crabshop-counter_0_0': (crab_counter, 'crabshop-counter'),
    'crabshop-crates_0_0': (crab_crates, 'crabshop-crates'),
    'bookshop-in-floor_0_0': (bookshop_floor, 'bookshop-in-floor'),
    'bookshop-in-wall-a_0_0': (bookshop_wall('a'), 'bookshop-in-wall'),
    'bookshop-in-wall-b_0_0': (bookshop_wall('b'), 'bookshop-in-wall'),
    'bookshop-in-shelf_0_0': (bookshop_shelf, 'bookshop-in-shelf'),
    'bookshop-in-table_0_0': (bookshop_table, 'bookshop-in-table'),
    'bookshop-in-counter_0_0': (bookshop_counter, 'bookshop-in-counter'),
    'bookshop-in-pile_0_0': (bookshop_pile, 'bookshop-in-pile'),
    'shateki-in-wall_0_0': (shateki_wall, 'shateki-in-wall'),
    'shateki-in-targets_0_0': (shateki_targets, 'shateki-in-targets'),
    'shateki-in-prizes_0_0': (shateki_prizes, 'shateki-in-prizes'),
    'shateki-in-rack_0_0': (shateki_rack, 'shateki-in-rack'),
    'shateki-in-counter_0_0': (shateki_counter, 'shateki-in-counter'),
    'shateki-in-crate_0_0': (shateki_crate, 'shateki-in-crate'),
    'foyer-in-wall_0_0': (foyer_wall, 'foyer-in-wall'),
    'foyer-in-wall-doors_0_0': (foyer_doors, 'foyer-in-wall-doors'),
    'foyer-in-wall-boxoffice_0_0': (foyer_boxoffice, 'foyer-in-wall-boxoffice'),
    'foyer-in-wall-poster-a_0_0': (foyer_poster(OPERA), 'foyer-in-wall-poster'),
    'foyer-in-wall-poster-b_0_0': (foyer_poster(SWAN), 'foyer-in-wall-poster'),
    'foyer-in-carpet_0_0': (foyer_carpet, 'foyer-in-carpet'),
    'foyer-in-rope_0_0': (foyer_rope, 'foyer-in-rope'),
    'okonomiyaki-in-wall_0_0': (okonomi_wall, 'okonomiyaki-in-wall'),
    'okonomiyaki-in-sign_0_0': (okonomi_sign, 'okonomiyaki-in-sign'),
    'okonomiyaki-in-hood_0_0': (okonomi_hood, 'okonomiyaki-in-hood'),
    'okonomiyaki-in-menu_0_0': (okonomi_menu, 'okonomiyaki-in-menu'),
    'okonomiyaki-in-range_0_0': (okonomi_range, 'okonomiyaki-in-range'),
    'okonomiyaki-in-dresser_0_0': (okonomi_dresser, 'okonomiyaki-in-dresser'),
    'okonomiyaki-in-counter-sauce_0_0': (okonomi_sauce, 'okonomiyaki-in-counter-sauce'),
    'okonomiyaki-in-counter-teppan_0_0': (okonomi_teppan, 'okonomiyaki-in-counter-teppan'),
    'okonomiyaki-in-counter-till_0_0': (okonomi_till, 'okonomiyaki-in-counter-till'),
    'shogi-in-wall_0_0': (shogi_wall, 'shogi-in-wall'),
    'shogi-in-nameboard_0_0': (shogi_nameboard, 'shogi-in-nameboard'),
    'shogi-in-frame_0_0': (shogi_frame, 'shogi-in-frame'),
    'shogi-in-board-a_0_0': (shogi_board('a'), 'shogi-in-board-a'),
    'shogi-in-board-b_0_0': (shogi_board('b'), 'shogi-in-board-b'),
    'shogi-in-desk_0_0': (shogi_desk, 'shogi-in-desk'),
    'shogi-in-shelf_0_0': (shogi_shelf, 'shogi-in-shelf'),
    'chaya-in-wall-bengara_0_0': (chaya_wall('bengara'), 'chaya-in-wall'),
    'chaya-in-wall-gunjo_0_0': (chaya_wall('gunjo'), 'chaya-in-wall'),
    'chaya-in-byobu_0_0': (chaya_byobu, 'chaya-in-byobu'),
    'chaya-in-shelf_0_0': (chaya_shelf, 'chaya-in-shelf'),
    'chaya-in-ro_0_0': (chaya_ro, 'chaya-in-ro'),
    'chaya-in-table_0_0': (chaya_table, 'chaya-in-table'),
    'chaya-in-shamisen_0_0': (chaya_shamisen, 'chaya-in-shamisen'),
    'gyoza-in-wall_0_0': (gyoza_wall, 'gyoza-in-wall'),
    'gyoza-in-menu_0_0': (gyoza_menu, 'gyoza-in-menu'),
    'gyoza-in-noren_0_0': (gyoza_noren, 'gyoza-in-noren'),
    'gyoza-in-grill_0_0': (gyoza_grill, 'gyoza-in-grill'),
    'gyoza-in-shelf_0_0': (gyoza_shelf, 'gyoza-in-shelf'),
    'gyoza-in-counter-a_0_0': (gyoza_counter_a, 'gyoza-in-counter-a'),
    'gyoza-in-counter-b_0_0': (gyoza_counter_b, 'gyoza-in-counter-b'),
    'whisky-in-wall_0_0': (whisky_wall, 'whisky-in-wall'),
    'whisky-in-backbar_0_0': (whisky_backbar, 'whisky-in-backbar'),
    'whisky-in-counter_0_0': (whisky_counter, 'whisky-in-counter'),
    'whisky-in-stool_0_0': (whisky_stool, 'whisky-in-stool'),
    'whisky-in-cask_0_0': (whisky_cask, 'whisky-in-cask'),
    'whisky-in-lamp_0_0': (whisky_lamp, 'whisky-in-lamp'),
    'arcade-in-floor-a_0_0': (arcade_floor('a'), 'arcade-in-floor'),
    'arcade-in-floor-b_0_0': (arcade_floor('b'), 'arcade-in-floor'),
    'arcade-in-mat_0_0': (arcade_mat, 'arcade-in-mat'),
    'arcade-in-wall_0_0': (arcade_wall, 'arcade-in-wall'),
    'arcade-in-wall-sign_0_0': (arcade_wall_sign, 'arcade-in-wall-sign'),
    'arcade-in-wall-prizes_0_0': (arcade_wall_prizes, 'arcade-in-wall-prizes'),
    'arcade-in-counter_0_0': (arcade_counter, 'arcade-in-counter'),
    'arcade-in-cabinet-pink_0_0': (arcade_cabinet('pink'), 'arcade-in-cabinet'),
    'arcade-in-cabinet-blue_0_0': (arcade_cabinet('blue'), 'arcade-in-cabinet'),
    'arcade-in-cabinet-mint_0_0': (arcade_cabinet('mint'), 'arcade-in-cabinet'),
    'arcade-in-crane-pink_0_0': (arcade_crane('pink'), 'arcade-in-crane'),
    'arcade-in-crane-mint_0_0': (arcade_crane('mint'), 'arcade-in-crane'),
    'arcade-in-table_0_0': (arcade_table, 'arcade-in-table'),
    'arcade-in-stool-w_0_0': (arcade_stool, 'arcade-in-stool'),
    'arcade-in-stool-e_0_0': (arcade_stool, 'arcade-in-stool'),
    'nakamise-door_0_0': (nakamise_door, 'nakamise-door'),
    'nakamise-in-floor_0_0': (nakamise_floor, 'nakamise-in-floor'),
    'nakamise-in-wall_0_0': (nakamise_wall, 'nakamise-in-wall'),
    'nakamise-in-sign_0_0': (nakamise_sign, 'nakamise-in-sign'),
    'nakamise-in-stall-fans_0_0': (nakamise_stall_fans, 'nakamise-in-stall-fans'),
    'nakamise-in-stall-cats_0_0': (nakamise_stall_cats, 'nakamise-in-stall-cats'),
    'nakamise-in-counter_0_0': (nakamise_counter, 'nakamise-in-counter'),
    'nakamise-in-senbei_0_0': (nakamise_senbei, 'nakamise-in-senbei'),
    'zuihoden-in-wall_0_0': (zuihoden_wall(), 'zuihoden-in-wall'),
    'zuihoden-in-wall-crest_0_0': (zuihoden_wall(crest=True), 'zuihoden-in-wall-crest'),
    'zuihoden-in-shrine_0_0': (zuihoden_shrine, 'zuihoden-in-shrine'),
    'zuihoden-in-saisen_0_0': (zuihoden_saisen, 'zuihoden-in-saisen'),
    'zuihoden-in-shokudai_0_0': (zuihoden_shokudai, 'zuihoden-in-shokudai'),
    'zuihoden-in-case_0_0': (zuihoden_case, 'zuihoden-in-case'),
    'zuihoden-in-armour_0_0': (zuihoden_armour, 'zuihoden-in-armour'),
    'himeji-keep-in-wall_0_0': (himeji_keep_wall, 'himeji-keep-in-wall'),
    'himeji-keep-in-wall-rack_0_0': (himeji_keep_rack, 'himeji-keep-in-wall-rack'),
    'himeji-keep-in-stair-up_0_0': (himeji_keep_stair_up, 'himeji-keep-in-stair-up'),
    'himeji-keep-in-edge_0_0': (himeji_keep_edge, 'himeji-keep-in-edge'),
    'himeji-keep-in-stair-down_0_0': (himeji_keep_stair_down, 'himeji-keep-in-stair-down'),
    'himeji-keep-in-armour_0_0': (himeji_keep_armour, 'himeji-keep-in-armour'),
    'himeji-keep-in-model_0_0': (himeji_keep_model, 'himeji-keep-in-model'),
    'himeji-keep-in-window-1_0_0': (himeji_window(1), 'himeji-keep-in-window-1'),
    'himeji-keep-in-window-2_0_0': (himeji_window(2), 'himeji-keep-in-window-2'),
    'himeji-keep-in-window-3_0_0': (himeji_window(3), 'himeji-keep-in-window-3'),
    'himeji-keep-in-window-4_0_0': (himeji_window(4), 'himeji-keep-in-window-4'),
    'okayama-keep-in-wall_0_0': (keep_wall, 'okayama-keep-in-wall'),
    'okayama-keep-in-wall-rack_0_0': (keep_rack, 'okayama-keep-in-wall-rack'),
    'okayama-keep-in-stair-up_0_0': (keep_stair_up, 'okayama-keep-in-stair-up'),
    'okayama-keep-in-edge_0_0': (keep_edge, 'okayama-keep-in-edge'),
    'okayama-keep-in-stair-down_0_0': (keep_stair_down, 'okayama-keep-in-stair-down'),
    'okayama-keep-in-armour_0_0': (keep_armour, 'okayama-keep-in-armour'),
    'okayama-keep-in-shachi_0_0': (keep_shachi, 'okayama-keep-in-shachi'),
    'okayama-keep-in-palanquin_0_0': (keep_palanquin, 'okayama-keep-in-palanquin'),
    'okayama-keep-in-window-1_0_0': (keep_window(1), 'okayama-keep-in-window-1'),
    'okayama-keep-in-window-2_0_0': (keep_window(2), 'okayama-keep-in-window-2'),
    'okayama-keep-in-window-3_0_0': (keep_window(3), 'okayama-keep-in-window-3'),
    'okayama-keep-in-window-4_0_0': (keep_window(4), 'okayama-keep-in-window-4'),
    'akarenga-in-wall_0_0': (akarenga_wall, 'akarenga-in-wall'),
    'akarenga-in-wall-portrait-a_0_0': (akarenga_portrait(OFFICIAL), 'akarenga-in-wall-portrait'),
    'akarenga-in-wall-portrait-b_0_0': (akarenga_portrait(ELDER), 'akarenga-in-wall-portrait'),
    'akarenga-in-wall-stair_0_0': (akarenga_stair, 'akarenga-in-wall-stair'),
    'akarenga-in-carpet_0_0': (akarenga_carpet, 'akarenga-in-carpet'),
    'akarenga-in-case_0_0': (akarenga_case, 'akarenga-in-case'),
    'akarenga-in-model_0_0': (akarenga_model, 'akarenga-in-model'),
    'tokeidai-in-wall_0_0': (tokeidai_wall, 'tokeidai-in-wall'),
    'tokeidai-in-wall-works_0_0': (tokeidai_works, 'tokeidai-in-wall-works'),
    'tokeidai-in-wall-window_0_0': (tokeidai_window, 'tokeidai-in-wall-window'),
    'tokeidai-in-wall-board-a_0_0': (tokeidai_board(PHOTO), 'tokeidai-in-wall-board'),
    'tokeidai-in-wall-board-b_0_0': (tokeidai_board(None), 'tokeidai-in-wall-board'),
    'daibutsuden-in-wall_0_0': (daibutsuden_wall, 'daibutsuden-in-wall'),
    'daibutsuden-in-buddha_0_0': (daibutsuden_buddha, 'daibutsuden-in-buddha'),
    'daibutsuden-in-pillar_0_0': (daibutsu_pillar(), 'daibutsuden-in-pillar'),
    'daibutsuden-in-pillar-hole_0_0': (daibutsu_pillar(hole=True), 'daibutsuden-in-pillar-hole'),
    'daibutsuden-in-saisen_0_0': (daibutsuden_saisen, 'daibutsuden-in-saisen'),
    'daibutsuden-in-jokoro_0_0': (daibutsuden_jokoro, 'daibutsuden-in-jokoro'),
    'daibutsuden-in-floor_0_0': (daibutsuden_floor, 'daibutsuden-in-floor'),
    **{f'openplan-window-{n}_0_0': (openplan_window(n), 'openplan-window') for n in range(1, 6)},
    'openplan-beer-fridge_0_0': (openplan_beer_fridge, 'openplan-beer-fridge'),
    'openplan-beanbag-w_0_0': (openplan_beanbag(RD, False), 'openplan-beanbag'),
    'openplan-beanbag-e_0_0': (openplan_beanbag(GN, True), 'openplan-beanbag'),
    'openplan-pingpong_0_0': (openplan_pingpong, 'openplan-pingpong'),
    'openplan-rug_0_0': (openplan_rug, 'openplan-rug'),
}
# Worth looking up at, from the floor in front of him (config game.lookUp.sprites, see "Looking up at
# landmarks" in hud-input-touch.md): a landscape phone's view is shorter than the room (issue #522)
LOOK_UP = {'daibutsuden-in-buddha': 0}


def main():
    built = {}
    for key, (fn, _) in SPRITES.items():
        im = fn()
        repaint(im, SWAP)
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        im.save(f'assets/sprites/{key}.png')
        built[key] = im

    # register so the game loads them: every sprite anchors on the centre of
    # its top-left cell (unrounded - a rounded anchor drifts off the grid)
    cfg = json.load(open('config.json'))
    for key, (_, label) in SPRITES.items():
        im = built[key]
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        cfg.setdefault('tileNames', {})[key] = label
    cfg['game'].setdefault('lookUp', {}).setdefault('sprites', {}).update(LOOK_UP)
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)
    print(f'{len(built)} home, lobby, bar and shop sprites written')

    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        ims = list(built.items())
        sheet = Image.new('RGBA', (1400, 600), rgb('c3c98c'))
        x = y = 12
        row_h = 0
        for key, im in ims:
            if x + im.width + 12 > sheet.width:
                x, y, row_h = 12, y + row_h + 12, 0
            sheet.alpha_composite(im, (x, y)); x += im.width + 12
            row_h = max(row_h, im.height)
        sheet.crop((0, 0, sheet.width, y + row_h + 12)).save(out)
        print('preview ->', out)


if __name__ == '__main__':
    main()
