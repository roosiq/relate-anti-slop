# Accuracy and value audit — not just code validity

**Verdict: ABSTAIN on construct validity.** Accuracy against resolved outcomes
is `null` / `untested`. The measured diagnostics below are real numbers, but
they are measured on the wrong input distribution and against research labels,
not human-resolved verdicts. Code validity (8/8 tests, 22/22 assertions,
10/10 repeatability) says nothing about whether the tool measures what it
claims to measure.

**Adjudicator: agent-adjudicated — NOT human-reviewed.** No independent
reviewer was dispatched.

Durable machine-readable record: `accuracy-and-value-audit.json` (v0.1,
2026-12-03). Unit of resolution: per developer draft.

## Why accuracy is untestable with available data

The 26 real examples are **complaint excerpts about slop**, not the artifacts
that caused the harm. Their `reader_burden` / `slop_not_burden` /
`clear_control` axis labels are research classifications, not resolved
outcomes. The tool's intended input is a developer's draft. No human-resolved
verdicts, no (draft, stated intent, resolved outcome) triples, no held-out
source-diverse calibration, no protected final set, no ≥2,000
provenance-backed instances. A numeric placeholder would fabricate evidence.

A search of `/orig-host` for `*challenge*.jsonl`, `*verdict*.json` and
`*gold*.json*` returned only unrelated worktree-merge and ontology-swarm gold
files. **No locally available corpus resolves value created or reader burden
per draft** — this is a structural gap; further retrieval lanes will not change
the abstention state.

## Test 1 — trivial-baseline confounds (accuracy)

Balanced accuracy separating `axis == reader_burden` on 26 examples
(14 positives / 12 negatives; chance = 0.500):

| Predictor | Balanced accuracy |
|---|---|
| **The detector firing** | **0.512** (sensitivity 0.357, specificity 0.667) |
| Trivial: contains a first-person pronoun | 0.554 |
| Trivial: contains an action verb | **0.661** |
| Trivial: word count over median | 0.423 |
| Trivial: more than one sentence | 0.315 |

Two trivial baselines beat the detector. Sensitivity is 0.357 — it misses 9
of 14 examples carrying the target. This is the classic confound where a
detector separates the label's definition (a corpus of obligation-sounding
complaint sentences) rather than the construct.

## Test 2 — value against a generic 3-question checklist

Baseline: a tool that always asks "who / when / which items" with no spans.

| Axis | n | diagnose findings | generic questions | Docs with zero findings |
|---|---|---|---|---|
| `clear_control` | 3 | **1** | 9 | 2 |
| `reader_burden` | 14 | 11 | 42 | **9** |
| `slop_not_burden` | 9 | 7 (artifacts) | 27 | 6 |

The tool's one measurable advantage is **specificity**: it is 9× quieter than
a generic checklist on clean drafts. That is genuinely valuable for an
in-editor tool (developers ignore noisy tools). But it is silent on 9 of 14
documents carrying the target, and its 7 findings on complaint prose are
measurement artifacts. **Value is low false alarms, not finding burden.**

## Test 3 — finding-level adjudication (agent-adjudicated)

Of 19 non-filled ambiguity-surface findings (2 `gloss` findings are excluded
from the diagnose surface by design):

- 9 `actionable_draft_ambiguity`
- 1 `false_positive` (`c_email`: "I will sign Friday" is an explicit owner and
  date, yet `owner='i'` was flagged as weak)
- 9 `complaint_prose_artifact` (pronouns/quantifiers in first-person
  complaints or quoted slop specimens)

Finding-level precision on this corpus: **0.474**. All 9 actionable findings
come from the authored `reader_burden_challenge.v1.jsonl` fixtures (8) plus one
real quoted manifesto line (1). **Zero come from the workplace complaint prose
that motivated the work.** The `verbatim` flag means verbatim-from-source, not
real-world provenance.

## Test 4 — STAND-IN mechanical recall (fixtures, NOT accuracy evidence)

