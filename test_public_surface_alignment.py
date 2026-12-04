#!/usr/bin/env python3
"""RED: all public web surfaces must align with the published repo and the new subdomain.

The Workers preview is moving to a real public hostname, so the false claims
it carried ("no public repo", "answers in a saved file") become public errors.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site' / 'src'


def read(p):
    return p.read_text()


class PublicSurfaceAlignment(unittest.TestCase):

    def test_index_has_no_stale_publication_claim(self):
        t = read(SITE / 'index.html')
        self.assertNotIn('Web address, public repo', t,
                         'index still claims the public repo does not exist (RED)')
        self.assertIn('https://github.com/roosiq/relate-anti-slop', t,
                      'index does not link the public repo (RED)')

    def test_status_has_no_stale_publication_claim(self):
        t = read(SITE / 'status.html')
        self.assertNotIn('Web address, public repo and hackathon entry not chosen', t,
                         'status page still claims the repo was not chosen (RED)')
        self.assertIn('https://github.com/roosiq/relate-anti-slop', t,
                      'status page does not record the public repo (RED)')
        self.assertIn('Not implemented, never relabelled DONE', t)
        self.assertIn('Editor or AI-assistant connection not built', t)

    def test_no_saved_file_claim(self):
        for f in ('index.html', 'status.html'):
            t = read(SITE / f).lower()
            self.assertNotIn('answers in a saved file', t,
                             f'{f} invents a saved-answers file (RED)')
            self.assertNotIn('answers live in a saved file', t,
                             f'{f} invents a saved-answers file (RED)')

    def test_install_uses_official_installer(self):
        t = read(SITE / 'index.html')
        self.assertIn('curl -sSfL https://relatedb.ai/install.sh | bash', t,
                      'site install section lacks the official installer (RED)')

    def test_wrangler_has_custom_domain(self):
        t = (ROOT / 'site' / 'wrangler.jsonc').read_text()
        self.assertIn('anti-slop.ryancook.name', t,
                      'no custom-domain route declared (RED)')

    def test_brand_open_decisions_are_current(self):
        b = json.loads((ROOT / 'brand' / 'brand.json').read_text())
        self.assertFalse(any('Publication: public repo' in x for x in b['open_decisions']),
                         'brand.json still lists publication as wholly open (RED)')
        w = (ROOT / 'brand' / 'WEBSITE-BRIEF.md').read_text()
        self.assertNotIn('Target repository / domain** — not chosen', w,
                         'website brief still says the address is not chosen (RED)')

    def test_deployment_record_is_current(self):
        s = (ROOT / 'sor.py').read_text()
        self.assertIn("'custom_domain': 'anti-slop.ryancook.name'", s,
                      'deployment node does not record the custom domain (RED)')
        self.assertIn("'public_repo': 'https://github.com/roosiq/relate-anti-slop'", s,
                      'deployment node still says public_repo=False (RED)')

    def test_live_verifier_checks_alignment(self):
        v = (ROOT / 'site' / 'scripts' / 'verify_live.py').read_text()
        self.assertIn('aligned-publication', v,
                      'live verifier has no alignment gate (RED)')


if __name__ == '__main__':
    unittest.main(verbosity=2)
