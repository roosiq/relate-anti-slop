#!/usr/bin/env python3
"""TDD acceptance suite: published-copy lane + submission case (PC1-PC7).

Written BEFORE C9/M17, claim_audit, the runtime sections and the Part B
artifacts exist. First run must fail on missing-artifact assertions, not on
import or syntax errors.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diagnose  # noqa: E402

STORE = ROOT / 'anti-slop.rl'
Q_PUB = ROOT / 'queries' / '21-published-copy-guidance.cypher'
Q_FIND = ROOT / 'queries' / '22-published-copy-findings.cypher'
LEDGER = ROOT / 'brand-ledger.json'
SOURCES_PY = str(ROOT / 'vendor' / 'sources.py')

HYPE_TEXT = ("Our platform transform your workflow with seamless, game-changing "
            "AI that unlocks effortless productivity. It detects AI with 100% "
            "accuracy and is private by design. Everything you need, all-in-one. "
            "Ready to reimagine work?")
QUIET_TEXT = ("Paste corporate prose and press Check. You get a score out of 100, "
              "the tier it lands in, and the two lanes behind it. Your text is "
              "scored once and not stored.")


class _P(HTMLParser):
    def __init__(self):
        super().__init__(); self.txt = []; self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script', 'head', 'svg'): self.skip += 1
    def handle_endtag(self, tag):
        if tag in ('style', 'script', 'head', 'svg') and self.skip: self.skip -= 1
    def handle_data(self, data):
        if not self.skip and data.strip(): self.txt.append(' '.join(data.split()))


def prose(p):
    q = _P(); q.feed(Path(p).read_text(encoding='utf-8', errors='replace'))
    return ' '.join(q.txt).strip()


def relate_rows(qf, graph=None):
    graph = graph or STORE
    p = subprocess.run(['relate', '-d', str(graph), '--json', '-c', qf.read_text()],
                       text=True, capture_output=True, cwd=str(ROOT), timeout=60)
    if p.returncode != 0: raise RuntimeError(p.stderr[:300])
    return [r for l in p.stdout.splitlines() if l.strip().startswith('{')
            for r in json.loads(l).get('data', [])]


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / 'diagnose.py'), *args],
                          text=True, capture_output=True, cwd=str(ROOT), timeout=60)


class TestPublishedCopy(unittest.TestCase):

    def test_PC1_published_construct_and_guidance_rules_in_store(self):
        self.assertTrue(Q_PUB.is_file(), '21-published-copy-guidance.cypher not built (RED)')
        rows = relate_rows(Q_PUB)
        self.assertEqual(len(rows), 5)
        self.assertEqual({r['kind'] for r in rows},
                         {'inflation', 'certainty', 'unsupported', 'vague_assertion', 'slogan'})
        self.assertTrue(all(r['axis'] == 'published_copy' for r in rows))
        self.assertTrue(all(r['fix'] and r['why'] and r['good_answer'] for r in rows))

    def test_PC2_claim_audit_detects_all_five_kinds(self):
        self.assertTrue(hasattr(diagnose, 'claim_audit'), 'claim_audit() not implemented (RED)')
        out = diagnose.claim_audit(HYPE_TEXT)
        self.assertEqual({f['kind'] for f in out},
                         {'inflation', 'certainty', 'unsupported', 'vague_assertion', 'slogan'})
        self.assertTrue(all(f['span'] and f['rule'] and f['status'] for f in out))
        self.assertEqual(out, diagnose.claim_audit(HYPE_TEXT), 'not deterministic')

    def test_PC3_real_hype_pages_flagged_quiet_control_abstains(self):
        self.assertTrue(hasattr(diagnose, 'claim_audit'), 'claim_audit() not implemented (RED)')
        hype_files = []
        for f in sorted((ROOT / 'vendor' / 'published-pages').glob('*/index.html')):
            t = prose(f)
            if len(t) > 150 and re.search(r'\b(leverage|synergy|game-changing|unlock)\b', t, re.I):
                hype_files.append((f, t))
        self.assertGreaterEqual(len(hype_files), 3)
        flagged = sum(1 for _f, t in hype_files
                      if any(x['kind'] in ('inflation', 'certainty') for x in diagnose.claim_audit(t)))
        self.assertGreaterEqual(flagged, 3, f'only {flagged}/{len(hype_files)} hype pages flagged')
        quiet = diagnose.claim_audit(QUIET_TEXT)
        self.assertFalse([x for x in quiet if x['kind'] in ('inflation', 'certainty')],
                         'quiet control produced hype findings')

    def test_PC4_published_mode_emits_the_right_sections(self):
        self.assertTrue(Q_PUB.is_file(), '21-published-copy-guidance.cypher not built (RED)')
        p = cli('--mode', 'published', '--text', HYPE_TEXT)
        self.assertEqual(p.returncode, 0, p.stderr[:300])
        for h in ['## Published-copy claims', '## Published-copy fixes (ranked)',
                  '## Graph context', '## Not assessed']:
            self.assertIn(h, p.stdout)
        self.assertIn('C9', p.stdout)
        self.assertIn('ABSTAIN', p.stdout)

    def test_PC5_fixes_are_graph_sourced_and_invent_nothing(self):
        self.assertTrue(Q_PUB.is_file(), '21-published-copy-guidance.cypher not built (RED)')
        scratch = Path(tempfile.mkdtemp(prefix='pc5-'))
        clone = scratch / 'store'
        try:
            c = subprocess.run(['relate', 'clone', str(STORE), str(clone)],
                               text=True, capture_output=True, cwd=str(ROOT), timeout=60)
            self.assertEqual(c.returncode, 0, c.stderr[:300])
            marker = 'GRAPH_SOURCED_CLAIM_MARKER_77'
            u = subprocess.run(['relate', '-d', str(clone), '--json', '-c',
                                f"MATCH (g:GuidanceRule {{kind:'inflation'}}) SET g.fix = '{marker}' RETURN count(g)"],
                               text=True, capture_output=True, cwd=str(ROOT), timeout=60)
            self.assertEqual(u.returncode, 0, u.stderr[:300])
            self.assertIn(marker, cli('--mode', 'published', '--text', HYPE_TEXT,
                                      '--graph', str(clone)).stdout)
            self.assertNotIn(marker, cli('--mode', 'published', '--text', HYPE_TEXT).stdout)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        out = cli('--mode', 'published', '--text', HYPE_TEXT).stdout
        for invented in ['2026-', 'Friday', 'Jordan', '99% accurate']:
            self.assertNotIn(invented, out)

    def test_PC6_default_mode_backwards_compatible(self):
        self.assertTrue(Q_PUB.is_file(), '21-published-copy-guidance.cypher not built (RED)')
        self.assertIn('## Ambiguity findings', cli('--text', 'Several things need to be handled soon.').stdout)

    def test_PC7_part_b_artifacts_exist_and_citations_verify(self):
        for f in ['BRAND.md', 'BUSINESS-CASE.md', 'SUBMISSION.md',
                  'assets/mark.svg', 'assets/mark.png']:
            self.assertTrue((ROOT / f).is_file(), f'{f} not built (RED)')
        self.assertTrue(LEDGER.is_file(), 'brand-ledger.json not built (RED)')
        env = {'HERMES_CITATION_LEDGER': str(LEDGER)}
        import os
        e = {**os.environ, **env}
        v = subprocess.run([sys.executable, SOURCES_PY, 'verify', 'BUSINESS-CASE.md'],
                           text=True, capture_output=True, cwd=str(ROOT), env=e)
        self.assertEqual(v.returncode, 0, (v.stdout + v.stderr)[-500:])
        self.assertGreater((ROOT / 'assets/mark.png').stat().st_size, 1000)

    def test_PC1b_real_published_pages_are_queryable_nodes(self):
        self.assertTrue(Q_FIND.is_file(), '22-published-copy-findings.cypher not built (RED)')
        rows = relate_rows(Q_FIND)
        self.assertGreater(len(rows), 0)
        self.assertTrue(all('page' in r and 'construct' in r for r in rows))


if __name__ == '__main__':
    unittest.main(verbosity=2)
