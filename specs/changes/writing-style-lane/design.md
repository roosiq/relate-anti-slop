# Design — writing-style lane

## Third construct, separate from the other two
`C10 writing_plainness` + `M18 Plain-language style check`, with four
`GuidanceRule` nodes (`axis='writing_style'`): `jargon`, `long_sentence`,
`passive`, `hidden_verb`. `methods.json` is read generically by `build.py`, so
these are ordinary catalogue entries. Query 27 loads them read-only at runtime;
the CLI fails closed if the store is missing, as the other lanes do.

## Detection (deterministic, no model)
- **jargon**: a curated phrase glossary from plain-language guidance
  (plainlanguage.gov / ISO 24495-1, already in the citation ledger).
- **long_sentence**: more than 25 words between sentence boundaries.
- **passive**: a conservative `be + past-participle` heuristic on a small
  participle list; flagged as "who does this?" not as a grammar verdict.
- **hidden_verb**: a small phrase list where a noun stands in for an action
  ("make a determination", "conduct an investigation", "provide assistance").

## Revision (faithful by construction)
`revise_style()` applies **only** the glossary substitutions. It never splits
sentences, never adds a subject, never invents a number or a name. Proof block
reports: substitutions, new numerals, sentence count unchanged, and that every
changed token came from the glossary. This is an *adjustment*, not a rewrite.

## Plain-language output
Every mode gains a short "In plain words" summary. `status: hard_gap` becomes
plain wording. `## Not assessed` and `## Graph context` are rewritten as normal
sentences; machine identifiers stay in a small parenthetical for traceability
and for the existing suites. The new style mode is plain by default and contains
no internal identifiers at all.

## Invariants preserved
Read-only runtime, fail-closed on missing store, graph-sourced fixes,
abstentions carry no numeric value, no raw text in the bundle, idempotent
rebuild, 10/10 logical repeatability.
