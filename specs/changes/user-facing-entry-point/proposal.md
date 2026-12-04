---
change-id: user-facing-entry-point
status: approved-for-implementation
authorization: "Build it and test it as a user" (owner, 2026-12-03)
date: 2026-12-03
extends: specs/changes/guidance-loop
target: /home/ryan/relate-anti-slop
---

# Build the user-facing entry point and test the real user journey

## Goal

Prior work verified `diagnose.py` as a library and as a CLI in isolated unit
tests. This change makes it **actually usable by a developer** inside an agent
(Copilot, Claude Code, or similar) and exercises the complete user path in
fresh processes.

1. `UNSLOP.md` — a copy-pasteable agent command contract: exact commands, the
   ranked-fix workflow, the "ask, never invent" rule, the improvement check,
   and the explicit abstention on value created. Portable into Copilot/Claude
   Code prompts, CLAUDE.md, or a Hermes skill.
2. Install the same contract as a Hermes skill (`unslop-draft`) so it is
   genuinely invocable in this environment.
3. `user_journey.py` — drives the real CLI in fresh subprocesses through five
   realistic developer scenarios and writes a readable
   `user-journey-transcript.md`.
4. `test_user_journey.py` — TDD acceptance assertions on **user-visible**
   output, not internals. RED gate first.

## Scenarios (realistic drafts, not synthetic slot probes)

| # | Scenario | Expected user-visible result |
|---|----------|------------------------------|
| S1 | Sloppy PR description, no answers | Verdict + ranked fixes, no invented values, ABSTAIN |
| S2 | Vague draft, concrete answers | Faithful revision + `Improvement verified` (3 -> 1) |
| S3 | Vague draft, vague answer (`soon-ish`) | `Improvement not verified`, no false success |
| S4 | Retry with concrete answers | Recovery path succeeds, `Improvement verified` |
| S5 | Clean draft | `No ambiguity findings`, tool stays quiet, ABSTAIN still present |

## Non-goals

- No web UI. The product target is an agent surface, so browser acceptance
  does not apply; this is stated explicitly in the report rather than implied.
- No MCP server, editor extension, or live Copilot/Claude Code runtime install
  (cannot be executed here). The contract is portable, not wired.
- No model, no network, no new corpus, no persistence of user drafts beyond the
  generated transcript.
- No changes to the detector, the graph, the 26 real examples, or the audit
  numbers. `value_created` stays `null` / `untested`.
- No deploy, publish, push, merge or submission.

## Acceptance criteria

| ID | Criterion |
|----|-----------|
| UJ1 | `UNSLOP.md` exists with exact runnable CLI commands and the never-invent rule. |
| UJ2 | `user_journey.py` exists and is runnable. |
| UJ3 | Running it produces a transcript with all 5 scenarios, `Improvement verified`, `Improvement not verified`, `No ambiguity findings`, `ABSTAIN`. |
| UJ4 | Transcript contains the real CLI output (`## Ambiguity findings`, `## Improvements (ranked)`, `Fix:`, `Why:`), no placeholders. |
| UJ5 | Guidance in the transcript contains no invented dates/names/counts. |
| UJ6 | The Hermes skill is installed and loadable via `skill_view`. |
| UJ7 | Full battery green; no repo modified; nothing deployed. |

## Verification commands

```
python3 test_user_journey.py        # RED first, then GREEN
python3 user_journey.py && cat user-journey-transcript.md
python3 -m py_compile *.py && python3 test_diagnose.py && python3 test_guidance.py
python3 build.py && python3 run.py && python3 verify.py && python3 test_repeat.py
```

## Must not change

- `/home/ryan/antemuse/**`, `/home/ryan/reader-burden/**`, the wiki, the 26
  examples, `diagnose.py` behavior verified by prior suites, the graph counts,
  the audit's `accuracy_vs_resolved_outcomes: null`.
- No deploy, publish, push, merge or submission.
