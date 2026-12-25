"""What the README pictures share: the colours, and text as outlines."""

from __future__ import annotations

import re
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
BLUE, YELLOW, RED = "#001489", "#ffcc00", "#ff6b5e"


class _Template(str):
    def format(self, **values) -> str:  # the label is text, the rest is markup
        values["label"] = escape(values["label"], quote=True)
        return super().format(**values)


SVG = _Template(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
    'aria-label="{label}"><title>{label}</title><style>{style}</style>{body}</svg>\n'
)


class Type:
    """One weight of a font, set as SVG outlines."""

    def __init__(self, file: Path, **axes: float) -> None:
        self.font = instantiateVariableFont(TTFont(file), axes)
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.unit = self.font["head"].unitsPerEm

    def width(self, text: str, size: float, tracking: float = 0) -> float:
        return sum(self.glyphs[self.cmap[ord(c)]].width / self.unit + tracking for c in text) * size

    def outline(self, text: str, x: float, y: float, size: float, tracking: float = 0) -> str:
        pen, scale = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".removesuffix(".0")), size / self.unit
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale + tracking * size
        return pen.getCommands()

    def path(self, text: str, x: float, y: float, size: float, tracking: float = 0, fill: str = "#fff") -> str:
        return f'<path fill="{fill}" d="{self.outline(text, x, y, size, tracking)}"/>'

    def marked(self, line: str, x: float, y: float, size: float, tracking: float) -> str:
        """A line where ``*word*`` is yellow and ``_word_`` is red."""
        out = ""
        for part in re.findall(r"\*[^*]+\*|_[^_]+_|[^*_]+", line):
            fill = {"*": YELLOW, "_": RED}.get(part[0], "#ffffff")
            text = part.strip("*_") if fill != "#ffffff" else part
            out += self.path(text, x, y, size, tracking, fill)
            x += self.width(text, size, tracking)
        return out
