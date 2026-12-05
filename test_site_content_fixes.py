#!/usr/bin/env python3
"""RED gate for the reader-first site rewrite + three measured detector gaps.

Written BEFORE the changes. First run must fail on real misses, not on import
or syntax errors.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'vendor'))
import diagnose  # noqa: E402

SITE = ROOT / 'site' / 'src' / 'index.html'
FIGURES = [
    'Boosts productivity by 300%.',
    'Improves throughput by 40%.',
    'Our platform boosts productivity by 300%.',
    'We improve throughput by 40% with our new engine.',
    'The update reduces latency by 25% across all regions.',
    'Industry experts argue our platform leverages a robust framework, boosting productivity by 300%.',
    'Customers see a 3x lift in output after onboarding.',
    'A 60% gain in throughput was recorded in the benchmark.',
]
CONTROLS = [
    'The 2026-12-03 build produced 503 nodes and 535 relationships.',
    'We measured 1,150 desk workers; 40% reported receiving workslop last month, at an estimated $186 per employee per month.',
    'A hedged estimate: this may improve throughput by roughly 10% in some deployments.',
]


def kinds(t):
    return {f['kind'] for f in diagnose.claim_audit(t)}


class SiteContentFixes(unittest.TestCase):

    def test_SF1_all_eight_natural_figure_sentences_flagged(self):
        missed = [s for s in FIGURES if 'unsupported' not in kinds(s)]
        self.assertEqual(missed, [], f'natural figure sentences missed: {missed}')

    def test_SF2_report_shaped_controls_stay_clean(self):
        fired = [s for s in CONTROLS if 'unsupported' in kinds(s)]
        self.assertEqual(fired, [], f'false positives on report prose: {fired}')

    def test_SF3_trailing_participle_analysis_withdrawn(self):
        # W06 was withdrawn 2026-12-05: a legitimate participial clause is an
        # authorship-adjacent cue, not benefit inflation. It produced 213
        # spurious findings on 257 published research notes.
        s = 'The census recorded 56,998 inhabitants, creating a lively community within its borders.'
        self.assertNotIn('inflation', kinds(s),
                         'W06 participle rule still active')

    def test_SF4_vague_authority_attribution_flagged(self):
        s = 'Industry experts argue the approach improves retention.'
        self.assertIn('vague_assertion', kinds(s), 'vague authority not detected')

    def test_SF5_five_kinds_still_detected_on_hype_text(self):
        hype = ('Our AI-powered platform detects AI with 100% accuracy and '
                'leverages game-changing synergy. It improves productivity by 300%. '
                'Everything you need, all in one place. Ready to reimagine work?')
        self.assertEqual(
            {f['kind'] for f in diagnose.claim_audit(hype)},
            {'certainty', 'unsupported', 'inflation', 'vague_assertion', 'slogan'})

    def test_SF6_site_is_reader_first(self):
        self.assertTrue(SITE.is_file())
        t = SITE.read_text()
        heads = re.findall(r'<h2>([^<]+)</h2>', t)
        reader = [h for h in heads if re.search(r'\b(you|your|page|before|after|try)\b', h, re.I)]
        self.assertGreaterEqual(len(reader), 2, f'not enough reader-facing headings: {heads}')
        self.assertNotIn('6 of 6', t, 'stale stat panel still present')
        self.assertNotIn('Why a saved file helps', t, 'internals section still present')
        self.assertIn('data-pending=', t, 'placeholders removed')
        self.assertEqual(t.count('data-pending='), 3)

    def test_SF7_site_negation_ratio_under_25_percent(self):
        import html as _html
        t = SITE.read_text()
        t = re.sub(r'<head\b.*?</head>', ' ', t, flags=re.S | re.I)
        t = re.sub(r'<(code|pre|script|style)\b.*?</\1>', ' ', t, flags=re.S | re.I)
        t = re.sub(r'<[^>]+>', ' ', t)
        t = _html.unescape(t)
        t = re.sub(r'\s+', ' ', t)
        sents = [s for s in re.split(r'(?<=[.!?])\s+', t) if s.strip()]
        neg = [s for s in sents if re.search(
            r'\b(?:not|never|no|nothing|cannot|does not|do not|is not|are not)\b', s, re.I)]
        ratio = len(neg) / max(1, len(sents))
        self.assertLess(ratio, 0.25, f'negation ratio {ratio:.0%} ({len(neg)}/{len(sents)})')

    def test_SF8_site_has_one_real_worked_example(self):
        t = SITE.read_text()
        self.assertIn('worked-example', t, 'no worked example section')
        self.assertIn('Before', t, 'no before text')
        self.assertIn('After', t, 'no after text')


if __name__ == '__main__':
    unittest.main(verbosity=2)
