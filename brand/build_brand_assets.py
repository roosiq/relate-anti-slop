#!/usr/bin/env python3
"""Generate the dark brand assets from brand/brand.json.

Direction: shadcn/ui dark conventions + distorted flowing imagery.
All lettering stays editable SVG <text>. Raster flow plates are text-free.
No webfonts, no external requests. Re-run after changing brand.json to rename.
"""
from __future__ import annotations
import colorsys
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)
B = json.loads((ROOT / 'brand.json').read_text())

# --- shadcn/ui dark theme, expressed as the HSL triplets shadcn expects ---
SHADCN = {
    '--background': '240 10% 3.9%',
    '--foreground': '0 0% 98%',
    '--card': '240 10% 3.9%',
    '--card-foreground': '0 0% 98%',
    '--popover': '240 10% 3.9%',
    '--popover-foreground': '0 0% 98%',
    '--primary': '168 58% 42%',
    '--primary-foreground': '0 0% 98%',
    '--secondary': '240 3.7% 15.9%',
    '--secondary-foreground': '0 0% 98%',
    '--muted': '240 3.7% 15.9%',
    '--muted-foreground': '240 5% 64.9%',
    '--accent': '240 3.7% 15.9%',
    '--accent-foreground': '0 0% 98%',
    '--destructive': '0 62.8% 30.6%',
    '--destructive-foreground': '0 0% 98%',
    '--border': '240 3.7% 15.9%',
    '--input': '240 3.7% 15.9%',
    '--ring': '168 58% 42%',
    '--radius': '0.5rem',
}
BRAND_SEMANTIC = {
    '--signal': '168 58% 42%',        # verified / source-preserved
    '--signal-soft': '166 45% 68%',
    '--amber': '38 74% 32%',          # declared / hand-curated
    '--slate': '215 20% 28%',         # graph / provenance
    '--violet': '255 32% 54%',        # derived output
    '--red': '3 55% 41%',             # boundary / abstention
}


def hsl_hex(spec: str) -> str:
    h, s, l = spec.replace('%', '').split()
    r, g, b = colorsys.hls_to_rgb(float(h) / 360, float(l) / 100, float(s) / 100)
    return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))


BG = hsl_hex(SHADCN['--background'])
FG = hsl_hex(SHADCN['--foreground'])
CARD = hsl_hex(SHADCN['--card'])
MUTED = hsl_hex(SHADCN['--muted'])
MUTED_FG = hsl_hex(SHADCN['--muted-foreground'])
BORDER = hsl_hex(SHADCN['--border'])
PRIMARY = hsl_hex(SHADCN['--primary'])
SOFT = hsl_hex(BRAND_SEMANTIC['--signal-soft'])
AMBER = hsl_hex(BRAND_SEMANTIC['--amber'])
RED = hsl_hex(BRAND_SEMANTIC['--red'])
VIOLET = hsl_hex(BRAND_SEMANTIC['--violet'])

# Explicit installed families first: a bare generic stack let Chrome fall back
# to a serif face at large sizes. Production CSS still uses the system stack.
MONO = 'Liberation Mono, DejaVu Sans Mono, monospace'
SANS = 'Liberation Sans, DejaVu Sans, sans-serif'


def lum(hexc):
    c = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def text(x, y, s, size, fill, family=SANS, weight=700, anchor='start', spacing=None):
    sp = f' letter-spacing="{spacing}"' if spacing else ''
    return (f'<text x="{x}" y="{y}" font-family="{html.escape(family)}" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{sp}>{html.escape(s)}</text>')


def svg(w, h, body, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">\n{b}\n{body}\n</svg>\n')


def wordmark_body(x, y, size, anchor='middle'):
    """Editable SVG text. Brackets appear only if the token itself is bracketed.

    The owner's decided name is unbracketed; a bracketed token remains a valid
    alternative without changing code. This keeps the wordmark replaceable.
    """
    wm = B['wordmark']
    bracketed = wm.startswith('[') and wm.endswith(']')
    inner = wm[1:-1] if bracketed else wm
    lead = f'<tspan fill="{SOFT}">[</tspan>' if bracketed else ''
    tail = f'<tspan fill="{SOFT}">]</tspan>' if bracketed else ''
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" '
            f'font-weight="700" text-anchor="{anchor}" letter-spacing="-0.02em">'
            + lead + f'<tspan fill="{FG}">{html.escape(inner)}</tspan>' + tail
            + '</text>')


