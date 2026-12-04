#!/usr/bin/env python3
"""TDD acceptance suite for the guidance loop (GC1-GC7).

Written BEFORE `measure_improvement()` and the `## Improvements` section exist.
The first run must fail on the hasattr guards, not on import or syntax errors.
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diagnose  # noqa: E402

PASSIVE = "Several things need to be handled soon."
GOOD_ANSWERS = {'quantity': 'Three migration items', 'deadline': 'by Friday'}


def run_cli(*args):
    p = subprocess.run([sys.executable, str(ROOT / 'diagnose.py'), *args],
                       text=True, capture_output=True, cwd=str(ROOT), timeout=30)
    assert p.returncode == 0, f"exit {p.returncode}: {p.stderr[:400]}"
    return p.stdout


def section(out, header):
    m = re.search(r'## ' + re.escape(header) + r'\n(.*?)(?=\n## |\Z)', out, re.S)
    return m.group(1) if m else ''


class TestGuidance(unittest.TestCase):

    def test_GC1_GC2_ranked_plainspoken_guidance_invents_nothing(self):
        self.assertTrue(hasattr(diagnose, 'GUIDANCE'), 'GUIDANCE not implemented (RED)')
        out = run_cli('--text', PASSIVE)
        sec = section(out, 'Improvements (ranked)')
        self.assertTrue(sec, 'no Improvements section')
        self.assertIn('Verdict:', sec)
        fixes = [l for l in sec.splitlines() if re.match(r'^\d+\.', l.strip())]
        self.assertEqual(len(fixes), 3, f'expected 3 ranked fixes, got {len(fixes)}')
        for kind in ['owner', 'deadline', 'quantity']:
            self.assertIn(kind, sec)
        for marker in ['Fix:', 'Why:', 'A good answer:', 'Do not invent']:
            self.assertIn(marker, sec)
        for invented in ['2026-', 'Friday', 'Jordan', 'three migration', 'the platform team']:
            self.assertNotIn(invented, sec, f'guidance invented "{invented}"')

    def test_GC3_measure_improvement_is_a_pure_function(self):
        self.assertTrue(hasattr(diagnose, 'measure_improvement'),
                        'measure_improvement() not implemented (RED)')
        a = diagnose.analyze({'id': 'probe', 'text': PASSIVE, 'axis': 'probe'})
        rev, _unres, proof = diagnose.revise(PASSIVE, a, GOOD_ANSWERS)
        m = diagnose.measure_improvement(PASSIVE, rev, proof)
        self.assertEqual(m['open_slots_before'], 3)
        self.assertEqual(m['open_slots_after'], 1)
        self.assertEqual(m['net_improvement'], 2)
        self.assertEqual(len(m['resolved']), 2)
        self.assertEqual(m['newly_introduced'], [])
        self.assertTrue(m['improvement_verified'])

    def test_GC4_vague_supplied_answer_fails_closed(self):
        self.assertTrue(hasattr(diagnose, 'measure_improvement'),
                        'measure_improvement() not implemented (RED)')
        a = diagnose.analyze({'id': 'probe', 'text': PASSIVE, 'axis': 'probe'})
        bad = {'deadline': 'soon-ish'}
        rev, _unres, proof = diagnose.revise(PASSIVE, a, bad)
        m = diagnose.measure_improvement(PASSIVE, rev, proof)
        self.assertFalse(m['improvement_verified'], 'a vague answer must not count as improvement')
        self.assertEqual(m['open_slots_before'], m['open_slots_after'])
        out = run_cli('--text', PASSIVE, '--answers', json.dumps(bad))
        self.assertIn('Improvement not verified', out)

    def test_GC5_verified_requires_faithful_and_no_new_ambiguity(self):
        self.assertTrue(hasattr(diagnose, 'measure_improvement'),
                        'measure_improvement() not implemented (RED)')
        # An unfaithful revision must never be reported as an improvement.
        fake_proof = {'faithful': False, 'introduced_tokens': ['Invented'],
                      'sentence_count_unchanged': True, 'new_numerals': [], 'substitutions': 1}
        m = diagnose.measure_improvement(PASSIVE, 'Someone invented a claim.', fake_proof)
        self.assertFalse(m['improvement_verified'])
        # A revision that introduces fresh ambiguity must be flagged.
        clean = 'Jordan will ship the three migration items by 2026-12-20.'
        worse = 'Several things need to be handled soon.'
        good_proof = {'faithful': True, 'introduced_tokens': [],
                      'sentence_count_unchanged': True, 'new_numerals': [], 'substitutions': 1}
        m2 = diagnose.measure_improvement(clean, worse, good_proof)
        self.assertTrue(m2['newly_introduced'], 'new ambiguity must be reported')
        self.assertFalse(m2['improvement_verified'])

    def test_GC6_answers_output_includes_improvement_check(self):
        self.assertTrue(hasattr(diagnose, 'measure_improvement'),
                        'measure_improvement() not implemented (RED)')
        out = run_cli('--text', PASSIVE, '--answers', json.dumps(GOOD_ANSWERS))
        self.assertIn('## Improvements (ranked)', out)
        self.assertIn('## Improvement check', out)
        self.assertIn('## Verification', out)
        self.assertIn('## Still unresolved', out)
        self.assertIn('`owner`', out, 'the unstated owner must remain unresolved')

    def test_GC7_guidance_is_deterministic(self):
        self.assertTrue(hasattr(diagnose, 'GUIDANCE'), 'GUIDANCE not implemented (RED)')
        outs = [run_cli('--text', PASSIVE, '--answers', json.dumps(GOOD_ANSWERS))
                for _ in range(5)]
        self.assertEqual(len(set(outs)), 1)

    def test_GC8_newly_introduced_slots_are_explained_not_hidden(self):
        # The lane misclassifies a concrete supplied owner containing a lexicon
        # word ("team") as weak. The tool must explain this rather than silently
        # claim success or silently fail.
        self.assertTrue(hasattr(diagnose, 'measure_improvement'),
                        'measure_improvement() not implemented (RED)')
        text = 'The report will be finalized shortly and shared with stakeholders.'
        ans = {'deadline': 'by 2026-12-20', 'owner': 'the platform team'}
        out = run_cli('--text', text, '--answers', json.dumps(ans))
        self.assertIn('Improvement not verified', out)
        self.assertIn('Lane limitation', out)
        self.assertIn('newly introduced', out)


if __name__ == '__main__':
    unittest.main(verbosity=2)
