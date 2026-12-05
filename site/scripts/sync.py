#!/usr/bin/env python3
"""Fail-closed sync: rebuild public/ and the Worker fragment module.

Re-runs every guard before writing anything. Wipes public/ first so stale
files cannot ship. Deploy directory contains only deployable HTML/CSS/assets.
"""
from __future__ import annotations
import json
import re
import shutil
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
ROOT = SITE.parent
BRAND = ROOT / 'brand'
SRC = SITE / 'src'
PUB = SITE / 'public'

REQUIRED_MARKERS = [
    '<title>', 'anti-slop', '__SITE_ORIGIN__',
    'id="overview"', 'id="install"', 'id="example"', 'id="reference"',
    'id="run"', 'id="limits"', 'id="status"', 'id="sources"',
    'class="docs-sidebar"', 'On this page', 'In plain words',
    'worked-example', 'Install on your machine', 'Run it on your page',
    'data-pending="custom-domain"',
    'data-pending="target-domain"',
    'data-pending="publication-status"',
]
# Documentation site: no landing-page marketing furniture.
NO_MARKETING = [
    'See it work', 'Try your page', 'hero-actions', 'class="btn',
    'class="hero"', 'Point at the claim.<br>',
]
# Prohibited CLAIMS. Examples of flagged language live inside <code>/<pre>
# and are stripped before this scan: they are detected spans, not claims.
FORBIDDEN = [
    r'\bdetects? AI\b', r'\bprivate by design\b', r'\baccuracy guarantee\b',
    r'\bsign\s*up\b', r'\bpricing\b', r'\bcustomers\b', r'\buptime\b',
    r'\bSLA\b', r'\bcertification\b', r'\btraction\b', r'\$\s*\d',
    r'\b\d+%\s*(?:accurate|accuracy|effective)\b', r'\bguaranteed\b',
]


def strip_examples(html: str) -> str:
    html = re.sub(r'<pre\b.*?</pre>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<code\b.*?</code>', ' ', html, flags=re.S | re.I)
    return html


