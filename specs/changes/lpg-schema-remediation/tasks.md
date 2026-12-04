# Tasks — LPG schema remediation

1. RED suite `test_lpg_schema_remediation.py` — 17 postconditions, all failing.
2. Probe `CREATE CONSTRAINT` / `CREATE INDEX` in a scratch clone (batch DDL).
3. Rename colliding pattern ids `C10`/`L10`; regenerate the registry.
4. Add `uid`, declared constraints/indexes, `build_id`, persisted source
   provenance, uniform Method fields and build-time integrity gates in build.py.
5. Split overloaded relationship types; drop reciprocal EVIDENCES edges;
   introduce `:Axis` nodes and `MAPS_TO` edges.
6. Replace derived Q-id literals with stable query stems; widen query 26;
   separate ADDRESSES status/role; type Precedent.revision as an integer.
7. Write `SCHEMA.md` and integrity queries 31/32.
8. Rebuild, run 32 queries, clone, run the RED suite and every TDD suite,
   verify, repeat, re-render figures, settle and refresh the bundle.
