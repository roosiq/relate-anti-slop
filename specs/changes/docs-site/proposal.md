# Convert the site to technical documentation with minimal marketing

## Goal
Owner request 2026-12-04: "make our site more like a technical documentation
site with minimal marketing". Replace the landing-page structure (hero, slogan,
CTAs, benefit cards, section numbers) with a documentation layout: a persistent
"On this page" sidebar, a factual title block, reference tables, code blocks,
a plain-language summary and compact status/limits tables.

## Non-goals
- No new routes, pages, client-side JS, external requests, forms, search,
  accounts, analytics or interactive components. CSP stays `script-src 'none'`.
- No change to the name (`anti-slop`), shadcn dark tokens, distorted flowing
  imagery direction, truth strip injection, `DRAFT_MODE` gating for `/status`,
  the 3 `data-pending` placeholders, or the removed-icon decision.
- No change to `diagnose.py`, the graph, the bundle or any detector.
- No invented capabilities, counts, accuracy claims or validation claims.
  Abstentions stay `null / untested` in the graph; public copy says "not
  measured" in plain words.
- No internal identifiers in public copy (WS7 gate).

## Acceptance
1. Sidebar nav links >=7 section ids; >=2 `<table>` reference blocks; >=2
   `<pre class="code">` blocks; `<h3>` subheadings present.
2. Zero marketing elements: no hero slogan, CTA buttons, benefit cards or
   "See it work"/"Try your page" copy.
3. `In plain words` summary states what the check does and what it does not
   conclude; 3 placeholders and the truth-strip token remain.
4. RED test fails before implementation; all 14 TDD suites stay green;
   52/52 assertions, 28/28 queries, 10/10 repeatability, 0 stale hashes.
5. Site redeployed; live verification green; browser QA at desktop and mobile
   confirms sidebar, tables and code blocks render without clipping or
   overflow, with keyboard focus visible and no console errors.

## Affected paths
`site/src/index.html`, `site/src/styles.css`, `site/scripts/sync.py`,
`site/scripts/check.mjs`, `site/scripts/verify_live.py`, `site/SPEC.md`,
`site/README.md`, `BRAND.md`, spec/acceptance docs.

## Must not change
Runtime read-only contract, fail-closed store check, graph-sourced fixes,
plain-language CLI output, shadcn tokens (all 19 still applied in CSS),
truth strip, `DRAFT_MODE`, 3 placeholders, no-favicon decision, abstention
values, 10/10 repeatability, Worker name/URL.
