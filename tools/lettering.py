"""Text as vector shapes, so an SVG shows the same lettering without needing the font.

Each glyph's outline is defined once per SVG (collected while letters() is called) and
reused with <use>; call flush_defs() when writing the SVG to get those definitions.
Needs fontTools (pip install fonttools).
"""
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

SWAP = {"·": "-", "’": "'"}


class Lettering:
    def __init__(self, font_path, prefix="g"):
        """prefix keeps glyph ids apart when two fonts are used in one SVG."""
        font = TTFont(font_path)
        self.prefix = prefix
        self.glyphs, self.cmap = font.getGlyphSet(), font.getBestCmap()
        self.upm = font["head"].unitsPerEm
        self.used = {}  # glyph name -> path data, for the SVG being built

    def _glyph(self, ch):
        ch = SWAP.get(ch, ch)
        return self.cmap.get(ord(ch)) or self.cmap.get(ord(" "))

    def measure(self, s, size):
        return sum(self.glyphs[self._glyph(ch)].width for ch in s) * size / self.upm

    def letters(self, s, x, y, size, fill, stroke=None, stroke_w=0, anchor="start", extra=""):
        """Text as one vector group. (x, y) is the baseline start (or middle/end, per anchor)."""
        w = self.measure(s, size)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k = size / self.upm
        parts, cx = [], 0
        for ch in s:
            name = self._glyph(ch)
            if name not in self.used:
                pen = SVGPathPen(self.glyphs)
                self.glyphs[name].draw(pen)
                self.used[name] = pen.getCommands()
            if self.used[name]:
                parts.append(f'<use href="#{self.prefix}-{name}" x="{cx}"/>')
            cx += self.glyphs[name].width
        stroke_attr = (f' stroke="{stroke}" stroke-width="{stroke_w / k:.1f}" stroke-linejoin="round" '
                       f'paint-order="stroke"') if stroke else ""
        return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" fill="{fill}"{stroke_attr}{extra}>'
                + "".join(parts) + "</g>")

    def wrap(self, s, size, width):
        lines, cur = [], ""
        for word in s.split():
            test = f"{cur} {word}".strip()
            if cur and self.measure(test, size) > width:
                lines.append(cur)
                cur = word
            else:
                cur = test
        return lines + [cur]

    def flush_defs(self):
        """The glyph definitions used since the last flush, ready for an SVG <defs>."""
        defs = "".join(f'<path id="{self.prefix}-{name}" d="{d}"/>' for name, d in self.used.items() if d)
        self.used.clear()
        return defs
