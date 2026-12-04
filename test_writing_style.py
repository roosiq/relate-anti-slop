#!/usr/bin/env python3
"""RED gate for the plain-language writing-style lane.

Written before the lane exists. Every failure must be a missing-artifact
assertion, not an import or syntax error.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'vendor'))
import diagnose  # noqa: E402

JARGON = ("We utilize a robust framework in order to facilitate the "
          "implementation of a determination regarding utilization.")
CLEAN = ("The check reads the text and asks for the evidence. "
         "It does not guess who wrote the text.")
LONG = ("The committee reviewed the draft and the notes and the figures and "
        "the supporting material and the earlier version and the revised "
        "version and the summary before it reached any decision at all.")
PASSIVE = "The report was written by the team and the file was reviewed."
HIDDEN = "We will make a determination and conduct an investigation."


def cli(*args):
    return subprocess.run([sys.executable, 'diagnose.py', *args],
                          cwd=str(ROOT), text=True, capture_output=True, timeout=60)


class WritingStyle(unittest.TestCase):

    def test_WS1_algorithm_exists(self):
        self.assertTrue(hasattr(diagnose, 'style_audit'), 'style_audit() not built (RED)')
        self.assertTrue(hasattr(diagnose, 'revise_style'), 'revise_style() not built (RED)')
        self.assertTrue(hasattr(diagnose, 'render_style'), 'render_style() not built (RED)')

    def test_WS2_flags_four_kinds_and_clean_control_abstains(self):
        self.assertTrue(hasattr(diagnose, 'style_audit'), 'style_audit() not built (RED)')
        kinds = {f['kind'] for f in diagnose.style_audit(JARGON + ' ' + LONG + ' ' + PASSIVE + ' ' + HIDDEN)}
        self.assertEqual(kinds, {'jargon', 'long_sentence', 'passive', 'hidden_verb'}, str(kinds))
        self.assertEqual(diagnose.style_audit(CLEAN), [])

    def test_WS3_revision_is_faithful_word_swaps_only(self):
        self.assertTrue(hasattr(diagnose, 'revise_style'), 'revise_style() not built (RED)')
        revised, swaps, proof = diagnose.revise_style(JARGON)
        self.assertTrue(swaps, 'no substitutions made')
        self.assertTrue(proof['faithful'])
        self.assertTrue(proof['sentence_count_unchanged'])
        self.assertEqual(proof['new_numerals'], [])
        self.assertNotIn('utilize', revised)
        self.assertNotIn('in order to', revised)
        self.assertEqual(diagnose.style_audit(JARGON), diagnose.style_audit(JARGON))

    def test_WS4_cli_style_mode_is_plain(self):
        p = cli('--mode', 'style', '--text', JARGON)
        self.assertEqual(p.returncode, 0, (p.stderr or p.stdout)[:300])
        self.assertIn('In plain words', p.stdout)
        self.assertIn('Plainer version', p.stdout)
        for bad in ['hard_gap', 'ABSTAIN', 'value_created', 'slop_likeness',
                    'authorship_probability', 'GuidanceRule', 'Construct(',
                    'EVIDENCED_BY', 'C9', 'M17']:
            self.assertNotIn(bad, p.stdout, f'internal jargon leaked: {bad}')

    def test_WS5_all_modes_have_a_plain_summary(self):
        for mode in ['ambiguity', 'published', 'style']:
            p = cli('--mode', mode, '--text', CLEAN)
            self.assertEqual(p.returncode, 0, f'{mode}: {(p.stderr or p.stdout)[:200]}')
            self.assertIn('In plain words', p.stdout, f'{mode} lacks a plain summary')

    def test_WS6_style_guidance_is_graph_sourced(self):
        q = ROOT / 'queries' / '27-writing-style-guidance.cypher'
        self.assertTrue(q.is_file(), 'query 27 not built (RED)')
        rows = subprocess.run(
            ['relate', '-d', str(ROOT / 'anti-slop.rl'), '--json', '-c', q.read_text()],
            cwd=str(ROOT), text=True, capture_output=True, timeout=60)
        data = [r for l in rows.stdout.splitlines() if l.strip().startswith('{')
                for r in json.loads(l).get('data', [])]
        self.assertEqual({r['axis'] for r in data}, {'writing_style'})
        self.assertGreaterEqual(len(data), 4)

    def test_WS7_site_copy_has_no_internal_jargon(self):
        p = ROOT / 'site' / 'src' / 'index.html'
        self.assertTrue(p.is_file())
        t = p.read_text()
        for bad in ['GuidanceRule', 'RunFinding', 'Construct(', 'EVIDENCED_BY',
                    'C9', 'M17', 'ABSTAIN', 'slop_likeness', 'authorship_probability',
                    'reader_burden', 'hard_gap', 'value_created', 'null / untested']:
            self.assertNotIn(bad, t, f'internal jargon in public copy: {bad}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
