---
change-id: agent-diagnose-value-abstention
status: implemented-and-verified
authorization: "Spec then build and test" (owner, 2026-12-03)
date: 2026-12-03
target: /orig-host/relate-anti-slop
repo_status: standalone research artifact directory; NOT a git repository
---

# Agent-facing ambiguity diagnosis and value-created abstention

## Goal

Reorient the anti-slop work from "detect slop" to "help a developer unslop a
draft inside an agent (Copilot, Claude Code, or similar)". Two deliverables:

1. **Encode the construct split in the graph.** Add `value_created` as an
   explicit abstention construct (no measuring methods), and `ambiguity` as a
   text-internal construct with its own executed lane. The graph must answer
   "what measures value created?" with zero methods plus an explicit abstention,
   never a score.
2. **Build `diagnose.py`** — an offline, deterministic, model-free CLI that takes
   a draft (and optional stated intent), emits ranked ambiguity clarification
   questions, explicitly abstains on value created, never fills an unfilled
   slot, and in `--answers` mode produces a faithful revision using ONLY
   developer-supplied values.

## Why

The prior turn established: ambiguity is a text-internal, measurable construct
we already have (the obligation/reader-burden slots); value created is a
resolved outcome, not a text property; and the "slop ↔ value created"
correlation is `null` / `untested` (`value-created-diagnostic.json`). A naive
value proxy built from the same feature family gives r = -0.8107 by
construction, and an independent text axis gives r = +0.2639. Scoring value
from text would conflate constructs and fabricate evidence.

For a developer editing their own draft, the useful output is a **clarification
queue**: point at the exact spans that leave the reader holding work, and ask.
It must never invent owners, dates, quantities or claims.

## Non-goals

- No value-created score, estimate, proxy presented as value, or correlation
  claim. The correlation remains `untested` with `null` recorded.
- No slop-likeness, authorship-probability or style scoring in this surface.
- No model, no network call, no LLM, no training, no pseudo-labeling, no
  self-training on unlabeled crawls.
- No persistent storage of the developer's draft; no raw draft text written to
  any durable artifact.
- No MCP server, editor extension, or live Copilot/Claude Code integration.
  The output is agent-friendly text; wiring it into a specific agent is a later
  change.
- No deploy, publish, repo push, or Devpost submission.

## Acceptance criteria

| ID | Criterion |
|----|-----------|
| AC1 | Graph has `C7 value_created` with zero `MEASURES` edges and an explicit `ABSTAINS_ON` reason. `17-value-created-coverage.cypher` returns zero methods and >=1 abstention reason. |
| AC2 | Graph has `C8 ambiguity` with its own measuring method `M16`, and `C8 PART_OF C3 reader_burden`. `18-ambiguity-coverage.cypher` returns M16 and its limits. |
| AC3 | `diagnose.py` on "Several things need to be handled soon." emits exactly 3 ambiguity findings (owner hard gap, quantity hard gap, deadline vague), with spans, rules and ranked questions, and zero slop-axis findings. |
| AC4 | Every `diagnose.py` output contains an explicit value-created abstention block and never a numeric value score. |
| AC5 | `diagnose.py` never fills an unfilled slot: no invented owner/date/quantity appears; `<unstated>` spans remain questions. |
| AC6 | `--answers` substitutes ONLY developer-supplied values into spans that literally occur. Proof: no token outside (original UNION supplied answers), sentence count unchanged, no new numerals. |
| AC7 | `--intent` emits an intent checklist, not a value score, and still abstains on value created. |
| AC8 | Deterministic: identical input is byte-identical across 10 runs; no network, no model, no file writes. |
| AC9 | Negative control: a concrete clear-control draft yields zero ambiguity findings and still shows the abstention. |
| AC10 | Full battery green: py_compile, `test_diagnose.py`, `build.py`, all queries, `verify.py`, `test_repeat.py`. |
| AC11 | No repo modified, nothing deployed. |

## Affected paths (all under /orig-host/relate-anti-slop)

- `specs/changes/agent-diagnose-value-abstention/{proposal,design,tasks,acceptance}.md` (new)
- `methods.json` — constructs C7/C8, out-of-scope O6, limits L20/L21, method M16
- `build.py` — `construct_abstains`, `construct_part_of` arrays + 2 Cypher statements
- `queries/17-value-created-coverage.cypher`, `queries/18-ambiguity-coverage.cypher` (new)
- `verify.py` — acceptance assertions for AC1, AC2, AC10
- `diagnose.py`, `test_diagnose.py` (new)
- `README.md`, `relate-anti-slop.zip`

## Verification commands

```
python3 -m py_compile build.py run.py verify.py test_repeat.py diagnose.py test_diagnose.py
python3 test_diagnose.py
python3 build.py && python3 run.py && python3 verify.py && python3 test_repeat.py
relate -d ./store --json < queries/17-value-created-coverage.cypher
relate -d ./store --json < queries/18-ambiguity-coverage.cypher
python3 diagnose.py --text "Several things need to be handled soon."
cd /orig-host/antemuse && git status --short --branch
cd /orig-host/reader-burden && git status --short --branch
```

## Must not change

- `/orig-host/antemuse/**`, `/orig-host/reader-burden/**`,
  `/orig-host/slop-wiki/wiki/**`, `/orig-host/toslop/**`, any live repo.
- `fixtures.json` (the 26 real examples), `sources.json`, the wiki citation
  ledger, the 24 wiki pages.
- The existing 16 queries' semantics, the 22 executed findings, the 6
  marketed-vs-measured mismatches, the C4 negative control, or the existing
  provenance levels.
- The recorded `value_created_correlation: null` / `result: untested` — do not
  replace with a number.
- No deploy, publish, push, merge, or submission.
