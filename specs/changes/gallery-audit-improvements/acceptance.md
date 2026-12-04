# Acceptance — gallery-audit submission improvements (2026-12-04)

## What changed

Documentation and handoff surfaces only. No CLI output, detector regex,
guidance rule, accuracy claim, site copy, deployment or Devpost submission
changed. The 188 gallery submissions were not re-scored; their corpus and
report are untouched.

| Finding from the audit | Fix | Postcondition |
|---|---|---|
| Documentation is the field's weakest criterion (7.2/15) | README Quick start above Prerequisites | `## Quick start` precedes `## Prerequisites` |
| Install path did not match the official one | `curl -sSfL https://relatedb.ai/install.sh \| bash`, PATH line, `relate --version`, `relate skill install`, `relate agent-context` | all present in README |
| Devpost README template items missing | `## Setup and run` with Mode / Why / What / Where, plus `## Where the data lives` | four markers inside the section |
| Top entries gave judges copy-pasteable verification | `## Verify it yourself` with clean-clone commands | section present |
| Top entries proved the graph was load-bearing | `DR039` ablation with before/after evidence and `test_graph_resident_rules.py` | `relate clone` + ablation commands present |
| "Load-bearing" claim contradicted the value audit | README now scopes it to the 125 rule nodes and calls the rest a queryable catalogue | both statements in one section |
| Only one judging criterion named | all five with point values | five names present |
| Published repo still described as absent | repo URL and topics recorded; Devpost gate stays open | stale claims gone |
| Stale counts | 29 → 32 queries; DEMO.md transcript annotated with current counts | no "29 named queries" in handoff docs |
| Portable contract hard-coded a host path | `UNSLOP.md` uses `<checkout>` | clean-room gate green |
| `relate skill install` / `AGENTS.md` missing | `AGENTS.md` with the official `## relate` block | all markers present |
| Internal scorecard/levers stale | status notes added, historical reasoning preserved | notes present |

## Verification (measured)

| Gate | Result |
|---|---|
| `test_submission_readiness.py` before | **16/16 fail** (RED), each for the missing feature |
| `test_submission_readiness.py` after | **16/16 OK** |
| `test_clean_room.py` | OK — the RED suite itself initially violated it with a literal host path; fixed with a dynamic home path |
| All TDD suites | **23 / 23 pass** |
| `verify.py` | **65 / 65 pass** |
| `test_repeat.py` | **10/10** on graph/info/parquet/results, bundle True |
| `python3 build.py` | succeeds; document family grew with the new spec records |
| `python3 run.py` | all named queries OK |
| Stale document hashes | 0 after the final settle |
| Figures | re-rendered from the current manifest |
| Bundle | `make_zip.py` refreshed |
| Published repo | updated; fresh clone builds and verifies green |

Exact node, query and document counts are read from `manifest.json` and
`results/_run_summary.json`, never hardcoded here.

## Honest boundaries

- Accuracy and value created remain `null / untested`; no human-resolved
  validation corpus exists.
- No Devpost submission was made. That is the remaining hard eligibility gate
  and requires explicit owner authorization.
- No site copy changed and no deployment occurred; the Workers preview is
  untouched.
- The gallery scores are inferred from submission text only and are not
  comparable to this project's full-repo self-assessment.
- No raw draft or published-page text in nodes; hash-only stays. No wall-clock
  timestamps; runtime store read-only.
