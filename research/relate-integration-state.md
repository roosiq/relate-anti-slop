# Is the project fully integrated with Relate? (SUPERSEDED)

> **SUPERSEDED 2026-12-04.** Every gap below was closed in the same-day
> integration layer (`specs/changes/relate-integration/`): 93 `Pattern` nodes,
> 3 `Precedent`, 3 `Detector` and 1 `Deployment` node, 4 connected edge
> families, 16 new hashed `Document` nodes, and named query 28. Kept as the
> verified record of what was found and replaced. Current graph: 642 nodes /
> 664 relationships, 59 hashed documents, 28 named queries.

**Verdict: no — not fully.** The runtime integration is real, deep and
verified. The last few turns' work is not in the graph, and the deployed site
has no Relate connection at all. Measured 2026-12-04.

---

## Layer 1 — runtime integration: YES [VERIFIED]

- `diagnose.py` opens `anti-slop.rl` **read-only on every run** through
  `relate -d <store> --json -c <cypher>`. Five named queries in
  `load_graph_context()` (`19`, `21`, `20`, `23`, `17`); style mode adds
  `27-writing-style-guidance.cypher`.
- **Fail-closed**: `test_graph_runtime.py::test_HG5` proves a missing store is
  a hard error, not a silent fallback.
- **Read-only proven**: after a real `python3 diagnose.py --mode published …`
  run, the store's sha256 and mtime were both unchanged. `test_HG7` asserts no
  files are created by a runtime query.
- **Fixes are graph-sourced**: `test_HG4` / `test_PC5` clone the store, edit one
  `GuidanceRule.fix`, and the CLI output changes with no Python edit.
- Graph: **525 nodes / 552 relationships**, **22 node labels**, **27 named
  `Query` nodes** with row counts, **43 hashed `Document` nodes**. 27/27
  queries OK, 45/45 assertions, 10/10 repeatability, bundle equivalence,
  0 stale document hashes.
- The line below was a **paraphrase, not rule text** (corrected 2026-12-04).
  The Official Rules require "meaningful use of Relate" and judge "how
  effectively the project uses Relate's graph relationships to support its
  main use case" (30 pts). Neither the Rules nor the overview contain the words
  "computational engine" or "static data dump". See
  `research/relate-value-audit.md`.
- Original claim, retained as history: *implement a procedure, method or
  repeatable workflow in Relate instead of a static data dump*.

## Layer 2 — the new work is NOT in the graph [VERIFIED]

- The three v0.7 detectors (`structural_claim_findings()` — A01, W06, W08) are
  **hardcoded Python regex**. `CLAIM_PATTERNS` and the structural detectors are
  both Python. A query for `Site|Deployment|Pattern|Detector|Rule|Page|Worker`
  labels returned **0 rows**. There is no `Pattern`/`Detector`/`Rule` family.
- **Nuance**: a finding produced by a new detector still gets a graph-sourced
  fix, because new findings map to existing kinds (`inflation`, `unsupported`,
  `vague_assertion`) whose `GuidanceRule` nodes are queried at runtime. The
  *detection rule* is Python; the *fix* is Relate.
- **0 of 6** checked new artifacts are hashed as `Document` nodes:
  `site/src/index.html`, `research/pattern-registry.json`,
  `research/current-content-audit.md`, `research/site-worked-example.txt`
  (plus the 93 registry patterns and the deployment record). `sor.py`'s
  `DOC_KINDS` hashes `UNSLOP.md`, `README.md`, `HACKATHON.md`, `SUBMISSION.md`
  and `specs/**/*.md` — the site and research trees are outside it.
- This conflicts with the project's own hard rule in `HACKATHON.md`: "the graph
  is the system of record … do not leave task-relevant evidence only in flat
  files."

## Layer 3 — the deployed site: NOT integrated [VERIFIED]

- `site/wrangler.jsonc` binds only `ASSETS` and `DRAFT_MODE`. No Relate binding.
- `site/src/worker.js` and `src/fragments.js` contain no `relate`, Cypher or
  `.rl` references. The Worker is a static asset server with runtime HTML
  injection.
- The before/after worked example is a **captured run rendered as static HTML**
  (`research/site-worked-example.txt`), not a live query.
- Relate capability surface used is narrow: CLI read-only Cypher plus
  `build.py`'s `UNWIND`/`CREATE`/`MATCH`. The 27 queries use `MATCH`,
  `OPTIONAL MATCH`, `WITH`, `ORDER BY`, `COUNT` — no variable-length paths,
  explicit transactions, embedded API, vector index or MCP. Other gallery
  entries (Claim Graph, Supersede) use the embedded Rust API, explicit
  transactions, `SUPERSEDES*` paths and MCP servers.

## Documentation drift found and corrected [VERIFIED]

| File | Was | Now |
|---|---|---|
| `SUBMISSION.md` ×2 | "all 25 named queries" / "Twenty-three named queries" | 27 / 27 |
| `HACKATHON.md` | "25 named queries, 29 hashed documents" | 27 / 43 |
| `HACKATHON.md` | test list omitted 3 suites | 10 suites listed |
| `README.md` | "all 25 named Cypher queries" | 27 |

Rebuilt the graph twice, re-cloned, all 10 suites green, 45/45 assertions,
10/10 repeatability, 0 stale hashes, zip rebuilt, live site still 200.

**Version note**: `methods.json` and `manifest.json` remain
`anti-slop-method-graph-v0.6` because the method catalogue did not change;
docs label the code/site change "v0.7". Different namespaces, but worth knowing
when comparing versions.

---

## What "fully integrated" would require

1. Add the **93 registry patterns** as `Pattern` nodes with `axis`, `source`,
   `detection_recipe`, `in_scope` decision, and edges to `GuidanceRule`,
   `Construct` and `Source`.
2. Hash the site copy, content audit, worked example and acceptance record as
   `Document` nodes (extend `sor.py` `DOC_KINDS` / the specs glob).
3. Record the deployed preview as a node — URL, version ID, `DRAFT_MODE=true`,
   "not a hosted service". Currently **0** such nodes.
4. Either move detection rules into the graph, or add an explicit node declaring
   them Python-only. The second is the honest option: Relate is not a regex
   engine, and pretending otherwise would misrepresent the architecture.
5. MCP / `relate serve` live agent wiring — already an open decision in
   `SUBMISSION.md`; other entries list it as "what's next" too.

## Honest limits

- I inspected the two repos' integration surfaces, not every Relate feature.
- The hackathon requirement is met on the **runtime** axis. The gaps are about
  completeness of evidence and the static preview, not a failure of that
  requirement.
- No code, site or deploy changed in this check beyond the doc-count
  corrections and the graph rebuild. Accuracy and value created remain
  `null / untested`.
