# Tasks — gallery-audit submission improvements

1. Write `test_submission_readiness.py` — 16 postconditions from the audit.
   Verify RED (16/16 fail).
2. README: Quick start, official installer, Setup and run, Where the data lives.
3. README: Verify it yourself with clone walkthrough and `DR039` ablation.
4. README: five criteria, published repo status, reconciled load-bearing claim,
   current honest-limits line.
5. `AGENTS.md`: official `## relate` block for this store.
6. `UNSLOP.md`: portable paths, current counts, published repo.
7. Handoff docs: `SUBMISSION.md`, `HACKATHON.md`, `DEMO.md`, scorecard, levers —
   correct stale claims, keep historical reasoning.
8. Spec record (`proposal.md`, `tasks.md`, `acceptance.md`).
9. GREEN `test_submission_readiness.py`; rebuild; full battery; 0 stale hashes.
10. Re-mirror the canonical tree into the publish tree, commit, push, and verify
    a fresh clone builds and verifies green.

Safe to parallelise: none — all tasks touch hashed documents and share the
same rebuild cycle.
