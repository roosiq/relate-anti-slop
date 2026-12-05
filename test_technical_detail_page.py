#!/usr/bin/env python3
"""RED: a dedicated technical-detail page must carry the depth, meaning first."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


class TechnicalDetailPage(unittest.TestCase):

    def test_page_exists(self):
        self.assertTrue((SITE / 'src/technical.html').is_file(),
                        'no technical detail page (RED)')

    def test_meaning_comes_first(self):
        t = text('site/src/technical.html')
        i, h2 = t.find('In plain words'), t.find('<h2')
        self.assertGreater(i, -1, 'no plain-words summary (RED)')
        self.assertGreater(h2, -1)
        self.assertLess(i, h2, 'technical detail precedes the meaning (RED)')
        self.assertIn('does not say who wrote', t, 'missing non-claims (RED)')

    def test_verbatim_runtime_query(self):
        t = text('site/src/technical.html')
        q = text('queries/21-published-copy-guidance.cypher').strip().splitlines()[0]
        self.assertIn(q, t, 'real runtime query missing (RED)')

    def test_graph_model_signatures(self):
        t = text('site/src/technical.html')
        for s in (':USES_GUIDANCE', ':MEASURES', ':LIMITED_BY', ':ABSTAINS_ON'):
            self.assertIn(s, t, f'missing graph model {s} (RED)')

    def test_measured_counts(self):
        t = text('site/src/technical.html')
        m = json.loads((ROOT / 'manifest.json').read_text())
        g = json.loads((ROOT / 'graph.json').read_text())
        counts = [sum(m['nodes'].values()), sum(m['edges'].values()),
                  len(g['queries']), len(g['documents']), 125, 14, 28]
        for n in counts:
            self.assertIn(str(n), t, f'stale/missing measured count {n} (RED)')

    def test_official_installer(self):
        t = text('site/src/technical.html')
        self.assertIn('curl -sSfL https://relatedb.ai/install.sh | bash', t,
                      'official installer missing (RED)')

    def test_disclosures(self):
        t = text('site/src/technical.html')
        self.assertIn('tencent/hy4', t)
        self.assertIn('vendor/pipeline.py', t)
        self.assertIn('MIT', t)

    def test_honest_boundary(self):
        t = text('site/src/technical.html')
        self.assertIn('not a detector', t, 'boundary missing (RED)')
        self.assertIn('variable-length', t, 'no traversal claim qualified (RED)')

    def test_worker_route_is_public_and_handles_aliases(self):
        w = text('site/src/worker.js')
        self.assertIn("'/technical'", w, 'no worker route (RED)')
        self.assertIn("'/technical/'", w, 'trailing-slash alias missing (RED)')
        self.assertIn("'/technical.html'", w, 'html alias missing (RED)')
        self.assertIn('TECHNICAL_HTML', w, 'fragment not served (RED)')
        self.assertNotIn('if (!draft) return reply(NOT_FOUND_HTML',
                         w[w.find("'/technical'"):w.find("'/technical'") + 500],
                         'technical page must not be draft-gated (RED)')

    def test_fragment_is_generated(self):
        f = text('site/src/fragments.js')
        self.assertIn('export const TECHNICAL_HTML', f, 'fragment missing (RED)')

    def test_sync_includes_page_in_fragments_and_routes(self):
        s = text('site/scripts/sync.py')
        self.assertIn('technical.html', s, 'sync ignores the page (RED)')
        self.assertIn("'/technical'", s, 'worker_routes allowlist missing (RED)')
        self.assertIn('TECHNICAL_HTML', s)

    def test_sync_gates_the_page(self):
        s = text('site/scripts/sync.py')
        self.assertIn('In plain words', s.split('def main()')[-1],
                      'no plain-words gate on technical page (RED)')

    def test_check_mjs_allows_route_and_gates_page(self):
        c = text('site/scripts/check.mjs')
        self.assertIn("'/technical'", c, 'route not allowlisted in check.mjs (RED)')
        self.assertIn('technical.html', c, 'technical page not gated (RED)')

    def test_index_links_the_page(self):
        self.assertIn('href="/technical"', text('site/src/index.html'),
                      'main page does not link technical detail (RED)')

    def test_sitemap_includes_page(self):
        self.assertIn('/technical', text('site/src/sitemap.xml'),
                      'sitemap omits technical page (RED)')

    def test_verify_live_checks_page(self):
        v = text('site/scripts/verify_live.py')
        self.assertIn('/technical', v, 'live verifier ignores the page (RED)')

    def test_submission_keeps_meaning_up_front(self):
        s = text('SUBMISSION.md')
        d = s[s.find('## Project description'):s.find('## Demo script')]
        self.assertIn('You are writing a page', d, 'plain meaning lost (RED)')
        self.assertIn('https://anti-slop.ryancook.name/technical', d,
                      'description does not point at technical page (RED)')
        self.assertNotIn('MATCH (m:Method', d,
                         'technical dump leaked into the description (RED)')

    def test_readme_links_page(self):
        self.assertIn('https://anti-slop.ryancook.name/technical',
                      text('README.md'), 'README has no pointer (RED)')

    def test_public_copy_gates_still_pass(self):
        p = subprocess.run([sys.executable, str(SITE / 'scripts/sync.py')],
                           text=True, capture_output=True, timeout=120)
        self.assertEqual(p.returncode, 0, p.stdout[-300:] + p.stderr[-300:])


if __name__ == '__main__':
    unittest.main(verbosity=2)
