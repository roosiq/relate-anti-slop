# Proposal — place the check inside the content creation process

## Owner direction

"Why do you say 'paste'? Isn't it setup almost like a skill?" →
"Yea, directionally we want this to seem embedded in the content creation
process."

## Goal

Remove the paste-box framing from every public surface and position anti-slop as
a check that runs on the file you are writing, invoked from an agent command or
skill contract, before the draft ships. Keep the slop vernacular and the short
page from the previous two changes.

## Non-goals / must not say

- **No shipped integration claim.** There is no MCP server, editor extension or
  live agent wiring. `UNSLOP.md` is a *portable command contract* that a human
  drops into an agent's prompt/skill folder. The draft-only status page keeps
  "Editor or AI-assistant connection not built. Not implemented, never
  relabelled DONE, never simulated." The public Status table lists editor wiring
  as OPEN. The Install section says "No plugin ships."
- No product rename, feature, storage, API, detector, CLI output, graph schema
  or accuracy/value claim change. `accuracy_vs_resolved_outcomes` and
  `value_created_correlation` stay `null / untested`.
- No custom domain, route, DNS, commit, push, public repo, topic tag or Devpost
  entry without explicit authorization.

## Acceptance

1. Zero "paste" verb on the page, status page, brand docs, submission lede,
   all 8 share copies and all 7 video compositions.
2. Public copy names the writing loop: the file being edited, the agent command
   or skill contract, and "before it ships".
3. RED suite fails before the rewrite and passes after; all structural gates
   stay green (8 section ids/ToC, 5 tables, 6 code blocks, 8 h3, In plain words,
   truth strip, 3 placeholders, draft gating, no-icon, no marketing, real
   captured worked example).
4. Word cap preserved: <=480 visible source words, <=45-word lede, lede names
   the tool and its function.
5. All 8 videos re-rendered with the new on-screen copy; Hyperframes check 7/7
   zero errors; posters baked as frame 0.
6. Full battery green; redeployed to the labelled `workers.dev` preview; live
   verify and desktop/mobile browser QA green.

## Affected paths

`site/src/index.html`, `site/src/status.html`, `brand/brand.json`, `BRAND.md`,
`brand/BRAND-BOOK.md`, `brand/WEBSITE-BRIEF.md`, `README.md`, `SUBMISSION.md`,
`brag-output/share-copy.txt`, `brag-output/brag-plan.md`,
`brag-output/work/render_frames.py`, `brag-output-full/work/generate.py`,
`brag-output-full/*/share-copy.txt`, `brag-output-full/*/composition/index.html`,
`test_embedded_framing.py`, `site/scripts/sync.py`, `verify.py`, `sor.py`,
`site/README.md`.
