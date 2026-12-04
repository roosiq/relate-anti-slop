# Owner decision: the product name is anti-slop

## Goal
Apply the owner's 2026-12-04 decision — "just call it anti-slop" — to every
brand, public, documentation and graph surface. Retire the unapproved bracketed
proposal without deleting the record of it.

## Non-goals
- No change to the visual direction (shadcn/ui dark + distorted flowing imagery
  stays; it was a separate owner decision).
- No new Cloudflare Worker, custom domain, DNS or route change. The existing
  `workers.dev` preview URL stays; renaming a Worker creates a new URL and is a
  separate infrastructure decision.
- No change to the Wikipedia maintenance-template example `{{citation needed}}`
  in `research/pattern-registry.*` — that is a real template, not our brand.
- No public repo, `relate` topic tag, Devpost submission, or trademark/domain
  purchase.
- No accuracy or value claim; abstentions stay `null / untested`.

## Acceptance
1. `brand/brand.json` holds `name: anti-slop`, `wordmark: anti-slop`, status
   OWNER DECIDED, and no longer lists the name as an open decision.
2. `test_owner_name.py` fails before implementation and passes after.
3. Swap test: one token edit renames all four generated SVGs; the old name
   appears nowhere in generators, sheet titles, CSS comments or assets.
4. Wordmark renders unbracketed editable SVG text; brackets appear only when the
   token itself is bracketed.
5. All public surfaces (index, status, 404, CSS, worker, fragments, site docs)
   carry the decided name; the draft status page stops claiming the name is
   open; the `final-product-name` placeholder becomes a genuinely open fact.
6. The `Deployment` node records `name='anti-slop'`, `name_status='decided'`.
7. All 12 TDD suites green, 50/50 assertions, 28/28 queries, 10/10
   repeatability, 0 stale document hashes.
8. Site redeployed, live verification green, desktop/mobile browser QA green.

## Affected paths
`brand/brand.json`, `brand/build_brand_assets.py`, `brand/assets/*`,
`brand/BRAND-BOOK.md`, `brand/WEBSITE-BRIEF.md`,
`brand/assets/_superseded-name/README.md`, `BRAND.md`, `site/src/*`,
`site/scripts/sync.py`, `site/scripts/verify_live.py`, `site/SPEC.md`,
`site/README.md`, `SUBMISSION.md`, `sor.py`, `build.py`, research + spec docs.

## Must not change
Runtime read-only contract, fail-closed store check, graph-sourced fixes,
plain-language output, shadcn tokens, truth strip, `DRAFT_MODE`, 3 placeholders,
abstention values, 10/10 repeatability, the Worker name/URL.
