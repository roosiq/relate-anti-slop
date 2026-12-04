#!/usr/bin/env python3
"""Regenerate published-pages-evidence.json from real published pages.

Read-only. Stores file hashes and detected claim terms, never raw page text.
Used by build.py to create PublishedPage / ClaimFinding nodes in Relate.
"""
import argparse
import hashlib
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diagnose  # noqa: E402


class Prose(HTMLParser):
    def __init__(self):
        super().__init__(); self.txt = []; self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script', 'head', 'svg'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('style', 'script', 'head', 'svg') and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.txt.append(' '.join(data.split()))


def prose(path):
    p = Prose()
    p.feed(Path(path).read_text(encoding='utf-8', errors='replace'))
    return ' '.join(p.txt).strip()


def main():
    ap = argparse.ArgumentParser(description='Scan real published pages for claim findings.')
    ap.add_argument('--roots', nargs='*',
                    default=[str(ROOT / 'vendor' / 'published-pages')],
                    help='directories to scan (default: vendored lab pages)')
    a = ap.parse_args()
    pages = []
    seen = set()
    candidates = []
    roots = a.roots
    for root in roots:
        candidates += sorted(Path(root).rglob('*.html'))
    for f in candidates:
        text = prose(f)
        if len(text) < 80:
            continue
        digest = hashlib.sha256(f.read_bytes()).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        findings = diagnose.claim_audit(text[:1200])
        pages.append({
            'path': str(f), 'slug': f.parent.name, 'sha256': digest,
            'chars': len(text), 'source_root': f.parts[2] if len(f.parts) > 2 else '',
            'n_claims': len(findings),
            'claim_kinds': sorted({x['kind'] for x in findings}),
            'terms': [x['span'] for x in findings[:12]],
        })
    flagged = [p for p in pages if p['n_claims'] > 0]
    quiet = [p for p in pages if p['n_claims'] == 0][:4]
    chosen = (flagged[:16] + quiet)[:20]
    for i, p in enumerate(chosen, 1):
        p['id'] = f'P{i:02d}'
    out = {
        'generated': '2026-12-03',
        'source_note': ('Real LLM-generated published pages, scanned read-only. '
                        'No raw page text stored: only file hashes and detected claim terms.'),
        'n_scanned': len(pages), 'n_flagged': len(flagged),
        'n_in_graph': len(chosen),
        'pages': chosen,
    }
    (ROOT / 'published-pages-evidence.json').write_text(json.dumps(out, indent=2))
    print(json.dumps({k: v for k, v in out.items() if k != 'pages'}, indent=2))
    for p in chosen[:6]:
        print(' ', p['id'], p['slug'], 'claims=', p['n_claims'], p['claim_kinds'])


if __name__ == '__main__':
    main()
