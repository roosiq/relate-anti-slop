#!/usr/bin/env python3
"""RED gate for integrating the new work into the Relate system of record.

Written BEFORE the changes. First run must fail on missing families, not on
import or syntax errors.
"""
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import sor  # noqa: E402

STORE = ROOT / 'anti-slop.rl'


def cypher(q):
    p = subprocess.run(['relate', '-d', str(STORE), '--json', '-c', q],
                       text=True, capture_output=True, cwd=str(ROOT), timeout=60)
    return [r for l in p.stdout.splitlines() if l.strip().startswith('{')
            for r in json.loads(l).get('data', [])]


class RelateIntegration(unittest.TestCase):

    def test_RI1_new_node_families_exist_in_graph_json(self):
        g = json.loads((ROOT / 'graph.json').read_text())
        for fam, n in [('patterns', 93), ('precedents', 3),
                       ('detectors', 3), ('deployments', 1)]:
            self.assertIn(fam, g, f'{fam} family not built (RED)')
            self.assertEqual(len(g[fam]), n, f'{fam}: expected {n}, got {len(g[fam])}')

    def test_RI2_new_edge_families_exist(self):
        g = json.loads((ROOT / 'graph.json').read_text())
        for fam in ['pattern_axis', 'pattern_precedent',
                    'detector_method', 'deployment_document']:
            self.assertIn(fam, g, f'{fam} edge family not built (RED)')
            self.assertTrue(g[fam], f'{fam} is empty')

    def test_RI3_patterns_are_queryable_in_the_store(self):
        rows = cypher('MATCH (p:Pattern) RETURN count(p) AS c')
        self.assertTrue(rows, 'Pattern label missing from store (RED)')
        self.assertEqual(rows[0]['c'], 93, f'store has {rows[0]["c"]} patterns')

    def test_RI4_deployment_node_is_honest(self):
        rows = cypher('MATCH (d:Deployment) RETURN d.url AS url, '
                      'd.version_id AS v, d.is_hosted_service AS hosted, '
                      'd.draft_mode AS draft, d.custom_domain AS domain, '
                      'd.public_repo AS repo')
        self.assertEqual(len(rows), 1, f'expected 1 deployment, got {len(rows)}')
        r = rows[0]
        self.assertEqual(r['url'], 'https://anti-slop.ryancook.name')
        self.assertEqual(r['domain'], 'anti-slop.ryancook.name')
        self.assertEqual(r['repo'], 'https://github.com/roosiq/relate-anti-slop')
        self.assertFalse(r['hosted'], 'preview must not be labelled a hosted service')
        self.assertTrue(r['draft'])
        self.assertTrue(r['v'])

    def test_RI5_detectors_declare_graph_resident_boundary(self):
        rows = cypher('MATCH (d:Detector) RETURN d.id AS id, d.graph_sourced AS gs, '
                      'd.fix_graph_sourced AS fgs, d.implementation AS impl')
        self.assertEqual(len(rows), 3, f'expected 3 detectors, got {len(rows)}')
        by_id = {r['id']: r for r in rows}
        self.assertEqual(set(by_id), {'DET01', 'DET02', 'DET03'})
        # DET02 (W06) was withdrawn 2026-12-05 after 213 false positives on
        # published research notes; it is no longer a graph-resident rule.
        for did in ('DET01', 'DET03'):
            self.assertTrue(by_id[did]['gs'])
            self.assertTrue(by_id[did]['fgs'])
            self.assertIn('cypher', by_id[did]['impl'])
        self.assertEqual(by_id['DET02']['impl'], 'withdrawn')
        self.assertFalse(by_id['DET02']['gs'])
        self.assertFalse(by_id['DET02']['fgs'])

    def test_RI6_new_artifacts_are_hashed_as_documents(self):
        g = json.loads((ROOT / 'graph.json').read_text())
        paths = {d['path'] for d in g['documents']}
        for p in ['site/src/index.html', 'site/src/status.html',
                  'research/current-content-audit.md',
                  'research/site-worked-example.txt',
                  'research/pattern-registry.json',
                  'research/relate-integration-state.md']:
            self.assertIn(p, paths, f'{p} not hashed as a Document (RED)')

    def test_RI7_no_raw_probe_text_in_node_properties(self):
        g = json.loads((ROOT / 'graph.json').read_text())
        for p in g.get('patterns', []):
            self.assertIn('probe_sha256', p, 'probe is stored as raw text')
            self.assertNotIn('probe', p, 'raw probe text leaked into a node')
            self.assertNotIn('example', p, 'raw example text leaked into a node')

    def test_RI8_named_query_28_resolves_the_connected_path(self):
        q = ROOT / 'queries' / '28-integration-overview.cypher'
        self.assertTrue(q.is_file(), 'query 28 not built (RED)')
        rows = cypher(q.read_text())
        self.assertTrue(rows, 'connected Pattern→Construct path returned no rows')
        self.assertTrue(all(r.get('axis_id') for r in rows))

    def test_RI9_manifest_partition_is_correct(self):
        m = json.loads((ROOT / 'manifest.json').read_text())
        self.assertIn('patterns', m['nodes'], 'patterns counted as edges (RED)')
        self.assertIn('pattern_axis', m['edges'],
                      'pattern edges counted as nodes (RED)')
        self.assertEqual(sum(m['nodes'].values()), m['store_info']['node_count'])
        self.assertEqual(sum(m['edges'].values()), m['store_info']['rel_count'])

    def test_RI10_collect_is_deterministic(self):
        a = json.dumps(sor.collect(), sort_keys=True, separators=(',', ':'))
        b = json.dumps(sor.collect(), sort_keys=True, separators=(',', ':'))
        self.assertEqual(hashlib.sha256(a.encode()).hexdigest(),
                         hashlib.sha256(b.encode()).hexdigest())


if __name__ == '__main__':
    unittest.main(verbosity=2)
