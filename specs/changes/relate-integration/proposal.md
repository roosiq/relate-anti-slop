# Integrate the new work into the Relate system of record

## Goal
Close the measured gaps in `research/relate-integration-state.md`: put the
93-pattern registry, the Python-only detectors, the deployed preview and the
site/audit/worked-example artifacts into the graph as first-class queryable
nodes with connected paths.

## Non-goals
- No MCP server, `relate serve`, embedded API, hosted service or live agent
  wiring (explicitly an open decision).
- No custom domain, route, DNS change, commit, push or Devpost submission.
- No claim that detection rules now run *inside* Relate. They stay Python and
  are **declared** as such; the graph records that boundary honestly.
- No raw draft text, raw published-page text or rendered CLI output as node
  properties. Probes/examples are hashed.
- No accuracy or value claim; abstentions stay `null` / `untested`.

## Acceptance
1. `Pattern` (93), `Precedent` (3), `Detector` (3) and `Deployment` (1) node
   families exist in `graph.json` and in the store, with connected edges.
2. Site copy, content audit, worked example, pattern registry and integration
   state are hashed as `Document` nodes.
3. A named Cypher query (`28-integration-overview.cypher`) resolves the
   Pattern → Construct → Precedent path; all named queries run.
4. The detector nodes explicitly declare `graph_sourced=false` and
   `fix_graph_sourced=true`.
5. RED test fails before implementation; all 10 existing suites stay green;
   45+ assertions, 10/10 repeatability, 0 stale hashes, manifest sums match.

## Affected paths
`sor.py` (DOC_KINDS + new families), `build.py` (NODE_KEYS + BUILD_CYPHER),
`queries/28-integration-overview.cypher`, `verify.py` (new invariants),
docs (query counts), RED suite `test_relate_integration.py`.

## Must not change
Runtime read-only contract, fail-closed store check, graph-sourced fixes,
plain-language output, deployed site bytes, shadcn tokens, truth strip,
`DRAFT_MODE`, 3 placeholders, abstention values, 10/10 repeatability.
