# Acceptance

RED gate: `test_system_of_record.py` written before the v0.5 graph exists; the
first run must fail on missing-artifact assertions, not import errors.

Measured results (2026-12-03, Relate v1.5.0):

| AC | Measured |
|----|----------|
| AC1 | 9 new node families, all non-empty: `Document` 29, `Query` 25, `Audit` 2, `AuditFinding` 9, `Run` 5, `RunFinding` 13, `RunAnswer` 5, `Revision` 3, `ImprovementCheck` 5. All hash/number properties only. |
| AC2 | 14 new edge families (76 rows) present; 9 new distinct relationship types: `EVIDENCES`, `INTERROGATES`, `USES_METHOD`, `APPLIES_GUIDANCE`, `ANSWERED_WITH`, `FILLS`, `REVISED_AS`, `CHECKED_BY`, `RECORDED_IN`. |
| AC3 | Zero node properties contain a rendered section header or raw draft text (`SOR3`, `test_SOR3`). |
| AC4 | Query 24 returns **13** connected paths, each with guidance, construct, method, limits and a non-empty `source` (e.g. `R1/deadline -> G2 -> C8 <- M16 - [L21,L20] - [S225,S224]`). |
| AC5 | Query 25 returns **10** coverage lines (5 REPRESENTED, 4 EXCLUDED, 1 NOTE) with `n_docs 29, n_queries 25, n_audits 2, n_runs 5`. |
| AC6 | Abstention gates unchanged: `accuracy_vs_resolved_outcomes = null / untested`, `value_created_correlation = null / untested`. The `-1` sentinel in `AuditFinding.value` is explicitly labelled "NOT a measurement". |
| AC7 | Graph grew 407/458 → **503 nodes / 535 relationships** (`anti-slop-method-graph-v0.5`); 25/25 queries, 6 TDD suites, 10/10 repeatability, bundle equivalence, negative control. |
| AC8 | No live write to `anti-slop.rl` in a normal CLI run: bundle + parquet + WAL hashes and mtime unchanged across two real CLI invocations. |

RED gate: `test_system_of_record.py` first run `Ran 8 tests / FAILED (failures=6)` on
missing labels, missing queries and missing `graph.json` families — real
missing-artifact failures, not import or syntax errors. Final run 8/8 OK.

`graph.json` is byte-identical across two consecutive rebuilds. All doc edits
were completed before the final build because the documents are hashed into the
graph.

No command deploys, publishes, pushes, merges or submits anything.