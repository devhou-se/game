#!/usr/bin/env python3
"""generate_family_mart_art.py — the Family Mart on the street (issue #374).

  family-mart_0_0        3x4  the second konbini chain's store: the 7-Eleven's
                              building (tools/generate_seven_eleven_art.py: its
                              roof, shopfront, doors and step, drawn by that
                              tool's own functions) under the chain's fascia,
                              white with FamilyMart in blue over a green band
                              and a blue one
  family-mart-sign_0_0   1x2  its pole sign: the FM board in the top cell, the
                              pole's foot in the bottom one

Same 192x256 size, anchor and door as the 7-Eleven, so the `family-mart`
prefab (tools/make_prefabs.py) is the `seven-eleven` one with this sprite, and
tools/generate_konbinis.py wires its door to a konbini interior as it does a
7-Eleven's. A redraw of the 7-Eleven's body changes this front with it: re-run
this tool then (check_generators.py fails until it is).

House look (docs/generators-and-checks.md): every colour is one the GuttyKreum
sheets use, the outline is the pack's navy, the lettering is set in the game's
own font (tools/house_look.py). Drawn at half size (32px a cell) and
pixel-doubled, with rectangles only, so a re-run draws the same pixels on any
Pillow. Needs Pillow. Registers both sprites in config.json.

Run from gamev2/:  python3 tools/generate_family_mart_art.py [--preview out.png]
"""
import os
import sys

from PIL import Image, ImageDraw

import art_register
import generate_seven_eleven_art as seven
import house_look as hl
from generate_seven_eleven_art import C, W, H, EAVE, FASCIA, rgb

SPRITES = seven.SPRITES
EDGE, WHITE, WHITE_SHADE, GREY = seven.EDGE, seven.WHITE, seven.WHITE_SHADE, seven.GREY
STEEL, STEEL_LIGHT, STEEL_DARK = seven.STEEL, seven.STEEL_LIGHT, seven.STEEL_DARK
GREEN, GREEN_DARK = rgb('83af6f'), rgb('508582')        # the band: the pack's leaf green, not the 7-Eleven's teal
BLUE, BLUE_DARK, LETTER = rgb('5a86de'), rgb('425faa'), rgb('314b8e')


def band(d, x0, x1, y):
    """The chain's two stripes from row `y`: four rows of green over three of blue."""
    d.rectangle([x0, y, x1, y + 3], fill=GREEN)
    d.rectangle([x0, y + 3, x1, y + 3], fill=GREEN_DARK)
    d.rectangle([x0, y + 4, x1, y + 6], fill=BLUE)
    d.rectangle([x0, y + 6, x1, y + 6], fill=BLUE_DARK)


def fascia(im):
    d = ImageDraw.Draw(im)
    d.rectangle([0, EAVE, W - 1, EAVE], fill=STEEL_LIGHT)
    d.rectangle([0, EAVE + 1, W - 1, EAVE + 2], fill=GREY)
    d.rectangle([0, EAVE + 3, W - 1, EAVE + 3], fill=EDGE)
    y = FASCIA
    d.rectangle([0, y, W - 1, y + 19], fill=WHITE)
    band(d, 1, W - 2, y + 13)
    d.rectangle([0, y, 0, y + 19], fill=EDGE)
    d.rectangle([W - 1, y, W - 1, y + 19], fill=EDGE)
    d.rectangle([0, y + 20, W - 1, y + 22], fill=seven.GLASS_DARK)   # the fascia's shade on the glass
    d.rectangle([0, y + 23, W - 1, y + 23], fill=EDGE)
    w, _ = hl.text_size('FamilyMart')
    hl.text(im, (W - w) // 2, y + 1, 'FamilyMart', LETTER)           # 59x12: its y's tail ends on the row above the band


def store():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    seven.roof(d)
    seven.shopfront(d)
    fascia(im)
    seven.step(d)
    return hl.double(im)


def sign():
    """1x2: a board in the top cell, its pole's foot in the bottom one."""
    im = hl.canvas(C, 2 * C)
    d = ImageDraw.Draw(im)
    d.rectangle([14, 26, 17, 2 * C - 5], fill=STEEL)                 # the pole
    d.rectangle([14, 26, 14, 2 * C - 5], fill=STEEL_LIGHT)
    d.rectangle([17, 26, 17, 2 * C - 5], fill=STEEL_DARK)
    d.rectangle([14, 26, 17, 27], fill=STEEL_DARK)                   # the board's shade on it
    d.rectangle([11, 2 * C - 4, 20, 2 * C - 2], fill=STEEL)          # its foot
    d.rectangle([11, 2 * C - 4, 20, 2 * C - 4], fill=STEEL_LIGHT)
    d.rectangle([11, 2 * C - 2, 20, 2 * C - 2], fill=STEEL_DARK)
    d.rectangle([2, 2, C - 3, 25], fill=WHITE)                       # the board
    d.rectangle([2, 24, C - 3, 25], fill=WHITE_SHADE)
    band(d, 2, C - 3, 16)
    w, _ = hl.text_size('FM')
    hl.text(im, (C - w) // 2, 5, 'FM', LETTER)
    hl.outline(im, EDGE)
    return hl.double(im)


def build():
    return {'family-mart_0_0': store(), 'family-mart-sign_0_0': sign()}


def main():
    built = build()
    for key, im in built.items():
        path = os.path.join(SPRITES, f'{key}.png')
        im.save(path)
        print('wrote', os.path.relpath(path), im.size)
    art_register.register(built)
    if '--preview' in sys.argv:
        # the sign, the front and the 7-Eleven it is built on, on paving grey, 3x
        pieces = [built['family-mart-sign_0_0'], built['family-mart_0_0'],
                  Image.open(os.path.join(SPRITES, 'seven-eleven_0_0.png')).convert('RGBA')]
        sheet = Image.new('RGBA', (sum(p.width for p in pieces) + 16 * (len(pieces) + 1),
                                   max(p.height for p in pieces) + 32), '#a9b4bb')
        x = 16
        for piece in pieces:
            sheet.alpha_composite(piece, (x, sheet.height - 16 - piece.height))
            x += piece.width + 16
        path = sys.argv[sys.argv.index('--preview') + 1]
        sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(path)
        print('wrote', path)


if __name__ == '__main__':
    main()
