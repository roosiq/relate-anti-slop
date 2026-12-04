# Design — v0.5 system-of-record layer

## Source of truth

`build.py::collect()` remains the only builder. A new `collect_sor(g)` reads
existing JSON/Markdown artifacts and appends node and edge families to the same
`graph.json`, so the build stays deterministic and offline. No new runtime
dependency and no new network calls.

## New node families

| Family | Source | Property policy |
|---|---|---|
| `Document` | relevant `.md` / `.json` reports | `path`, `kind`, `sha256`, `chars` — hash only |
| `Query` | `queries/*.cypher` + `results/_run_summary.json` | `stem`, `row_count`, `cypher_sha256` |
| `Audit` | `accuracy-and-value-audit.json`, `value-created-diagnostic.json` | `kind`, `result`, `verdict` (short), `adjudicator` |
| `AuditFinding` | `measurements` in both audits | `metric`, `value`, `status`, `note` |
| `Run` | 5 scenarios in `user-journey-transcript.md` | `scenario`, `draft_sha256`, `n_findings` |
| `RunFinding` | `## Ambiguity findings` lines | `kind`, `span`, `rule`, `status` |
| `RunAnswer` | `--answers` JSON in each scenario command | `kind`, `accepted` |
| `Revision` | `## Faithful revision` text | `text_sha256`, `substitutions` |
| `ImprovementCheck` | `## Improvement check` numbers | `before`, `after`, `net`, `verified`, `faithful` |

## New relationship families

- `Audit -HAS_FINDING-> AuditFinding`
- `Audit -ABSTAINS_ON-> Construct` (C7 value, C4 factual accuracy)
- `Audit -DOCUMENTED_IN-> Document`
- `Query -INTERROGATES-> Construct` / `Query -USES_METHOD-> Method` (ids parsed
  from the `.cypher` text; unmatched queries simply have no such edge)
- `Document -EVIDENCES-> Audit`
- `Run -HAS_FINDING-> RunFinding`
- `RunFinding -APPLIES_GUIDANCE-> GuidanceRule` (join on `kind` + ambiguity axis)
- `Run -ANSWERED_WITH-> RunAnswer`
- `RunAnswer -FILLS-> RunFinding` (same `run` + `kind`)
- `Run -REVISED_AS-> Revision`
- `Revision -CHECKED_BY-> ImprovementCheck`
- `Run -RECORDED_IN-> Document` (transcript)
- `Run -USES_METHOD-> Method (M16)`

## Deliberate exclusions, recorded as literal rows in query 25

Tooling (`build.py`, `run.py`, `diagnose.py`, `test_*.py`, `diagram_*.py`,
`make_zip.py`, `assets/*`), `graph.json` and `manifest.json`, and the raw text
of any draft or published page. Reasons: machinery is not anti-slop knowledge;
raw text is a privacy and retention hazard and would break hash-based
reproducibility.

## Invariants preserved

- `build()` still deletes `store/` before rebuild (idempotence).
- Every Cypher statement is self-contained `UNWIND ... CREATE` or
  `UNWIND ... MATCH ... CREATE` (Relate has no cross-statement variables).
- `run.py` and `diagnose.py` remain read-only.
- `accuracy_vs_resolved_outcomes` and `value_created_correlation` remain `null`.
