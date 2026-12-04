# Proposal — make the graph the system of record for anti-slop

## Goal

Anything relevant to the task of anti-slop is represented in the persistent
Relate graph, not only the declared method catalogue. Currently the graph holds
methods, constructs, sources, limits, abstentions, findings, guidance rules and
real published pages, but the project's own evidence (accuracy/value audits, 23
named query results, verification and repeatability records, the user-facing
contract, and the five executed user-journey runs) exists only as flat files.

## Non-goals

- Do not store raw user drafts, raw published page text, or rendered CLI output
  as node properties. Store hashes, detected spans, rules, statuses and numbers.
  This matches `published-pages-evidence.json`, which already records hashes
  only.
- Do not add a live write path that mutates the judge-inspectable
  `anti-slop.rl` during a normal CLI run. Runtime stays read-only by default.
- Do not import tooling (build.py, run.py, tests, diagram scripts, zip scripts)
  as anti-slop knowledge. Those are machinery, not evidence.
- Do not claim accuracy against human-resolved outcomes or a value-created
  correlation. Both remain `null` / `untested`.
- Do not push, publish, deploy or submit.

## Success criteria

1. Every anti-slop-relevant artifact outside the graph is represented by a node
   with a hash or a measured number, plus at least one relationship into the
   existing declared catalogue.
2. A single Cypher query traverses from an executed run's finding to its
   `GuidanceRule`, `Construct`, `Method`, `Limit` and `Source`.
3. No node property contains raw draft text, raw page text or a rendered section
   header.
4. All existing invariants survive: 23 named queries, all TDD suites, 10/10
   repeatability, bundle equivalence, negative control, abstention gates.
5. A coverage query reports which source files are represented and which are
   deliberately excluded, with reasons.
