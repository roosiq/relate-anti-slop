# Acceptance — exact commands and expected output

All commands run from `/home/ryan/relate-anti-slop`.

| AC | Command | Expected |
|----|---------|----------|
| AC1 | `relate -d ./store --json < queries/17-value-created-coverage.cypher` | `n_methods = 0`, >=1 abstention reason, verdict `ABSTAIN` |
| AC2 | `relate -d ./store --json < queries/18-ambiguity-coverage.cypher` | exactly `M16`, limits include `L20` and `L21`, `part_of = C3` |
| AC3 | `python3 diagnose.py --text "Several things need to be handled soon."` | 3 ambiguity findings, 0 slop findings |
| AC4 | same + `--intent "..."` + `--answers ...` | `## Not assessed` present; no numeric value score |
| AC5 | same without `--answers` | `<unstated>` owner remains a question; no invented names/dates |
| AC6 | `python3 test_diagnose.py` | `introduced_tokens == set()`, sentence count equal, no new numerals |
| AC7 | `python3 diagnose.py --text ... --intent "..."` | `## Intent check` present, still abstains |
| AC8 | `python3 test_diagnose.py` | 10/10 byte-identical outputs; no files created |
| AC9 | `python3 test_diagnose.py` | clear control yields 0 ambiguity findings, abstention still present |
| AC10 | full battery | `verify.py` all pass; `test_repeat.py` 10/10; 18/18 queries |
| AC11 | `git status` in `/home/ryan/antemuse`, `/home/ryan/reader-burden` | unchanged from baseline |

Baseline (measured before this change): store 372 nodes / 397 relationships,
16/16 queries, 16/16 checks, 10/10 repeatability, 22 executed findings,
6 marketed-vs-measured mismatches, C4 negative control passes.

No command in this file deploys, publishes, pushes, merges or submits anything.

## Final measured results (2026-12-03, re-run after implementation)

| AC | Measured |
|----|----------|
| AC1 | `17` returns 1 row: `n_methods=0`, `verdict=ABSTAIN`, 1 abstention reason containing `untested` and `null`. `C7` also appears in `04-unmeasured-constructs`. |
| AC2 | `18` returns 1 row: `M16`, limits `L20`/`L21`, `part_of=['C3']`. |
| AC3 | 3 ranked findings (owner/quantity hard gaps, deadline vague); 0 slop-axis findings. |
| AC4 | `## Not assessed` + `ABSTAIN` in every mode; no numeric value score. |
| AC5 | `<unstated>` owner remains a question; no invented names/dates. |
| AC6 | `introduced_tokens=[]`, sentence count unchanged, `new_numerals=[]`, `faithful=True`. |
| AC7 | `## Intent check` present; still abstains; no score. |
| AC8 | 10/10 byte-identical; no files created. |
| AC9 | clear control: 0 findings, `No ambiguity findings`, abstention present. |
| AC10 | py_compile OK; `test_diagnose.py` 8/8; 18/18 queries; `verify.py` 25/25 (3 added by the accuracy-and-value audit); `test_repeat.py` 10/10 on graph/info/parquet/results; bundle match True; negative control True. |
| AC11 | `/home/ryan/antemuse` and `/home/ryan/reader-burden` working trees unchanged. |

**Post-implementation accuracy-and-value audit** (owner request: "Test the
accuracy and value of what we're making here. Not just the code validity"):
`accuracy-and-value-audit.md` / `.json`. Accuracy vs resolved outcomes is
`null` / `untested` (no human-resolved corpus exists locally). Measured:
detector balanced accuracy 0.512 vs trivial baselines 0.661 / 0.554;
finding-level precision 0.474 (agent-adjudicated); value = 9× fewer false
alarms than a generic checklist on clean drafts; STAND-IN recall 8/9 on
self-authored slots. Three `verify.py` assertions now guard the abstention.

TDD red gate: the first `test_diagnose.py` run failed with
`ModuleNotFoundError: No module named 'diagnose'`. Store grew 372/397 →
378/406; the `value_created_correlation: null` record was not replaced with a
number.
