"""Bangla text as SVG paths, shaped with HarfBuzz (the vowel sign ে goes before its consonant).
The frame renderer's own text layout drew করিমের as করিস্ম; outlines need no font at render time."""
import functools
import uharfbuzz as hb
from fontTools.ttLib import TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT = "C:/Windows/Fonts/Nirmala.ttc"

@functools.lru_cache(None)
def _font(index):
    blob = hb.Blob.from_file_path(FONT)
    face = hb.Face(blob, index)
    return hb.Font(face), TTCollection(FONT).fonts[index]

def bn_text(text, x, y, size, fill, anchor="middle", bold=True):
    """An SVG <path> of `text` with its baseline at y; anchor start|middle|end at x."""
    font, tt = _font(1 if bold else 0)
    upem = tt["head"].unitsPerEm
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {})
    glyphs = tt.getGlyphSet(); order = tt.getGlyphOrder()
    width = sum(p.x_advance for p in buf.glyph_positions)
    k = size / upem
    x0 = x - (width * k / 2 if anchor == "middle" else width * k if anchor == "end" else 0)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")); cx = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        # font units → px, y up → y down
        t = TransformPen(pen, (k, 0, 0, -k, x0 + (cx + pos.x_offset) * k, y - pos.y_offset * k))
        glyphs[order[info.codepoint]].draw(t)
        cx += pos.x_advance
    return f"<path d='{pen.getCommands()}' fill='{fill}'/>"

if __name__ == "__main__":
    print(bn_text("করিমের চা", 0, 0, 30, "#000")[:200])
