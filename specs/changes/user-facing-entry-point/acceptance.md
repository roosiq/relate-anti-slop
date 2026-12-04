# Acceptance — user-facing entry point

| AC | Command | Expected |
|----|---------|----------|
| UJ1 | `test_user_journey.py` RED then GREEN | `UNSLOP.md` with runnable commands + never-invent rule |
| UJ2 | same | `user_journey.py` runnable |
| UJ3 | `python3 user_journey.py` | transcript with S1-S5, both verdict phrases, `No ambiguity findings`, `ABSTAIN` |
| UJ4 | `test_user_journey.py` | real CLI headings, `Fix:`/`Why:`, no `TODO`/`PLACEHOLDER` |
| UJ5 | `test_user_journey.py` | no invented dates/names in guidance |
| UJ6 | `skill_view(name='unslop-draft')` | skill loads with the exact workflow |
| UJ7 | full battery | 8/8 + 7/7 + user-journey tests, 18/18 queries, verify all pass, 10/10 repeatability |

RED gate: `test_user_journey.py` written before `UNSLOP.md`, `user_journey.py`
and the skill exist; the first run must fail on missing-file assertions, not on
import or syntax errors.

## Final measured results (2026-12-03)

| AC | Measured |
|----|----------|
| UJ1 | `UNSLOP.md` with runnable commands, `--intent`, `--answers`, never-invent rule, ABSTAIN, Copilot + Claude Code install paths. |
| UJ2 | `user_journey.py` runs in fresh processes, exit 0. |
| UJ3 | Transcript with S1–S5, `Improvement verified`, `Improvement not verified`, `No ambiguity findings`, `ABSTAIN`, `value_created`. |
| UJ4 | Real CLI headings, `Fix:`/`Why:`/`A good answer:`, no placeholders. |
| UJ5 | Guidance invents no dates/names/counts. |
| UJ6 | Hermes skill `unslop-draft` installed and loadable via `skill_view`. Deterministic journey, only the transcript written. |
| UJ7 | RED then GREEN: intent renders cleanly, `--answers` commands are copy-pasteable. Exact documented command run verbatim in a real shell → `Improvement verified` (3 → 1). |
| Battery | Full battery: 8/8 + 7/7 + 7/7 TDD, 18/18 queries, 31/31 `verify.py` assertions, 10/10 repeatability. |

**Two UX defects found by reading the transcript as a user**: literal quote
characters in the rendered intent, and non-pasteable `--answers` commands.
Both fixed test-first, not silently. One open UX observation: the Improvements
section repeats the numbered findings list before the fixes (readable but
verbose). No web UI was built — browser acceptance does not apply to an agent
surface; no live Copilot/Claude Code runtime wiring was installed.

No repo was modified; nothing deployed, published, pushed or submitted.

No command deploys, publishes, pushes, merges or submits anything.
