#!/usr/bin/env python3
"""Regression guard for audit finding C1: the bundle must be self-contained.

The failing evidence was recorded in ADVERSARIAL-AUDIT.md (C1). This suite
keeps a clean extraction from silently regrowing host-only dependencies.
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'vendor'))


class CleanRoom(unittest.TestCase):

    def test_CR1_no_absolute_host_paths_in_shipped_python(self):
        offenders = []
        for p in sorted(ROOT.rglob('*.py')):
            if 'vendor' in p.relative_to(ROOT).parts or '__pycache__' in p.parts:
                continue
            for i, line in enumerate(p.read_text().splitlines(), 1):
                if re.search(r"""['"]/home/[A-Za-z0-9._-]+/""", line):
                    offenders.append(f'{p.relative_to(ROOT)}:{i}')
        self.assertEqual(offenders, [], f'host-only paths: {offenders}')

    def test_CR7_no_loopback_or_local_model_in_shipped_python(self):
        import re
        bad = re.compile(r'127\.0\.0\.1|localhost|Qwen4|CONSTRUCT_URL|ANTISLOP_LLM_URL|8094')
        offenders = []
        # Shipped runtime = repo-root modules + the installable skill package.
        # views/, brand/, site/, assets/ and research/ are local-only build,
        # demo and research tooling, not part of what a dev installs.
        shipped = list(ROOT.glob('*.py'))
        for pkg in ('antislop-package', 'antislop'):
            d = ROOT / pkg
            if d.is_dir():
                shipped += list(d.glob('*.py'))
        for p in sorted(shipped):
            if p.name.startswith('test_'):   # guards legitimately name the literals
                continue
            for i, line in enumerate(p.read_text().splitlines(), 1):
                if bad.search(line):
                    offenders.append(f'{p.relative_to(ROOT)}:{i}')
        self.assertEqual(offenders, [], f'local-only dependencies: {offenders}')

    def test_CR8_no_absolute_host_paths_in_data_or_docs(self):
        import re
        bad = re.compile(rb'/home/[A-Za-z0-9._-]+')
        offenders = []
        for p in sorted(ROOT.rglob('*')):
            rel = p.relative_to(ROOT).as_posix()
            if not p.is_file() or rel.startswith('.git/') or '__pycache__' in p.parts:
                continue
            if p.suffix in ('.pyc', '.parquet', '.png', '.jpg', '.woff', '.woff2'):
                continue
            if p.name.startswith('test_') or p.name in ('install.py', 'PORTABILITY-AUDIT.md'):
                continue  # detectors and the audit narrative legitimately name the shape
            if bad.search(p.read_bytes()):
                offenders.append(rel)
        self.assertEqual(offenders, [], f'host paths in shipped artifacts: {offenders}')

    def test_CR2_pipeline_resolves_inside_the_bundle(self):
        import build
        rb = getattr(build, 'rb')
        f = Path(str(rb.__file__)).resolve()
        self.assertTrue(str(f).startswith(str(ROOT)),
                        f'pipeline imported from outside the bundle: {f}')

    def test_CR3_diagnose_uses_vendored_pipeline(self):
        import diagnose  # noqa: F401
        mod = sys.modules.get('pipeline')
        assert mod is not None and mod.__file__ is not None
        f = Path(str(mod.__file__)).resolve()
        self.assertTrue(str(f).startswith(str(ROOT / 'vendor')), str(f))

    def test_CR4_all_vendored_inputs_present(self):
        v = ROOT / 'vendor'
        for name in ['pipeline.py', 'fixtures.json', 'wiki-pages.json',
                     'sources.py', '_hermes_home.py', 'diagram_primitives.py',
                     'README.md', 'published-pages']:
            self.assertTrue((v / name).exists(), f'vendored input missing: {name}')
        pages = list((v / 'published-pages').glob('*/index.html'))
        self.assertGreaterEqual(len(pages), 12, f'only {len(pages)} published pages vendored')
        self.assertEqual(len(json.loads((v / 'wiki-pages.json').read_text())['pages']), 24)

    def test_CR5_license_and_prerequisites_present(self):
        self.assertTrue((ROOT / 'LICENSE').is_file())
        self.assertIn('Prerequisites', (ROOT / 'README.md').read_text())
        self.assertIn('Relate v1.5.0', (ROOT / 'README.md').read_text())

    def test_CR6_no_numeric_abstention_in_graph(self):
        g = json.loads((ROOT / 'graph.json').read_text())
        for f in g['audit_findings']:
            if f['status'] == 'ABSTAIN':
                self.assertNotIn('value', f,
                                 f'{f["metric"]} carries a numeric value')
                self.assertTrue(f['abstains'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
