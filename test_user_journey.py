#!/usr/bin/env python3
"""User-journey acceptance suite (UJ1-UJ5).

Written BEFORE UNSLOP.md, user_journey.py and the Hermes skill exist.
The first run must fail on missing-file assertions, not import/syntax errors.
Tests the USER-VISIBLE output, not internals.
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTRACT = ROOT / 'UNSLOP.md'
RUNNER = ROOT / 'user_journey.py'
TRANSCRIPT = ROOT / 'user-journey-transcript.md'


def journey():
    return subprocess.run([sys.executable, str(RUNNER)], text=True,
                          capture_output=True, cwd=str(ROOT), timeout=120)


class TestUserJourney(unittest.TestCase):

    def test_UJ1_contract_exists_with_runnable_commands_and_never_invent_rule(self):
        self.assertTrue(CONTRACT.is_file(), 'UNSLOP.md not built (RED)')
        t = CONTRACT.read_text(encoding='utf-8')
        for cmd in ['python3 diagnose.py', '--answers', '--intent']:
            self.assertIn(cmd, t)
        self.assertIn('never invent', t.lower())
        self.assertIn('ABSTAIN', t)
        self.assertIn('Copilot', t)
        self.assertIn('Claude Code', t)

    def test_UJ2_journey_runner_exists_and_runs(self):
        self.assertTrue(RUNNER.is_file(), 'user_journey.py not built (RED)')
        p = journey()
        self.assertEqual(p.returncode, 0, p.stderr[:400])

    def test_UJ3_transcript_covers_all_five_scenarios(self):
        self.assertTrue(RUNNER.is_file(), 'user_journey.py not built (RED)')
        journey()
        self.assertTrue(TRANSCRIPT.is_file(), 'no transcript produced')
        t = TRANSCRIPT.read_text(encoding='utf-8')
        for name in ['S1', 'S2', 'S3', 'S4', 'S5']:
            self.assertIn(f'Scenario {name}', t)
        for phrase in ['Improvement verified', 'Improvement not verified',
                       'No ambiguity findings', 'ABSTAIN', 'value_created']:
            self.assertIn(phrase, t)

    def test_UJ4_transcript_shows_real_cli_output_not_placeholders(self):
        self.assertTrue(RUNNER.is_file(), 'user_journey.py not built (RED)')
        journey()
        t = TRANSCRIPT.read_text(encoding='utf-8')
        for h in ['## Ambiguity findings', '## Improvements (ranked)',
                  'Fix:', 'Why:', 'A good answer:', '# Ambiguity diagnosis']:
            self.assertIn(h, t)
        for bad in ['TODO', 'PLACEHOLDER', 'Lorem ipsum', '<<<']:
            self.assertNotIn(bad, t)

    def test_UJ5_guidance_invents_no_concrete_values(self):
        self.assertTrue(RUNNER.is_file(), 'user_journey.py not built (RED)')
        journey()
        t = TRANSCRIPT.read_text(encoding='utf-8')
        sec = re.search(r'## Improvements \(ranked\)\n(.*?)(?=\n## |\n```)', t, re.S)
        self.assertTrue(sec, 'no Improvements section in transcript')
        assert sec is not None
        for invented in ['2026-', 'Friday', 'Jordan', 'Priya', 'the platform team owns']:
            self.assertNotIn(invented, sec.group(1), f'guidance invented "{invented}"')

    def test_UJ7_transcript_commands_are_copy_pasteable_and_intent_renders_cleanly(self):
        self.assertTrue(RUNNER.is_file(), 'user_journey.py not built (RED)')
        journey()
        t = TRANSCRIPT.read_text(encoding='utf-8')
        # A real shell consumes quotes; the runner must not embed them in the value.
        self.assertIn('Intent: `Assign the migration work`', t)
        self.assertNotIn('Intent: `"', t)
        # Displayed --answers commands must be pasteable (JSON single-quoted).
        self.assertIn("--answers '{\"", t)
        self.assertNotIn('--answers {"', t)

    def test_UJ6_journey_is_deterministic_and_writes_only_the_transcript(self):
        self.assertTrue(RUNNER.is_file(), 'user_journey.py not built (RED)')
        journey()  # warm-up so any interpreter cache exists in both snapshots
        before = {p.name for p in ROOT.iterdir()}
        p1 = journey()
        p2 = journey()
        self.assertEqual(p1.stdout, p2.stdout)
        after = {p.name for p in ROOT.iterdir()}
        self.assertEqual(before, after, 'the journey created unexpected files')


if __name__ == '__main__':
    unittest.main(verbosity=2)
