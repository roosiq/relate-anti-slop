# Proposal — lead with the person, not the evidence

Owner correction (2026-12-04): "why is this so much about evidence" →
"make it more about what the person does and how it helps them".

## Goal
Reframe the public copy of anti-slop from the tool's audit posture
("asks for the evidence", "verified facts", "abstains on…", "accuracy:
null / untested") to the reader's actions and outcome: paste → see →
decide → edit → publish.

## Copy contract

- **Audience:** someone about to publish a landing page, product page, doc or
  release note.
- **Job:** decide which lines to keep, change or cut before publishing.
- **Voice:** second person, active verbs, short declaratives. One compact
  honest boundary sentence, not a headline.
- **Must say:** paste the page; see the exact lines; you make the edit; nothing
  is invented for you; runs offline from a checkout. State once what it does
  not conclude.
- **Must not say:** invent accuracy, customers, outcomes, guarantees, hosted
  availability, or any prohibited claim from `brand/brand.json`. Do not make
  the tool's abstentions the headline. Do not degrade into benefit inflation
  ("transform", "unlock", "confidence").
- **Preserve:** product name `anti-slop`; docs-site structure (sidebar,
  "On this page" ToC, tables, code blocks, `<h3>` subheadings, no marketing
  furniture); truth strip; draft gating; no icon; all section ids and headings
  that build/live gates assert; honest limits table; accuracy `null / untested`
  in the status and audit records.
- **Remove:** "asks for the evidence" as the primary framing; "verified facts"
  and "accuracy null / untested" as video punchlines; the repeated
  "stays silent on…" construction in the hero.

## Affected paths (copy-only)
`brand/brand.json`, `BRAND.md`, `brand/BRAND-BOOK.md`,
`brand/WEBSITE-BRIEF.md`, `site/src/index.html`, `site/src/status.html`,
`site/src/fragments.js`, `README.md`, `SUBMISSION.md`, `UNSLOP.md`,
all `share-copy.txt` + brag plans/briefs, `brag-output/work/render_frames.py`,
`brag-output-full/work/generate.py`, and the regenerated videos.

## Non-goals
No product rename, no new features, no storage/API/infra change, no data
claims, no graph schema change, no change to CLI output or detector behavior,
no validation claim. Internal research/audit docs keep their "evidence"
vocabulary — that is their subject, not public product copy.

## Verification
`python3 site/scripts/sync.py`, `node site/scripts/check.mjs`, all 15 TDD
suites, `python3 verify.py`, `python3 test_repeat.py`, `python3 make_zip.py`,
`npx hyperframes check` for all 7 compositions, `ffprobe` on all 8 videos,
vision check of posters, browser QA desktop/mobile, live `verify_live.py`,
0 stale document hashes.
