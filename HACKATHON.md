# Hackathon submission notes — Relate by Neo4j

Technical detail: https://anti-slop.ryancook.name/technical

Challenge: **Context, connected** — "Build a project that shows how connected
data helps agents, apps, or people find and use the relationships that matter."

## Plain-language description (draft)

A developer pastes a messy PR description into their coding agent. Instead of
guessing what's wrong, the agent asks three specific questions — who owns it,
by when, exactly which items — and produces a clearer draft using only the
answers the developer gives. The reasoning behind every question lives in a
queryable graph, so the agent can show *why* a fix is suggested and refuse to
invent facts the developer never supplied.

## Where connected data actually does the work (30-point criterion)

This is the part that was missing before this change: the user-facing loop
previously bypassed the graph entirely. It now queries a persistent Relate
store **at runtime**, read-only, on every draft.

Traversal used to produce the guidance (`diagnose.py` → `anti-slop.rl`):

```text
MATCH (m:Method {id:'M16'})-[:USES_GUIDANCE]->(g:GuidanceRule)     -> ranked fixes
MATCH (c:Construct {id:'C8'})<-[:MEASURES]-(m:Method)
      (m)-[:LIMITED_BY]->(l:Limit)                                  -> why the method is bounded
      (m)-[:EVIDENCED_BY]->(s:Source)                               -> evidence provenance
MATCH (c:Construct {id:'C7'})-[:CONSTRUCT_ABSTAINS_ON]->(o:OutOfScope)         -> explicit non-claim
```

The `## Improvements (ranked)` text is **loaded from `GuidanceRule` nodes**, not
a hardcoded Python dict. Proof: `test_graph_runtime.py::test_HG4` clones the
store, changes one `GuidanceRule.fix` in the graph, and the CLI output changes
with no Python edit. A missing store is a hard error, not a silent fallback.

The graph is also the **system of record** for the project's own evidence:
audits, all 32 named queries, hashed documents, verification/repeatability
records, and the five executed user-journey runs (findings, answers, revisions,
improvement checks). Query `24` joins an executed finding to its
`GuidanceRule -> Construct <- MEASURES - Method - LIMITED_BY -> Limit` and
`- EVIDENCED_BY -> Source`. Query `25` records deliberate exclusions with
reasons. No raw draft or page text is stored.

For **published copy** the runtime path is `M17 - USES_GUIDANCE -> GuidanceRule`
(axis `published_copy`) and `ClaimFinding - CLAIM_ON_CONSTRUCT -> C9`. Real published
pages are stored as `PublishedPage` nodes with hashes and detected terms, joined
by `HAS_CLAIM_FINDING` and `EVALUATED_BY`. Query `22` traverses them.

The relationships that matter here are the ones that keep the tool honest:
`MEASURES` vs `MARKETED_AS` (6 methods are sold as measuring something else),
`ABSTAINS_ON` for constructs the graph cannot measure, and
`EVIDENCED_BY → REPORTED_BY` for source provenance with three explicit
verification levels.

## Persistent store judges can inspect

- `store/` — native Relate directory store; exact counts in `manifest.json`.
- `anti-slop.rl` — single-file Relate bundle, identical graph, portable.
- `graph.json` — canonical parameter file used by `build.py` (`UNWIND $g.*`).
- `manifest.json` — build manifest; node/edge array sums equal the store counts.

Rebuild is idempotent (replaces `store/`; running twice gives the same graph).
The bundle is **self-contained**: every input lives under `vendor/` and no
shipped Python resolves a path outside the checkout. README documents the
Prerequisites (Relate v1.5.0, Python 3 stdlib only); `LICENSE` is MIT.
`ADVERSARIAL-AUDIT.md` records the audit and its remediation.

## Working code and prompts

- `diagnose.py` — the runtime loop (diagnose → ask → apply → verify).
- `build.py`, `run.py`, `verify.py`, `test_repeat.py` — build, all named Cypher
  queries, acceptance assertions, 10× fresh-process repeatability.
- `UNSLOP.md` — portable prompt contract for `.github/prompts/`,
  `.claude/commands/`, `CLAUDE.md`; also installed as Hermes skill
  `unslop-draft`.
