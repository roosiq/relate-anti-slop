#!/usr/bin/env python3
"""RED gate — detection rules must live in the Relate graph, not in Python.

Falsification contract (from research/score-levers.md): deleting a DetectorRule
node in a cloned store must remove that finding from CLI output. If it does not,
the change is cosmetic and earns nothing.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'vendor'))
import diagnose  # noqa: E402

BASE = json.loads((ROOT / 'research' / 'graph-rules-baseline.json').read_text())
RULES = json.loads((ROOT / 'research' / 'detector-rules.json').read_text())['rules']


def cli(graph, mode, text):
    p = subprocess.run(
        ['python3', 'diagnose.py', '--graph', str(graph), '--mode', mode, '--text', text],
        capture_output=True, text=True, cwd=str(ROOT))
    return p.returncode, p.stdout, p.stderr


def cypher(graph, q):
    p = subprocess.run(['relate', '-d', str(graph), '--json', '--max-rows', '1000',
                        '-c', q],
                       capture_output=True, text=True, cwd=str(ROOT))
    rows = [r for line in p.stdout.splitlines() if line.strip().startswith('{')
            for r in json.loads(line).get('data', [])]
    return p.returncode, rows, p.stderr


def clone_store():
    d = Path(tempfile.mkdtemp(prefix='grrules-', dir=str(Path(tempfile.gettempdir()))))
    dst = d / 'store'
    shutil.copytree(ROOT / 'store', dst)
    return d, dst


class TestGraphResidentRules(unittest.TestCase):

    def test_GR1_canonical_rule_file_is_complete(self):
        self.assertGreaterEqual(len(RULES), 100)
        fields = {'id', 'kind', 'axis', 'family', 'role', 'regex',
                  'replacement', 'rank', 'method_id', 'source'}
        for r in RULES:
            self.assertTrue(fields <= set(r), f'missing fields in {r}')
            re.compile(r['regex'], re.I)  # must compile
        self.assertEqual(len({r['id'] for r in RULES}), len(RULES), 'ids not unique')

    def test_GR2_store_has_detector_rule_nodes_and_edges(self):
        rc, rows, err = cypher(ROOT / 'anti-slop.rl',
                               'MATCH (r:DetectorRule) RETURN count(r) AS c')
        self.assertEqual(rc, 0, err)
        self.assertEqual(rows[0]['c'] if rows else 0, len(RULES))
        rc, rows, err = cypher(
            ROOT / 'anti-slop.rl',
            'MATCH (m:Method)-[:USES_RULE]->(r:DetectorRule) '
            'RETURN count(r) AS c')
        self.assertEqual(rc, 0, err)
        self.assertEqual(rows[0]['c'] if rows else 0, len(RULES))

    def test_GR3_diagnose_has_no_hardcoded_detection_lexicon(self):
        src = (ROOT / 'diagnose.py').read_text()
        for banned in ('CLAIM_PATTERNS = {', 'STYLE_GLOSSARY = [',
                       'STYLE_PATTERNS = {', 'HEDGE_RE = re.compile(',
                       'CHANGE_VERB_RE = re.compile(', 'VAGUE_AUTHORITY_RE = re.compile('):
            self.assertNotIn(banned, src, f'{banned} still hardcoded in diagnose.py')

    def test_GR4_loader_reads_rules_from_the_store(self):
        self.assertTrue(hasattr(diagnose, 'load_detector_rules'),
                        'load_detector_rules() not implemented (RED)')
        rows = diagnose.load_detector_rules(ROOT / 'anti-slop.rl')
        self.assertEqual(len(rows), len(RULES))
        self.assertTrue(all('regex' in r for r in rows))

    def test_GR5_cli_output_is_byte_identical_to_baseline(self):
        for name, case in BASE.items():
            rc, out, err = cli(ROOT / 'anti-slop.rl', case['mode'], case['text'])
            self.assertEqual(rc, case['exit'], f'{name} exit changed: {err}')
            self.assertEqual(out, case['stdout'], f'{name} output changed')

    def test_GR6_deleting_one_rule_breaks_output(self):
        """THE falsification test. A purely decorative graph fails this."""
        target = next(r for r in RULES if r['regex'] == r'\bdelve into\b')
        probe = 'We delve into the details.'
        rc, full, err = cli(ROOT / 'anti-slop.rl', 'published', probe)
        self.assertEqual(rc, 0, err)
        self.assertIn('delve into', full, 'probe does not exercise the target rule')

        d, store = clone_store()
        try:
            rc, _, err = cypher(store, f"MATCH (r:DetectorRule {{id:'{target['id']}'}}) "
                                       'DETACH DELETE r')
            self.assertEqual(rc, 0, err)
            rc, ablated, err = cli(store, 'published', probe)
            self.assertEqual(rc, 0, err)
            self.assertNotEqual(ablated, full,
                                'ABLATION FAILED: deleting a DetectorRule node did '
                                'not change CLI output — the graph is decorative')
            self.assertNotIn('delve into', ablated)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_GR7_editing_a_rule_changes_which_spans_are_flagged(self):
        target = next(r for r in RULES if r['regex'] == r'\bdelve into\b')
        probe = 'We delve into the details.'
        d, store = clone_store()
        try:
            rc, _, err = cypher(
                store, f"MATCH (r:DetectorRule {{id:'{target['id']}'}}) "
                       "SET r.regex = 'QUANTUM_NEVER_MATCH'")
            self.assertEqual(rc, 0, err)
            rc, edited, err = cli(store, 'published', probe)
            self.assertEqual(rc, 0, err)
            self.assertNotIn('delve into', edited,
                             'editing a rule in the store did not change output')
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_GR8_missing_rules_fail_closed(self):
        d, store = clone_store()
        try:
            cypher(store, 'MATCH (r:DetectorRule) DETACH DELETE r')
            rc, out, err = cli(store, 'published', 'We delve into the details.')
            self.assertEqual(rc, 2, f'expected fail-closed exit 2, got {rc}')
            self.assertEqual(out, '')
            self.assertIn('DetectorRule', err)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_GR9_named_query_29_exists_and_runs(self):
        q = ROOT / 'queries' / '29-detector-rules.cypher'
        self.assertTrue(q.exists(), 'named query 29 missing')
        rc, rows, err = cypher(ROOT / 'anti-slop.rl', q.read_text())
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(rows), len(RULES))

    def test_GR10_detector_nodes_declare_the_new_boundary(self):
        rc, rows, err = cypher(
            ROOT / 'anti-slop.rl',
            'MATCH (d:Detector) RETURN d.id AS id, d.graph_sourced AS gs, '
            'd.implementation AS impl, d.fix_graph_sourced AS fgs')
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(rows), 3)
        by_id = {r['id']: r for r in rows}
        self.assertEqual(set(by_id), {'DET01', 'DET02', 'DET03'})
        # W06 was withdrawn: it is an authorship-adjacent cue, not benefit
        # inflation. A1 and W8 remain graph-resident rules.
        for did in ('DET01', 'DET03'):
            r = by_id[did]
            self.assertTrue(r['gs'], f'{did} must declare graph-sourced rules')
            self.assertTrue(r['fgs'])
            self.assertIn('cypher', r['impl'])
        w = by_id['DET02']
        self.assertEqual(w['impl'], 'withdrawn')
        self.assertFalse(w['gs'])
        self.assertFalse(w['fgs'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
