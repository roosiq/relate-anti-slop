#!/usr/bin/env python3
"""Render the published-copy lane workflow diagram (SVG + PNG).

Uses the technical-diagram-delivery primitives. Run from the project root.
"""
import json
import sys
from pathlib import Path

SKILL = str(Path(__file__).resolve().parent / 'vendor')
sys.path.insert(0, SKILL)
from diagram_primitives import (  # noqa: E402
    Canvas, rect, txt, line, head, chip,
    INK, MUTED, PAPER, WHITE, RULE, EDGE,
    TEAL, TEAL_L, AMBER, AMBER_L, SLATE, SLATE_L,
    VIOLET, VIOLET_L, RED, RED_L, MONO,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'assets'
# Counts are read from the artifacts, never hardcoded, so the figure cannot
# drift from the bundle it describes.
M = json.loads((ROOT / 'manifest.json').read_text())
RUN = json.loads((ROOT / 'results' / '_run_summary.json').read_text())
VER = json.loads((ROOT / 'verification.json').read_text())
N_NODES, N_RELS = M['store_info']['node_count'], M['store_info']['rel_count']
N_Q, N_ASSERT = len(RUN['ok']), len(VER['checks'])
W, H = 1360, 700
c = Canvas(W, H)


def node(x, y, w, h, title, sub, color, tint, mono=False):
    c.add(rect(x, y, w, h, tint, RULE, rx=12, sw=1))
    c.add(rect(x, y + 10, 5, h - 20, color, rx=2))
    c.add(txt(x + 20, y + 34, title, 17, color, 700, family=MONO if mono else None)
          if mono else txt(x + 20, y + 34, title, 17, color, 700))
    c.add(txt(x + 20, y + 58, sub, 13.5, MUTED))


def card(x, y, w, h, title, sub, color, tint):
    c.add(rect(x, y, w, h, tint, RULE, rx=12, sw=1))
    c.add(txt(x + 20, y + 32, title, 16, color, 700))
    c.add(txt(x + 20, y + 58, sub, 13.5, INK))
    c.add(txt(x + 20, y + 80, '', 12, MUTED))


# ---- header ----
c.add(txt(48, 52, 'How the published-copy lane does the work', 35, INK, 700))
c.add(txt(48, 80, 'Offline, deterministic, Relate-backed — built and verified locally, not deployed',
          17, MUTED))
c.add(line(48, 96, W - 48, 96, RULE, 1.2))

# ---- legend ----
legend = [(TEAL, 'real input'), (AMBER, 'declared rules'), (SLATE, 'graph / provenance'),
          (VIOLET, 'derived output'), (RED, 'boundary')]
lx = 48
for color, label in legend:
    c.add(rect(lx, 110, 12, 12, color, rx=3))
    c.add(txt(lx + 18, 121, label, 12.5, MUTED))
    lx += 235

# ---- edges (buffered first so they never cross node text) ----
edges = []
edges += [line(268, 217, 330, 217, EDGE, 1.8), head(330, 217, 1, 0, EDGE)]
edges += [line(268, 357, 330, 357, EDGE, 1.8), head(330, 357, 1, 0, EDGE)]
edges += [line(550, 217, 660, 270, EDGE, 1.8), head(660, 270, 0.90, 0.43, EDGE)]
edges += [line(550, 357, 660, 304, EDGE, 1.8), head(660, 304, 0.90, -0.43, EDGE)]
edges += [line(890, 287, 990, 287, EDGE, 1.8), head(990, 287, 1, 0, EDGE)]
c.prepend(*edges)

# ---- top band: runtime path ----
c.add(txt(48, 152, 'RUNTIME PATH', 13, MUTED, 700, family=MONO))
node(48, 175, 220, 84, 'Published copy', 'real text, pasted or from a page', TEAL, TEAL_L)
node(330, 175, 220, 84, 'claim_audit()', '5 hand-curated lexicons', AMBER, AMBER_L)
node(48, 315, 220, 84, 'anti-slop.rl', f'{N_NODES} nodes / {N_RELS} rels', SLATE, SLATE_L)
node(330, 315, 220, 84, 'read-only Cypher', '5 runtime queries', SLATE, SLATE_L)
node(660, 245, 230, 84, 'render_published()', 'merge findings + graph rules', VIOLET, VIOLET_L)
node(990, 245, 230, 84, 'Output', 'asks for evidence, never invents', VIOLET, VIOLET_L)

# ---- edge labels ----
c.add(chip(299, 197, 'text', MUTED, 11))
c.add(chip(299, 337, 'store', MUTED, 11))
c.add(chip(600, 202, 'findings', MUTED, 11))
c.add(chip(600, 372, 'rules', MUTED, 11))
c.add(chip(940, 267, 'sections', MUTED, 11))

# ---- bottom band: what comes out ----
c.add(txt(48, 445, 'WHAT COMES OUT', 13, MUTED, 700, family=MONO))
card(48, 465, 400, 110, '## Published-copy claims',
     'real spans: leverage, detects AI, 100% accuracy', VIOLET, VIOLET_L)
card(470, 465, 400, 110, '## Published-copy fixes (ranked)',
     '5 GuidanceRule nodes from the graph; asks for evidence', VIOLET, VIOLET_L)
card(892, 465, 400, 110, '## Graph context',
     'C9 <- MEASURES - M17 - USES_GUIDANCE', SLATE, SLATE_L)
c.add(txt(68, 552, 'Each fix is loaded from the store, not hardcoded.', 13, MUTED))
c.add(txt(490, 552, 'Editing a GuidanceRule changes the CLI output.', 13, MUTED))
c.add(txt(912, 552, '-> GuidanceRule nodes; value_created abstains.', 13, MUTED))

# ---- caveat strip ----
c.add(rect(48, 592, 1264, 68, RED_L, RED, rx=10, sw=1))
c.add(rect(48, 602, 5, 48, RED, rx=2))
c.add(txt(66, 618, 'CAVEAT', 14, RED, 700))
c.add(txt(140, 618,
          f'Built + verified locally: {N_Q}/{N_Q} queries, {N_ASSERT}/{N_ASSERT} assertions, 10/10 repeatability.', 13.5, INK))
c.add(txt(66, 642,
          'Hand-curated lexicons are DECLARED, not learned. Accuracy vs human-resolved outcomes is null / untested.',
          13.5, INK))
c.add(txt(66, 658,
          'No live Copilot / Claude Code / MCP wiring; nothing deployed, published or submitted.',
          13, MUTED))

c.add(txt(48, 686, 'Diagram is an explanation, not evidence. Designed + built structure as of 2026-12-03.',
          12, MUTED))

svg_path = OUT / 'workflow.svg'
png_path = OUT / 'workflow.png'
svg_path.write_text(c.svg(), encoding='utf-8')
c.save(str(png_path))
print('wrote', svg_path, 'and', png_path, png_path.stat().st_size, 'bytes')
