#!/usr/bin/env python3
"""RED suite: the copy must place the check inside the writing loop, not at a paste box."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site' / 'src'
SHARES = ([ROOT / 'brag-output' / 'share-copy.txt'] +
          sorted((ROOT / 'brag-output-full').glob('*/share-copy.txt')))
COMPS = sorted((ROOT / 'brag-output-full').glob('*/composition/index.html'))
PUBLIC = ([SITE / 'index.html', SITE / 'status.html',
           ROOT / 'brand' / 'brand.json', ROOT / 'BRAND.md',
           ROOT / 'brand' / 'BRAND-BOOK.md', ROOT / 'brand' / 'WEBSITE-BRIEF.md',
           ROOT / 'SUBMISSION.md'] + SHARES + COMPS)

EMBEDDED = ('file you', 'you are writing', "you're writing", "you're editing",
            'agent command', 'skill', 'command contract', 'draft you')


def prose_words(html):
    c = re.sub(r'<pre\b.*?</pre>', ' ', html, flags=re.S | re.I)
    c = re.sub(r'<code\b.*?</code>', ' ', c, flags=re.S | re.I)
    return re.sub(r'<[^>]+>', ' ', c).lower()


class EmbeddedFraming(unittest.TestCase):
    def test_no_paste_verb_on_public_surfaces(self):
        bad = [str(p.relative_to(ROOT)) for p in PUBLIC
               if re.search(r'\bpaste\b', p.read_text().lower())]
        self.assertEqual(bad, [], f'"paste" still on public surfaces: {bad} (RED)')

    def test_page_frames_the_check_inside_writing(self):
        t = prose_words((SITE / 'index.html').read_text())
        self.assertTrue(any(v in t for v in EMBEDDED),
                        'copy does not place the check in the writing loop (RED)')

    def test_share_copies_frame_the_check_inside_writing(self):
        bad = [p.parent.name if p.parent.name != 'brag-output' else 'slim'
               for p in SHARES
               if not any(v in p.read_text().lower() for v in EMBEDDED)]
        self.assertEqual(bad, [], f'share copies lack workflow framing: {bad} (RED)')

    def test_honest_boundary_kept(self):
        t = (SITE / 'status.html').read_text()
        self.assertIn('Not implemented, never relabelled DONE', t)
        self.assertIn('Editor or AI-assistant connection not built', t)


if __name__ == '__main__':
    unittest.main(verbosity=2)
