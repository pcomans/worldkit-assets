"""Feed a positioned OpenType grapheme through the shared Blender lettering helper."""

from functools import cache

import uharfbuzz as hb
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


@cache
def compound_face(source, text, folder):
    # Blender curves use one code point per outline. Shape the grapheme once
    # in font units, including pre-base vowels and conjunct substitutions.
    face = hb.Font(hb.Face(source.read_bytes()))
    run = hb.Buffer()
    run.add_str(text)
    run.guess_segment_properties()
    hb.shape(face, run)
    with TTFont(source) as font:
        pen = TTGlyphPen(font.getGlyphSet())
        x = 0
        for info, pos in zip(run.glyph_infos, run.glyph_positions, strict=True):
            if not info.codepoint or pos.y_advance:
                raise ValueError(f"{source}: cannot shape {text!r}")
            name = font.getGlyphName(info.codepoint)
            pen.addComponent(name, (1, 0, 0, 1, x + pos.x_offset, pos.y_offset))
            x += pos.x_advance
        if x <= 0:
            raise ValueError(f"{source}: no advance for {text!r}")
        # Only this temporary face maps the leading scalar to the compound.
        # The asset carries the original sequence and the measured advance.
        key = "joined." + ".".join(str(ord(c)) for c in text)
        glyph = pen.glyph()
        glyph.recalcBounds(font["glyf"])
        font["glyf"][key] = glyph
        font["hmtx"][key] = (x, glyph.xMin)
        for table in font["cmap"].tables:
            if table.isUnicode() and ord(text[0]) in table.cmap:
                table.cmap[ord(text[0])] = key
        path = folder / (key + ".ttf")
        font.save(path)
        return path