8/9 known authored slots caught on 8 tiny probes. P5 missed the referent; P6
("review this 2,000-word document and tell me what it means") fired two
*spurious* owner/deadline findings instead of recognising a
proportion/distill-meaning problem; P7 (rework) and P8 (task mismatch) fired
zero. There is no lane for wall-of-text, distill-meaning, redo-work or
task-mismatch complaints — the lane either stays silent or misfires on generic
obligation slots.

A fixture authored by and for the same rule engine cannot expose
under-scoping. This is a smoke test only, not accuracy evidence.

## What would actually answer the question

1. ≥2,000 provenance-backed `(draft, stated intent, resolved outcome)`
   instances, each with an https resolution URL and date.
2. Held-out source-diverse calibration and a protected final evaluation set.
3. Predeclared abstention states and an absolute quality floor.
4. Independent human adjudication with a written rubric — agent-adjudicated
   is not human-reviewed.
5. A value measure independent of the text features that define slop,
   otherwise the correlation is definitional (already measured: r = -0.8107
   for a value proxy built from the same feature family).

## Revisited — guiding improvements, not classifying (2026-12-03)

The owner reframed the goal: **guide a developer to make improvements based on
the parsing results**. That changes the yardstick from "did the parser classify
correctly" (the tests above, which came out badly) to "did the draft get better
because of the output". The detector-accuracy findings above **stand unchanged**;
they answer a different question.

**New measurable outcome** — re-parse the revised draft with the same
deterministic lane and compare open ambiguity slots:

- Worked example: "Several things need to be handled soon." → two developer
  values → "Three migration items need to be handled by Friday." Open slots
  **3 → 1**, net improvement **2**, resolved `[deadline/soon, quantity/several]`,
  newly introduced `[]`, faithful `True`, `improvement_verified = True`. The
  unstated owner stays asked, not invented.
- STAND-IN set of 6 developer-like drafts: mean net improvement **1.17**,
  **4/6 verified**, **6/6 faithful**, 2 newly-introduced slots total.
- Fail-closed: a vague supplied answer (`soon-ish`) leaves open slots unchanged
  and reports `improvement_verified = False` instead of claiming success. 2/2
  vague-answer cases correctly rejected.

**Real defect found by testing it:** `WEAK_OWNERS` contains `team`, so a
concrete supplied owner such as "the platform team" is re-flagged as weak.
That is why 2 of 6 STAND-IN cases were rejected despite a genuine improvement.
The tool now emits an explicit `Lane limitation` explanation and keeps the
verification bar strict — the bar was **not** lowered to make the numbers look
better.

**What this does NOT establish:** it measures ambiguity reduction in the text
on authored developer-like drafts, not whether the developer produced a better
document in the world, whether the supplied values are true, or whether any
reader benefited. `value_created` remains `null` / `untested`. Adjudicator:
machine-measured (deterministic re-parse), NOT human-reviewed.

## Honest limits

- BA 0.512 is measured against research axis labels on complaint excerpts,
  not against resolved outcomes on developer drafts.
- The tool was evaluated on the wrong input distribution; its intended input
  is a developer draft, and the only real corpus is complaint prose.
- No independent reviewer was dispatched for this audit.
- Nothing here upgrades the `value_created` correlation from `null` /
  `untested`, and nothing was deployed, published, pushed or submitted.


## Human evaluation instrument (2026-12-04)

`research/human-eval/` now holds a hash-only sampling frame built from real
published pages in our own projects, blank human-adjudication records, a
fail-closed assessor with named abstention states, the guidance intervention
yardstick and a negative-control diagnostic. `build_frame.py` reconstructs the
texts into a protected tree outside the repo; no raw page text is published.

**The abstention verdict is unchanged.** No record has been resolved by a human;
accuracy against resolved outcomes remains `null / untested`. The Qwen weak-label
files are model-generated and inadmissible as ground truth. See
`specs/changes/human-eval-instrument/proposal.md` for the predeclared bars.
