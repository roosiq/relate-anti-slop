# Human annotation instrument — anti-slop published copy

**This is an instrument, not a result.** No record has been resolved by a human.
Accuracy and value created remain `null / untested`. See
`../../accuracy-and-value-audit.md`.

## What resolves the property

The unit of resolution is one published page (or one flagged span within it). The
authority is a **named human adjudicator**. The tool's own flags, the Qwen weak
labels under `toslop-private-artifacts/`, and any model score are explicitly NOT
resolutions. A record with no human adjudicator, https resolution URL, resolution
date and ruling excerpt is inadmissible at load time.

## Where the text lives

The sampling frame (`sampling-frame.json`) is hash-only. Each record's
`text_location` points to a protected tree at
`~/.hermes/cache/scratch/human-eval-protected/<sha256>.html`, rebuilt
by `build_frame.py` and **excluded from publication**. The source pages in our
own projects stay read-only. No raw page text is committed to this repo.

## The adjudication operation

1. Start from `labels.blank.json`, one blank record per sampled page. Every
   resolution field is `null`.
2. Randomise the order. Duplicate a fraction of items as **order probes**; each
   probe records `order_probe_of` pointing at its first occurrence. Disagreement
   between an item and its probe stops the batch before the full budget is spent.
3. For each item the human reads the protected page and records:
   - `statement_excerpt` (verbatim span) and `statement_is_verbatim`;
   - `resolution_source`, an https `resolution_url`, `resolution_date`, and a
     verbatim `ruling_excerpt` with `ruling_is_verbatim`;
   - `outcome` in `true` / `false` / `control`, and `intent_adjudicated`;
   - `pattern_tags`, `adjudicator`, `adjudicator_type: "human"`.
4. **Exclusions, not classes:** `unclear` and inter-rater disagreement are
   exclusions. Never coerce them into an outcome. Verified controls carry a
   declared denominator.
5. Write the finished records to `labels.resolved.json` (never published), then
   run `assess.py --validate-corpus labels.resolved.json` before admitting it.
6. Only then run `assess.py`. It returns a named abstention state until every
   predeclared bar is met: 2,000 provenance-backed adjudicated instances,
   verified controls, held-out source-diverse calibration (at least two dev
   sources), a protected final set with both outcome classes, and at least ten
   seeded stratified splits.

## The measurable yardstick for this tool

anti-slop guides a user to improve an artifact, so detector accuracy is the
wrong yardstick. `intervention.py BEFORE AFTER [SUPPLIED_VALUES_JSON]` re-runs the
same deterministic published-copy lane on both artifacts and reports resolved,
newly introduced and `improvement_verified`. It fails closed: no positive net
delta, any newly introduced flag, any new numeral, or any token outside the
original plus human-supplied values means `improvement_not_verified`.

That is a **text-level proxy**. It does not establish that value was created,
that a supplied value is true, or that a reader benefited. The world-level
construct stays an explicit `null / untested` abstention on every surface.

## Negative control

`negative_control.py` reports what a naive baseline measures on the existing
Qwen silver labels. Those labels are model-generated, inadmissible as human
ground truth, and the result is a confound by construction. It is included so a
high-looking number is never mistaken for validation.

## Predeclared bars are not lowered

`feasibility.json` is a regenerable gap ledger. It states that the frame has
fewer than 2,000 records and zero adjudications, so no subject can currently
satisfy the bars. Adding retrieval lanes does not change that. The single
decision that needs a human is the source of real human adjudication; the
instrument, inventory and negative control do not depend on it.
