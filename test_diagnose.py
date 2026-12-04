#!/usr/bin/env python3
"""TDD acceptance suite for diagnose.py (AC3-AC9).

Written BEFORE diagnose.py exists. The first run must fail on import; that
failure is the gate in tasks.md T1.
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'vendor'))

import diagnose  # noqa: E402  (expected to fail on the first TDD run)

PASSIVE = "Several things need to be handled soon."
CLEAR = "Jordan will ship the three migration items by 2026-12-20."


def run_cli(*args):
    p = subprocess.run([sys.executable, str(ROOT / 'diagnose.py'), *args],
                       text=True, capture_output=True, cwd=str(ROOT), timeout=30)
    assert p.returncode == 0, f"exit {p.returncode}: {p.stderr[:400]}"
    return p.stdout


def findings_section(out):
    m = re.search(r'## Ambiguity findings\n(.*?)(?=\n## |\Z)', out, re.S)
    return m.group(1) if m else ''


class TestDiagnose(unittest.TestCase):

    def test_AC3_three_ambiguity_findings_no_slop(self):
        out = run_cli('--text', PASSIVE)
        sec = findings_section(out)
        self.assertIn('owner', sec)
        self.assertIn('deadline', sec)
        self.assertIn('quantity', sec)
        self.assertIn('action:owner_missing', sec)
        self.assertIn('action:date_vague', sec)
        self.assertIn('quantity:unresolved', sec)
        rows = [l for l in sec.splitlines() if re.match(r'^\d+\.', l.strip())]
        self.assertEqual(len(rows), 3, f'expected 3 ranked findings, got {len(rows)}: {rows}')
        self.assertNotIn('gloss', sec)
        self.assertNotIn('slop:', sec)
        self.assertNotIn('surface_register', sec)

    def test_AC4_always_abstains_on_value_created(self):
        for args in [('--text', PASSIVE),
                     ('--text', PASSIVE, '--intent', 'Tell the team what to do'),
                     ('--text', PASSIVE, '--answers', '{"quantity": "three items"}')]:
            out = run_cli(*args)
            self.assertIn('## Not assessed', out)
            self.assertIn('value_created', out)
            self.assertIn('ABSTAIN', out)
            self.assertNotRegex(out, r'value[_ -]?created\s*[:=]\s*\d', 'numeric value score leaked')

    def test_AC5_never_fills_an_unfilled_slot(self):
        out = run_cli('--text', PASSIVE)
        self.assertIn('<unstated>', out)
        self.assertIn('Who owns this action?', out)
        for invented in ['Jordan', 'Friday', 'three items', '2026-', 'by 2026']:
            self.assertNotIn(invented, out, f'invented claim "{invented}" appeared')
        self.assertNotIn('## Faithful revision', out)

    def test_AC6_faithful_revision_proof(self):
        analysis = diagnose.analyze({'id': 'probe', 'text': PASSIVE, 'axis': 'probe'})
        answers = {'quantity': 'three migration items', 'deadline': 'by Friday'}
        revised, unresolved, proof = diagnose.revise(PASSIVE, analysis, answers)
        self.assertEqual(revised, "Three migration items need to be handled by Friday.")
        self.assertIn('owner', unresolved, 'the <unstated> owner must remain unresolved')
        self.assertEqual(proof['introduced_tokens'], [])
        self.assertTrue(proof['sentence_count_unchanged'])
        self.assertEqual(proof['new_numerals'], [])
        self.assertTrue(proof['faithful'])

    def test_AC7_intent_is_a_checklist_not_a_score(self):
        out = run_cli('--text', PASSIVE, '--intent', 'Assign the migration work')
        self.assertIn('## Intent check', out)
        self.assertIn('Assign the migration work', out)
        self.assertIn('ABSTAIN', out)
        self.assertNotRegex(out, r'\b(?:score|verdict)\s*[:=]\s*\d', 'intent was scored')

    def test_AC8_deterministic_and_no_disk_writes(self):
        before = {p.name for p in ROOT.iterdir()}
        outs = [run_cli('--text', PASSIVE, '--intent', 'x') for _ in range(10)]
        self.assertEqual(len(set(outs)), 1, 'outputs differ across 10 runs')
        after = {p.name for p in ROOT.iterdir()}
        self.assertEqual(before, after, 'diagnose.py wrote a file')
        self.assertFalse(any('http' in o.lower() and 'requests' in o.lower() for o in outs))

    def test_AC9_negative_control_clear_text(self):
        out = run_cli('--text', CLEAR)
        sec = findings_section(out)
        rows = [l for l in sec.splitlines() if re.match(r'^\d+\.', l.strip())]
        self.assertEqual(len(rows), 0, f'clear control produced findings: {rows}')
        self.assertIn('No ambiguity findings', out)
        self.assertIn('ABSTAIN', out)

    def test_AC10_output_is_agent_friendly_markdown(self):
        out = run_cli('--text', PASSIVE)
        self.assertTrue(out.startswith('# '))
        for h in ['## Ambiguity findings', '## Not assessed']:
            self.assertIn(h, out)


if __name__ == '__main__':
    unittest.main(verbosity=2)
