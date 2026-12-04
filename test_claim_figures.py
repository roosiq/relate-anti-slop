#!/usr/bin/env python3
"""RED gate for audit finding I2: bare-figure claims were silently missed.

Written before CLAIM_PATTERNS['unsupported'] is widened. The first run must
fail on real detector misses, not on import or syntax errors.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diagnose  # noqa: E402

# Claim-shaped figures: no measurement contract in the copy. Must be flagged.
CLAIMS = [
    "Improves productivity by 300%.",
    "Cuts costs by 85% for every team.",
    "Boosts conversion 47% with no downside.",
    "10x faster than the leading alternative.",
    "Delivers up to 60% more efficient workflows.",
    "Generates 3x more throughput per engineer.",
]

# Report-shaped figures and plain prose: must NOT produce `unsupported` findings.
CONTROLS = [
    "The 2026-12-03 build produced 503 nodes and 535 relationships.",
    "We measured 1,150 desk workers; 40% reported receiving workslop last "
    "month, at an estimated $186 per employee per month.",
    "Accuracy against human-resolved outcomes is untested.",
    "The team shipped the migration on Friday.",
    "A hedged estimate: this may improve throughput by roughly 10% in some deployments.",
]


def kinds(text):
    return [f['kind'] for f in diagnose.claim_audit(text)
            if f['kind'] == 'unsupported']


class ClaimFigures(unittest.TestCase):

    def test_CF1_all_six_bare_figure_claims_are_flagged(self):
        missed = [t for t in CLAIMS if not kinds(t)]
        self.assertEqual(missed, [], f'bare-figure claims missed: {missed}')

    def test_CF2_no_false_positives_on_report_shaped_prose(self):
        fired = [t for t in CONTROLS if kinds(t)]
        self.assertEqual(fired, [], f'unsupported fired on clean prose: {fired}')

    def test_CF3_deterministic(self):
        for t in CLAIMS + CONTROLS:
            self.assertEqual(diagnose.claim_audit(t), diagnose.claim_audit(t))

    def test_CF4_coverage_is_disclosed(self):
        p = ROOT / 'claim-coverage.json'
        self.assertTrue(p.is_file(), 'claim-coverage.json not built (RED)')
        import json
        d = json.loads(p.read_text())
        self.assertEqual(d['n_claims'], len(CLAIMS))
        self.assertEqual(d['n_controls'], len(CONTROLS))
        self.assertGreaterEqual(d['claim_recall'], 0.9)
        self.assertEqual(d['control_false_positives'], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
