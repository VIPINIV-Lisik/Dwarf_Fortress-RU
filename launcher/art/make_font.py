"""Optional artwork step. Rebuild the bundled TTF from the DF-RU 8x12 tiles.

Run with Pillow and fontTools installed. The launcher build uses the finished
font and needs neither package nor a copy of the game.
"""
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image


def outline(rows):
    pen = TTGlyphPen(None)
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            if not row[x]:
                x += 1
                continue
            start = x
            while x < len(row) and row[x]:
                x += 1
            top = (10 - y) * 100
            pen.moveTo((start * 100, top))
            pen.lineTo((x * 100, top))
            pen.lineTo((x * 100, top - 100))
            pen.lineTo((start * 100, top - 100))
            pen.closePath()
    return pen.glyph()


def build(atlas):
    if atlas.size != (128, 192):
        raise ValueError("Expected 16 by 16 tiles of 8 by 12 pixels")
    # DF-RU remaps some CP866 slots. See work/common.py.
    table = list(bytes(range(256)).decode("cp866"))
    for i, char in zip((174, 175, 196, 242, 243, 244, 245), "«»—Ёёоп"):
        table[i] = char
    glyphs = {".notdef": outline([])}
    cmap = {}
    for i in [*range(32, 127), *range(128, 176), 196, *range(224, 240), 242, 243, 244, 245, 248, 250]:
        name = "uni%04X" % ord(table[i])
        cmap[ord(table[i])] = name
        glyphs[name] = outline([[atlas.getpixel((i % 16 * 8 + x, i // 16 * 12 + y))[1] > 127
                                 for x in range(8)] for y in range(12)])
    cmap[0xA0] = cmap[32]
    cmap[0x2026] = "ellipsis"
    glyphs["ellipsis"] = outline([[]] * 8 + [[1, 1, 0, 1, 1, 0, 1, 1]] * 2)

    fb = FontBuilder(1200, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({name: (800, g.xMin) for name, g in glyphs.items()})
    fb.setupHorizontalHeader(ascent=1000, descent=-200)
    fb.setupNameTable(dict(familyName="DF-RU Tiles", styleName="Regular",
                           fullName="DF-RU Tiles Regular", psName="DFRUTiles-Regular",
                           uniqueFontIdentifier="DF-RU Tiles 1.0", version="Version 1.0",
                           description="Launcher outlines from the DF-RU localization by FOXed.",
                           licenseDescription="CC BY-NC-SA 4.0",
                           licenseInfoURL="https://creativecommons.org/licenses/by-nc-sa/4.0/"))
    fb.setupOS2(sTypoAscender=1000, sTypoDescender=-200, usWinAscent=1000, usWinDescent=200)
    fb.setupPost(isFixedPitch=1)
    fb.font.recalcTimestamp = False
    fb.font["head"].created = fb.font["head"].modified = 3800000000
    fb.save(Path(__file__).with_name("tiles.ttf"))


if __name__ == "__main__":
    with Image.open(sys.argv[1]) as image:
        build(image.convert("RGB"))