def render(name, body, w, h, preview_bg=None):
    """Render via headless Chrome (supports SVG filters and local <image>).

    preview_bg only affects the PNG preview: a transparent SVG with light
    lettering would otherwise render on a white page and wash out.
    """
    src = ASSETS / name
    src.write_text(body, encoding='utf-8')
    render_src = src
    if preview_bg:
        tmp = ASSETS / ('_preview_' + name)
        tmp.write_text(body.replace('>', f'><rect width="{w}" height="{h}" fill="{preview_bg}"/>', 1),
                       encoding='utf-8')
        render_src = tmp
    dst = ASSETS / (name[:-4] + '.png')
    cmd = ['google-chrome', '--headless', '--disable-gpu', '--no-sandbox',
           '--hide-scrollbars', f'--window-size={w},{h}',
           f'--screenshot={dst}', f'file://{render_src}']
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if p.returncode != 0 or not dst.exists():
        import cairosvg
        cairosvg.svg2png(bytestring=body.encode(), write_to=str(dst),
                         output_width=w, output_height=h, url=str(src))
    from PIL import Image
    im = Image.open(dst)
    if im.size != (w, h):
        im = im.resize((w, h))
        im.save(dst)
    if preview_bg:
        render_src.unlink(missing_ok=True)
    return name


# ---------- 1. wordmark (transparent, editable) ----------
render('wordmark.svg', svg(760, 180, wordmark_body(380, 112, 58)), 760, 180, preview_bg=BG)

# ---------- 2. lockup on dark: wordmark only, no geometric mark ----------
body = wordmark_body(36, 108, 46, anchor='start')
body += text(38, 146, B['tagline'], 18, MUTED_FG, weight=500, anchor='start')
render('lockup.svg', svg(1000, 200, body, bg=BG), 1000, 200)

# ---------- 3. OG card: text-free flow plate + editable lettering ----------
og = (f'<image href="flow-og.png" x="0" y="0" width="1200" height="630"/>'
      f'<rect x="0" y="0" width="1200" height="6" fill="{SOFT}"/>'
      # Dark scrim behind the lettering: the flow plate is text-free but busy.
      f'<rect x="0" y="196" width="760" height="434" rx="16" fill="{BG}" opacity="0.74"/>'
      + wordmark_body(72, 292, 74, anchor='start')
      + text(74, 358, B['tagline'], 30, SOFT, weight=500)
      + text(74, 458, 'Local prototype - offline, no account, no hosted service.', 22, FG, weight=400)
      + text(74, 496, 'Flags claims the copy cannot support. Never guesses who wrote it.', 22, FG, weight=400)
      + f'<rect x="72" y="540" width="660" height="1" fill="{BORDER}"/>'
      + text(74, 586, B['working_label'] + '  /  Relate by Neo4j Hackathon', 18, FG,
             family=MONO, weight=500))
render('og-card.svg', svg(1200, 630, og, bg=BG), 1200, 630)

# ---------- 5. design-system one-pager (dark) ----------
ds = [f'<rect width="1200" height="1020" fill="{BG}"/>']
ds.append(text(48, 56, B['name'] + ' - design system', 34, FG, weight=700))
ds.append(text(48, 84, 'shadcn dark / distorted flowing imagery / system fonts / no external requests',
               16, MUTED_FG, weight=500))
ds.append(f'<rect x="48" y="100" width="1104" height="1" fill="{BORDER}"/>')

ds.append(text(48, 136, 'TOKENS  -  shadcn HSL triplets, contrast vs #09090B', 14, SOFT,
               family=MONO, weight=700))
tokens = [('--background', '240 10% 3.9%'), ('--foreground', '0 0% 98%'),
          ('--primary', '168 58% 42%'), ('--secondary', '240 3.7% 15.9%'),
          ('--muted', '240 3.7% 15.9%'), ('--muted-foreground', '240 5% 64.9%'),
          ('--border', '240 3.7% 15.9%'), ('--destructive', '0 62.8% 30.6%')]
for i, (k, v) in enumerate(tokens):
    y = 156 + i * 34
    c = hsl_hex(v)
    ds.append(f'<rect x="48" y="{y-16}" width="26" height="22" rx="4" fill="{c}" stroke="{BORDER}"/>')
    ds.append(text(88, y, k, 15, FG, family=MONO, weight=700))
    ds.append(text(400, y, v, 14, MUTED_FG, family=MONO, weight=500))
    ds.append(text(620, y, f'{c}  {contrast(c, BG):.2f}:1', 14, SOFT, family=MONO, weight=500))

ds.append(text(48, 460, 'TYPE  -  system-ui / ui-monospace, no webfonts', 14, SOFT,
               family=MONO, weight=700))
for i, (size, sample) in enumerate([(56, 'Aa'), (40, 'Aa'), (28, 'Aa'),
                                     (20, 'Point at the claim.'),
                                     (16, 'Point at the claim. Ask for the evidence.'),
                                     (14, 'A claim without a source is an open question.'),
                                     (12, 'SPAN / KIND / RULE / STATUS')]):
    y = 496 + i * 42
    ds.append(text(48, y, f'{size}px', 12, MUTED_FG, family=MONO, weight=500))
    ds.append(text(130, y, sample, size, FG, family=SANS if size >= 16 else MONO, weight=700))

