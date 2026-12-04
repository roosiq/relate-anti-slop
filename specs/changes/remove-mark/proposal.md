# Remove the geometric mark from all public surfaces

## Goal
Owner request 2026-12-04: "remove the weird icon". The small triangular
three-node mark (`favicon.svg`) used as a header image and browser-tab icon is
retired. The brand becomes text-only on every user-facing surface.

## Non-goals
- No change to the name (`anti-slop`), tagline, dark visual direction, tokens,
  flow-field imagery, page copy, graph behaviour or deployment target.
- Original standalone `assets/mark.svg` / `mark.png` files stay in place as
  archived design artifacts — `test_published_copy.py` asserts they exist.
  The generated favicon copies are archived, not deleted.
- No accuracy or value claim; abstentions stay `null / untested`.

## Acceptance
1. No `favicon.svg` reference or `<img>` element on index, status, 404,
   truth strip, generated Worker fragments, or served HTML.
2. `sync.py` no longer deploys a favicon; `verify_live.py` asserts the live
   page has no icon.
3. Generated `lockup.svg` and `og-card.svg` contain no mark geometry
   (`<circle>`) and still carry the `anti-slop` wordmark.
4. RED test fails before implementation; all 13 TDD suites stay green;
   51/51 assertions, 28/28 queries, 10/10 repeatability, 0 stale hashes.
5. Site redeployed, live verification green, browser QA confirms a text-only
   header at desktop and mobile widths.

## Affected paths
`site/src/index.html`, `status.html`, `404.html`, `site/scripts/sync.py`,
`site/scripts/verify_live.py`, `brand/build_brand_assets.py`,
`brand/assets/*`, `BRAND.md`, `brand/BRAND-BOOK.md`,
`brand/WEBSITE-BRIEF.md`, `HACKATHON.md`, `README.md`.

## Must not change
Runtime read-only contract, fail-closed store check, graph-sourced fixes,
plain-language output, shadcn tokens, truth strip, `DRAFT_MODE`, 3 placeholders,
abstention values, 10/10 repeatability, Worker name/URL.
