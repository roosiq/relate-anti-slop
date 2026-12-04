# Acceptance — published-copy lane + submission case

| AC | Command | Expected |
|----|---------|----------|
| PC1 | `queries/21-published-copy-guidance.cypher` | 5 ranked published-copy GuidanceRule rows |
| PC2/PC3 | `test_published_copy.py` | 5 kinds detected; hype pages flagged; quiet controls abstain |
| PC4 | `python3 diagnose.py --mode published --text "..."` | published sections + C9 graph path + ABSTAIN |
| PC5 | `test_published_copy.py` | clone-and-edit graph proof; no invented claims |
| PC6 | full battery | 5 TDD suites, all queries, verify, 10/10 repeatability |
| PC7 | `BRAND.md`, `BUSINESS-CASE.md`, `SUBMISSION.md`, `assets/mark.png` | exist; citations verify; PNG renders |

RED gate: `test_published_copy.py` written before C9/M17/claim_audit/Part B
artifacts exist; first run must fail on missing-artifact assertions, not
import or syntax errors.

## Final measured results (2026-12-03)

| AC | Measured |
|----|----------|
| PC1 | `C9 published_copy_claims`, `M17`, 5 `GuidanceRule` nodes with `axis='published_copy'`; `21` returns 5 ranked rows. |
| PC2 | `claim_audit()` deterministic, detects all 5 kinds with span/rule/status. |
| PC3 | Real hype pages flagged (4/4 antemuse public-lab pages with `leverage`/`synergy`/`game-changing`/`unlock`); quiet control produces no hype findings. A test truncation bug was found and fixed with a real RED, not loosened. |
| PC4 | `--mode published` emits `## Published-copy claims`, `## Published-copy fixes (ranked)`, `## Graph context` (C9/M17), `ABSTAIN`. |
| PC5 | Clone-and-edit a published `GuidanceRule` in the store changes CLI output with no Python edit; no invented claim/date/name in guidance. |
| PC6 | Existing four TDD suites remain green; default mode still emits `## Ambiguity findings`. |
| PC7 | `BRAND.md`, `BUSINESS-CASE.md` (8-source ledger, `sources.py verify` exit 0), `SUBMISSION.md`, `assets/mark.svg` + rendered 480×480 `mark.png` (11,374 bytes). |
| Battery | 8/8 + 7/7 + 7/7 + 7/7 + 8/8 TDD, 23/23 queries, 39/39 `verify.py` assertions, 10/10 repeatability. |

Graph grew 383/416 → **407 nodes / 458 relationships** (v0.4). Real published
pages are stored as 8 `PublishedPage` nodes and 7 `ClaimFinding` nodes with
file hashes and detected terms only — no raw page text. `end-to-end` was
removed from the vague-assertion lexicon after it produced a false positive on
descriptive prose; the lexicon change was verified against the real pages.

Accuracy against human-resolved outcomes remains `null` / `untested`; the
`value_created` correlation remains `null` / `untested`. Both records were
preserved. No repo was modified; nothing deployed, published, pushed or
submitted.

## Honest gaps

- The published-copy lexicons are hand-curated and validated only on local
  published pages; no human-resolved verdicts exist.
- No public product name was introduced; it is an open owner decision.
- No public repo, `relate` topic tag or Devpost submission — explicit
  authorization is still required.

No command deploys, publishes, pushes, merges or submits anything.
