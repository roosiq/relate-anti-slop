# Design — graph-resident detection rules

## Before
`diagnose.py` held `CLAIM_PATTERNS` (5 kinds, 53 regexes), five compiled
structural regexes, `STYLE_PATTERNS`, and `STYLE_GLOSSARY` as Python constants.
`main()` queried the store only for `GuidanceRule` fixes and provenance. The
graph was a catalogue, not a computation.

## After
`research/detector-rules.json` is the canonical rule file (125 rules: 57
published-copy, 68 writing-style; families lexicon 88, structural 6, glossary
31). `sor.py` collects it into `g['detector_rules']` plus `g['method_rule']`
edges. `build.py` creates `(:DetectorRule)` nodes and
`(:Method)-[:USES_RULE]->(:DetectorRule)` relationships.

At runtime `diagnose.load_detector_rules(graph)` runs
`queries/29-detector-rules.cypher` (read-only) and returns compiled rule groups:
`claim_patterns`, `claim_rank`, `structural`, `style_patterns`, `style_glossary`.
`claim_audit`, `structural_claim_findings`, `style_audit` and `revise_style` are
a deterministic interpreter over those groups. `main()` loads them once for the
`--graph` store and fails closed when the query returns nothing.

Direct library calls (`claim_audit(text)` from tests and the evidence builders)
lazy-load the same rules from the default `anti-slop.rl` store. There is no
Python fallback containing the regexes.

## Honest boundary
Matching is still Python `re`; Relate does not execute regex. The *rule set* is
graph-resident and the runtime loop is dependent on it: an ablation that deletes
a node breaks the output. Sentence splitting, word counting and numeral checks
remain procedural helpers, not detection rules. The `Detector` nodes are updated
to `graph_sourced=true` / `implementation='cypher-loaded-regex'`.

## Falsification
Clone `store/` to a scratch dir, `DETACH DELETE` one `DetectorRule`, run the CLI
on a probe containing only that rule's phrase, and assert the finding vanishes.
A flat-file reimplementation is still possible in principle for any
deterministic program; the claim is about the shipped runtime path, not about
the impossibility of a rewrite.
