#!/usr/bin/env python3
"""Render two views of anti-slop.rl: full inventory + typed path zoom.

Uses the technical-diagram-delivery primitives. Run from the project root.
Counts are measured from the bundle, not invented.
"""
import json
import subprocess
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
BUNDLE = ROOT / 'anti-slop.rl'


def rows(cypher):
    p = subprocess.run(['relate', '-d', str(BUNDLE), '--json', '-c', cypher],
                       text=True, capture_output=True, cwd=str(ROOT), timeout=60)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[:300])
    return [r for l in p.stdout.splitlines() if l.strip().startswith('{')
            for r in json.loads(l).get('data', [])]


LABELS = rows("MATCH (n) RETURN labels(n) AS labels, count(n) AS n ORDER BY labels")
EDGES = rows("MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS n ORDER BY type")
node_total = sum(r['n'] for r in LABELS)
edge_total = sum(r['n'] for r in EDGES)
assert node_total > 0 and edge_total > 0, (node_total, edge_total)
assert sum(r['n'] for r in LABELS) == node_total
assert sum(r['n'] for r in EDGES) == edge_total

FAMILY = {
    'Source': (TEAL, TEAL_L), 'WikiPage': (TEAL, TEAL_L),
    'ResearchStream': (TEAL, TEAL_L),
    'Construct': (AMBER, AMBER_L), 'Method': (AMBER, AMBER_L),
    'Limit': (AMBER, AMBER_L), 'Assumption': (AMBER, AMBER_L),
    'Example': (SLATE, SLATE_L), 'Finding': (SLATE, SLATE_L),
    'PublishedPage': (SLATE, SLATE_L), 'ClaimFinding': (SLATE, SLATE_L),
    'GuidanceRule': (VIOLET, VIOLET_L),
    'OutOfScope': (RED, RED_L),
    'Document': (TEAL, TEAL_L), 'Query': (VIOLET, VIOLET_L),
    'Audit': (RED, RED_L), 'AuditFinding': (RED, RED_L),
    'Run': (SLATE, SLATE_L), 'RunFinding': (SLATE, SLATE_L),
    'RunAnswer': (SLATE, SLATE_L), 'Revision': (SLATE, SLATE_L),
    'ImprovementCheck': (SLATE, SLATE_L),
}


def legend(c, y=110):
    items = [(TEAL, 'evidence / provenance'), (AMBER, 'declared catalogue'),
             (SLATE, 'observations / real pages'), (VIOLET, 'runtime guidance'),
             (RED, 'boundary / abstention')]
    x = 48
    for color, label in items:
        c.add(rect(x, y, 12, 12, color, rx=3))
        c.add(txt(x + 18, y + 11, label, 12.5, MUTED))
        x += 258


def header(c, title, subtitle):
    c.add(txt(48, 52, title, 35, INK, 700))
    c.add(txt(48, 80, subtitle, 17, MUTED))
    c.add(line(48, 96, 1312, 96, RULE, 1.2))


def tally_card(c, x, y, w, h, label, count, color, tint, size: float = 14):
    c.add(rect(x, y, w, h, tint, RULE, rx=9, sw=1))
    c.add(rect(x, y + 8, 4, h - 16, color, rx=2))
    c.add(txt(x + 14, y + h / 2 + 4, label, size, INK, 700))
    c.add(txt(x + w - 12, y + h / 2 + 4, str(count), size, color, 700, 'end'))


# ===================== DIAGRAM A: full inventory =====================
# Dynamic layout: the grid grows with the graph instead of clipping.
L_COLS, L_W, L_H, L_STEP = 5, 240, 54, 68
E_COLS, E_W, E_H, E_STEP = 6, 200, 42, 46
l_rows = (len(LABELS) + L_COLS - 1) // L_COLS
e_rows = (len(EDGES) + E_COLS - 1) // E_COLS
y_lab = 178
y_edge_hdr = y_lab + l_rows * L_STEP + 36
y_edge = y_edge_hdr + 20
y_cav = y_edge + e_rows * E_STEP + 22
CANVAS_H = y_cav + 92
a = Canvas(1360, CANVAS_H)
header(a, 'anti-slop.rl — what is in the bundle',
       'A single %d KB file: %d nodes, %d relationships, %d labels, %d edge types'
       % (BUNDLE.stat().st_size // 1024, node_total, edge_total,
          len(LABELS), len(EDGES)))
