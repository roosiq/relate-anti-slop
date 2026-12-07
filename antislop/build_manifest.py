#!/usr/bin/env python3
"""Regenerate MANIFEST.json for the antislop package (source-pull install).

The installer in from-source mode fetches this file first, then downloads each
listed file and verifies its SHA-256. Run this after changing any bundled file.
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP_SUFFIX = {'.pyc', '.pyo'}
SKIP_NAMES = {'__pycache__', 'install.py', 'README.md', 'MANIFEST.json',
              'SOURCE.json', 'AGENT.md', 'build_manifest.py', '.DS_Store'}

files = {}
for p in sorted(HERE.rglob('*')):
    if not p.is_file() or p.suffix in SKIP_SUFFIX:
        continue
    if any(part in SKIP_NAMES for part in p.parts) or p.name in SKIP_NAMES:
        continue
    rel = p.relative_to(HERE).as_posix()
    files[rel] = hashlib.sha256(p.read_bytes()).hexdigest()

(HERE / 'MANIFEST.json').write_text(json.dumps({
    'version': 1,
    'source_repo': 'https://github.com/roosiq/relate-anti-slop',
    'note': 'SHA-256 per file; the installer refuses any mismatch.',
    'files': files,
}, indent=1, sort_keys=True) + '\n')
print(f'wrote MANIFEST.json with {len(files)} files')
