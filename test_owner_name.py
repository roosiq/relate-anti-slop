#!/usr/bin/env python3
"""RED gate for the owner's product-name decision: anti-slop.

Written BEFORE the changes. First run must fail on the real stale surfaces,
not on import or syntax errors.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# The Wikipedia maintenance template {{citation needed}} is a real template,
# not our brand. These files legitimately contain it and are excluded.
WIKIPEDIA_TEMPLATE_FILES = {
    'research/pattern-registry.json', 'research/pattern-registry.md',
    'research/build_pattern_registry.py',
}
# Records of the superseded proposal keep the old name as history.
ARCHIVE_FILES = {
    'brand/assets/_superseded-light/README.md',
    'research/relate-integration-state.md',
}
SURFACES = [
    'site/src/index.html', 'site/src/status.html', 'site/src/404.html',
    'site/src/styles.css', 'site/src/worker.js',
    'site/SPEC.md', 'site/README.md', 'site/wrangler.jsonc',
    'brand/brand.json', 'brand/BRAND-BOOK.md', 'brand/WEBSITE-BRIEF.md',
    'BRAND.md', 'BUSINESS-CASE.md', 'SUBMISSION.md', 'HACKATHON.md',
    'README.md', 'UNSLOP.md',
]
OLD = ['[citation needed]', 'Citation Needed', 'citation needed']


def strip_urls(t):
    return re.sub(r'https?://\S+', ' ', t)


class OwnerName(unittest.TestCase):

    def test_N1_brand_token_is_the_owner_decision(self):
        b = json.loads((ROOT / 'brand' / 'brand.json').read_text())
        self.assertEqual(b['name'], 'anti-slop', 'name token not switched (RED)')
        self.assertEqual(b['wordmark'], 'anti-slop', 'wordmark token not switched (RED)')
        self.assertNotIn('PROPOSED', b['status'], 'status still says proposed (RED)')
        self.assertIn('DECIDED', b['status'].upper())

    def test_N2_final_name_no_longer_an_open_decision(self):
        b = json.loads((ROOT / 'brand' / 'brand.json').read_text())
        joined = ' '.join(b['open_decisions']).lower()
        self.assertNotIn('final product name', joined,
                         'name still listed as an open decision (RED)')

    def test_N3_old_name_absent_from_brand_and_public_surfaces(self):
        offenders = []
        for rel in SURFACES:
            p = ROOT / rel
            if not p.exists():
                continue
            t = strip_urls(p.read_text(errors='replace'))
            hits = [o for o in OLD if o.lower() in t.lower()]
            if hits:
                offenders.append((rel, hits))
        self.assertEqual(offenders, [], f'stale name on public surfaces: {offenders}')

    def test_N4_status_page_no_longer_says_the_name_is_unpicked(self):
        t = (ROOT / 'site' / 'src' / 'status.html').read_text()
        self.assertNotIn('A final name', t,
                         'draft status still claims the name is open (RED)')
        self.assertIn('Not implemented, never relabelled DONE', t)

    def test_N5_placeholder_for_an_unpicked_name_is_gone(self):
        t = (ROOT / 'site' / 'src' / 'index.html').read_text()
        self.assertNotIn('data-pending="final-product-name"', t,
                         'name placeholder still asserts an unconfirmed name (RED)')
        self.assertEqual(t.count('data-pending='), 3, 'placeholder count changed')

    def test_N6_generated_wordmark_has_no_hardcoded_brackets(self):
        wm = (ROOT / 'brand' / 'assets' / 'wordmark.svg').read_text()
        self.assertIn('anti-slop', wm, 'generated wordmark not regenerated (RED)')
        self.assertNotIn('<tspan fill="#89d2c1">[</tspan>', wm,
                         'brackets still hardcoded around the wordmark (RED)')
        self.assertNotIn('citation needed', wm.lower())

    def test_N7_graph_records_the_decided_name(self):
        g = json.loads((ROOT / 'graph.json').read_text())
        d = g['deployments'][0]
        self.assertEqual(d.get('name'), 'anti-slop',
                         'graph still says the name is undecided (RED)')
        self.assertEqual(d.get('name_status'), 'decided')

    def test_N8_wikipedia_template_example_is_preserved(self):
        t = (ROOT / 'research' / 'build_pattern_registry.py').read_text()
        self.assertIn('{{citation needed}} on a brand-new page', t,
                      'the Wikipedia template example was wrongly renamed')


if __name__ == '__main__':
    unittest.main(verbosity=2)
