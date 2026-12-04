#!/usr/bin/env python3
"""Generate text-free distorted flowing imagery for the brand.

Deterministic, offline, no model and no external requests. A smooth vertical
ribbon gradient is displaced by layered value noise + sinusoidal flow, so the
bands bend, fold and smear instead of sitting flat.

Raster plates are TEXT-FREE on purpose: production lettering stays editable
SVG text or real HTML (see brand/build_brand_assets.py and WEBSITE-BRIEF.md).
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent / 'assets'
OUT.mkdir(exist_ok=True)

# Dark shadcn-zinc ground + the semantic accents. Deep teal -> mint -> violet
# -> amber -> back to near-black.
STOPS = [
    (0.00, (9, 9, 11)),       # #09090B  shadcn dark background
    (0.16, (11, 59, 52)),     # deep teal
    (0.32, (31, 110, 96)),    # signal
    (0.47, (143, 208, 194)),  # mint highlight
    (0.61, (91, 75, 158)),    # violet
    (0.76, (138, 93, 18)),    # amber
    (0.90, (20, 30, 34)),     # slate shadow
    (1.00, (9, 9, 11)),
]


def palette_lut(n=2048):
    xs = np.array([s[0] for s in STOPS])
    cols = np.array([s[1] for s in STOPS], dtype=np.float32)
    t = np.linspace(0, 1, n)
    out = np.stack([np.interp(t, xs, cols[:, i]) for i in range(3)], axis=1)
    return out.astype(np.float32)


LUT = palette_lut()


def value_noise(h, w, seed, scale):
    rng = np.random.default_rng(seed)
    sh, sw = max(2, h // scale), max(2, w // scale)
    small = rng.random((sh, sw)).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0


def remap_bilinear(img, mapx, mapy):
    h, w = img.shape[:2]
    x0 = np.clip(np.floor(mapx).astype(np.int32), 0, w - 1)
    y0 = np.clip(np.floor(mapy).astype(np.int32), 0, h - 1)
    x1 = np.clip(x0 + 1, 0, w - 1)
    y1 = np.clip(y0 + 1, 0, h - 1)
    wx = (mapx - x0)[..., None]
    wy = (mapy - y0)[..., None]
    a = img[y0, x0] * (1 - wx) + img[y1, x0] * wx
    b = img[y0, x1] * (1 - wx) + img[y1, x1] * wx
    return a * (1 - wy) + b * wy


def render(w, h, seed, strength=1.0, contrast=1.0, out='flow-hero.png'):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = xx / w, yy / h
    n1 = value_noise(h, w, seed, 14)
    n2 = value_noise(h, w, seed + 11, 7)
    n3 = value_noise(h, w, seed + 29, 30)

    # A smooth ribbon field, then a displacement field that bends and folds it.
    ribbon = (ny
              + 0.16 * np.sin(2.4 * np.pi * nx + 1.8 * np.pi * ny + 3.2 * n1)
              + 0.09 * np.sin(5.1 * np.pi * nx - 2.2 * np.pi * ny + 4.0 * n2)
              + 0.10 * (n3 - 0.5))
    ribbon = np.clip((ribbon - ribbon.min()) / (ribbon.max() - ribbon.min()), 0, 1)

    disp_x = strength * (95 * (n1 - 0.5) + 42 * np.sin(5.0 * ny + 3.4 * n2))
    disp_y = strength * (80 * (n2 - 0.5) + 55 * np.cos(4.2 * nx + 2.6 * n1))
    mapx = np.clip(xx + disp_x, 0, w - 1)
    mapy = np.clip(yy + disp_y, 0, h - 1)

    # Base colour from the ribbon field, then warp it with the displacement.
    idx = np.clip((ribbon * (len(LUT) - 1)).astype(np.int32), 0, len(LUT) - 1)
    base = LUT[idx]
    warped = remap_bilinear(base, mapx, mapy)

    # Soft glow: screen the blurred highlight back over the sharp version.
    sharp = Image.fromarray(np.clip(warped, 0, 255).astype(np.uint8))
    glow = sharp.filter(ImageFilter.GaussianBlur(radius=max(6, w // 90)))
    g = np.asarray(glow).astype(np.float32)
    merged = 255.0 - (255.0 - warped) * (255.0 - g * 0.42) / 255.0

    # Vignette keeps text legible when lettering is layered on top.
    cx, cy = 0.5 * w, 0.5 * h
    r = np.sqrt(((xx - cx) / w) ** 2 + ((yy - cy) / h) ** 2)
    vig = np.clip(1.0 - 0.55 * (r / 0.72) ** 2, 0.35, 1.0)[..., None]
    merged = merged * vig

    # Contrast control: low-contrast plates sit behind text.
    merged = (merged - 128) * contrast + 128
    # Dark ground + left scrim: lettering sits on the left, imagery shows right.
    # This is what makes the plate usable as a website background rather than a
    # standalone artwork.
    merged = np.clip(merged, 0, 255)
    keep = 0.26 + 0.74 * np.clip(nx / 0.62, 0, 1)
    merged = merged * keep[..., None] * 0.86
    # Fine grain, deterministic (low amplitude keeps PNG size sane).
    rng = np.random.default_rng(seed + 777)
    grain = rng.normal(0, 0.7, (h, w, 1)).astype(np.float32)
    arr = np.clip(merged + grain, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    im.save(OUT / out, optimize=True)
    # WebP mirror for the web: same pixels, far smaller transfer.
    if out.endswith('.png'):
        im.save(OUT / (out[:-4] + '.webp'), 'WEBP', quality=88, method=5)
    return out


def filtered_svg():
    """Editable/vector web version: gradient ribbons through feTurbulence +
    feDisplacementMap. Browsers render the distortion natively; no raster needed.
    """
    stops = ''.join(
        f'<stop offset="{o*100:.0f}%" stop-color="#{r:02x}{g:02x}{b:02x}"/>'
        for o, (r, g, b) in STOPS)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">
  <defs>
    <linearGradient id="ribbons" x1="0" y1="0" x2="0.25" y2="1">
      {stops}
      <stop offset="0%" stop-color="#09090b"/>
    </linearGradient>
    <filter id="distort" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.0035 0.011" numOctaves="4" seed="17" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="190" xChannelSelector="R" yChannelSelector="G"/>
      <feGaussianBlur stdDeviation="7"/>
    </filter>
    <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="9"/>
      <feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="linear" slope="0.05"/></feComponentTransfer></filter>
  </defs>
  <rect width="1600" height="900" fill="#09090b"/>
  <g filter="url(#distort)">
    <rect x="-200" y="-200" width="2000" height="1300" fill="url(#ribbons)"/>
    <ellipse cx="1180" cy="220" rx="520" ry="190" fill="#8fd0c2" opacity="0.20"/>
    <ellipse cx="330" cy="760" rx="470" ry="170" fill="#5b4b9e" opacity="0.24"/>
  </g>
  <rect width="1600" height="900" filter="url(#grain)" opacity="0.5"/>
  <rect width="1600" height="900" fill="url(#vignette)"/>
  <defs><radialGradient id="vignette"><stop offset="55%" stop-color="#09090b" stop-opacity="0"/>
    <stop offset="100%" stop-color="#09090b" stop-opacity="0.72"/></radialGradient></defs>
</svg>
'''


def main():
    (OUT / 'flow.svg').write_text(filtered_svg(), encoding='utf-8')
    plates = [
        (1600, 900, 17, 1.0, 1.0, 'flow-hero.png'),
        (1200, 630, 41, 1.0, 1.0, 'flow-og.png'),
        (1200, 980, 83, 0.85, 0.42, 'flow-texture.png'),
        (600, 400, 127, 1.1, 1.0, 'flow-swatch.png'),
    ]
    for w, h, s, st, c, name in plates:
        print('  wrote', render(w, h, s, st, c, name))


if __name__ == '__main__':
    main()
