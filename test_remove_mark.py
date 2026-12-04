#!/usr/bin/env python3
"""RED gate: remove the geometric three-node mark from all public surfaces.

Written BEFORE the changes. First run must fail on real remaining references,
not on import or syntax errors.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site' / 'src'


class RemoveMark(unittest.TestCase):

    def test_M1_index_has_no_icon_references(self):
        t = (SITE / 'index.html').read_text()
        self.assertNotIn('favicon.svg', t, 'index still references the favicon (RED)')
        self.assertNotIn('<img', t, 'header still has an image element (RED)')

    def test_M2_draft_pages_have_no_favicon(self):
        for f in ('status.html', '404.html'):
            p = SITE / f
            if p.exists():
                self.assertNotIn('favicon.svg', p.read_text(),
                                 f'{f} still references the favicon (RED)')

    def test_M3_generated_fragments_have_no_favicon(self):
        t = (SITE / 'fragments.js').read_text()
        self.assertNotIn('favicon.svg', t, 'Worker fragments still inject the favicon (RED)')

    def test_M4_sync_and_live_checks_drop_the_favicon(self):
        sync = (ROOT / 'site' / 'scripts' / 'sync.py').read_text()
        live = (ROOT / 'site' / 'scripts' / 'verify_live.py').read_text()
        self.assertNotIn("'favicon.svg'", sync, 'sync still deploys the favicon (RED)')
        self.assertNotIn('/assets/favicon.svg', live,
                         'live check still requires the favicon (RED)')

    def test_M5_generated_compositions_have_no_mark_geometry(self):
        for f in ('lockup.svg', 'og-card.svg'):
            t = (ROOT / 'brand' / 'assets' / f).read_text()
            self.assertNotIn('<circle', t, f'{f} still contains the mark geometry (RED)')
            self.assertIn('anti-slop', t, f'{f} lost its wordmark')

    def test_M6_favicon_asset_no_longer_generated(self):
        self.assertFalse((ROOT / 'brand' / 'assets' / 'favicon.svg').exists(),
                         'favicon.svg still generated (RED)')

    def test_M7_no_regressions_on_name_and_placeholders(self):
        t = (SITE / 'index.html').read_text()
        self.assertIn('anti-slop', t)
        self.assertEqual(t.count('data-pending='), 3)


if __name__ == '__main__':
    unittest.main(verbosity=2)
