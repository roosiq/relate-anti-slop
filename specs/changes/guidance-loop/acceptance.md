# Acceptance — guidance loop

| AC | Command | Expected |
|----|---------|----------|
| GC1/GC2 | `python3 diagnose.py --text "Several things need to be handled soon."` | `## Improvements (ranked)` with verdict, 3 ranked fixes, no invented dates/names |
| GC3 | `python3 test_guidance.py` | before=3, after=1, net=2, resolved=2, verified=true |
| GC4 | same with `--answers '{"deadline":"soon-ish"}'` | `improvement_verified: False`, no success claim |
| GC5 | `python3 test_guidance.py` | verified requires faithful + no newly introduced slots |
| GC6 | `python3 test_guidance.py` | `## Improvement check` present, owner still unresolved |
| GC7 | full battery | 8/8 existing TDD + new guidance tests, 18/18 queries, verify.py all pass, 10/10 repeatability |

RED gate: `test_guidance.py` written before `measure_improvement()` and the
guidance section exist; the first run must fail on `hasattr` assertions, not on
an import or syntax error.

## Final measured results (2026-12-03)

| AC | Measured |
|----|----------|
| GC1/GC2 | `## Improvements (ranked)` with verdict, 3 plainspoken fixes, `Fix:`/`Why:`/`A good answer:`/`Do not invent`; zero invented dates, names or counts. |
| GC3 | `measure_improvement()` pure; before=3, after=1, net=2, resolved=2, newly_introduced=[], verified=True. |
| GC4 | `soon-ish` answer → `improvement_verified=False`, `Improvement not verified` in output. |
| GC5 | Unfaithful revision rejected; a revision introducing new ambiguity rejected; strict bar kept. |
| GC6 | `## Improvement check` and `## Verification` present; owner still unresolved. |
| GC7 | Full battery: 8/8 `test_diagnose.py`, 7/7 `test_guidance.py`, 18/18 queries, 28/28 `verify.py` assertions, 10/10 repeatability. |
| GC8 | RED gate confirmed, then GREEN: `Lane limitation` note explains newly-introduced slots without lowering the bar. |

**Real defect surfaced:** `WEAK_OWNERS` contains `team`, so a concrete supplied
owner is re-flagged as weak on re-parse; 2 of 6 STAND-IN drafts were correctly
rejected rather than falsely claimed. Documented in
`accuracy-and-value-audit.json` / `.md`. The detector-accuracy findings and the
`null` / `untested` value-created record were **not** rewritten.

No repo was modified; nothing deployed, published, pushed or submitted.

No command deploys, publishes, pushes, merges or submits anything.