- `user_journey.py` → `user-journey-transcript.md` — five realistic developer
  scenarios through the real CLI.
- `README.md`, `specs/changes/*/` — spec-driven change record.
- `BRAND.md`, `BUSINESS-CASE.md`, `SUBMISSION.md`, `assets/mark.svg` / `mark.png`
  (the geometric mark is retired from public surfaces since 2026-12-04; kept as
  archived artifacts)
  — voice system, cited business case, description/demo, and a rendered mark.
  No public product name is invented; naming is an open owner decision.

## Verification (measured, 2026-12-03)

- 8/8 `test_diagnose.py`, 7/7 `test_guidance.py`, 7/7
  `test_user_journey.py`, 7/7 `test_graph_runtime.py`, 8/8 `test_published_copy.py`,
  9/9 `test_system_of_record.py`, 4/4 `test_claim_figures.py`, 6/6
  `test_clean_room.py`, 7/7 `test_writing_style.py`, 8/8
  `test_site_content_fixes.py`.
- all named queries, `verify.py` all assertions pass, 10/10 repeatability on
  graph/info/parquet/results, single-file bundle query-identical.
- Every suite had a real RED gate before implementation.

## Honest gaps — do not claim these are done

- The public GitHub repo (https://github.com/roosiq/relate-anti-slop) and the
  required `relate` topic are in place. **No Devpost submission has been
  made** — that is the single largest remaining step and needs explicit
  authorization.
- No live Copilot / Claude Code / MCP runtime integration. `UNSLOP.md` is a
  portable contract; a real product wiring was not built.
- The CLI has no interactive web UI; a static documentation site was built
  and browser-tested at desktop and mobile viewports. No live agent wiring.
- Accuracy against human-resolved outcomes is `null` / `untested`; value created
  is an explicit abstention. No human review corpus exists. See
  `accuracy-and-value-audit.md`.
- Detector balanced accuracy against research labels was 0.512 (two trivial
  baselines beat it). This tool is a guidance loop, not a validated detector.
- The published-copy lane is a **correction to a construct mismatch**, measured
  on local published pages, not a validated product. The earlier ambiguity lane
  was nearly inert on published copy (100 findings on 106 pages, almost all one
  repeated false positive; zero on real product pages).

## Judging criteria mapping (self-assessment, not claimed scores)

- **Creativity:** reframing "detect slop" into "guide a developer to improve a
  draft", with ask-not-invent and fail-closed improvement verification.
- **Integration layer (v0.8):** 93 declared `Pattern` nodes with axis, source,
  detection recipe and in-scope decision; 3 `Precedent` nodes for the Wikipedia
  primary pages; 3 `Detector` nodes that honestly declare the detection rules
  are Python-only while their fixes remain graph-sourced; 1 `Deployment` node
  recording the labelled workers.dev preview as "not a hosted service". Four
  new connected edge families and named query 28 resolve the
  Pattern → Construct → Precedent path. Site copy, audits, worked examples and
  the pattern registry are now hashed as `Document` nodes.
> **Measured boundary (2026-12-04):** "load-bearing" here means the CLI is
> wired to fail closed without a store, not that the graph computes something a
> flat file cannot. `research/relate-value-audit.md` ablated 333 of 648 nodes
> with no output change and reproduced the CLI output from `methods.json` alone.
> The graph is a queryable catalogue and audit trail, not a detector.

- **Relate and connected context:** runtime graph-sourced guidance, all named
  queries (see `results/_run_summary.json`), construct-separation edges,
  provenance chain, abstention as graph nodes.
- **Functionality and completeness:** end-to-end CLI, persistent store, bundle,
  test suites, idempotent rebuild.
- **Usefulness:** agent-ready output for a real developer workflow.
- **Documentation and reproducibility:** README (with Prerequisites), MIT
  LICENSE, self-contained `vendor/` inputs, specs, transcript, exact
  verification commands, honest limits.
- **Disclosed limits:** `claim-coverage.json` measures the hand-curated
  unsupported-figure lexicon on a disclosed probe set (six claim probes, five
  clean controls). It is a coverage measurement, not validation; accuracy vs
  human-resolved outcomes remains `null / untested`.
