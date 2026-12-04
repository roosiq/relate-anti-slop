# Acceptance — Relate integration layer (v0.8)

**All gates green, 2026-12-04.**

## RED gate
`test_relate_integration.py` first run: `Ran 10 tests / FAILED (failures=8)` —
all missing-family assertions (no `patterns`/`precedents`/`detectors`/
`deployments` in `graph.json`, no edge families, no `Pattern` label in the
store, no `Deployment`, no detector boundary, new artifacts unhashed, query 28
absent, manifest partition wrong). RI7 and RI10 were green guards. Final run
**10/10 OK**.

## Measured results

| AC | Result |
|----|--------|
| 1 | `Pattern` **93**, `Precedent` **3**, `Detector` **3**, `Deployment` **1** in `graph.json` and in the store (`MATCH (p:Pattern) RETURN count(p)` → 93). Graph grew **525 → 642 nodes**, **552 → 664 relationships**. |
| 2 | **16 new hashed `Document` nodes** (43 → 59): site copy, site status, content audit and evidence, worked example, pattern registry (.json/.md), Wikipedia research, skill audit, design note, two evidence runs, integration state. `site/` and `research/` are now inside `DOC_KINDS`. |
| 3 | `28-integration-overview.cypher` resolves the **Pattern → Construct → Precedent** path and returns **28 rows**. All **28/28** named queries pass. Four new edge families: `ON_AXIS`, `CITED_PRECEDENT`, `IMPLEMENTS`, `PUBLISHES`. |
| 4 | All 3 `Detector` nodes declare `graph_sourced=false`, `fix_graph_sourced=true`, `implementation='python-regex'`. No claim that detection runs inside Relate. |
| 5 | **11/11 TDD suites green (81 tests)**, **50/50 assertions** (5 new `INT` invariants), 10/10 repeatability, bundle equivalence, negative control, 0 stale document hashes, manifest node/edge sums match `relate info`, abstentions carry no numeric value. |
| 6 | Hash-only preserved: every `Pattern` stores `probe_sha256`/`example_sha256`; no raw probe, example, draft or rendered CLI text as a node property (`INT2`, `SOR3`). |

## Honesty boundary
Detection rules remain Python regex; the graph records that boundary explicitly
rather than pretending Relate executes them. The `Deployment` node records
`is_hosted_service=false`, `draft_mode=true`, `public_repo=false`,
`devpost_submission=false`, `name='anti-slop'`, `name_status='decided'`
(owner decision 2026-12-04). No MCP server,
`relate serve`, embedded API, custom domain, route, DNS change, commit or push.
The deployed site bytes did not change.

## Deployment
Unchanged: `https://citation-needed.r-k-cook.workers.dev`, version
`026d8d17-7982-41e7-b3df-564697a8c85e` (100%), labelled `DRAFT_MODE=true`
preview on workers.dev only.

## Honest limits
The 93 patterns are declared observations, not validated detector features.
Probes are constructed minimal triggers. Accuracy and value created remain
`null / untested`. No user research, no held-out corpus. Query 28 returns
connected paths, not accuracy evidence.

> **Later deployments:** the site was renamed `anti-slop`, had its
> geometric mark removed and was converted to technical documentation
> (all 2026-12-04). See `site/README.md` for the current deployed
> version. This record keeps the version that was live at its own
> sign-off.
