# Proposal — write the copy in the language people use about slop

## Owner direction

"This is meant to unslop the content. Look at how people are talking about slop
content and use similar language." Two earlier framings were rejected:
evidence/claim-first, then "person-first" (paste → see → decide → edit →
publish). Both described the checker's mechanism instead of the reader's
problem.

## Goal

Reframe every public surface of anti-slop — documentation page, draft status
page, brand tagline, brand/website briefs, share copies and launch videos —
using the vernacular people actually use for slop content: slop, AI slop,
filler, generic, soulless, AI tells, cut the slop, unslop, keep the facts, you
keep final cut. Grounded in `research/slop-voice-sources.md`.

## Non-goals

- No product rename, feature, storage, API, detector, CLI output or graph
  schema change. No new claim kinds.
- No accuracy, authorship, truth or value claim. `accuracy_vs_resolved_outcomes`
  and `value_created_correlation` stay `null / untested`.
- No custom domain, route, DNS, commit, push or deploy without explicit
  authorization.
- No deployment of an unapproved name; `anti-slop` stays.

## Acceptance

1. Public prose uses slop vernacular and contains no "evidence", "abstain",
   "null / untested" or "verified fact"; one compact plain-language boundary.
2. Tagline and all 8 share copies use the same voice; 7 video compositions and
   the slim video carry the new on-screen copy.
3. RED suite fails before the rewrite and passes after.
4. Docs-site structure preserved: 8 section ids, ToC, 5 tables, 6 code blocks,
   truth strip, 3 placeholders, draft gating, no-icon decision, no marketing.
5. Full pipeline green: 16 suites, verify, repeatability, 0 stale hashes,
   bundle equivalence, zip.
6. Sources list gains the slop-language primary references.

## Affected paths

`site/src/index.html`, `site/src/status.html`, `brand/brand.json`, `BRAND.md`,
`brand/BRAND-BOOK.md`, `brand/WEBSITE-BRIEF.md`, `README.md`, `SUBMISSION.md`,
`site/SPEC.md`, `verify.py`, `site/scripts/sync.py`,
`brag-output/share-copy.txt`, `brag-output/work/render_frames.py`,
`brag-output-full/work/generate.py`, `brag-output-full/*/share-copy.txt`,
`research/slop-voice-sources.md`, `test_slop_voice.py`, `sor.py`.

## Must not change

No raw page text in the graph; no numeric abstention; runtime stays read-only;
CLI output strings stay byte-identical (suites assert on them); the captured
worked example stays real; word lists and detector rules untouched.