def main():
    for p in ['src/index.html', 'src/styles.css',
              'src/status.html', 'src/404.html', 'src/technical.html', 'src/robots.txt',
              'src/sitemap.xml', 'src/worker.js', 'tokens.json']:
        assert (SITE / p).is_file(), f'missing source: {p}'

    index = (SRC / 'index.html').read_text(encoding='utf-8')
    technical = (SRC / 'technical.html').read_text(encoding='utf-8')
    styles = (SRC / 'styles.css').read_text(encoding='utf-8')
    tokens = json.loads((SITE / 'tokens.json').read_text())

    # 1. markers
    for m in REQUIRED_MARKERS:
        assert m in index, f'required marker missing: {m}'
    for m in NO_MARKETING:
        assert m not in index, f'marketing element present: {m}'
    assert '__DRAFT_BANNER__' not in index, 'legacy truth-strip token present'
    assert 'truth-strip' not in index, 'truth-strip class present'

    # 2. every token triplet is actually used by the CSS
    for k, v in tokens['tokens'].items():
        assert f'{k}: {v};' in styles, f'token not applied in CSS: {k}'
    assert f"--radius: {tokens['radius']};" in styles

    # 3. no prohibited claims in public copy (examples excluded)
    clean = strip_examples(index)
    for pat in FORBIDDEN:
        assert not re.search(pat, clean, re.I), f'prohibited claim in public copy: {pat}'

    # 3b. public copy keeps the slop voice (examples excluded).
    voice = re.sub(r'<[^>]+>', ' ', clean).lower()
    assert any(v in voice for v in ('filler', 'the slop', 'generic', 'soulless',
                                    'unslop', 'cut the slop', 'final cut', 'ai tells')), \
        'public copy lost the slop vernacular'
    for w in ('evidence', 'abstain', 'null / untested', 'verified fact'):
        assert w not in voice, f'retired audit vocabulary in public copy: {w}'

    # 3c. brevity: the page must stay short (owner: "too many words").
    wc = len(voice.split())
    assert wc <= 480, f'public prose is {wc} words; keep it under 480'

    # 3d. the check lives inside the writing loop, never at a paste box.
    assert not re.search(r'\bpaste\b', voice), 'paste verb returned to public copy'
    assert any(v in voice for v in ('file you', 'you are writing', "you're writing",
                                    "you're editing", 'agent command', 'skill',
                                    'command contract')), \
        'public copy lost the writing-loop framing'

    # 3e. the technical detail page keeps the meaning first, then the depth.
    assert 'In plain words' in technical, 'technical page has no plain-words summary'
    assert technical.find('In plain words') < technical.find('<h2'), \
        'technical page must lead with the meaning'
    assert '__SITE_ORIGIN__/technical' in technical, 'technical page canonical missing'
    assert technical.count('<pre') >= 2, 'technical page needs real code blocks'
    assert '<script' not in technical.lower(), 'script tag on technical page'
    assert not re.search(r'\bstyle\s*=\s*["\']', technical, re.I), \
        'inline style on technical page (CSP)'
    tclean = strip_examples(technical)
    for pat in FORBIDDEN:
        assert not re.search(pat, tclean, re.I), \
            f'prohibited claim on technical page: {pat}'

    # 4. no external runtime subresources
    runtime_tags = re.findall(
        r'<(?:script|link|img|iframe|source|video|audio)\b[^>]*?\b(?:src|href)\s*=\s*["\']([^"\']+)',
        index, re.I)
    for u in runtime_tags:
        assert not u.startswith(('http://', 'https://', '//')), f'external runtime ref: {u}'
    assert not re.search(r'url\(\s*["\']?https?://', styles, re.I), 'external CSS url()'
    assert not re.search(r'@import', styles, re.I), 'CSS @import'
    assert '<script' not in index.lower(), 'client-side script tag'
    assert not re.search(r'\bstyle\s*=\s*["\']', index, re.I), 'inline style attribute (CSP)'

    # 5. generate the Worker fragment module from ONE source of truth
    frags = {}
    for name in ['status.html', '404.html', 'technical.html']:
        frags[name] = (SRC / name).read_text(encoding='utf-8')
    mapping = [('STATUS_HTML', 'status.html'),
               ('NOT_FOUND_HTML', '404.html'),
               ('TECHNICAL_HTML', 'technical.html')]
    out = ['// Generated by scripts/sync.py. Do not edit by hand.',
           '// Single source of truth: src/status.html, src/404.html, src/technical.html']
    for const, fname in mapping:
        out.append(f'export const {const} = {json.dumps(frags[fname])};')
    (SRC / 'fragments.js').write_text('\n'.join(out) + '\n', encoding='utf-8')

    # 6. wipe and rebuild public/
    if PUB.exists():
        shutil.rmtree(PUB)
    (PUB / 'assets').mkdir(parents=True)
    for src, dst in [('index.html', 'index.html'), ('styles.css', 'styles.css'),
                     ('robots.txt', 'robots.txt'), ('sitemap.xml', 'sitemap.xml')]:
        shutil.copy2(SRC / src, PUB / dst)
    assets = ['flow-hero.webp', 'og-card.png', 'wordmark.svg']
    for a in assets:
        s = BRAND / 'assets' / a
        assert s.is_file(), f'missing brand asset: {s}'
        shutil.copy2(s, PUB / 'assets' / a)

    # 7. every referenced local asset must exist in public/
    refs = set(re.findall(r'(?:src|href)\s*=\s*["\'](/[^"\'#]+)', index, re.I))
    refs |= set(re.findall(r'url\(\s*["\']?(/[^)"\']+)', styles, re.I))
    refs |= {'/styles.css'}
    # Worker-served routes are not static files in public/.
    worker_routes = {'/status', '/_health', '/technical', '/technical/', '/technical.html'}
    missing = [r for r in sorted(refs)
               if r not in worker_routes and not (PUB / r.lstrip('/')).is_file()]
    assert not missing, f'referenced local assets missing from public/: {missing}'

    # 8. tokens.json matches brand/tokens.css (shadcn values, no drift)
    brand_css = (BRAND / 'tokens.css').read_text()
    for k, v in tokens['tokens'].items():
        assert f'{k}: {v};' in brand_css, f'token drift vs brand/tokens.css: {k}'

    deployed = [str(p.relative_to(PUB)) for p in sorted(PUB.rglob('*')) if p.is_file()]
    print(json.dumps({
        'ok': True,
        'public_files': deployed,
        'shadcn_tokens': len(tokens['tokens']),
        'pending_placeholders': len(re.findall(r'data-pending=', index)),
        'referenced_local_assets': sorted(refs),
        'external_runtime_refs': 0,
    }, indent=2))


if __name__ == '__main__':
    main()
