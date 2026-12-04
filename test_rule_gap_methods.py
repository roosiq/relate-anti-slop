#!/usr/bin/env python3
"""RED gate: declared rules, patterns and gaps must be connected in the graph."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / 'anti-slop.rl'


def query(cypher):
    p = subprocess.run(['relate', '-d', str(BUNDLE), '--json', '--max-rows', '5000', 'query'],
                       input=cypher, text=True, capture_output=True,
                       cwd=str(ROOT), timeout=60)
    if p.returncode != 0:
        raise RuntimeError((p.stderr.strip() or p.stdout.strip())[:300])
    return [r for l in p.stdout.splitlines() if l.strip().startswith('{')
            for r in json.loads(l).get('data', [])]


class RuleGapMethods(unittest.TestCase):

    def test_RG1_gap_methods_exist(self):
        rows = query("MATCH (m:Method {family:'gap_reconciliation'}) "
                     "RETURN m.id AS id ORDER BY id")
        self.assertEqual({r['id'] for r in rows},
                         {'M19', 'M20', 'M21', 'M22'},
                         f'gap methods missing: {rows}')

    def test_RG2_rules_derive_from_declared_patterns(self):
        rows = query('MATCH (:DetectorRule)-[r:DERIVES_FROM]->(:Pattern) RETURN count(r) AS n')
        self.assertGreaterEqual(rows[0]['n'], 5,
                                'rules are not bound to their declared patterns')

    def test_RG3_methods_connect_to_rules_and_gaps(self):
        r = query("MATCH (m:Method {family:'gap_reconciliation'})-[:BINDS_RULE]->(:DetectorRule) "
                  "RETURN count(*) AS n")[0]['n']
        a = query("MATCH (:Method {family:'gap_reconciliation'})-[:ADDRESSES]->(:Pattern) "
                  "RETURN count(*) AS n")[0]['n']
        self.assertGreaterEqual(r, 5, 'no method-to-rule edges')
        self.assertGreaterEqual(a, 20, 'no method-to-gap edges')

    def test_RG4_negative_controls_bound_to_rules(self):
        rows = query('MATCH (:DetectorRule)-[r:GUARDED_BY]->(:Pattern) RETURN count(r) AS n')
        self.assertGreaterEqual(rows[0]['n'], 4,
                                'negative controls are not bound to rules')

    def test_RG5_authorship_cues_never_become_rules(self):
        rows = query("MATCH (:DetectorRule)-[r:DERIVES_FROM]->(p:Pattern) "
                     "WHERE p.axis = 'authorship_triage' RETURN count(r) AS n")
        self.assertEqual(rows[0]['n'], 0,
                         'an authorship cue became an executable rule')

    def test_RG6_abstention_has_no_numeric_value(self):
        rows = query("MATCH (m:Method {id:'M22'}) RETURN m.status AS status, "
                     "m.abstains AS abstains, m.graph_sourced AS graph_sourced, "
                     "m.basis_status AS basis_status, keys(m) AS keys")
        self.assertTrue(rows, 'M22 missing')
        m = rows[0]
        self.assertEqual(m['status'], 'ABSTAIN')
        self.assertIs(m['abstains'], True)
        self.assertIs(m['graph_sourced'], False)
        self.assertEqual(m['basis_status'], 'absent')
        self.assertNotIn('value', m['keys'], 'abstention carries a numeric value')
        abst = query("MATCH (:Method {id:'M22'})-[r:ABSTAINS_ON]->(:OutOfScope {id:'O6'}) "
                     "RETURN count(r) AS n")
        self.assertEqual(abst[0]['n'], 1, 'abstention is not bound to O6')

    def test_RG7_open_decision_recorded(self):
        rows = query("MATCH (m:Method {id:'M20'}) RETURN m.status AS status")
        self.assertEqual(rows[0]['status'], 'open_decision')
        n = query("MATCH (:Method {id:'M20'})-[:ADDRESSES]->(p:Pattern) "
                  "WHERE p.axis = 'claim_support' RETURN count(*) AS n")[0]['n']
        self.assertGreaterEqual(n, 20, 'claim-support tier not connected')

    def test_RG8_coverage_query_executes(self):
        q = ROOT / 'queries' / '30-rule-gap-coverage.cypher'
        self.assertTrue(q.is_file(), 'coverage query missing')
        rows = query(q.read_text())
        self.assertTrue(rows, 'coverage query returned no rows')


if __name__ == '__main__':
    unittest.main(verbosity=2)
