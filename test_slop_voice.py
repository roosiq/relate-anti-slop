#!/usr/bin/env python3
"""RED suite: public copy must speak the language people use about slop."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RETIRED = ('evidence', 'abstain', 'null / untested', 'verified fact')
# Exclude the bare product name: "anti-slop" alone is not a voice.
VOICE = ('filler', 'unslop', 'the slop', 'ai slop', 'generic', 'soulless',
         'cut the slop', 'reads like a bot', 'ai tells', 'boilerplate',
         'slop in your', 'slop it')


def public_prose(html):
    html = re.sub(r'<pre\b.*?</pre>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<code\b.*?</code>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<[^>]+>', ' ', html)
    return html.lower()


class SlopVoice(unittest.TestCase):
    def test_site_prose_uses_slop_voice(self):
        t = public_prose((ROOT / 'site' / 'src' / 'index.html').read_text())
        self.assertTrue(any(v in t for v in VOICE), 'no slop vernacular in public prose (RED)')
        for w in RETIRED:
            self.assertNotIn(w, t, f'retired audit vocabulary in public prose: {w}')

    def test_tagline_uses_slop_voice(self):
        b = json.loads((ROOT / 'brand' / 'brand.json').read_text())
        self.assertTrue(any(v in b['tagline'].lower() for v in VOICE),
                        'tagline does not use slop language (RED)')

    def test_share_copies_use_slop_voice(self):
        shares = ([ROOT / 'brag-output' / 'share-copy.txt'] +
                  sorted((ROOT / 'brag-output-full').glob('*/share-copy.txt')))
        self.assertEqual(len(shares), 8, 'expected 8 share copies')
        for p in shares:
            t = p.read_text().lower()
            self.assertTrue(any(v in t for v in VOICE), f'{p.name}: no slop language (RED)')
            for w in RETIRED:
                self.assertNotIn(w, t, f'{p.name}: retired vocabulary {w}')

    def test_video_compositions_use_slop_voice(self):
        comps = sorted((ROOT / 'brag-output-full').glob('*/composition/index.html'))
        self.assertEqual(len(comps), 7, 'expected 7 full compositions')
        for p in comps:
            t = p.read_text().lower()
            self.assertTrue(any(v in t for v in VOICE),
                            f'{p.parent.parent.name}: no slop on screen (RED)')

    def test_source_notes_exist(self):
        t = (ROOT / 'research' / 'slop-voice-sources.md').read_text()
        self.assertIn('en.wikipedia.org/wiki/AI_slop', t, 'primary slop source not cited (RED)')


if __name__ == '__main__':
    unittest.main(verbosity=2)
