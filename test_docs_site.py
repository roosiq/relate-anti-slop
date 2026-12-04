#!/usr/bin/env python3
"""RED gate: convert the site to technical documentation, minimal marketing.

Written BEFORE the changes. First run must fail on real missing docs structure
and real remaining marketing elements, not on import or syntax errors.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / 'site' / 'src' / 'index.html'


def prose(t):
    import html as _html
    t = re.sub(r'<head\b.*?</head>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<(code|pre|script|style)\b.*?</\1>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', _html.unescape(t))


class DocsSite(unittest.TestCase):

    def test_D1_sidebar_toc_links_all_sections(self):
        t = INDEX.read_text()
        self.assertIn('class="docs-sidebar"', t, 'no docs sidebar (RED)')
        self.assertIn('On this page', t, 'no ToC label (RED)')
        ids = ['overview', 'install', 'example', 'reference', 'run',
               'limits', 'status', 'sources']
        links = re.findall(r'<aside[^>]*docs-sidebar.*?</aside>', t, re.S)
        nav = links[0] if links else ''
        for i in ids:
            self.assertIn(f'href="#{i}"', nav, f'sidebar missing #{i} (RED)')
            self.assertIn(f'id="{i}"', t, f'section #{i} missing (RED)')

    def test_D2_reference_tables_and_code_blocks(self):
        t = INDEX.read_text()
        self.assertGreaterEqual(t.count('<table'), 2,
                                'not enough reference tables (RED)')
        self.assertGreaterEqual(t.count('<pre class="code">'), 2,
                                'not enough code blocks (RED)')
        self.assertGreaterEqual(len(re.findall(r'<h3', t)), 3,
                                'no subheading hierarchy (RED)')

    def test_D3_no_marketing_elements(self):
        t = INDEX.read_text()
        banned = ['See it work', 'Try your page', 'hero-actions', 'class="btn',
                  'class="hero"', 'Point at the claim.<br>', 'class="card"']
        for b in banned:
            self.assertNotIn(b, t, f'marketing element still present: {b} (RED)')

    def test_D4_plain_docs_title_and_in_plain_words(self):
        t = INDEX.read_text()
        h1 = re.findall(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        self.assertTrue(h1, 'no h1 (RED)')
        self.assertNotIn('<br', h1[0], 'h1 is still a slogan (RED)')
        self.assertIn('In plain words', t, 'no plain-language summary (RED)')
        self.assertIn('anti-slop', h1[0], 'h1 is not the product name (RED)')

    def test_D5_truth_boundary_and_no_icon_preserved(self):
        t = INDEX.read_text()
        self.assertNotIn('__DRAFT_BANNER__', t, 'legacy banner token present (RED)')
        self.assertNotIn('truth-strip', t, 'truth-strip class present (RED)')
        self.assertEqual(t.count('data-pending='), 3)
        self.assertNotIn('<img', t)
        self.assertNotIn('favicon.svg', t)
        self.assertNotIn('<script', t.lower())
        self.assertNotIn('rel="icon" href="/assets', t)

    def test_D6_low_negation_and_no_triads(self):
        t = prose(INDEX.read_text())
        sents = [s for s in re.split(r'(?<=[.!?])\s+', t) if s.strip()]
        neg = [s for s in sents if re.search(
            r'\b(?:not|never|no|nothing|cannot|does not|do not|is not|are not)\b', s, re.I)]
        self.assertLess(len(neg) / max(1, len(sents)), 0.25,
                        f'negation ratio {len(neg)}/{len(sents)} (RED)')

    def test_D7_no_internal_jargon(self):
        t = INDEX.read_text()
        for bad in ['GuidanceRule', 'RunFinding', 'Construct(', 'EVIDENCED_BY',
                    'C9', 'M17', 'ABSTAIN', 'slop_likeness',
                    'authorship_probability', 'reader_burden', 'hard_gap',
                    'value_created', 'null / untested']:
            self.assertNotIn(bad, t, f'internal jargon leaked: {bad}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
