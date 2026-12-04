# Tasks

- [ ] T1 RED: write `test_system_of_record.py` asserting the new node/edge
      families exist, no raw text is stored, and the connected path resolves.
- [ ] T2 Add `collect_sor(g)` and new `g` keys to `build.py`; add self-contained
      `BUILD_CYPHER` statements; bump `graph_version` to v0.5; replace the
      fragile `nodes`/`edges` manifest comprehensions with explicit key sets.
- [ ] T3 Add `queries/24-runtime-finding-to-evidence.cypher` and
      `queries/25-system-of-record-coverage.cypher`.
- [ ] T4 Add acceptance assertions to `verify.py` (families present, no raw
      text, abstention gates unchanged, connected path non-empty).
- [ ] T5 Update `README.md`, `HACKATHON.md`, `SUBMISSION.md` counts and add the
      system-of-record section.
- [ ] T6 Full battery: py_compile, 6 TDD suites, build, 25 queries, clone,
      verify, 10x repeat, citation QA, guarded zip.