ds.append(text(48, 810, 'COMPONENTS  +  FLOW PLATE', 14, SOFT, family=MONO, weight=700))
# shadcn-style card
ds.append(f'<rect x="48" y="828" width="330" height="72" rx="8" fill="{CARD}" stroke="{BORDER}"/>')
ds.append(text(64, 854, 'leverage', 16, FG, family=MONO, weight=700))
ds.append(text(64, 878, 'inflation / What does it actually do?', 13, MUTED_FG, weight=500))
# badges
ds.append(f'<rect x="396" y="828" width="176" height="34" rx="17" fill="{PRIMARY}" opacity="0.18"/>')
ds.append(text(484, 851, 'needs evidence', 13, SOFT, family=MONO, weight=700, anchor='middle'))
ds.append(f'<rect x="588" y="828" width="130" height="34" rx="17" fill="{RED}" opacity="0.22"/>')
ds.append(text(653, 851, 'ABSTAIN', 13, '#EFA9A2', family=MONO, weight=700, anchor='middle'))
ds.append(f'<rect x="734" y="828" width="150" height="34" rx="8" fill="{FG}"/>')
ds.append(text(809, 851, 'Run the check', 13, BG, weight=600, anchor='middle'))
# flow plate sample (local reference, text-free)
ds.append(f'<image href="flow-swatch.png" x="900" y="820" width="252" height="88" '
          f'preserveAspectRatio="xMidYMid slice"/>')
ds.append(f'<rect x="900" y="820" width="252" height="88" rx="8" fill="none" stroke="{BORDER}"/>')

ds.append(f'<rect x="48" y="930" width="1104" height="1" fill="{BORDER}"/>')
ds.append(text(48, 960, 'SPACING 4/8/12/16/24/32/48/64/96   RADIUS 0.5rem (shadcn)   FOCUS 2px ring   MOTION 120ms, reduced-motion honoured',
               13, MUTED_FG, family=MONO, weight=500))
ds.append(text(48, 988, 'Lettering is editable SVG text. Flow plates are text-free rasters. PNGs below are previews.',
               13, MUTED_FG, weight=500))
render('design-system.svg', svg(1200, 1020, '\n'.join(ds)), 1200, 1020)

# ---------- 6. tokens.css (shadcn-compatible) ----------
css = '''/* Brand theme - shadcn/ui dark conventions.
 * Generated from brand/brand.json by build_brand_assets.py.
 * HSL triplets are what shadcn components consume. No webfonts, no external URLs.
 */
@layer base {
  :root {
'''
for k, v in SHADCN.items():
    if k != '--radius':
        css += f'    {k}: {v};\n'
for k, v in BRAND_SEMANTIC.items():
    css += f'    {k}: {v};\n'
css += f'''    --radius: {SHADCN['--radius']};
    --font-sans: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }}
}}

/* Dark is the brand. There is no light theme. */
body {{
  background: hsl(var(--background));
  color: hsl(var(--foreground));
  font-family: var(--font-sans);
}}

/* Distorted flowing imagery: text-free plate behind editable HTML lettering. */
.cn-flow {{
  background-image: url("assets/flow-hero.webp");
  background-size: cover;
  background-position: center;
}}
.cn-flow::after {{
  content: "";
  position: absolute; inset: 0;
  background: linear-gradient(90deg, hsl(var(--background) / 0.92) 0%, hsl(var(--background) / 0.35) 62%, transparent 100%);
  pointer-events: none;
}}

/* First-screenful truth strip. Inject from a runtime flag so publishing
 * changes configuration, not page copy. */
.cn-truth-strip {{
  border: 1px solid hsl(var(--border));
  background: hsl(var(--secondary));
  color: hsl(var(--muted-foreground));
  border-radius: var(--radius);
  padding: 12px 16px;
  font-size: 14px;
}}
.cn-claim-card {{
  background: hsl(var(--card));
  border: 1px solid hsl(var(--border));
  border-radius: var(--radius);
  padding: 16px;
}}
.cn-claim-span {{ font-family: var(--font-mono); color: hsl(var(--foreground)); }}
.cn-verdict {{ color: hsl(var(--primary)); }}
.cn-abstain {{ color: hsl(var(--destructive)); }}
:focus-visible {{ outline: 2px solid hsl(var(--ring)); outline-offset: 2px; }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation-duration: 0ms !important; }} }}
'''
(ROOT / 'tokens.css').write_text(css, encoding='utf-8')

# ---------- 7. verification ----------
external = []
for p in sorted(ASSETS.glob('*.svg')):
    t = p.read_text()
    # xmlns is a namespace, not a request. Local relative hrefs are fine.
    for m in re.finditer(r'(?:xlink:href|href)\s*=\s*["\']https?://|url\(\s*["\']?https?://|@import', t):
        external.append((p.name, m.group(0)[:60]))
print('external requests in SVG assets:', external or 'NONE')
print('contrast vs background (text tokens):')
for k in ['--foreground', '--primary', '--muted-foreground']:
    c = hsl_hex(SHADCN[k])
    print(f'  {k:20s} {c}  {contrast(c, BG):.2f}:1')
# --destructive is a BACKGROUND token; its foreground is a separate token.
print('  --destructive-foreground on --destructive:',
      f'{contrast(hsl_hex(SHADCN["--destructive-foreground"]), hsl_hex(SHADCN["--destructive"])):.2f}:1')
print('name:', B['name'], '| status:', B['status'])
