#!/usr/bin/env python3
"""HISTORICAL proof-of-concept — superseded 2026-12-04.

This reproduced the CLI output from flat methods.json *before* the
graph-resident-rules change. It is kept as the evidence behind
research/relate-value-audit.md, which now carries a REMEDIATED banner.

It no longer proves that a flat file suffices: diagnose.py now loads all 125
executable detection rules from DetectorRule nodes via read-only Cypher, so
running this shim still requires a Relate store for load_detector_rules().
Deleting one of those nodes breaks the output (test_graph_resident_rules::GR6).
"""
import io, json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / 'vendor'))
import diagnose  # noqa: E402

M = json.loads((R / 'methods.json').read_text())
GR, MG, CA = M['guidance_rules'], M['method_guidance'], M['construct_abstains']
# build.py derives these edge families from each method's own fields.
MEAS = [{'mid': m['id'], 'cid': cid} for m in M['methods'] for cid in m['measures']]
ML = [{'mid': m['id'], 'lid': lid} for m in M['methods'] for lid in m['limits']]
ME = [{'mid': m['id'], 'sid': f"S{sid:03d}"}
      for m in M['methods'] for sid in m['source_ids']]
OOS = {o['id']: o for o in M['out_of_scope']}
CON = {c['id']: c for c in M['constructs']}
METH = {m['id']: m for m in M['methods']}


def rules_for(mid, axis):
    gids = [x['gid'] for x in MG if x['mid'] == mid]
    return sorted([dict(g) for g in GR if g['id'] in gids and g['axis'] == axis],
                  key=lambda r: r['rank'])


def context_for(cid, with_id=False):
    out = []
    for x in MEAS:
        if x['cid'] != cid:
            continue
        mid = x['mid']
        d = {'construct': CON[cid]['name'], 'method': mid,
             'method_name': METH[mid]['name'],
             'limits': [y['lid'] for y in ML if y['mid'] == mid],
             'evidence': [y['sid'] for y in ME if y['mid'] == mid]}
        if with_id:
            d['construct_id'] = cid
        out.append(d)
    return sorted(out, key=lambda r: r['method'])


def abstention():
    nm = len([x for x in MEAS if x['cid'] == 'C7'])
    reasons = [OOS[x['oid']]['reason'] for x in CA if x['cid'] == 'C7']
    return [{'construct': 'C7', 'name': 'value_created', 'n_methods': nm,
             'abstention_reasons': reasons,
             'verdict': 'ABSTAIN' if nm == 0 else 'MEASURED'}]


diagnose.load_graph_context = lambda graph: (
    rules_for('M16', 'ambiguity'), rules_for('M17', 'published_copy'),
    context_for('C8'), context_for('C9', True), abstention())
diagnose.load_style_rules = lambda graph: rules_for('M18', 'writing_style')

TEXT = ('Our platform boosts productivity by 300%. Industry experts argue the '
        'approach improves retention.')
MODE = sys.argv[1] if len(sys.argv) > 1 else 'published'
sys.argv = ['diagnose.py', '--graph', str(R / 'anti-slop.rl'),
            '--mode', MODE, '--text', TEXT]
buf = io.StringIO()
old = sys.stdout
sys.stdout = buf
rc = diagnose.main()
sys.stdout = old
sys.stdout.write(buf.getvalue())
sys.exit(rc)
