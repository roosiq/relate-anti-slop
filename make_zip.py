#!/usr/bin/env python3
"""Rebuild relate-anti-slop.zip with a guard against self-inclusion.

The output archive must never be one of its own inputs: a previous unbounded
walk read the growing zip while writing it and produced a 20 GB file.
"""
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'relate-anti-slop.zip'
# brag-output/ is a skill trial artifact (600 PNG frames ~23 MB), not part of
# the hackathon submission bundle. It stays on disk at the project root.
SKIP_DIRS = {'repeats', '__pycache__', '.git', 'brag-output', 'brag-output-full'}
SKIP_FILES = {OUT.name}

files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
    for fn in sorted(filenames):
        if fn in SKIP_FILES:
            continue
        p = Path(dirpath) / fn
        if p.is_file() and not p.is_symlink():
            files.append(p)

assert not any(f == OUT for f in files), 'refusing to include the output archive in itself'
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in files:
        z.write(p, f'relate-anti-slop/{p.relative_to(ROOT)}')

with zipfile.ZipFile(OUT) as z:
    names = z.namelist()
print('zip', OUT.stat().st_size, 'bytes;', len(files), 'files')
print('includes workflow.png:', 'relate-anti-slop/assets/workflow.png' in names)
print('includes itself:', any(n.endswith('relate-anti-slop.zip') for n in names))
