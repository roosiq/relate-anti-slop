# Relate value audit — measured, 2026-12-04

> **REMEDIATED 2026-12-04 — this audit describes the state BEFORE the
> `graph-resident-rules` change.** The negative result is preserved as history,
> not deleted. The shipped CLI no longer matches it: **125 executable
> `DetectorRule` nodes** now load via read-only Cypher at runtime; deleting one
> node removes a finding (`test_graph_resident_rules.py::GR6`); editing one
> changes which spans are flagged (GR7); the CLI fails closed with none (GR8);
> and `research/graph-rules-baseline.json` proves output is otherwise
> byte-identical. See `specs/changes/graph-resident-rules/` and `DEMO.md`.
> The flat-file argument below is kept as the honest reason the change was made.

> **Verdict:** the graph helps as a **queryable, editable catalogue and audit
> trail**, not as a computational engine. At runtime it supplies 14 fix strings,
> four provenance lists and one abstention gate. A flat JSON file reproduces the
> CLI output. **617 of 648 nodes (95%) are decorative at runtime.** "Load-bearing"
> is a design choice (fail-closed), not a technical necessity.

## Protocol (falsification, not assertion)

Question: *if the cheapest baseline returns the same rows, is the mechanism
decorative?* Tests run on a fixed input:

```
Our platform boosts productivity by 300%. Industry experts argue the approach
improves retention.
```

Modes: `published`, `style`, `ambiguity`. Store: `anti-slop.rl` (648 nodes /
664 relationships, 26 labels, 28 named queries). All ablations used scratch
copies under `~/.hermes/cache/scratch/graph-ablation/`; the shipped store was
never modified. `DETACH DELETE` was verified to work on a scratch clone first.

## Measured results [VERIFIED]

| Test | Result |
|---|---|
| Runtime queries | **6 of 28** named queries run on a draft: `19`, `20`, `17`, `21`, `23`, `27`. The other 22 are build/audit/evidence queries run by `run.py`, not by the CLI. |
| Nodes touched | The 6 queries touch **31 distinct nodes (4.8%)**: 3 `Method` (M16/M17/M18), all 14 `GuidanceRule`, 3 `Construct` (C7/C8/C9), 4 `Limit`, 6 `Source`, 1 `OutOfScope`. |
| Ablation A | Deleted **333 nodes** (all `Document`, `Query`, `Pattern`, `Precedent`, `Detector`, `Deployment`, `Example`, `Finding`, `Run*`, `Audit*`, `WikiPage`, `PublishedPage`, `ClaimFinding`, `ResearchStream`, `Assumption`, `Revision`, `ImprovementCheck`). Result: `style` output **byte-identical**; `published` and `ambiguity` identical except the store *filename* in one provenance line (`anti-slop.rl` → `abl`). All findings, ranked fixes, verdicts and abstentions unchanged. |
| Ablation B | Reduced to **48 nodes** (only `Method`, `GuidanceRule`, `Construct`, `OutOfScope`). Result: all findings, ranked fixes and abstentions identical. Only two substantive line changes: the store filename, and the limits/evidence provenance lists becoming `[]`. |
| Ablation C | Deleted `GuidanceRule`. Result: **exit 2**, zero stdout, `Error: the Relate store returned no GuidanceRule rows; refusing to fall back to hardcoded guidance.` This is the one genuinely enforced dependency. |
| Flat baseline | `flat_shim.py` replaces `load_graph_context` / `load_style_rules` with functions reading **only `methods.json`** — the same canonical parameter file `build.py` uses to CREATE the graph. No Relate query is made. Result: `style` **byte-identical**; `published` and `ambiguity` differ only in the **order** of two ID lists in provenance display (`['L23','L22']` vs `['L22','L23']`). Zero differences in findings, fixes, abstention or verdicts. |
| Detection without a store | `diagnose.claim_audit(text)` returns 2 findings and `style_audit(text)` returns 6 findings with **no store present**. Detection is 100% Python regex. Matches the `Detector` nodes' honest `graph_sourced=false`, `fix_graph_sourced=true`. |

## What the graph actually contributes

1. **14 ranked fix strings** (`fix` / `why` / `good_answer` / `rank`) — editable
   in the store, proven by `test_HG4` (editing one `GuidanceRule.fix` in a clone
   changes CLI output). A flat JSON file is equally editable.
2. **One abstention gate** — `C7` has zero measuring methods, so `value_created`
   is `ABSTAIN`. That is a single count; the same fact is in `methods.json`.
3. **Four connected provenance lists** — limits and evidence sources displayed
   in `## Graph context`. Decorative to the decision; they are the only lines
   that change when `Source`/`Limit` nodes are removed.
4. **Queryable connected paths** — queries `24` and `28` join a run finding back
   to its guidance rule, construct, method, limits and sources in one
   traversal. This is the one thing a flat file does not do naturally. But
   `run.py` executes these as **evidence for a judge**, not on a user's draft.
5. **Fail-closed enforcement** — the CLI refuses to run without a store. This
   is a deliberate design invariant, not a requirement of the computation.

## What the graph does not do

- It does not detect anything. All detection is Python regex; `graph_sourced`
  is `false` on all three `Detector` nodes.
- It does not improve accuracy, coverage or output quality by measurement.
  `accuracy_vs_resolved_outcomes` and `value_created_correlation` remain
  `null / untested`.
- It does not make a flat-file equivalent impossible. The cheapest baseline
  reproduced the output.
- The 617 unused nodes are not *useless* — they are the system of record
  (hashed documents, audits, patterns, runs, deployment). They are simply not
  on the runtime path.

## Negative result carried forward [INFERRED judgment]

The shipped docs said "Relate is load-bearing" and "The relationships are
load-bearing, not decorative". Both are **true only in the narrow sense that the
CLI is wired to fail closed without a store**. They are false if read as "the
graph computes something a flat file cannot". `README.md`, `HACKATHON.md` and
`SUBMISSION.md` now carry a pointer to this audit so the claim is not left
standing unqualified. No code, site or submission was changed to hide the
result.

## Honest limits

- One fixed input text, three modes, one ablation ladder. No human-resolved
  verdicts, no held-out corpus, no benchmark.
- The flat shim is a **proof of concept**, not a supported alternative; it is in
  a scratch directory, not shipped as a code path.
- Whether the connected-path queries earn judging points under "Relate and
  connected context" is a **judgment**, not a measurement. No judging,
  competitor or uniqueness study was done.
- Ablation used `DETACH DELETE` on scratch copies; the shipped store is intact
  and re-cloned from `store/` on every build.
- No claim that the graph is generally unnecessary for anti-slop — only that
  *this* runtime loop does not need it.

## Sources (local paths)

- `/orig-host/relate-anti-slop/diagnose.py` — `load_graph_context`,
  `render_published`, `render`, `main`, `claim_audit`, `style_audit`.
- `/orig-host/relate-anti-slop/queries/17,19,20,21,23,27-*.cypher`.
- `/orig-host/relate-anti-slop/methods.json` — canonical flat parameter file.
- `/orig-host/relate-anti-slop/build.py` — `method_measures` / `method_limits` /
  `method_evidence` derived from `methods[].measures/limits/source_ids`.
- `/orig-host/.hermes/cache/scratch/graph-ablation/flat_shim.py` — flat baseline.
- `/orig-host/relate-anti-slop/test_graph_runtime.py::test_HG4` — edit-a-rule proof.
