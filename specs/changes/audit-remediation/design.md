# Design — audit remediation

## C1 self-contained bundle

Add `vendor/` containing: `pipeline.py`, `fixtures.json`, `wiki-pages.json`
(24 wiki filenames), `sources.py` + `_hermes_home.py`, `diagram_primitives.py`,
and `published-pages/` (22 real lab `index.html` files). All shipped Python
resolves these via `ROOT / 'vendor'` where `ROOT = Path(__file__).resolve().parent`.

- `build.py`: `READER_BURDEN = ROOT/'vendor'`; wiki pages read from
  `vendor/wiki-pages.json` instead of globbing an external dir.
- `diagnose.py`, `test_diagnose.py`: `sys.path.insert(0, str(ROOT/'vendor'))`.
- `test_published_copy.py`: `SOURCES_PY = ROOT/'vendor'/'sources.py'`; PC3 globs
  `vendor/published-pages/*/index.html`; `tempfile.mkdtemp` uses the default
  temp dir, not `/orig-host/.hermes/cache/scratch`.
- `test_graph_runtime.py`: same temp-dir change.
- `diagram_bundle.py`, `diagram_workflow.py`: import primitives from `vendor/`.
- `build_published_evidence.py`: `--roots` defaults to `vendor/published-pages`;
  shipped `published-pages-evidence.json` remains a frozen snapshot of a wider
  local scan (documented in `vendor/README.md`).
- `SUBMISSION.md` demo #4 points at the vendored page.
- README gains a Prerequisites section (Relate v1.5.0, Python 3, how to get the
  binary) and the project gains a LICENSE.

Verification: extract the zip to scratch, assert `build.rb.__file__` resolves
inside the extracted tree, and run build + CLI there. A static check asserts no
`/orig-host/` runtime path remains in shipped Python.

## I1 abstention integrity

For `status='ABSTAIN'` `AuditFinding` rows, omit `value` entirely (Relate skips
absent properties) and set `abstains: true`. Add
`queries/26-abstention-integrity.cypher` returning abstention findings with
their `value`, and a `verify.py` assertion that none is numeric. This closes the
gap where `verify.py` checked only JSON files.

## I2 unsupported figures

Extend `CLAIM_PATTERNS['unsupported']` with claim-shaped numeric patterns
(verb + percent, percent + improvement noun, `Nx` multipliers) while leaving
report-shaped statistics (`40% reported`, `1,150 desk workers`, `$186`) alone.
Add `test_claim_figures.py` with a RED gate, plus a disclosed probe set in
`claim-coverage.json` so the coverage claim is measurable rather than implied.
Soften the product description to say coverage is partial and hand-curated.

## Invariants preserved

Idempotent rebuild, self-contained `UNWIND` statements, read-only runtime,
bundle equivalence, negative control, abstention gates, no raw text.
