#!/usr/bin/env python3
"""RED gate: the human evaluation instrument must be real, hash-only and fail-closed."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HE = ROOT / 'research' / 'human-eval'


def load(p):
    return json.loads(p.read_text())


class HumanEvalInstrument(unittest.TestCase):

    def test_spec_record_exists(self):
        self.assertTrue((ROOT / 'specs/changes/human-eval-instrument/proposal.md').exists())

    def test_frame_is_hash_only(self):
        p = HE / 'sampling-frame.json'
        self.assertTrue(p.exists(), 'no sampling frame (RED)')
        d = load(p)
        self.assertGreaterEqual(d['n_records'], 20, 'frame too small (RED)')
        for r in d['records']:
            self.assertRegex(r['content_sha256'], r'^[0-9a-f]{64}$')
            import hashlib
            import os
            # Provenance is repository-relative; resolve against a configured
            # source root only when one is available. On a clean clone the
            # frame must still carry recoverable https provenance.
            self.assertFalse(Path(r['source_path']).is_absolute(),
                             'host-absolute path in frame (RED)')
            root = os.environ.get('ANTISLOP_SOURCE_ROOT')
            src = (Path(root) / r['source_path']) if root else None
            if src is not None and src.exists():
                self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),
                                 r['content_sha256'], 'hash drift (RED)')
            else:
                self.assertTrue(r['source_url'].startswith('https://'),
                                'external source has no https provenance (RED)')
            for k in ('page_text', 'body', 'html', 'raw_text'):
                self.assertNotIn(k, r, 'raw text published (RED)')

    def test_frame_is_source_diverse_and_split_disjoint(self):
        d = load(HE / 'sampling-frame.json')
        self.assertGreaterEqual(len(d['sources']), 2, 'single source (RED)')
        dev = {r['content_sha256'] for r in d['records'] if r['split'] == 'dev'}
        fin = {r['content_sha256'] for r in d['records'] if r['split'] == 'protected_final'}
        self.assertTrue(dev and fin, 'a split is empty (RED)')
        self.assertFalse(dev & fin, 'hash leaks across splits (RED)')

    def test_blank_labels_have_no_pseudo_labels(self):
        p = HE / 'labels.blank.json'
        self.assertTrue(p.exists(), 'no blank label file (RED)')
        for r in load(p):
            for k in ('adjudicator', 'outcome', 'resolution_url', 'resolution_date',
                      'ruling_excerpt', 'resolution_source'):
                self.assertIsNone(r.get(k), f'{k} pre-filled (RED)')
        blob = json.dumps(load(p)).lower()
        for bad in ('qwen', 'gpt', 'llm', 'model_generated', 'pseudo'):
            self.assertNotIn(bad, blob, f'{bad} leaked into blank labels (RED)')

    def test_no_production_resolved_corpus_exists(self):
        self.assertFalse((HE / 'labels.resolved.json').exists(),
                         'production resolved corpus must be absent (RED)')

    def test_assessment_abstains_without_human_labels(self):
        out = subprocess.run([sys.executable, str(HE / 'assess.py')],
                             text=True, capture_output=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr[:300])
        d = json.loads(out.stdout)
        self.assertIn(d['state'], ('no_human_adjudication', 'insufficient_provenance',
                                   'not_calibrated', 'no_protected_final_eval'), d['state'])
        self.assertIsNone(d['accuracy_vs_resolved_outcomes'], 'accuracy invented (RED)')
        self.assertIsNone(d['value_created'], 'value invented (RED)')
        self.assertEqual(d['result'], 'untested')
        self.assertFalse(d['scorer_constructed'], 'scorer touched while abstained (RED)')

    def test_raising_stub_never_constructed(self):
        sys.path.insert(0, str(HE))
        import assess
        d = assess.assess([], load(HE / 'sampling-frame.json')['records'],
                          scorer_factory=assess.RaisingScorer)
        self.assertIsNone(d['accuracy_vs_resolved_outcomes'])
        self.assertFalse(d['scorer_constructed'])

    def test_degenerate_calibration_paths_are_named(self):
        sys.path.insert(0, str(HE))
        import assess
        frame = [{'source_key': 'a', 'split': 'dev'},
                 {'source_key': 'a', 'split': 'protected_final'}]
        labels = assess.synthetic_labels(2000, sources=['a'], classes=['true'],
                                        include_final=True)
        d = assess.assess(labels, frame, scorer_factory=assess.RaisingScorer)
        self.assertIn(d['state'], ('insufficient_dev_source_diversity', 'single_class_dev',
                                   'single_class_protected_final', 'not_calibrated'))
        self.assertIsNone(d['accuracy_vs_resolved_outcomes'])

    def test_corpus_validator_rejects_tampered_record(self):
        sys.path.insert(0, str(HE))
        import assess
        good = assess.synthetic_labels(4, sources=['a', 'b'], classes=['true', 'false'],
                                       include_final=True)
        self.assertEqual(assess.validate_corpus(good), [], 'valid record rejected (RED)')
        bad = [dict(r) for r in good]
        bad[0]['resolution_url'] = 'not-an-https-url'
        self.assertTrue(assess.validate_corpus(bad), 'tamper not rejected (RED)')
        self.assertEqual(assess.validate_corpus(good), [], 'restore not green (RED)')

    def test_intervention_fails_closed_on_identity(self):
        # Use a vendored page that ships with the repo, so the identity probe
        # never depends on a sibling checkout that only exists on one machine.
        page = str(ROOT / 'vendor' / 'published-pages' /
                   '2026-10-10-wordgate-digits' / 'index.html')
        out = subprocess.run([sys.executable, str(HE / 'intervention.py'), page, page],
                             text=True, capture_output=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr[:300])
        d = json.loads(out.stdout)
        self.assertFalse(d['improvement_verified'], 'identity reported as improvement (RED)')
        self.assertEqual(d['resolved'], 0)

    def test_negative_control_reports_confound(self):
        out = subprocess.run([sys.executable, str(HE / 'negative_control.py')],
                             text=True, capture_output=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr[:300])
        d = json.loads(out.stdout)
        self.assertFalse(d['admissible_as_human_ground_truth'])
        self.assertIn('confound', d['interpretation'].lower() + d['note'].lower())

    def test_negative_control_is_machine_independent(self):
        nc = (HE / 'negative_control.py').read_text()
        self.assertNotIn("'toslop-private-artifacts/", nc,
                         'negative control hardcodes a private home artifact')
        self.assertIn('ANTISLOP_WEAK_LABELS', nc)

    def test_feasibility_ledger_names_the_gap(self):
        d = load(HE / 'feasibility.json')
        self.assertIn('2000', json.dumps(d), 'bar not stated (RED)')
        self.assertTrue(d['required_data'], 'no required-data list (RED)')

    def test_abstention_invariant_on_every_surface(self):
        a = load(ROOT / 'accuracy-and-value-audit.json')
        self.assertIsNone(a['accuracy_vs_resolved_outcomes'], 'JSON surface (RED)')
        self.assertEqual(a['result'], 'untested')
        g = load(ROOT / 'graph.json')
        abstains = [x for x in g.get('audit_findings', [])
                    if x.get('metric') in ('accuracy_vs_resolved_outcomes',
                                           'value_created_correlation')]
        self.assertTrue(abstains, 'no abstention findings in graph (RED)')
        for x in abstains:
            self.assertIsNone(x.get('value'), 'graph surface has a number (RED)')
            self.assertTrue(x.get('status') == 'ABSTAIN')
        q = (ROOT / 'queries/26-abstention-integrity.cypher').read_text()
        self.assertIn('n.abstains = true', q)


if __name__ == '__main__':
    unittest.main(verbosity=2)
