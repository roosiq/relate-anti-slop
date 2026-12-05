# Acceptance — technical detail page (2026-12-05)

| Gate | Result |
|---|---|
| `test_technical_detail_page.py` RED | 18/19 fail for the right reasons |
| `test_technical_detail_page.py` GREEN | **19/19 OK** |
| `site/scripts/sync.py` | OK |
| `site/scripts/check.mjs` | OK |
| All TDD suites | **26 / 26** |
| `verify.py` | **65 / 65** |
| `test_repeat.py` | **10/10** |
| `python3 build.py` | **825 / 880**, 102 hashed docs; new Document node for the technical page |
| Stale document hashes | 0 after final settle |
| Live checks, custom domain | **51 / 51** |
| Live checks, workers.dev | **51 / 51** |
| `/technical`, `/technical/`, `/technical.html` | all HTTP 200 |
| Browser QA | desktop 1280x2200 and mobile 390x844 clean; meaning visible first on mobile |

Two defects were caught by gates rather than inspection: the page initially
contained "no signup" (tripped the prohibited-claim regex) and HTML-escaped
`->` inside the Cypher block (so the verbatim query did not match). A live check
also caught a redundant "Draft status" nav link reintroducing a retired banner
token; it was removed and the site redeployed.

Honest boundary preserved on the page: the graph is a queryable catalogue and
audit trail, not a detector; the detectors are deterministic expressions loaded
from it; no variable-length traversal computes the answer.
