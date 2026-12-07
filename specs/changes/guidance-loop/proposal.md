---
change-id: guidance-loop
status: approved-for-implementation
authorization: "We want to guide the user to make improvements based on the results of our parsing. Please revisit." (owner, 2026-12-03)
date: 2026-12-03
extends: specs/changes/agent-diagnose-value-abstention
target: /orig-host/relate-anti-slop
---

# Guidance loop: from parsing results to a better draft

## What changes in the framing

The prior audits evaluated the tool as a **detector**: "did the parser classify
the text correctly?" measured against research axis labels. That was the wrong
yardstick for this product. The stated goal is to **guide a developer to make
improvements based on the parsing results**. The success criterion becomes:

> Given a draft and the parsing output, does the developer produce a draft with
fewer unresolved obligations, without the tool inventing any claim?

That is an **intervention outcome**, not a classification accuracy. It can be
measured mechanically by re-parsing the revised draft with the same
deterministic lane and comparing open ambiguity slots before and after.

## Goal

1. Add plainspoken, ranked **improvement guidance** to `diagnose.py`: verdict,
   ranked fixes, why each one burdens the reader, and the shape of a good answer
   (never an invented value). Matches the standing "plainspoken skeptical
   reader-burden editor: verdicts, ranked fixes, optional faithful revisions"
   preference.
2. Add an **improvement check**: re-parse the revised draft, report
   `open_slots_before`, `open_slots_after`, `resolved`, `newly_introduced`,
   `net_improvement`, `improvement_verified`.
3. **Fail closed**: when the developer's supplied answer is itself vague (e.g.
   `soon-ish`), the tool must report `improvement_verified: false` rather than
   claiming success.
4. Revisit the accuracy/value audit with a new, separate **intervention-outcome
   axis**. Keep the existing detector-accuracy abstention intact; do not
   rewrite it to look better.

## Non-goals

- No claim that the revised draft creates more value in the world. Value
  created remains `null` / `untested`.
- No human-resolved verdicts, no new corpus, no model, no network, no training.
- No new accuracy claim for the detector. BA 0.512 stands as recorded.
- No invented owner/date/quantity/claim in guidance or revision.
- No MCP server/editor extension, no deploy/publish/push/submission.

## Acceptance criteria

| ID | Criterion |
|----|-----------|
| GC1 | `diagnose.py` emits a `## Improvements (ranked)` section with a verdict, one plainspoken fix per open slot, why, and the shape of a good answer. |
| GC2 | Guidance contains no invented concrete values (dates, names, counts). |
| GC3 | `measure_improvement()` is a pure function; on the passive draft with two answers it reports before=3, after=1, net=2, resolved=2, newly_introduced=[], improvement_verified=true. |
| GC4 | A vague supplied answer (`soon-ish`) reports improvement_verified=false and the tool does not claim success. |
| GC5 | `improvement_verified` requires `faithful` and no newly introduced ambiguity. |
| GC6 | `--answers` output includes `## Improvement check`; the `<unstated>` owner remains listed as still unresolved. |
| GC7 | Full battery green; accuracy-vs-outcomes abstention unchanged; no repo modified. |

## Verification commands

```
python3 test_guidance.py          # RED first, then GREEN
python3 diagnose.py --text "Several things need to be handled soon." --answers '{"quantity":"Three migration items","deadline":"by Friday"}'
python3 build.py && python3 run.py && python3 verify.py && python3 test_repeat.py
```

## Must not change

- `accuracy-and-value-audit.json` measured numbers and its
  `accuracy_vs_resolved_outcomes: null` / `result: untested`.
- `value-created-diagnostic.json` (`null` / `untested`).
- The 26 real examples, the wiki, the graph's existing nodes/edges/queries.
- The existing `test_diagnose.py` assertions (all must stay green).
- No deploy, publish, push, merge or submission.
