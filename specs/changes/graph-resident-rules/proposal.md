# Proposal — graph-resident detection rules

Owner request (2026-12-04): "let's work on improving the score before submission".

## Goal
Make the Relate graph computationally load-bearing for the main use case, by
moving the executable detection rules out of Python constants and into
`DetectorRule` nodes that `diagnose.py` loads via read-only Cypher at runtime.

## Why
`research/relate-value-audit.md` measured a negative result: deleting 333 of
648 nodes changed no CLI output, 6 of 28 queries ran at runtime, and a flat
`methods.json` shim reproduced the output. That caps the 30-point "Relate and
connected context" criterion. `research/score-levers.md` ranks the fix as the
highest-ceiling lever (+5-8).

## Non-goals
- No publication, push, `relate` topic tag or Devpost submission. Those remain
  explicit owner decisions.
- No validation claim, no human-resolved corpus, no accuracy number.
  `accuracy_vs_resolved_outcomes` and `value_created_correlation` stay null.
- No change to the site, brand, name, deployment, or the ambiguity reader-burden
  lane (`vendor/pipeline.py` stays as-is).
- No graph write at runtime. All Cypher remains read-only.

## Acceptance criteria
1. `research/detector-rules.json` holds all executable detection rules, each
   with `id/kind/axis/family/role/regex/replacement/rank/method_id/source`;
   every regex compiles.
2. The Relate store has one `DetectorRule` node per rule, joined by `USES_RULE`
   from Method M17 / M18. Query `29-detector-rules.cypher` returns them all.
3. `diagnose.py` contains no hardcoded detection lexicon or compiled structural
   regex. It loads rules from the store and fails closed if the query is empty.
4. CLI output on the four captured baselines is **byte-identical** to
   `research/graph-rules-baseline.json` (no regression).
5. **Falsification / ablation:** deleting one `DetectorRule` node in a cloned
   store removes that finding from CLI output. Editing a rule's regex in a
   cloned store changes which spans are flagged. If either fails, the change is
   cosmetic and earns nothing.
6. All 14 existing TDD suites stay green; new `test_graph_resident_rules.py`
   goes RED then green; `verify.py` gains GR gates.
7. `research/relate-value-audit.md` carries a prominent REMEDIATED note pointing
   at this change, without deleting the negative result.
8. `README.md` answers the official template (Mode / Why / What the graph models
   / Where the data lives) and discloses AI-assisted development and reused code.

## Affected paths
`research/detector-rules.json`, `research/graph-rules-baseline.json`, `sor.py`,
`build.py`, `queries/29-detector-rules.cypher`, `diagnose.py`, `verify.py`,
`test_graph_resident_rules.py`, `test_relate_integration.py`, `README.md`,
`HACKATHON.md`, `SUBMISSION.md`, `UNSLOP.md`, `research/relate-value-audit.md`,
`research/hackathon-scorecard.md`, `research/score-levers.md`, `DEMO.md`.

## Verification commands
`python3 build.py`, `python3 run.py`, `relate clone ./store ./anti-slop.rl`,
all 15 `test_*.py` suites, `python3 verify.py`, `python3 test_repeat.py`,
`python3 make_zip.py`, plus the ablation script in `test_graph_resident_rules.py`.

## Must not change
No product behaviour change visible to a reader of the CLI output. No invented
facts, owners, deadlines, metrics or sources. No numeric abstention sentinel.
No public repo or submission.
