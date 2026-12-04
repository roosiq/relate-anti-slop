# Tasks — rule-gap methods

1. Write the RED suite `test_rule_gap_methods.py`; run it and record real failures.
2. Write `queries/30-rule-gap-coverage.cypher`.
3. Add the gap-reconciliation method and edge families to `sor.py`, including
   the research note as a hashed `Document`.
4. Add `gap_methods` to `NODE_KEYS` and the new `UNWIND` statements to
   `BUILD_CYPHER` in `build.py`.
5. Rebuild, run all named queries, clone the single-file store, and run the RED
   suite plus every existing suite.
6. Re-render both flow diagrams from the live counts and vision-check them.
7. Record measured results in `acceptance.md`, add the superseded-counts note to
   `research/relate-knowledge-gap-analysis.md`, settle the graph, refresh the
   bundle.
