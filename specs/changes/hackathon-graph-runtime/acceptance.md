# Acceptance — hackathon graph runtime

| AC | Command | Expected |
|----|---------|----------|
| HG1 | `relate -d ./anti-slop.rl --json < queries/19-runtime-guidance.cypher` | 5 ranked GuidanceRule rows |
| HG2 | `queries/20-runtime-context.cypher` | C8 + M16 + limits + evidence |
| HG3 | `python3 diagnose.py --text "..."` | `## Graph context` with bundle, traversal, ABSTAIN |
| HG4 | `test_graph_runtime.py` | editing a graph GuidanceRule changes CLI output |
| HG5 | `python3 diagnose.py --graph /nonexistent/path.rl` | nonzero exit, explicit error |
| HG6 | `verify.py` | graph rows == Python GUIDANCE oracle |
| HG7 | full battery | all suites, all queries, verify, repeatability |

RED gate: `test_graph_runtime.py` written before GuidanceRule nodes, the new
queries and the runtime graph code exist; the first run must fail on
missing-artifact assertions, not import or syntax errors.

## Final measured results (2026-12-03)

| AC | Measured |
|----|----------|
| HG1 | 5 `GuidanceRule` nodes (G1–G5), `USES_GUIDANCE` from M16, `APPLIES_TO` C8; `19` returns 5 ranked rows. |
| HG2 | `20` returns `ambiguity` / `M16` with limits `['L21','L20']` and evidence `['S225','S224']`. |
| HG3 | CLI emits `## Graph context` with `anti-slop.rl`, the traversal, `GuidanceRule`, and `ABSTAIN`. |
| HG4 | Cloning the store and editing one `GuidanceRule.fix` changes CLI output with no Python edit; default store does not contain the marker. |
| HG5 | `--graph /nonexistent/...` exits 2 with an explicit store error; no silent fallback. |
| HG6 | Python `GUIDANCE` mirror matches all 5 graph rows exactly. |
| HG7 | Runtime queries are read-only (no new files). Full battery: 8/8 + 7/7 + 7/7 + 7/7 TDD, 20/20 queries, 34/34 `verify.py` assertions, 10/10 repeatability. |

Graph grew 378/406 → **383 nodes / 416 relationships** (graph_version v0.3).
`HACKATHON.md` documents the Devpost criteria mapping and the honest gaps: no
public repo, no `relate` topic tag, no submission, no deploy. The
`null` / `untested` accuracy and value-created records were not rewritten.

No repo was modified; nothing deployed, published, pushed or submitted.

No command deploys, publishes, pushes, merges or submits anything.
