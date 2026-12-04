#!/usr/bin/env python3
"""TDD acceptance suite for making Relate load-bearing at runtime (HG1-HG7).

Written BEFORE GuidanceRule nodes, the runtime queries and the graph code
exist. The first run must fail on missing-artifact assertions, not on import or
syntax errors.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diagnose  # noqa: E402

STORE = ROOT / 'anti-slop.rl'
Q_GUIDANCE = ROOT / 'queries' / '19-runtime-guidance.cypher'
Q_CONTEXT = ROOT / 'queries' / '20-runtime-context.cypher'
PASSIVE = "Several things need to be handled soon."


def relate_rows(query_file, graph=None):
    graph = graph or STORE
    cypher = query_file.read_text(encoding='utf-8')
    p = subprocess.run(['relate', '-d', str(graph), '--json', '-c', cypher],
                       text=True, capture_output=True, cwd=str(ROOT), timeout=60)
    if p.returncode != 0:
        raise RuntimeError(f'relate exit {p.returncode}: {p.stderr[:300]}')
    objs = [json.loads(l) for l in p.stdout.splitlines() if l.strip().startswith('{')]
    return [r for o in objs for r in o.get('data', [])]


def run_cli(*args):
    return subprocess.run([sys.executable, str(ROOT / 'diagnose.py'), *args],
                          text=True, capture_output=True, cwd=str(ROOT), timeout=60)


class TestGraphRuntime(unittest.TestCase):

    def test_HG1_guidance_rules_live_in_the_store(self):
        self.assertTrue(Q_GUIDANCE.is_file(), '19-runtime-guidance.cypher not built (RED)')
        rows = relate_rows(Q_GUIDANCE)
        self.assertEqual(len(rows), 5)
        self.assertEqual({r['kind'] for r in rows},
                         {'owner', 'deadline', 'quantity', 'referent', 'evidence'})
        self.assertTrue(all(r['fix'] and r['why'] and r['good_answer'] for r in rows))

    def test_HG2_connected_context_query_returns_the_path(self):
        self.assertTrue(Q_CONTEXT.is_file(), '20-runtime-context.cypher not built (RED)')
        rows = relate_rows(Q_CONTEXT)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['construct'], 'ambiguity')
        self.assertEqual(rows[0]['method'], 'M16')
        self.assertTrue(set(rows[0]['limits']))
        self.assertTrue(set(rows[0]['evidence']))

    def test_HG3_cli_output_shows_the_graph_traversal(self):
        self.assertTrue(Q_GUIDANCE.is_file(), '19-runtime-guidance.cypher not built (RED)')
        p = run_cli('--text', PASSIVE)
        self.assertEqual(p.returncode, 0, p.stderr[:300])
        self.assertIn('## Graph context', p.stdout)
        self.assertIn('anti-slop.rl', p.stdout)
        # v0.6: user-facing output is plain English. Assert the plain wording
        # for graph-sourced fixes, not the internal node label.
        self.assertIn('In plain words', p.stdout)
        self.assertIn('ranked fixes are stored as rules', p.stdout)
        self.assertIn('ABSTAIN', p.stdout)

    def test_HG4_guidance_is_graph_sourced_not_hardcoded(self):
        # Clone the store, change ONE GuidanceRule in the graph, and prove the
        # CLI output changes without any Python edit.
        self.assertTrue(Q_GUIDANCE.is_file(), '19-runtime-guidance.cypher not built (RED)')
        scratch = Path(tempfile.mkdtemp(prefix='hg4-'))
        clone = scratch / 'store'
        try:
            c = subprocess.run(['relate', 'clone', str(STORE), str(clone)],
                               text=True, capture_output=True, cwd=str(ROOT), timeout=60)
            self.assertEqual(c.returncode, 0, c.stderr[:300])
            marker = 'GRAPH_SOURCED_MARKER_42'
            u = subprocess.run(['relate', '-d', str(clone), '--json', '-c',
                                f"MATCH (g:GuidanceRule {{kind:'owner'}}) SET g.fix = '{marker}' RETURN count(g) AS n"],
                               text=True, capture_output=True, cwd=str(ROOT), timeout=60)
            self.assertEqual(u.returncode, 0, u.stderr[:300])
            p = run_cli('--text', PASSIVE, '--graph', str(clone))
            self.assertEqual(p.returncode, 0, p.stderr[:300])
            self.assertIn(marker, p.stdout, 'CLI did not read guidance from the graph')
            self.assertNotIn(marker, run_cli('--text', PASSIVE).stdout)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)

    def test_HG5_missing_store_fails_closed(self):
        self.assertTrue(Q_GUIDANCE.is_file(), '19-runtime-guidance.cypher not built (RED)')
        p = run_cli('--text', PASSIVE, '--graph', '/nonexistent/definitely-missing.rl')
        self.assertNotEqual(p.returncode, 0, 'missing store must not silently fall back')
        self.assertIn('store', (p.stderr + p.stdout).lower())

    def test_HG6_python_mirror_matches_graph_rows(self):
        self.assertTrue(Q_GUIDANCE.is_file(), '19-runtime-guidance.cypher not built (RED)')
        rows = {r['kind']: r for r in relate_rows(Q_GUIDANCE)}
        self.assertEqual(set(rows), set(diagnose.GUIDANCE))
        for kind, g in diagnose.GUIDANCE.items():
            self.assertEqual(rows[kind]['fix'], g['fix'])
            self.assertEqual(rows[kind]['why'], g['why'])
            self.assertEqual(rows[kind]['good_answer'], g['good'])

    def test_HG7_runtime_queries_are_read_only(self):
        self.assertTrue(Q_GUIDANCE.is_file(), '19-runtime-guidance.cypher not built (RED)')
        run_cli('--text', PASSIVE)  # warm-up
        before = {p.name for p in ROOT.iterdir()}
        run_cli('--text', PASSIVE)
        after = {p.name for p in ROOT.iterdir()}
        self.assertEqual(before, after, 'runtime graph query created files in the project')


if __name__ == '__main__':
    unittest.main(verbosity=2)
