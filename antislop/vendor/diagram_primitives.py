#!/usr/bin/env python3
"""Reusable SVG primitives for hand-authored technical diagrams.

Import from a diagram script:

    from diagram_primitives import Canvas, rect, txt, line, head, chip, path
    from diagram_primitives import wrap_segments, text_line
    from diagram_primitives import INK, MUTED, PAPER, WHITE, RULE, EDGE
    from diagram_primitives import TEAL, TEAL_L, AMBER, AMBER_L
    from diagram_primitives import SLATE, SLATE_L, VIOLET, VIOLET_L, RED, RED_L

Run directly to render a smoke-test PNG and confirm CairoSVG + fonts work:

    python3 diagram_primitives.py [output.png]
"""
import html
import os
import re

try:
    import cairosvg
except ImportError as exc:
    raise SystemExit("cairosvg is required: pip install cairosvg") from exc

FONT = "Inter, 'Liberation Sans', sans-serif"
MONO = "'DejaVu Sans Mono', 'Liberation Mono', monospace"
INK = "#16212B"
MUTED = "#5C6B78"
PAPER = "#FAFAF8"
WHITE = "#FFFFFF"
TEAL = "#0E7C6B"
TEAL_L = "#E4F3EF"
AMBER = "#B8700A"
AMBER_L = "#FDF0DC"
SLATE = "#3E6397"
SLATE_L = "#E8EEF8"
VIOLET = "#724A9C"
VIOLET_L = "#F0E9F8"
RED = "#B93C3C"
RED_L = "#FBE9E9"
RULE = "#DDE3E8"
EDGE = "#A7B3BD"


def esc(s):
    return html.escape(str(s), quote=True)


def rect(x, y, w, h, fill=WHITE, stroke=None, rx=10, sw=1, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    s = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ""
    return ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" '
            'fill="%s"%s%s/>' % (x, y, w, h, rx, fill, s, d))


def txt(x, y, s, size=16, fill=INK, weight=400, anchor="start", family=FONT):
    return ('<text x="%s" y="%s" font-family="%s" font-size="%s" '
            'font-weight="%s" fill="%s" text-anchor="%s">%s</text>'
            % (x, y, family, size, weight, fill, anchor, esc(s)))


def line(x1, y1, x2, y2, stroke=EDGE, sw=1.4, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" '
            'stroke-width="%s"%s/>' % (x1, y1, x2, y2, stroke, sw, d))


def path(d, stroke=EDGE, sw=1.4, dash=None):
    dd = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s/>'
            % (d, stroke, sw, dd))


def head(x, y, ux, uy, color, size=9):
    """Triangle arrowhead with its tip at (x, y), pointing along (ux, uy)."""
    bx, by = x - ux * size, y - uy * size
    px, py = -uy * size * 0.52, ux * size * 0.52
    pts = "%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (
        x, y, bx + px, by + py, bx - px, by - py)
    return '<polygon points="%s" fill="%s"/>' % (pts, color)


def chip(cx, cy, label, color=MUTED, fs=10.5):
    """White rounded edge-label chip centred at (cx, cy)."""
    w = max(40, len(label) * fs * 0.62 + 14)
    h = 19
    return (rect(cx - w / 2, cy - h / 2, w, h, WHITE, RULE, rx=9, sw=0.8)
            + txt(cx, cy + 3.6, label, fs, color, 700, "middle", MONO))


def wrap_segments(full, phrases, max_width=440, size=17):
    """Word-wrap `full` into lines of (token, highlighted) pairs.

    `phrases` must be substrings of `full` in order of appearance and must not
    overlap. Highlighted tokens are rendered by `text_line`.
    """
    spans, pos = [], 0
    for ph in phrases:
        i = full.find(ph, pos)
        if i < 0:
            raise ValueError("phrase not found in source: %r" % ph)
        if i > pos:
            spans.append((full[pos:i], False))
        spans.append((ph, True))
        pos = i + len(ph)
    if pos < len(full):
        spans.append((full[pos:], False))
    if "".join(s for s, _ in spans) != full:
        raise ValueError("phrases must be ordered and non-overlapping")
    tokens = []
    for s, hl in spans:
        for tok in re.findall(r"\S+\s*", s):
            tokens.append((tok, hl))
    lines, cur, cw = [], [], 0.0
    for tok, hl in tokens:
        width = len(tok) * (size * 0.50 if hl else size * 0.48)
        if cur and cw + width > max_width:
            lines.append(cur)
            cur, cw = [], 0.0
        cur.append((tok, hl))
        cw += width
    if cur:
        lines.append(cur)
    return lines


def text_line(x, y, tokens, size=17, plain=INK, highlight=AMBER):
    """Emit one wrapped line as <text> with per-token <tspan> colouring."""
    parts = []
    for tok, hl in tokens:
        parts.append('<tspan fill="%s" font-weight="%s">%s</tspan>'
                     % (highlight if hl else plain,
                        "700" if hl else "400", esc(tok)))
    return ('<text x="%s" y="%s" font-family="%s" font-size="%s" '
            'xml:space="preserve">%s</text>'
            % (x, y, FONT, size, "".join(parts)))


class Canvas:
    """Ordered SVG string buffer.

    Add nodes with `add()`, then edges with `prepend()` so the edge buffer is
    emitted BEFORE nodes; otherwise lines cross over node text.
    """

    def __init__(self, width, height, bg=PAPER):
        self.width, self.height = width, height
        self.parts = [rect(0, 0, width, height, bg, rx=0)]

    def add(self, *items):
        self.parts.append("".join(items))

    def prepend(self, *items):
        self.parts.insert(1, "".join(items))

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" '
                'height="%d" viewBox="0 0 %d %d">%s</svg>'
                % (self.width, self.height, self.width, self.height,
                   "".join(self.parts)))

    def save(self, out_path):
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        cairosvg.svg2png(bytestring=self.svg().encode(), write_to=out_path,
                         output_width=self.width, output_height=self.height)
        return out_path


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.environ.get("TMPDIR", "."), "diagram-smoke.png")
    c = Canvas(760, 260)
    c.add(rect(40, 40, 300, 80, WHITE, RULE, rx=12),
          txt(58, 78, "(:Node A)", 18, TEAL, 700, family=MONO),
          txt(58, 102, "status: reconstructive", 14, MUTED))
    c.add(rect(420, 40, 300, 80, WHITE, RULE, rx=12),
          txt(438, 78, "(:Node B)", 18, AMBER, 700, family=MONO),
          txt(438, 102, "status: declared", 14, MUTED))
    c.prepend(line(340, 80, 420, 80, EDGE, 1.6), head(420, 80, 1, 0, EDGE))
    c.add(chip(380, 62, "RELATES_TO", MUTED, 11))
    c.add(txt(40, 190, "Smoke test: one edge, two nodes, one label.", 16, INK))
    print(c.save(out))
