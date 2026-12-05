# Acceptance — human evaluation instrument (2026-12-04)

## What was built

A human annotation instrument from real published pages in our own projects.
**Not a validation result.** No record has been adjudicated by a human; accuracy
against resolved outcomes and value created remain `null / untested`.

| Component | Evidence |
|---|---|
| Hash-only sampling frame | 174 real `index.html` pages from `antemuse.com`, `concept.cooking`, `ryancook.name`, `toslop.com`; 4 sources; 142 dev / 32 protected-final; splits disjoint by hash; frozen-eval exclusions 0 |
| Protected text tree | rebuilt by hash into `~/.hermes/cache/scratch/human-eval-protected/`, outside the published repo; no raw page text committed |
| Blank label records | 174 records, every resolution field `null`, no model/agent label present |
| Fail-closed assessor | returns `no_human_adjudication` with `accuracy_vs_resolved_outcomes: null`, `value_created: null`, `result: untested`, `scorer_constructed: false` |
| Raising-stub proof | a stub throwing on construction and every attribute is never consulted while abstained |
| Named abstention states | `no_human_adjudication`, `insufficient_provenance`, `insufficient_dev_source_diversity`, `single_class_dev`, `no_protected_final_eval`, `single_class_protected_final`, `not_calibrated`, `calibrated` — chained, not collapsed |
| Corpus validator | rejects missing fields, non-https URLs, bad dates, bad outcomes, duplicate ids, non-human adjudicators; tamper → reject → restore → green |
| Intervention yardstick | real `diagnose.py` published lane on before/after; identity control returns `improvement_not_verified` with `resolved: 0` |
| Negative control | 200 Qwen silver labels, 100/100 classes, majority baseline 0.5, label-defining field 1.0 — reported as a confound, inadmissible as ground truth |
| Feasibility ledger | 174 frame records, 0 adjudicated, bar 2,000, `can_any_subject_satisfy_bars: false`, exact `required_data` list |
| Cross-surface invariant | abstention asserted on `accuracy-and-value-audit.json`, `graph.json` audit findings, query 26 and rendered copy |

## Verification (measured)

| Gate | Result |
|---|---|
| `test_human_eval.py` before | 10 of 13 fail/error (RED) |
| `test_human_eval.py` after | **13/13 OK** |
| `test_clean_room.py` | OK after replacing literal host paths with `Path.home()` |
| All TDD suites | **25 / 25 pass** |
| `verify.py` | **65 / 65** |
| `test_repeat.py` | **10/10** on graph/info/parquet/results, bundle True |
| `python3 build.py` | succeeds; document family grew with the new spec records |
| Stale document hashes | 0 after the final settle |
| Fresh clone | builds, runs 32 named queries and passes every suite |

Two defects were found and fixed by the gates rather than by inspection: the
corpus validator initially treated a boolean `False` as a missing field, and the
new scripts initially carried literal host paths that broke the clean-room rule.

## Honest boundaries

- No human adjudication exists. The instrument is verified; the validation is not.
- Qwen weak labels are model-generated silver labels and are explicitly
  inadmissible as human ground truth. They are used only as a negative control.
- `vendor/fixtures.json` examples and authored stand-ins are smoke tests only.
- The intervention delta is a text-level proxy. It does not prove value created,
  truth of supplied values, or reader benefit; those stay explicit abstentions.
- No predeclared bar was lowered. `feasibility.json` names the single decision
  that needs a human: the source of real human adjudication.
- No `diagnose.py`, detector rule, guidance rule, CLI output, site copy or
  deployment change. No Devpost submission.
