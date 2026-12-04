#!/usr/bin/env python3
"""Render the anti-slop flow diagrams (dark / brand-aligned) from live graph data.

Re-runnable: python3 assets/build_flow_diagram.py
Outputs: assets/flow-anti-slop.{svg,png}, assets/lanes-anti-slop.{svg,png}
Uses the vendored primitives so it runs from an extracted bundle.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Use the vendored copy so the generator runs from an extracted bundle.
sys.path.insert(0, str(ROOT / 'vendor'))
from diagram_primitives import Canvas, rect, txt, line, head, path, MONO

ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)

# ---- live measurements (never hardcoded totals) ----
m = json.loads((ROOT / 'manifest.json').read_text())
g = json.loads((ROOT / 'graph.json').read_text())
NODES = m['store_info']['node_count']
RELS = m['store_info']['rel_count']
QUERIES = len(g['queries'])
DETECTORS = len(g['detector_rules'])
GUIDANCE = len(g['guidance_rules'])
METHODS = len(g['methods'])
CONSTRUCTS = len(g['constructs'])
DOCS = len(g['documents'])

# ---- local dark palette (one meaning per colour, declared in legend) ----
BG = '#09090B'
PANEL = '#11151A'
PANEL2 = '#0C1014'
BORDER = '#2A3036'
GRIDDOT = '#1C2229'
INK = '#FAFAFA'
MUTED = '#A8B0B8'
TEAL = '#33C2A6'    # built graph / source-preserved
AMBER = '#E8B060'   # declared contract
SLATE = '#82B0EC'   # queries / provenance
VIOLET = '#C092EA'  # emitted output
RED = '#EE7A7A'     # boundary / abstention


def blend(fg, bg, a):
    """Blend two hex colours; a = weight of fg over bg."""
    f = [int(fg[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(f[i] * a + b[i] * (1 - a)) for i in range(3))


def tint(accent, a=0.13):
    return blend(accent, PANEL, a)


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(fg, bg):
    a, b = lum(fg), lum(bg)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def check_contrast():
    print('WCAG text contrast (target >= 4.5):')
    ok = True
    for label, fg, bg in [('ink/panel', INK, PANEL), ('muted/panel', MUTED, PANEL),
                          ('teal/panel', TEAL, PANEL), ('amber/panel', AMBER, PANEL),
                          ('slate/panel', SLATE, PANEL), ('violet/panel', VIOLET, PANEL),
                          ('red/panel', RED, PANEL),
                          ('ink/tint-teal', INK, tint(TEAL)),
                          ('ink/tint-red', INK, tint(RED, 0.16))]:
        r = contrast(fg, bg)
        ok &= r >= 4.5
        print('  %-17s %.2f  %s' % (label, r, 'OK' if r >= 4.5 else 'FAIL'))
    assert ok, 'a text token failed WCAG 4.5 on the dark background'


# ---- decorative layers (drawn first) ----
def defs():
    return ('<defs>'
            '<radialGradient id="glow"><stop offset="0" stop-color="#33C2A6" '
            'stop-opacity="0.16"/><stop offset="1" stop-color="#33C2A6" '
            'stop-opacity="0"/></radialGradient>'
            '<linearGradient id="hr" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#33C2A6"/>'
            '<stop offset="0.55" stop-color="#C092EA"/>'
            '<stop offset="1" stop-color="#33C2A6" stop-opacity="0"/>'
            '</linearGradient></defs>')


def grid(w, h):
    out = []
    for yy in range(0, h, 40):
        for xx in range(0, w, 40):
            out.append('<circle cx="%d" cy="%d" r="1" fill="%s"/>' % (xx, yy, GRIDDOT))
    return ''.join(out)


def glow(cx, cy, rx, ry):
    return ('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="url(#glow)"/>'
            % (cx, cy, rx, ry))


def grad_rule(x, y, w):
    return '<rect x="%d" y="%d" width="%d" height="3" rx="1.5" fill="url(#hr)"/>' % (x, y, w)


def pill(c, x, y, label, accent, fs=10.5):
    w = len(label) * fs * 0.66 + 26
    c.add(rect(x, y, w, 24, tint(accent, 0.10), accent, rx=12, sw=0.9))
    c.add(rect(x + 10, y + 10, 5, 5, accent, rx=2))
    c.add(txt(x + 22, y + 16, label, fs, accent, 700, family=MONO))


def eyebrow(c, x, y, text, accent=TEAL):
    c.add(txt(x, y, text, 11.5, accent, 700, family=MONO))


def node(c, x, y, w, h, title, lines, accent, num, fs=13):
    c.add(rect(x, y, w, h, tint(accent, 0.10), BORDER, rx=14))
    c.add(line(x + 16, y + 1.5, x + w - 16, y + 1.5,
               blend(accent, BORDER, 0.55), 1.2))
    c.add(rect(x, y + 14, 4, h - 28, accent, rx=2))
    c.add(txt(x + 18, y + 29, title, 16, accent, 700))
    for i, s in enumerate(lines):
        c.add(txt(x + 18, y + 52 + i * 19, s, fs, INK))
    c.add(rect(x + w - 42, y + 12, 30, 22, tint(accent, 0.20), accent, rx=7, sw=0.8))
    c.add(txt(x + w - 27, y + 27, num, 11.5, accent, 700, 'middle', MONO))


def chip_dark(c, cx, cy, label, accent, fs=10.5):
    w = max(44, len(label) * fs * 0.62 + 26)
    h = 22
    c.add(rect(cx - w / 2, cy - h / 2, w, h, PANEL2, BORDER, rx=11, sw=0.9))
    c.add(rect(cx - w / 2 + 9, cy - 2.5, 5, 5, accent, rx=2))
    c.add(txt(cx + 5, cy + 3.8, label, fs, INK, 700, 'middle', MONO))


def arrow(c, x1, y1, x2, y2, accent, label, ly):
    c.prepend(line(x1, y1, x2, y2, blend(accent, BG, 0.22), 7),
              line(x1, y1, x2, y2, accent, 1.9),
              head(x2, y2, 1, 0, accent, 10))
    chip_dark(c, (x1 + x2) / 2, ly, label, accent)


def legend(c, y, items):
    xs = [40, 292, 544, 796, 1048]
    for x, (col, lab) in zip(xs, items):
        c.add(rect(x, y - 11, 12, 12, col, rx=3))
        c.add(txt(x + 19, y, lab, 12.5, MUTED))


LEGEND = [(TEAL, 'teal: built graph'), (AMBER, 'amber: declared contract'),
          (SLATE, 'slate: queries / provenance'),
          (VIOLET, 'violet: emitted output'), (RED, 'red: boundary')]

check_contrast()

# =====================================================================
# Diagram 1 — full end-to-end flow (two-band pipeline)
# =====================================================================
W, H = 1320, 800
c = Canvas(W, H, BG)
eyebrow(c, 40, 22, 'ANTI-SLOP  /  SYSTEM FLOW  /  v0.8')
pill(c, 1074, 14, 'OFFLINE - DETERMINISTIC', TEAL)
c.add(txt(40, 52, 'anti-slop — how a draft gets checked', 35, INK, 700))
c.add(txt(40, 78, 'Two phases: the graph is built once; the check runs on each draft. '
                   'The static docs site is not in the loop.', 17.5, MUTED))
c.add(grad_rule(40, 88, 1240))

# ---- Band A: build once ----
c.add(txt(40, 112, '1   BUILD ONCE  —  offline, deterministic, model-free', 18, TEAL, 700))
A = [50, 350, 650, 950]
AW, AH = 270, 130
node(c, A[0], 155, AW, AH, 'Declared sources',
     ['methods.json, research/, docs', f'{METHODS} methods, {CONSTRUCTS} constructs',
      'hand-curated detector input'], SLATE, '01')
node(c, A[1], 155, AW, AH, 'build.py + sor.py',
     ['graph.json -> CREATE nodes', 'store/ replaced, not appended',
      'hashed documents, no raw text'], TEAL, '02')
node(c, A[2], 155, AW, AH, 'Relate store',
     ['store/ (directory, record)', 'anti-slop.rl (single file)',
      'query-identical clone'], TEAL, '03')
node(c, A[3], 155, AW, AH, 'run.py',
     [f'{QUERIES} named Cypher queries', 'results/*.json + summary',
      'no server, no network'], SLATE, '04')
ay = 220
arrow(c, 320, ay, 350, ay, SLATE, 'declared inputs', 136)
arrow(c, 620, ay, 650, ay, TEAL, 'CREATE', 136)
arrow(c, 920, ay, 950, ay, TEAL, 'clone', 136)

# telemetry bar
c.add(rect(40, 292, 1240, 32, PANEL2, BORDER, rx=9, sw=0.9))
c.add(txt(56, 313, 'BUILT STORE', 11.5, TEAL, 700, family=MONO))
c.add(txt(160, 313,
          f'{NODES} nodes  /  {RELS} rels   -   {QUERIES} named queries   -   '
          f'{DETECTORS} DetectorRule   -   {GUIDANCE} GuidanceRule   -   {DOCS} hashed docs',
          12.5, INK, 400, family=MONO))
c.add(line(40, 340, 1280, 340, BORDER, 1.2))

# ---- Band B: run on each draft ----
c.add(txt(40, 372, '2   RUN ON EACH DRAFT  —  invoked by an agent; the edit stays with the human',
          18, AMBER, 700))
B = [40, 286, 532, 778, 1024]
BW, BH = 228, 130
by = 415
node(c, B[0], by, BW, BH, 'Agent harness',
     ['UNSLOP.md contract in', 'command / skill folder', 'portable, not installed'], AMBER, '01')
node(c, B[1], by, BW, BH, 'diagnose.py',
     ['--file ./copy.html', '--mode published / style', '/ ambiguity (default)'], AMBER, '02')
node(c, B[2], by, BW, BH, 'Read-only Cypher',
     ['5 guidance queries', f'{DETECTORS} detector rules', '27 style rules (style)'], TEAL, '03')
node(c, B[3], by, BW, BH, 'Markdown stdout',
     ['## Published-copy claims', '## Plainer version', '## Faithful revision',
      '## Improvement check'], VIOLET, '04')
node(c, B[4], by, BW, BH, 'You edit the file',
     ['agent asks, never invents', 'human supplies facts', 'you keep final cut'], VIOLET, '05')
ry = 480
for i, lab in enumerate(['invokes CLI', 'Cypher', 'rows', 'sections', 'edits']):
    if i < 4:
        arrow(c, B[i] + BW, ry, B[i + 1], ry, [AMBER, TEAL, VIOLET, VIOLET][i], lab, 396)
c.prepend(path('M 1138 545 L 1138 588 L 400 588 L 400 545',
               blend(VIOLET, BG, 0.55), 1.7, '5,4'),
          head(400, 545, 0, -1, VIOLET, 10))
chip_dark(c, 769, 608,
          'ambiguity only: --answers -> faithful revision + ## Improvement check', VIOLET)

# ---- boundary + legend ----
c.add(rect(40, 636, 1240, 62, tint(RED, 0.10), RED, rx=12, sw=1))
c.add(rect(40, 650, 4, 34, RED, rx=2))
c.add(txt(58, 658, 'Honest boundary: no MCP server, editor extension or live agent wiring. '
                   'UNSLOP.md is a portable contract, not an installed plugin.', 13.2, INK))
c.add(txt(58, 680, 'Accuracy / value created: null / untested. Built: CLI, store, '
                   f'{QUERIES} queries, 3 lanes. Declared only: the harness wiring.', 13.2, MUTED))
legend(c, 742, LEGEND)
# background layers drawn first (prepend LAST => lands first in parts)
c.prepend(defs() + grid(W, H) + glow(785, 220, 300, 150) + glow(660, 480, 300, 140))
p1 = ASSETS / 'flow-anti-slop'
c.save(str(p1) + '.png')
Path(str(p1) + '.svg').write_text(c.svg())
print('diagram 1:', p1.name, W, H)

# =====================================================================
# Diagram 2 — lane detail (three modes, three outputs)
# =====================================================================
W2, H2 = 1320, 700
c2 = Canvas(W2, H2, BG)
eyebrow(c2, 40, 22, 'ANTI-SLOP  /  LANE DETAIL  /  3 MODES')
pill(c2, 1120, 14, 'READ-ONLY CYPHER', TEAL)
c2.add(txt(40, 52, 'What each lane actually does', 35, INK, 700))
c2.add(txt(40, 78, 'One draft, one mode. All three read the same store through read-only Cypher; '
                    'none of them scores authorship or value.', 17.5, MUTED))
c2.add(grad_rule(40, 88, 1240))

LANES = [
    (40, '--mode published', 'Flags slop shapes in published copy.',
     ['A file, or --text string', 'pages, docs, release notes'],
     [f'{DETECTORS} DetectorRule nodes', 'lexicon + clause shapes'],
     ['## Published-copy claims', '## Published-copy fixes (ranked)',
      '## Not assessed / Graph context'],
     'authorship, truth, value created', TEAL, '01'),
    (455, '--mode style', 'Offers a plainer version, no grade.',
     ['Hard-to-read words', 'long / passive sentences'],
     ['27-writing-style-guidance', 'fixed meaning-preserving swaps'],
     ['## Hard-to-read wording', '## Plainer version', '## What changed (proof)'],
     'style score, AI-likeness verdict', VIOLET, '02'),
    (870, 'default (ambiguity)', 'Resolves who / when / which items.',
     ['Short action drafts', 'owner, deadline, quantity'],
     ['19-runtime-guidance', '5 read-only context queries'],
     ['## Faithful revision', '## Verification', '## Improvement check'],
     'value created (no numeric score)', AMBER, '03'),
]
CW, CY, CH = 390, 120, 400
for x, mode, purpose, reads, rules, emits, abst, accent, num in LANES:
    c2.add(rect(x, CY, CW, CH, tint(accent, 0.08), BORDER, rx=14))
    c2.add(line(x + 16, CY + 1.5, x + CW - 16, CY + 1.5,
                blend(accent, BORDER, 0.55), 1.2))
    c2.add(rect(x, CY + 14, 4, CH - 28, accent, rx=2))
    c2.add(rect(x + CW - 42, CY + 12, 30, 22, tint(accent, 0.20), accent, rx=7, sw=0.8))
    c2.add(txt(x + CW - 27, CY + 27, num, 11.5, accent, 700, 'middle', MONO))
    c2.add(txt(x + 18, CY + 30, mode, 15.5, accent, 700, family=MONO))
    c2.add(txt(x + 18, CY + 52, purpose, 13, MUTED))
    c2.add(line(x + 18, CY + 66, x + CW - 18, CY + 66, BORDER, 1))

    def block(y0, label, lines, fill, acc):
        hh = 20 + 19 * len(lines)
        c2.add(rect(x + 14, y0 - 15, CW - 28, hh, fill, rx=9))
        c2.add(rect(x + 14, y0 - 15, 3, hh, acc, rx=2))
        c2.add(txt(x + 28, y0, label, 11.5, acc, 700, family=MONO))
        for i, s in enumerate(lines):
            c2.add(txt(x + 28, y0 + 20 + i * 19, s, 13, INK))

    block(CY + 90, 'READS', reads, PANEL2, MUTED)
    block(CY + 162, 'RULES (from the built graph)', rules, tint(TEAL, 0.11), TEAL)
    block(CY + 234, 'EMITS', emits, tint(VIOLET, 0.11), VIOLET)
    c2.add(txt(x + 28, CY + 344, 'ABSTAINS', 11.5, RED, 700, family=MONO))
    c2.add(txt(x + 28, CY + 364, abst, 13, INK))
    c2.add(txt(x + 28, CY + 390, 'human: answer the questions, edit the file', 12.5, MUTED))

c2.add(rect(40, 540, 1240, 92, tint(RED, 0.08), RED, rx=12, sw=1))
c2.add(rect(40, 554, 4, 64, RED, rx=2))
c2.add(txt(58, 562, 'Shared by all three: offline, deterministic, model-free, no network, '
                    'writes no files; the store is read-only at runtime.', 13.2, INK))
c2.add(txt(58, 584, 'Five constructs stay separate: published-copy support, ambiguity, '
                    'plainness, slop-likeness, authorship. value_created is an abstention.', 13.2, INK))
c2.add(txt(58, 606, 'Accuracy against human judgements: null / untested. Built: CLI + store + '
                    'queries. The agent/harness wiring is a portable contract, not installed.', 13.2, MUTED))
legend(c2, 668, LEGEND)
c2.prepend(defs() + grid(W2, H2) + glow(660, 300, 420, 260))
p2 = ASSETS / 'lanes-anti-slop'
c2.save(str(p2) + '.png')
Path(str(p2) + '.svg').write_text(c2.svg())
print('diagram 2:', p2.name, W2, H2)
print(f'data: {NODES}/{RELS} nodes/rels, {QUERIES} queries, {DETECTORS} detectors, '
      f'{GUIDANCE} guidance, {METHODS} methods, {CONSTRUCTS} constructs, {DOCS} docs')
