#!/usr/bin/env python3
"""RED suite: no injected prototype banner; the honest fact stays once, quietly."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'site' / 'src'


class NoBanner(unittest.TestCase):
    def test_index_has_no_banner_token(self):
        t = (SRC / 'index.html').read_text()
        self.assertNotIn('__DRAFT_BANNER__', t, 'legacy banner token present (RED)')
        self.assertNotIn('truth-strip', t, 'truth-strip class present (RED)')

    def test_truth_strip_source_removed(self):
        self.assertFalse((SRC / 'truth-strip.html').exists(),
                         'truth-strip.html still shipped (RED)')

    def test_worker_does_not_inject_banner(self):
        w = (SRC / 'worker.js').read_text()
        self.assertNotIn('TRUTH_STRIP', w, 'worker still imports TRUTH_STRIP (RED)')
        self.assertNotIn('__DRAFT_BANNER__', w, 'worker still injects banner (RED)')

    def test_honest_status_still_stated_once(self):
        t = (SRC / 'index.html').read_text()
        self.assertIn('Local prototype', t,
                      'local-prototype fact removed entirely (RED)')
        self.assertIn('href="/status"', t, 'status link removed (RED)')
        self.assertEqual(t.count('Local prototype'), 1,
                         'prototype fact should appear once, not as a banner (RED)')

    def test_draft_status_page_still_gated(self):
        w = (SRC / 'worker.js').read_text()
        self.assertIn('DRAFT_MODE', w)
        self.assertIn('STATUS_HTML', w)


if __name__ == '__main__':
    unittest.main(verbosity=2)
