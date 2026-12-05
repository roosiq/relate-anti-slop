#!/usr/bin/env python3
"""Verify the deployed workers.dev surface. Usage: verify_live.py <base-url>"""
from __future__ import annotations
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
PUB = SITE / 'public'
BASE = (sys.argv[1] if len(sys.argv) > 1 else '').rstrip('/')
assert BASE.startswith('https://'), f'expected an https workers.dev URL, got {BASE!r}'
origin = BASE


def get(path, accept='*/*'):
    req = urllib.request.Request(BASE + path, headers={'Accept': accept,
                                                        'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, dict(r.headers), r.read()


def check(name, cond, detail=''):
    results.append({'check': name, 'pass': bool(cond), 'detail': detail})


results = []
# 1. raw-body byte hash against the expected body AFTER Worker substitutions.
status, headers, body = get('/', 'text/html')
expected = (PUB / 'index.html').read_bytes().decode('utf-8')
expected = expected.replace('__SITE_ORIGIN__', origin).encode('utf-8')
check('root status 200', status == 200, str(status))
check('root content-type text/html', 'text/html' in headers.get('Content-Type', ''),
      headers.get('Content-Type', ''))
# Cloudflare's Web Analytics auto-injects a beacon <script> on custom-domain
# requests. Our Worker never emits a script; the CSP `script-src 'none'` blocks
# it. Normalize that one known zone-level injection before comparing bytes.
BEACON_RE = re.compile(rb'\n<script\b[^>]*cloudflareinsights\.com[^>]*>\s*</script>', re.I)
beacon = BEACON_RE.search(body)
compare_body = BEACON_RE.sub(b'', body)
csp = next((v for k, v in headers.items() if k.lower() == 'content-security-policy'), '')
check('zone analytics beacon is inert under CSP script-src none',
      not beacon or "script-src 'none'" in csp,
      'beacon present' if beacon else 'no beacon')
check('raw body byte-identical after token substitution',
      hashlib.sha256(compare_body).hexdigest() == hashlib.sha256(expected).hexdigest(),
      f'live {hashlib.sha256(body).hexdigest()[:16]} expected {hashlib.sha256(expected).hexdigest()[:16]}')
check('no unsubstituted tokens remain', b'__DRAFT_BANNER__' not in body and b'__SITE_ORIGIN__' not in body)
check('no prototype banner injected', b'truth-strip' not in body and b'Draft status' not in body)
check('local-prototype fact retained once', b'Local prototype' in body)
s = body.decode('utf-8', 'replace')
for marker in ['anti-slop', 'Documentation', 'On this page', 'In plain words',
               'Overview', 'Install on your machine', 'Worked example',
               'Reference', 'Run it on your page', 'Limits and abstentions',
               'Status', 'Sources',
               'Nothing flagged. No unsupported claim shapes found.']:
    check(f'marker: {marker[:30]}', marker in s)
check('3 data-pending placeholders', len(re.findall(r'data-pending=', s)) == 3)
check('rejected name absent from live page', 'citation needed' not in s.lower())
check('no geometric mark icon on the live page',
      'favicon.svg' not in s and '<img' not in s)

# 2. security headers
for h in ['X-Content-Type-Options', 'Referrer-Policy', 'X-Frame-Options',
          'Content-Security-Policy', 'Strict-Transport-Security']:
    check(f'security header {h}', h.lower() in {k.lower() for k in headers}, headers.get(h, ''))

# 3. assets
for a, ct in [('/styles.css', 'text/css'),
              ('/assets/flow-hero.webp', 'image/webp'), ('/assets/og-card.png', 'image/png'),
              ('/assets/wordmark.svg', 'image/svg')]:
    try:
        st, hd, _ = get(a)
        check(f'asset {a} 200', st == 200, str(st))
        check(f'asset {a} content-type', ct in hd.get('Content-Type', ''), hd.get('Content-Type', ''))
    except Exception as e:
        check(f'asset {a} 200', False, str(e))

# 4. routes
st, hd, hb = get('/_health', 'application/json')
check('/_health 200 json', st == 200 and 'application/json' in hd.get('Content-Type', ''))
check('/_health reports draft_mode', json.loads(hb).get('draft_mode') is True)
st, _, sb = get('/status', 'text/html')
check('/status reachable in draft preview', st == 200 and b'Draft-only page' in sb, str(st))
try:
    st404, _, b404 = get('/this-route-does-not-exist', 'text/html')
except urllib.error.HTTPError as e:
    st404, b404 = e.code, e.read()
check('unknown route branded 404', st404 == 404 and b'No claim here.' in b404, str(st404))
stt, hdt, tb = get('/technical', 'text/html')
check('technical detail page 200', stt == 200 and 'text/html' in hdt.get('Content-Type', ''), str(stt))
check('technical detail page leads with the meaning',
      b'In plain words' in tb and tb.find(b'In plain words') < tb.find(b'<h2'))
check('technical detail page carries the real runtime query', b'MATCH (m:Method' in tb)
check('technical detail page canonical resolves to this host', origin.encode() in tb)
check('technical detail page states the honest boundary', b'not a detector' in tb)
for p in ['/robots.txt', '/sitemap.xml']:
    stp, hdp, bp = get(p)
    check(f'{p} 200 and origin resolved', stp == 200 and b'__SITE_ORIGIN__' not in bp
          and origin.encode() in bp, str(stp))

# --- alignment: the live public surface must match the published repo ----
check('aligned-publication: repo linked on the root page',
      b'https://github.com/roosiq/relate-anti-slop' in body)
check('aligned-publication: no stale "Web address, public repo" claim',
      b'Web address, public repo' not in body)
check('aligned-publication: no invented saved-answers file',
      b'Answers in a saved file' not in body
      and b'answers live in a saved file' not in sb)
check('aligned-publication: official installer present',
      b'curl -sSfL https://relatedb.ai/install.sh | bash' in body)

failed = [r for r in results if not r['pass']]
print(json.dumps({'base': BASE, 'total': len(results), 'passed': len(results) - len(failed),
                  'failed': failed}, indent=2))
sys.exit(1 if failed else 0)
