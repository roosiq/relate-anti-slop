# Tasks — withdraw W06

1. RED `test_w06_false_positive_fix.py` with real wiki-derived participle
   sentences, positive controls for lexicon inflation / A01 / W08, a graph
   assertion on DET02 and a durable-record assertion. Verify RED (8 failures).
2. Investigate and reject the newline-split hypothesis with a measured probe
   (213 -> 282), establishing the real root cause: construct conflation plus
   an unmitigated documented false-positive risk.
3. `diagnose.py`: remove the W06 emission from `structural_claim_findings`;
   document the withdrawal in its docstring.
4. `sor.py`: mark DET02 `implementation='withdrawn'`, `graph_sourced=False`,
   update its note; extend the DR056/DR057 `DERIVES_FROM` fidelity notes.
5. `test_site_content_fixes.py` SF3: assert the withdrawal instead of the old
   behaviour, with the measured justification in a comment.
6. Write this spec's proposal, tasks and acceptance (hashed Documents).
7. GREEN; full battery; `verify.py`; repeat; final settle build LAST; figures;
   0 stale hashes.
8. Re-run the published-copy lane over the 257 published notes and compare
   before/after. Mirror to the public repo and verify a fresh clone.
