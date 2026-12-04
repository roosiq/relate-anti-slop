# Tasks (dependency-ordered, TDD)

1. **T1 — Write the failing test first.** Create `test_diagnose.py` asserting
   AC3–AC9 against `diagnose.py` (which does not exist yet). Run it and confirm
   the expected import failure. *Gate: a real failing run, not a description.*
2. **T2 — Add the graph construct split** (independent of T3): edit
   `methods.json` (C7, C8, O6, L20, L21, M16), `build.py` (two arrays + two
   Cypher statements), add `queries/17-*.cypher` and `queries/18-*.cypher`.
3. **T3 — Implement `diagnose.py`** until `test_diagnose.py` passes. Pure
   `revise()` function so the proof can be asserted directly.
4. **T4 — Extend `verify.py`** with acceptance assertions for AC1, AC2 and the
   new query row counts; keep every existing assertion green.
5. **T5 — Rebuild and run the full battery**: py_compile, test_diagnose, build,
   run, verify, test_repeat; re-clone `anti-slop.rl`; rebuild the zip.
6. **T6 — Update `README.md`** with the new constructs, the CLI contract and
   the measured verification results.
7. **T7 — Independent mechanical acceptance check**: re-run every command in
   `acceptance.md`, record real output, and confirm the untouched repos.

T2 and T3 are independent; T4 depends on T2; T5 depends on T2+T3+T4; T6/T7
depend on T5. Files are disjoint between T2 and T3, so no merge conflict.
