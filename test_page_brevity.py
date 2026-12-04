#!/usr/bin/env python3
"""RED suite: the page must be short and must describe what the tool does."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HTML = (ROOT / 'site' / 'src' / 'index.html').read_text()


def prose_words(html):
    c = re.sub(r'<pre\b.*?</pre>', ' ', html, flags=re.S | re.I)
    c = re.sub(r'<code\b.*?</code>', ' ', c, flags=re.S | re.I)
    c = re.sub(r'<[^>]+>', ' ', c)
    return re.sub(r'\s+', ' ', c).strip().split()


class PageBrevity(unittest.TestCase):
    def test_total_prose_is_short(self):
        n = len(prose_words(HTML))
        self.assertLessEqual(n, 480, f'{n} visible prose words; cut to <=480 (RED)')

    def test_lede_is_short(self):
        m = re.search(r'<p class="lede">(.*?)</p>', HTML, re.S)
        self.assertIsNotNone(m, 'lede missing')
        n = len((m.group(1) if m else '').split())
        self.assertLessEqual(n, 45, f'lede is {n} words; cut to <=45 (RED)')

    def test_page_leads_with_what_the_tool_does(self):
        m = re.search(r'<p class="lede">(.*?)</p>', HTML, re.S)
        lede = (m.group(1) if m else '').lower()
        self.assertIn('anti-slop', lede, 'lede does not name the tool (RED)')
        self.assertTrue(any(v in lede for v in ('flags', 'points', 'marks', 'catches')),
                        'lede does not say what the tool does (RED)')

    def test_slop_voice_survives_the_cut(self):
        t = re.sub(r'<[^>]+>', ' ', HTML).lower()
        self.assertTrue(any(v in t for v in ('filler', 'the slop', 'cut the slop',
                                             'final cut', 'unslop', 'slop it')),
                        'slop vernacular lost (RED)')
        for w in ('evidence', 'abstain', 'null / untested', 'verified fact'):
            self.assertNotIn(w, t, f'retired vocabulary returned: {w}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
