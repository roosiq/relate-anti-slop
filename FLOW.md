# How anti-slop actually runs

A helper visualization for the architecture. Both figures are generated from
the live `graph.json` / `manifest.json` by `assets/build_flow_diagram.py`;
re-run that script after any graph change and the counts refresh themselves.

## The whole flow

![End-to-end flow: build once, run on each draft](assets/flow-anti-slop.png)

The graph is built once, offline; the check runs on each draft. The static
documentation site is not in the loop — it documents the check but never runs
it. The dashed loop-back is the ambiguity mode's apply/verify cycle.

## What each lane does

![The three modes and their outputs](assets/lanes-anti-slop.png)

One draft, one mode. All three read the same store through read-only Cypher.
The `RULES` blocks are graph-resident (`DetectorRule`, `GuidanceRule`); editing
a node changes CLI output with no Python change. The `EMITS` blocks are the
markdown sections an agent reads.

## Reading the colours

The figures use the project's dark brand palette (`#09090b` background,
`#2da990` teal accent) with a dot grid, neon arrow underlays, numbered stage
badges and a mono telemetry bar. Text contrast is computed in the generator and
asserted at WCAG ≥ 4.5 for every token.

- **Teal** — built graph / source-preserved (store, rules, queries).
- **Amber** — declared contract (agent harness, CLI invocation).
- **Slate** — metadata / provenance (sources, query results).
- **Violet** — derived output (markdown sections, human edit).
- **Red** — boundary / abstention.

## Honest boundary

- **Built and verified:** `diagnose.py`, the Relate store, the named Cypher
  queries, the three lanes and their deterministic outputs.
- **Declared, portable, not installed:** `UNSLOP.md` is a command contract you
  copy into an agent's prompt or skill folder. There is no MCP server, editor
  extension or live agent runtime wiring.
- **Not measured:** accuracy against human judgements is `null / untested`;
  `value_created` is an explicit abstention, never a score.
- The figures describe a **designed harness integration**, not a running
  integration. Counts in the first figure are measured from the built store at
  render time; they are not evidence of detection quality.

## Source files

- `assets/flow-anti-slop.svg` / `.png` — full flow, 1320×800.
- `assets/lanes-anti-slop.svg` / `.png` — lane detail, 1320×700.
- `assets/build_flow_diagram.py` — re-runnable generator.
- `UNSLOP.md` — the agent command contract.
- `README.md` — how the store is built and queried.
