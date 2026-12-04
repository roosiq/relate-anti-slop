# Acceptance — LPG schema remediation (2026-12-04)

## All 15 findings remediated

| ID | Fix | Postcondition |
|---|---|---|
| F11 | `CREATE CONSTRAINT ... REQUIRE n.uid IS UNIQUE` + `CREATE INDEX ... ON (n.id)` for all 28 labels in `build.py`; build fails on duplicate `(label,id)` or duplicate `uid` | `SHOW CONSTRAINTS` = 28 rows; 0 duplicate ids/uids |
| F12 | Globally unique `uid` (`label:id`); WikiPage ids → `WPxx`, Audit ids → `AUD1/AUD2`, Pattern ids `C10`/`L10` → `PC10`/`PL10` | 0 cross-label id collisions (803→816 nodes, all distinct ids) |
| F05 | `gap_methods` merged into `methods`; one CREATE with a common property set; `graph_sourced` declared on all 22 | 1 keyset variant; `MATCH (m:Method)` = 22 |
| F01 | `sor.py` qmap uses query **stems**, resolved to ids in `build.py`; derived Q ids are display-only | no literal `Q\d\d` in `sor.py` |
| F02 | 5 overloaded types split into 43 single-domain types | `queries/32` shows 0 overloaded types |
| F03 | `Source.accessed` / `ledger_id` persisted; `Document.build_id` and `Query.build_id` content-derived | 0 missing provenance fields |
| F04 | `queries/26` rewritten as `MATCH (n) WHERE n.abstains = true`; `verify.py` asserts 3 rows | 3 abstaining nodes, all with null `value` |
| F06 | 7 `:Axis` nodes; `ON_AXIS` → Axis; 3 `MAPS_TO` → Construct | 7 / 28 / 3 measured |
| F07 | manifest `methods` = 22, `gap_methods` removed; `SCHEMA.md` documents the partition | manifest agrees with Cypher |
| F08 | `executed_lane` + `graph_resident_rules` declared on every Method | 22/22 present |
| F09 | `Query.row_count` versioned with `build_id` | 32/32 present |
| F10 | `ADDRESSES` has separate `status` and `role` | 40/40 have `role` |
| F13 | reciprocal `EVIDENCES` edges removed | 0 `EVIDENCES` edges |
| F14 | scalar FK properties documented as **derived** in `SCHEMA.md`; build-time drift assertion | 0 mismatches |
| F15 | `Precedent.revision` now integer; ISO-8601 date forms declared; hardcoded literals preserve determinism | 3/3 integers |

`SCHEMA.md` carries the full identity, domain/range, abstention, derived-value
and determinism contract plus the v0.9→v1.0 relationship-name migration table.
Historical change specs under `specs/changes/` were left intact as records.

## Verification (measured)

| Gate | Result |
|---|---|
| RED `test_lpg_schema_remediation.py` before | 16 failures + 1 error (17/17 fail) |
| RED after | **17/17 OK** |
| Build | `anti-slop-method-graph-v0.8`, **816 nodes / 880 rels**, manifest sum_ok True |
| Named queries | **32 ok / 0 failed** |
| `relate clone ./store ./anti-slop.rl` | PASS |
| All TDD suites | **22 / 22 pass** |
| `verify.py` | **65 / 65 pass** |
| `test_repeat.py` | **10/10** on graph/info/parquet/results, bundle True |
| Integrity queries 31/32 | executed by `run.py` |
| `SHOW CONSTRAINTS` / `SHOW INDEXES` | 28 constraints; `id` indexes declared |
| Relationship overloading | 43 types, **0** with >1 (source,target) pair |
| Stale hashes | 0 |
| Figures | re-rendered at 1320x800 / 1320x700, vision-checked clean |

## Honest boundaries

- **No runtime behaviour changed**: `diagnose.py`, all 125 `DetectorRule`
  nodes, 14 `GuidanceRule` nodes, lexicons and CLI output are untouched.
  `USES_RULE` still means exactly the 125 runtime-loaded rules; governance
  bindings use `BINDS_RULE` (deliberate deviation from F05's "one
  method→rule type" suggestion, because merging them breaks query 29 and
  three graph-resident-rule assertions).
- Accuracy and value created remain `null / untested`; no held-out human
  review exists. `M22` stays `graph_sourced: false`.
- Hash-only, no wall-clock timestamps, runtime store read-only, no raw draft
  or published-page text in nodes.
- No deployment, custom domain, public repo, commit, push or Devpost entry.
