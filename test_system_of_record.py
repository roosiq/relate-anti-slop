#!/usr/bin/env python3
"""RED gate for the v0.5 system-of-record layer.

Written before the graph was extended: every assertion here should fail until
build.py, the new queries and verify.py are updated.
"""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / 'anti-slop.rl'


def query(cypher):
    p = subprocess.run(['relate', '-d', str(BUNDLE), '--json', 'query'],
                       input=cypher, text=True, capture_output=True,
                       cwd=str(ROOT), timeout=60)
    if p.returncode != 0:
        raise RuntimeError((p.stderr.strip() or p.stdout.strip())[:300])
    return [r for l in p.stdout.splitlines() if l.strip().startswith('{')
            for r in json.loads(l).get('data', [])]


NEW_LABELS = ['Document', 'Query', 'Audit', 'AuditFinding', 'Run',
              'RunFinding', 'RunAnswer', 'Revision', 'ImprovementCheck']
NEW_TYPES = ['HAS_FINDING', 'INTERROGATES', 'USES_METHOD', 'CONTRIBUTES_TO',
             'APPLIES_GUIDANCE', 'ANSWERED_WITH', 'FILLS',
             'REVISED_AS', 'CHECKED_BY', 'RECORDED_IN', 'DOCUMENTED_IN']


class SystemOfRecord(unittest.TestCase):

    def test_SOR1_new_node_families_exist(self):
        rows = query("MATCH (n) RETURN labels(n) AS labels, count(n) AS n")
        have = {r['labels'][0] for r in rows}
        self.assertTrue(set(NEW_LABELS) <= have,
                        f'missing labels: {sorted(set(NEW_LABELS) - have)}')

    def test_SOR2_new_edge_families_exist(self):
        rows = query("MATCH ()-[r]->() RETURN type(r) AS t, count(r) AS n")
        have = {r['t'] for r in rows}
        # DOCUMENTED_IN already existed; the rest are new.
        self.assertTrue({'INTERROGATES', 'USES_METHOD', 
                         'APPLIES_GUIDANCE', 'ANSWERED_WITH', 'FILLS',
                         'REVISED_AS', 'CHECKED_BY', 'RECORDED_IN'} <= have,
                        f'missing edge types: {have}')

    def test_SOR3_no_raw_text_in_node_properties(self):
        rows = query("""MATCH (n)
WHERE any(k IN keys(n) WHERE toString(n[k]) CONTAINS '## Ambiguity findings'
   OR toString(n[k]) CONTAINS '## Published-copy claims'
   OR toString(n[k]) CONTAINS 'Faithful revision'
   OR toString(n[k]) CONTAINS 'Several things need to be handled')
RETURN count(n) AS n""")
        self.assertEqual(rows[0]['n'], 0,
                         'raw draft text or rendered output leaked into a node')

    def test_SOR4_documents_are_hashed_not_stored(self):
        rows = query("MATCH (d:Document) RETURN d.sha256 AS sha, d.path AS path LIMIT 3")
        self.assertTrue(rows, 'no Document nodes')
        for r in rows:
            self.assertTrue(r['sha'] and len(r['sha']) == 64,
                            f'Document missing sha256: {r}')

    def test_SOR5_connected_path_resolves(self):
        q = (ROOT / 'queries' / '24-runtime-finding-to-evidence.cypher')
        self.assertTrue(q.is_file(), 'query 24 not built (RED)')
        rows = query(q.read_text())
        self.assertTrue(rows, 'connected path returned no rows')
        self.assertTrue(all(r.get('source') for r in rows),
                        'a path has no Source at the end')

    def test_SOR6_coverage_query_exists(self):
        q = (ROOT / 'queries' / '25-system-of-record-coverage.cypher')
        self.assertTrue(q.is_file(), 'query 25 not built (RED)')
        rows = query(q.read_text())
        self.assertTrue(rows, 'coverage query returned no rows')

    def test_SOR7_graph_version_bumped(self):
        g = json.loads((ROOT / 'graph.json').read_text())
        self.assertTrue(any(k.startswith('runs') or k == 'documents' for k in g),
                        'graph.json has no system-of-record families (RED)')

    def test_SOR9_no_numeric_abstention_in_graph(self):
        rows = query("""MATCH (f:AuditFinding) WHERE f.status = 'ABSTAIN'
RETURN f.metric AS metric, f.value AS value, f.abstains AS abstains""")
        self.assertTrue(rows, 'no abstention findings')
        for r in rows:
            self.assertIsNone(r['value'],
                              f'{r["metric"]} carries a numeric value: {r["value"]}')
            self.assertTrue(r['abstains'])

    def test_SOR8_abstention_gates_unchanged(self):
        a = json.loads((ROOT / 'accuracy-and-value-audit.json').read_text())
        v = json.loads((ROOT / 'value-created-diagnostic.json').read_text())
        self.assertIsNone(a['accuracy_vs_resolved_outcomes'])
        self.assertIsNone(v['value_created_correlation'])
        self.assertEqual(a['result'], 'untested')
        self.assertEqual(v['result'], 'untested')


if __name__ == '__main__':
    unittest.main(verbosity=2)
