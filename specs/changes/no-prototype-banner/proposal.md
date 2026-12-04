# Proposal — remove the injected prototype banner

## Owner direction

"Remove the banner for local prototype, etc."

## Goal

Delete the `DRAFT_MODE`-injected truth strip from the top of the public page and
remove its injection machinery. The page should read like a real tool's docs,
not a labelled hackathon draft.

## Honest boundary (must not change)

The product is still a local prototype. Removing the banner must not turn the
page into an implied hosted service. So:

- The local-prototype fact stays **once**, quietly, as the `Availability` value
  in the first-screenful metadata grid.
- The draft-only `/status` page stays, still gated by `DRAFT_MODE`, still
  carrying "Editor or AI-assistant connection not built. Not implemented,
  never relabelled DONE, never simulated." The Limits section keeps its link to
  it.
- `verify_live.py` gains a positive assertion that the fact remains.

Removed: the top strip, the "Draft status >" link inside it, the duplicate
"Local prototype - offline" sidebar line, the footer "Local prototype." line,
and the `truth-strip.html` source.

## Non-goals

No product rename, feature, detector, CLI, graph schema, accuracy or value
claim change. No custom domain, commit, push, public repo, topic tag or Devpost
entry. `DRAFT_MODE` stays true for `/status` gating.

## Acceptance

1. RED suite fails before, passes after; no `__DRAFT_BANNER__`, no
   `truth-strip` class, no `TRUTH_STRIP` import, no injected banner.
2. "Local prototype" appears exactly once on the public page; `/status` link
   remains; status page gating intact.
3. All structural gates and the full battery stay green.
4. Redeployed to the labelled preview; live verify and desktop/mobile browser
   QA green.

## Affected paths

`site/src/index.html`, `site/src/truth-strip.html` (deleted),
`site/src/worker.js`, `site/src/styles.css`, `site/src/fragments.js` (generated),
`site/scripts/sync.py`, `site/scripts/check.mjs`,
`site/scripts/verify_live.py`, `test_docs_site.py`, `test_owner_name.py`,
`test_remove_mark.py`, `test_no_banner.py`, `site/SPEC.md`, `site/README.md`,
`brand/WEBSITE-BRIEF.md`, `sor.py`.
