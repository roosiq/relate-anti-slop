# Proposal — human evaluation instrument from our own projects

## Goal

Create the instrument that turns real published pages from our own projects into
**human-resolved** evaluation records. This is a tool a human adjudicator uses;
it is not a validation result. Accuracy and value created stay `null / untested`
until a human actually resolves the samples.

## Why this shape

The existing `accuracy-and-value-audit.md` records a structural gap: no human
adjudicator, no (draft, stated intent, resolved outcome) triples, no held-out
source-diverse calibration, no protected final set, and no 2,000 provenance-backed
instances. The `vendor/fixtures.json` examples are authored stand-ins, and the
Qwen files under `toslop-private-artifacts/` are **model-generated weak labels** —
inadmissible as human ground truth. Per the provenance-grounded-detection and
prototype-verification recipes, the correct response is to build the annotation
instrument and the negative-control diagnostic, not to fabricate labels.

## Predeclared basis (fixed before any labels exist)

- **Unit of resolution:** one published page / one flagged span (per-instance).
- **Resolution authority:** a named human adjudicator. Agent-generated verdicts,
  model scores, weak labels and pseudo-label self-training are explicitly excluded.
- **Required record fields (finished corpus):** record id, subject/excerpt,
  resolution source, https resolution URL, resolution date, ruling excerpt,
  verbatim flags for statement and ruling, outcome, intent adjudicated, pattern
  tags. Reject at load time on any missing field, non-https URL, duplicate id or
  empty ruling.
- **Minimum bars:** 2,000 provenance-backed adjudicated instances; verified
  controls with a declared denominator; held-out source-diverse calibration with
  at least two sources in dev; a protected final set with both outcome classes;
  at least 10 seeded stratified splits.
- **Named abstention states (chained, never collapsed into one boolean):**
  `no_human_adjudication`, `insufficient_provenance`, `insufficient_dev_source_diversity`,
  `single_class_dev`, `single_class_protected_final`, `no_protected_final_eval`,
  `not_calibrated`, `calibrated`. An uncomputable metric is `None`, never a constant.
- **Scorer proof:** a raising-stub scorer that throws on construction and on every
  attribute access must never be touched while any bar is unmet.

## Measurable yardstick for a guidance tool

Detector accuracy is the wrong yardstick for a tool that guides a user to improve
an artifact. The instrument measures the **intervention delta**: re-run the same
deterministic published-copy lane on the before and after artifact, count flagged
spans, report resolved / newly introduced / improvement verified, require a
positive net delta with no newly introduced flags, and fail closed otherwise.
This is a text-level proxy. It does not establish that value was created, that a
supplied value is true, or that a reader benefited; that world-level construct
stays an explicit `null / untested` abstention.

## Changes

- `research/human-eval/build_frame.py` — regenerates the hash-only sampling frame,
  blank label records and the feasibility gap ledger from real files in our own
  projects. Round-robin across (source, doc-type) groups; dev / protected-final
  splits; no raw text in the repo.
- `research/human-eval/sampling-frame.json`, `labels.blank.json`, `feasibility.json`
  — generated, hash-only.
- `research/human-eval/annotation-instrument.md` — published human rubric: what
  resolves the property, order probes, exclusion rules, where the protected text
  lives and how to produce `labels.resolved.json` (never published).
- `research/human-eval/assess.py` — fail-closed assessment, raising-stub proof and
  `--validate-corpus` mode enforcing every schema invariant.
- `research/human-eval/intervention.py` — intervention-delta measurement on two
  real artifacts, with the no-new-claims / no-new-numerals proof.
- `research/human-eval/negative_control.py` — naive-baseline diagnostic on the
  existing Qwen weak labels, explicitly labelled inadmissible as ground truth.
- `test_human_eval.py` — RED gate for all of the above plus a cross-surface
  assertion that the `null / untested` value survives in source JSON, graph store,
  query results and rendered copy.
- Update `accuracy-and-value-audit.md` / `.json` to record that the instrument now
  exists, without changing the abstention verdict.

## Non-goals / must not change

- No numeric accuracy, correlation, AUROC, base rate or value score is invented.
- No agent verdict, weak label, silver label or pseudo-label enters the frame.
- No raw page text is published; the protected tree lives outside the repo.
- No change to `diagnose.py`, detector rules, guidance rules or CLI output.
- No lowering of the predeclared bars; a fixture may relax a bar only as an
  explicit argument, never in the production config.
- No Devpost submission, deploy or publication step.

## Acceptance

- `test_human_eval.py`: RED (all fail) then GREEN.
- Full battery stays green; `verify.py` 65/65; repeat 10/10; 0 stale hashes.
- `assess.py` returns a named abstention with `accuracy_vs_resolved_outcomes: null`
  while the production label file is absent.
- `intervention.py` reports `improvement_not_verified` on an identity control.
- Feasibility ledger states the exact data required and is byte-stable across
  regeneration.
