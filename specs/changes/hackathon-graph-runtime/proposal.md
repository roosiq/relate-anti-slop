---
change-id: hackathon-graph-runtime
status: approved-for-implementation
authorization: "We need to update this to make it relevant for the hackathon" (owner, 2026-12-03)
date: 2026-12-03
extends: specs/changes/user-facing-entry-point
target: /orig-host/relate-anti-slop
---

# Make Relate load-bearing at runtime

## The problem

The Devpost "Relate by Neo4j Hackathon" weights **Relate and connected context
at 30 of 100 points**. The current user-facing loop (`diagnose.py`) bypasses the
graph entirely: I proved byte-identical output with no store present. The graph
is a queryable catalogue, not a runtime dependency. That is the single biggest
relevance gap.

## Goal

Make connected data do real work at the moment a developer unslops a draft:

1. Move the ranked-fix guidance text **into the persistent Relate store** as
   `GuidanceRule` nodes (`kind`, `rank`, `fix`, `why`, `good_answer`), joined by
   `(:Method M16)-[:USES_GUIDANCE]->(:GuidanceRule)-[:APPLIES_TO]->(:Construct C8 ambiguity)`.
2. `diagnose.py` queries `anti-slop.rl` (the single-file bundle judges can
   inspect) **at runtime** via Cypher for the guidance rules, the connected
   method/limit/evidence path, and the `value_created` abstention. The
   `## Improvements (ranked)` section is built from graph rows, not a hardcoded
   Python dict.
3. Emit a `## Graph context` section showing the actual traversal.
4. **Fail closed**: a missing store produces an explicit error, not a silent
   fallback. No graph, no guidance.
5. `HACKATHON.md` mapping the project to the Devpost criteria and requirements,
   stating honestly what is done and what is not (no public repo, no push, no
   submission, no deploy).

## Non-goals

- No writes to the store at runtime (read-only queries only; verified).
- No model, no network, no new corpus, no training.
- No change to the 26 examples, the wiki, or the audit numbers. `value_created`
  stays `null` / `untested`; accuracy vs resolved outcomes stays `null`.
- No public GitHub repo, push, merge, deploy, publish, or Devpost submission —
  those require explicit authorization.
- No browser acceptance: no web UI is introduced.

## Acceptance criteria

| ID | Criterion |
|----|-----------|
| HG1 | Store has 5 `GuidanceRule` nodes with `USES_GUIDANCE` from M16 and `APPLIES_TO` C8; `19-runtime-guidance.cypher` returns 5 ranked rows. |
| HG2 | `20-runtime-context.cypher` returns the connected path `Construct <- MEASURES - Method - LIMITED_BY/EVIDENCED_BY`. |
| HG3 | `diagnose.py` output contains `## Graph context` naming the bundle, the traversal, and `ABSTAIN` for value_created. |
| HG4 | Ranked fixes in the output come from the store: modifying a `GuidanceRule` in the graph changes the CLI output without touching Python. |
| HG5 | Missing store → explicit error, nonzero exit, no silent fallback. |
| HG6 | `GUIDANCE` in Python is retained only as a checked-in test oracle; `verify.py` asserts graph rows equal it. |
| HG7 | Full battery green; no repo modified; nothing deployed. |

## Verification commands

```
python3 test_graph_runtime.py        # RED first, then GREEN
python3 build.py && python3 run.py && python3 verify.py && python3 test_repeat.py
relate -d ./anti-slop.rl --json < queries/19-runtime-guidance.cypher
python3 diagnose.py --text "Several things need to be handled soon." | grep -A20 "Graph context"
python3 diagnose.py --text "x" --graph /nonexistent/path.rl   # must fail
```

## Must not change

- `/orig-host/antemuse/**`, `/orig-host/reader-burden/**`, the 24 wiki pages,
  `fixtures.json`, `sources.json`, the ledger.
- The existing 18 query results, 22 executed findings, 6 conflation rows,
  `value_created_correlation: null`, `accuracy_vs_resolved_outcomes: null`.
- No deploy, publish, push, merge or submission.
