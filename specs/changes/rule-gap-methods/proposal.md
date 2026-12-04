# Proposal — instantiate rule-to-gap methods in the graph

## Goal

Create `Method` nodes and connected edges that join executable `DetectorRule`
nodes to the declared `Pattern` nodes and the gaps they leave, so the graph
records the reconciliation explicitly. Where a gap cannot be reconciled,
instantiate an abstaining method that names the missing basis.

## Non-goals / must not change

- No `diagnose.py` output, detector regex, guidance rule, lexicon or CLI
  behaviour change. The runtime lanes stay byte-for-byte the same.
- No new `DetectorRule`, `Pattern`, `Construct`, `Limit`, `Assumption`,
  `Source`, `Precedent`, `Query` node beyond the one new named coverage query;
  the existing 125 rules, 93 patterns and 29 queries stay as measured.
- No construct conflation: no `authorship_triage` pattern becomes an executable
  rule, and no accuracy/value score is emitted.
- No raw draft text, raw published-page text or rendered CLI output in any node.
- No deployment, custom domain, public repo, commit, push or Devpost entry.
- The abstention on accuracy and value created stays `null / untested`.

## Affected paths

`methods.json` is untouched; new methods are added as a `gap_methods` family in
`sor.py` and created with the `Method` label by `build.py`. New edge families
and their `UNWIND` statements live in `sor.py` / `build.py`. A named query
`30-rule-gap-coverage.cypher` makes the connections auditable through
`run.py`.

## Acceptance

1. RED suite `test_rule_gap_methods.py` fails before, passes after.
2. Four gap-reconciliation methods exist with the declared properties.
3. `DERIVES_FROM`, `GUARDED_BY`, `ADDRESSES`, `BINDS_RULE`, `ABSTAINS_ON`,
   `REQUIRES`, `LIMITED_BY`, `DOCUMENTED_IN` and `USES_METHOD` edges connect the
   new methods, the existing rules, patterns and evidence.
4. The unreconcilable gap is a method with `status: ABSTAIN`, `abstains: true`,
   `graph_sourced: false` and no numeric value property.
5. Authorship-triage patterns never reach a `DERIVES_FROM` edge.
6. Full battery green: all TDD suites, verify checks, 10/10 repeatability,
   0 stale hashes, bundle equivalence, and the derived figures re-rendered with
   the new measured counts.