legend(a)

a.add(txt(48, 158, 'NODE LABELS  ·  %d NODES' % node_total, 13, MUTED, 700, family=MONO))
xs = [48 + i * 258 for i in range(L_COLS)]
ys = [y_lab + i * L_STEP for i in range(l_rows)]
for i, r in enumerate(LABELS):
    name = r['labels'][0] if isinstance(r['labels'], list) else r['labels']
    color, tint = FAMILY.get(name, (SLATE, SLATE_L))
    tally_card(a, xs[i % L_COLS], ys[i // L_COLS], L_W, L_H,
               name, r['n'], color, tint, 13.5)

a.add(txt(48, y_edge_hdr, 'RELATIONSHIP TYPES  ·  %d EDGES' % edge_total,
          13, MUTED, 700, family=MONO))
exs = [48 + i * 216 for i in range(E_COLS)]
eys = [y_edge + i * E_STEP for i in range(e_rows)]
for i, r in enumerate(EDGES):
    tally_card(a, exs[i % E_COLS], eys[i // E_COLS], E_W, E_H,
               r['type'], r['n'], SLATE, SLATE_L, 12.0)

a.add(rect(48, y_cav, 1264, 62, RED_L, RED, rx=10, sw=1))
a.add(rect(48, y_cav + 10, 5, 42, RED, rx=2))
a.add(txt(66, y_cav + 24, 'CAVEAT', 14, RED, 700))
a.add(txt(140, y_cav + 24, 'Hand-declared research graph, not a learned model and not validation data.', 13.5, INK))
a.add(txt(66, y_cav + 46, 'Counts measured from the bundle itself. Accuracy vs human-resolved outcomes is null / untested; nothing deployed.', 13, MUTED))
a.add(txt(48, y_cav + 84, 'Diagram is an explanation, not evidence. Built structure as of 2026-12-03.', 12, MUTED))
a.save(str(OUT / 'bundle-inventory.png'))
(OUT / 'bundle-inventory.svg').write_text(a.svg(), encoding='utf-8')


# ===================== DIAGRAM B: typed path zoom =====================
b = Canvas(1360, 690)
header(b, 'anti-slop.rl — the typed paths the runtime traverses',
       'What connected data gives that flat rows do not: the reason a fix is suggested')
legend(b)


def node(c, x, y, w, h, title, sub, color, tint):
    c.add(rect(x, y, w, h, tint, RULE, rx=11, sw=1))
    c.add(rect(x, y + 10, 5, h - 20, color, rx=2))
    c.add(txt(x + 18, y + 30, title, 16, color, 700))
    c.add(txt(x + 18, y + 52, sub, 13, MUTED))


# --- Path 1: real published page -> construct, with edges buffered first ---
b.add(txt(48, 150, 'PATH 1  ·  from a real published page to the construct', 13, MUTED, 700, family=MONO))
p1 = [(48, 'PublishedPage', '8 real pages'), (310, 'ClaimFinding', '7 detected terms'),
      (572, 'Construct C9', 'published_copy_claims'), (834, 'Method M17', 'claim audit lane'),
      (1096, 'Source', '244 with provenance')]
cols = [(SLATE, SLATE_L), (SLATE, SLATE_L), (AMBER, AMBER_L), (AMBER, AMBER_L), (TEAL, TEAL_L)]
mid = 226
edges = []
edges += [line(228, mid, 310, mid, EDGE, 1.8), head(310, mid, 1, 0, EDGE)]
edges += [line(490, mid, 572, mid, EDGE, 1.8), head(572, mid, 1, 0, EDGE)]
edges += [line(834, mid, 752, mid, EDGE, 1.8), head(752, mid, -1, 0, EDGE)]
edges += [line(1014, mid, 1096, mid, EDGE, 1.8), head(1096, mid, 1, 0, EDGE)]
b.prepend(*edges)
for (x, t, s), (color, tint) in zip(p1, cols):
    node(b, x, 190, 180, 72, t, s, color, tint)
for cx, lab in [(269, 'HAS_CLAIM_FINDING'), (531, 'ON_CONSTRUCT'),
                (793, 'MEASURES  (Method -> Construct)'), (1055, 'EVIDENCED_BY')]:
    b.add(chip(cx, 172, lab, MUTED, 10.5))

# --- Path 2: method -> graph-sourced fixes ---
b.add(txt(48, 300, 'PATH 2  ·  from the method to the graph-sourced fixes', 13, MUTED, 700, family=MONO))
edges2 = [line(278, 376, 400, 376, EDGE, 1.8), head(400, 376, 1, 0, EDGE),
          line(630, 376, 752, 376, EDGE, 1.8), head(752, 376, 1, 0, EDGE)]
b.prepend(*edges2)
node(b, 48, 340, 230, 72, 'Method M17', 'USES_GUIDANCE source', AMBER, AMBER_L)
node(b, 400, 340, 230, 72, 'GuidanceRule', '10 ranked fix nodes', VIOLET, VIOLET_L)
node(b, 752, 340, 230, 72, 'Construct C9', 'APPLIES_TO target', AMBER, AMBER_L)
b.add(chip(339, 322, 'USES_GUIDANCE', MUTED, 10.5))
b.add(chip(691, 322, 'APPLIES_TO', MUTED, 10.5))

# --- Boundary path ---
b.add(txt(48, 450, 'BOUNDARY  ·  what the graph refuses to measure', 13, MUTED, 700, family=MONO))
b.prepend(line(278, 522, 400, 522, EDGE, 1.8), head(400, 522, 1, 0, EDGE))
node(b, 48, 490, 230, 64, 'Construct C7', 'value_created', RED, RED_L)
node(b, 400, 490, 230, 64, 'OutOfScope O6', 'explicit abstention', RED, RED_L)
b.add(chip(339, 472, 'ABSTAINS_ON', MUTED, 10.5))
b.add(txt(660, 528, 'Zero MEASURES edges. Query 17 returns verdict: ABSTAIN.', 13.5, MUTED))

b.add(txt(48, 578, 'Query 22:', 12.5, MUTED, 700, family=MONO))
b.add(txt(130, 578,
          'MATCH (p:PublishedPage)-[:HAS_CLAIM_FINDING]->(f:ClaimFinding)-[:ON_CONSTRUCT]->(c:Construct)',
          12.5, INK, family=MONO))

b.add(rect(48, 592, 1264, 62, RED_L, RED, rx=10, sw=1))
b.add(rect(48, 602, 5, 42, RED, rx=2))
b.add(txt(66, 616, 'CAVEAT', 14, RED, 700))
b.add(txt(140, 616, 'These are DECLARED relationships in a hand-built graph, not learned or validated.', 13.5, INK))
b.add(txt(66, 638, 'The runtime queries them read-only. Accuracy vs human-resolved outcomes is null / untested; nothing deployed.', 13, MUTED))
b.add(txt(48, 676, 'Diagram is an explanation, not evidence. Built structure as of 2026-12-03.', 12, MUTED))
b.save(str(OUT / 'bundle-path.png'))
(OUT / 'bundle-path.svg').write_text(b.svg(), encoding='utf-8')

print('wrote bundle-inventory.png and bundle-path.png')
print('measured:', node_total, 'nodes /', edge_total, 'edges /', len(LABELS), 'labels /', len(EDGES), 'edge types')
