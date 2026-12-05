# Tasks — human evaluation instrument

1. Write `test_human_eval.py` with 13 postconditions. Verify RED (10 fail).
2. Write `specs/changes/human-eval-instrument/proposal.md` with the predeclared
   basis, bars, abstention states and non-goals before any code.
3. Build `research/human-eval/build_frame.py`: hash-only sampling frame from real
   published pages in our own projects; protected text tree outside the repo;
   blank labels; feasibility gap ledger. Deterministic, no raw text published.
4. Write `assess.py`: chained named abstention states, raising-stub scorer proof,
   `--validate-corpus` schema enforcement.
5. Write `intervention.py`: guidance intervention delta with faithfulness proof
   and fail-closed verdict.
6. Write `negative_control.py`: naive-baseline confound on Qwen silver labels,
   explicitly inadmissible as ground truth.
7. Write `annotation-instrument.md` (the published human rubric).
8. Update `accuracy-and-value-audit.md` / `.json` without changing the abstention.
9. GREEN `test_human_eval.py`; full battery; verify 65/65; repeat 10/10; final
   settle build; 0 stale hashes.
10. Mirror to the public repo, push, verify a fresh clone builds and passes.

Safe to parallelise: none — all tasks share the hashed-document rebuild cycle.
