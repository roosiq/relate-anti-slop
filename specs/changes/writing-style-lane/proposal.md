# Proposal — a plain-language writing-style lane

## Goal
Change the algorithm so it also **adjusts writing style**, and make every
user-facing term easy to understand. Today the output is full of internal
jargon (`hard_gap`, `ABSTAIN`, `Construct(C9…)`, `GuidanceRule`,
`slop_likeness`, `value_created`, `EVIDENCED_BY`). A normal reader cannot use
it.

## Non-goals
- Do not judge whether a claim is true, who wrote the text, or whether the text
  achieved anything. Those stay explicit non-claims.
- Do not invent facts. The revised version is **word-level substitutions only**.
- Do not claim accuracy or validation. Coverage is hand-curated and partial.
- Do not change the existing ambiguity/reader-burden or published-copy
  *constructs*. Style is a third, separate lane.
- Do not deploy, publish, push or tag.

## Acceptance
1. `--mode style` flags hard-to-read writing: jargon, long sentences, passive
   phrasing and hidden verbs; a clean control yields zero findings.
2. It emits a **plainer version** produced only by meaning-preserving glossary
   swaps, with a proof block (no new numbers, sentence count unchanged, no
   invented facts).
3. All user-facing output (all three modes) is plain English: an "In plain
   words" summary, plain statuses and a plain explanation of the graph section.
   Machine tokens that existing suites assert remain traceable.
4. Style guidance lives in the graph as `GuidanceRule` nodes with
   `axis='writing_style'`, loaded read-only at runtime like the other lanes.
5. The marketing page has no internal jargon.
6. RED test fails before implementation; full battery green after.
