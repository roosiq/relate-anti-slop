# Proposal — remediate all 15 LPG schema audit findings

## Goal

Apply every finding from `/orig-host/relate-lpg-schema-audit.md` (F01–F15) to
the anti-slop Relate store: declared uniqueness constraints and indexes, a
globally unique identity key with no cross-label id collisions, one meaning per
relationship type, homogeneous `:Method` schema, persisted source provenance,
a label-agnostic abstention gate, stable build keys, an explicit `:Axis`
ontology, and corrected derived/typed values.

## Non-goals / must not change

- No `diagnose.py` output, detector regex, guidance rule or CLI behaviour change.
- No accuracy or value-created score; the abstention stays `null / untested`.
- No raw draft/published-page text in nodes; hash-only stays.
- No wall-clock timestamps (10/10 repeatability must stay green).
- No deployment, custom domain, public repo, commit, push or Devpost entry.
- Runtime store stays read-only; `M22` stays `graph_sourced: false`.

## Design decisions

- **Identity**: composite `(label,id)` plus a globally unique `uid` (`label:id`),
  declared with uniqueness constraints and an `id` index per label. The 16
  cross-label collisions are eliminated by renaming the colliding WikiPage,
  Audit and two Pattern ids at the source, not by a post-build rewrite.
- **Relationships**: one domain/range per type; the minority families get
  distinct names. The reciprocal `EVIDENCES` duplicate is removed.
- **`:Method`**: merge `methods` + `gap_methods` into one family with a common
  property set, so the manifest and `MATCH (m:Method)` agree at 22.
- **`USES_RULE` vs `BINDS_RULE`**: kept distinct deliberately. Merging them
  would make query 29 return 132 rows and break three graph-resident-rule
  assertions; F02 is satisfied by giving each type one meaning.

## Affected paths

`build.py`, `sor.py`, `research/build_pattern_registry.py` (2 ids),
`queries/17,22,26,28,30,31,32`, `verify.py`, `test_system_of_record.py`,
`assets/build_flow_diagram.py`, `SCHEMA.md`, `specs/changes/lpg-schema-remediation/`.

## Acceptance

RED suite `test_lpg_schema_remediation.py` fails before, passes after; all TDD
suites, verify checks, 10/10 repeatability, 0 stale hashes, bundle equivalence,
and re-rendered figures with the new measured counts.
