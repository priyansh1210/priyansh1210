"""Convert text to SVG path outlines with fontTools (no font file needs embedding)."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

_cache = {}


def load(path):
    if path not in _cache:
        f = TTFont(path)
        _cache[path] = (f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _cache[path]


def text_path(path, text, size, x=0.0, y=0.0, tracking=0.0):
    """Return (d, width) for text laid out from baseline (x, y)."""
    font, gs, cmap, hmtx, upem = load(path)
    s = size / upem
    pen = SVGPathPen(gs)
    cx = 0.0
    for ch in text:
        g = cmap.get(ord(ch)) or cmap.get(ord("?"))
        adv = hmtx[g][0]
        tp = TransformPen(pen, (s, 0, 0, -s, x + cx, y))
        gs[g].draw(tp)
        cx += adv * s + tracking
    return pen.getCommands(), cx


def _num(v):
    s = f"{v:.1f}"
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return "0" if s in ("-0", "") else s


def glyph_runs(path, text, size, tracking=0.0):
    """Return (placements, glyph_defs, width).

    placements: list of (glyph_name, x_offset) for the text at the given size.
    glyph_defs: {glyph_name: d} with outlines already scaled, origin at the baseline.
    """
    font, gs, cmap, hmtx, upem = load(path)
    s = size / upem
    placements, defs, cx = [], {}, 0.0
    for ch in text:
        g = cmap.get(ord(ch)) or cmap.get(ord("?"))
        if ch != " ":
            if g not in defs:
                pen = SVGPathPen(gs, ntos=_num)
                gs[g].draw(TransformPen(pen, (s, 0, 0, -s, 0, 0)))
                defs[g] = pen.getCommands()
            placements.append((g, cx))
        cx += hmtx[g][0] * s + tracking
    return placements, defs, cx
