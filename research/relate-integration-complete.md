# Relate integration — complete (2026-12-04)

Replaces `research/relate-integration-state.md` (kept, marked SUPERSEDED).
Spec: `specs/changes/relate-integration/`. RED suite: `test_relate_integration.py`.

## What is now in the graph

| Family | Count | Properties / edges |
|---|---|---|
| `Pattern` | 93 | id, group, axis, in_scope decision, status (`declared`), source, source_url, shortcut, definition, surface signal, detection recipe, false-positive risk, `probe_sha256`, `example_sha256` |
| `Precedent` | 3 | WP:AISIGNS, AI Cleanup Guide, Speedy deletion G15 — each with URL, revision, capture date and its own caveat |
| `Detector` | 3 | A01 / W06 / W08 — **historical snapshot**. As of 2026-12-04 these declare `graph_sourced=true`, `implementation='cypher-loaded-regex'`; see `specs/changes/graph-resident-rules/`. |
| `Deployment` | 1 | URL, version ID, `draft_mode=true`, `is_hosted_service=false`, `public_repo=false`, `devpost_submission=false`, `name='anti-slop'`, `name_status='decided'` |
| `Document` | 59 | 16 new: site copy/status, content audit + evidence, worked example, pattern registry (.json/.md), Wikipedia research, skill audit, design note, two evidence runs, integration state |

Four new connected edge families: `Pattern -ON_AXIS-> Construct`,
`Pattern -CITED_PRECEDENT-> Precedent`, `Detector -IMPLEMENTS-> Method(M17)`,
`Deployment -PUBLISHES-> Document`. Named query
`28-integration-overview.cypher` resolves the Pattern → Construct → Precedent
path and returns 28 rows.

Graph: **642 nodes / 664 relationships**, 26 labels, 28 named queries,
`anti-slop-method-graph-v0.8`.

## The honest boundary

Detection rules stay Python regex. The graph records that explicitly rather
than pretending Relate executes them; the ranked fixes still come from
`GuidanceRule` nodes through read-only Cypher. Probes and examples are hashed,
never stored as raw text. The preview is recorded as a labelled draft, not a
hosted service.

## Verification

RED gate 8 real failures → **10/10 OK**. 11/11 TDD suites (81 tests),
**50/50 assertions** (5 new `INT` invariants), 28/28 queries, 10/10
repeatability, bundle equivalence, negative control, 0 stale document hashes,
manifest node/edge sums match `relate info`, abstentions carry no numeric
value. Deployed site bytes unchanged: live 34/34, root 200.

## What is still open

- **MCP / `relate serve` / live agent wiring** — an explicit owner decision;
  other gallery entries list it as "what's next". Not built.
- The 93 patterns are declared observations, not validated detector features.
  Accuracy and value created remain `null / untested`.
- No custom domain, public repo, `relate` topic tag or Devpost submission.

No code, site or deploy changed beyond the integration layer, the doc-count
corrections and the graph rebuild.
