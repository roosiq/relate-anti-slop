# Vendored inputs

These files make `relate-anti-slop.zip` self-contained. Everything here is
resolved relative to the project root; no runtime path points outside the
bundle.

| Path | Origin | Used by |
|---|---|---|
| `pipeline.py`, `fixtures.json` | `/orig-host/relate-reader-burden` | `build.py`, `diagnose.py`, `test_diagnose.py` |
| `wiki-pages.json` | 24 filenames from `/orig-host/slop-wiki/wiki` | `build.py` (WikiPage nodes) |
| `published-pages/*/index.html` | 22 real LLM-generated lab pages from `/orig-host/antemuse/public/lab` | `test_published_copy.py` PC3, `SUBMISSION.md` demo, `build_published_evidence.py` |
| `sources.py`, `_hermes_home.py` | grounded-citations skill scripts | `test_published_copy.py` PC7 citation verification |
| `diagram_primitives.py` | technical-diagram-delivery skill | `diagram_bundle.py`, `diagram_workflow.py` |

**Provenance note.** `published-pages-evidence.json` and the
`PublishedPage`/`ClaimFinding` nodes in `methods.json` are a **frozen snapshot**
of a wider read-only scan (185 pages across several local project trees) taken
on 2026-12-03. Their `path` fields record original provenance and will not
resolve on a clean machine. The 22 vendored pages are the subset used by the
tests and the demo. `build_published_evidence.py` now defaults to the vendored
pages; regenerating it produces a narrower evidence file, which is expected.

No raw page text is stored in the graph — only SHA-256 hashes, slugs and
detected claim terms. Copies here ship solely so a judge can reproduce the
published-copy lane offline.
