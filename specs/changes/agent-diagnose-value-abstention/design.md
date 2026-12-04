# Design

## Construct ontology (the split is encoded, not just stated)

- `C7 value_created` — **resolved outcome**. Question: "Did this document cause
  the reader to act, decide, or save time?" Not observable from text. Zero
  `MEASURES` edges. `C7 ABSTAINS_ON O6`, where `O6` carries the reason:
  "requires (draft, stated intent, resolved outcome) triples; no such corpus
  exists; correlation with slop is untested (null)".
- `C8 ambiguity` — **text-internal**. Question: "Which spans leave meaning the
  reader must supply?" Measured directly by `M16`. `C8 PART_OF C3
  reader_burden`: ambiguity is one component of reader burden, not a synonym.
  M13 is left untouched so every pre-existing finding and aggregate stays
  byte-identical.
- `O6` is an `OutOfScope` node (existing label) so the abstention is a
  first-class graph node with a queryable reason, not a zero score.

New arrays: `construct_abstains` (`C7 → O6`), `construct_part_of`
(`C8 → C3`). New limits: `L20` "Cannot assess value created without a resolved
outcome", `L21` "Cannot fill an unfilled slot without inventing a claim".
`M16` carries both and `abstains: ['O6']`.

`M16` is a declared alias of the executed slot lane, not a second
implementation; `claim_strength: direct`, `executable: true`, no `marketed_as`.
That keeps `02-marketed-vs-measured` at 6 rows and `08-executed-findings-by-axis`
at 22 findings.

## diagnose.py contract

Input: `--text`, `--file`, or stdin; optional `--intent TEXT`; optional
`--answers JSON` (mapping slot `kind` → developer-supplied value). No other
flags. Reads no network, writes no files, calls no model.

Output (markdown, agent-friendly):

1. `## Ambiguity findings` — ranked by `RANK = owner, deadline, quantity,
   referent, evidence`. Only `axis='burden'` slots. `status` is `hard_gap`
   (no fill) or `vague` (fill with quality `vague`); concrete fills are omitted.
   Each row: kind, span, rule, status, the literal question to ask.
   **Slop-axis (`gloss`) slots are excluded entirely.**
2. `## Not assessed` — explicit abstention for `value_created` (with the exact
   reason and the `untested`/`null` note), plus a line that slop-likeness and
   authorship probability are off this surface by design.
3. `## Intent check` (only when `--intent` is given) — a short checklist the
   developer confirms. No score, no verdict.
4. `--answers`: `## Faithful revision`, `## Still unresolved`, and a
   `## Verification` block with the machine-checked proof.

### Faithful-revision algebra

`revise(text, analysis, answers) -> (revised, unresolved, proof)`:

- Candidate slots: burden-axis slots that are `hard_gap` or `vague` and whose
  `span` is not `<unstated>` and occurs literally in the text.
- For each unique `(span, kind)` with `kind in answers`, replace that span ONCE
  with `answers[kind]`. Longest span first. Never insert a new clause.
- `<unstated>` spans (e.g. `action:owner_missing`) cannot be substituted and are
  reported in `## Still unresolved` — asked, never filled.
- Concrete fills and slop-axis slots are never touched.

Proof (asserted in code, printed in output):

- `introduced_tokens = tokens(revised) - (tokens(original) UNION tokens(all
  supplied answers))` must be empty.
- `sentence_count(revised) == sentence_count(original)`.
- `new_numerals = numerals(revised) - numerals(original) - numerals(answers)`
  must be empty.

This is the mechanical guarantee behind "faithful revision adds no new claims".

## Why this is not a detector accuracy claim

No human-resolved value verdicts, no (draft, intent, outcome) triples, no
held-out source-diverse corpus, no >=2,000 provenance-backed instances, no
predeclared abstention under evaluation. The provenance gate abstains. The CLI
emits questions and abstentions, never predictive scores.
