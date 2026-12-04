# Acceptance — rule-gap methods (2026-12-04)

## What was instantiated in the graph

- Four `Method` nodes, family `gap_reconciliation`: `M19` declared-to-executable
  rule provenance, `M20` claim-support tier adoption gate (`open_decision`),
  `M21` negative-control guard binding, `M22` resolved-outcome basis
  abstention (`status: ABSTAIN`, `abstains: true`, `graph_sourced: false`,
  `basis_status: absent`, no numeric value property).
- 5 `DERIVES_FROM` edges (`DR056`/`DR057`→`W06`, `DR055`→`W08`,
  `DR053`/`DR054`→`A01`) each with a fidelity flag and an honest note about
  the lost grammar.
- 4 `GUARDED_BY` edges binding negative controls (`X06`, `L01`, `X04`) to
  `DR056`/`DR055`.
- 40 `ADDRESSES` edges: all 22 `claim_support` patterns to `M20`, all 15
  `negative_control` patterns to `M21`, and the measured gap patterns
  `A03`/`A01` to `M19`/`M21`.
- 7 `BINDS_RULE` edges from `M19`/`M21` to the five rules they govern.
- 1 `ABSTAINS_ON` edge (`M22`→`O6`), 7 `REQUIRES`, 10 `LIMITED_BY`,
  9 `DOCUMENTED_IN` and 6 `USES_METHOD` edges joining the new methods to
  assumptions, limits, hashed documents and named queries.
- Named query `30-rule-gap-coverage.cypher` returns 7 rows through `run.py`.
- The research note and the three spec files are now hashed `Document` nodes.

## RED gate (real)

`test_rule_gap_methods.py` before the change: **6 failures + 1 error**
(methods absent, 0 derivations, 0 method-to-rule edges, 0 guards, M22 missing,
coverage query empty, RG7 indexing an empty result). After: **8/8 OK**.

A real regression surfaced during integration: adding `USES_RULE` edges from
the new methods made named query 29 return 132 rows instead of 125 and broke
3 assertions in `test_graph_resident_rules.py`. Fixed by giving governance
bindings their own `BINDS_RULE` relationship, so `USES_RULE` keeps its exact
runtime meaning ("the 125 rules the CLI loads read-only").

## Verification commands and measured results

| Gate | Command | Result |
|---|---|---|
| Syntax | `python3 -m py_compile sor.py build.py test_rule_gap_methods.py` | PASS |
| Build | `python3 build.py` | `anti-slop-method-graph-v0.8`, **803 nodes / 878 rels**, sum_ok True |
| Named queries | `python3 run.py` | **30 ok / 0 failed**, Q30 = 7 rows |
| Clone | `relate clone ./store ./anti-slop.rl` | PASS |
| RED suite | `python3 test_rule_gap_methods.py` | **8/8 OK** |
| All TDD suites | 21 `test_*.py` | **21 / 21 pass** |
| Acceptance assertions | `python3 verify.py` | **65 / 65 pass** |
| Repeatability | `python3 test_repeat.py` | **10/10** on graph/info/parquet/results, bundle True |
| Figures | `python3 assets/build_flow_diagram.py` | 2 PNGs re-rendered at 1320x800 / 1320x700, both vision-checked clean |
| Contrast | generator WCAG check | 9/9 tokens >= 4.5 |
| Citation check | `sources.py verify research/relate-knowledge-gap-analysis.md` | citations OK |

## Honest boundaries

- **No runtime behaviour changed.** `diagnose.py`, all 125 `DetectorRule`
  nodes, all 14 `GuidanceRule` nodes, the lexicons, the CLI output and the site
  are untouched. `M19`/`M20`/`M21` are governance methods, not executed lanes.
- **No construct conflation.** No `authorship_triage` pattern has a
  `DERIVES_FROM` edge to any rule (asserted by RG5). Negative controls stay on
  their own axis.
- **The unreconcilable gap stays an abstention.** `M22` records the missing
  basis in plain language; accuracy and value created remain `null / untested`.
  No resolved-outcome corpus was invented.
- **Hash-only.** No raw draft or published-page text in any node; new node
  properties are ids, flags, short notes and hashes.
- `graph_sourced: false` is explicit on `M22` so the graph does not imply a
  capability it does not have.
- No deployment, custom domain, public repo, commit, push or Devpost entry.
- Counts in `research/relate-knowledge-gap-analysis.md` describe the
  pre-change measurement; that note carries a superseded-counts pointer here.
