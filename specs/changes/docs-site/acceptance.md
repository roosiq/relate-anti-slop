# Acceptance — documentation site, minimal marketing

**All gates green, 2026-12-04.** Owner request: "make our site more like a
technical documentation site with minimal marketing".

## RED gate
`test_docs_site.py` first run: `Ran 7 tests / FAILED (failures=4)` — no docs
sidebar or eight-section ToC, zero reference tables and code blocks, marketing
furniture still present, and a slogan `<h1>` with no `In plain words` summary.
D5 (truth boundary), D6 (negation) and D7 (no jargon) were green guards. Final
run **7/7 OK**.

## Measured results

| AC | Result |
|----|--------|
| 1 | Sticky left sidebar with **8** "On this page" links to `overview`, `install`, `example`, `reference`, `run`, `limits`, `status`, `sources`. **5** reference tables, **6** `<pre class="code">` blocks, **8** `<h3>` subheadings. Desktop sidebar fixed; mobile sidebar stacks (`position: static`). |
| 2 | **Zero** marketing elements: no hero slogan, CTA, benefit card, section-number furniture, `See it work` or `Try your page`. `sync.py` gained a `NO_MARKETING` fail-closed gate; `check.mjs` and `verify_live.py` markers updated to the new section names. |
| 3 | `In plain words` summary states what the check does and what it does not conclude. Negation ratio **2.0%** (1/50 prose sentences), **0** rule-of-three triads. The truth-strip token, 3 `data-pending` placeholders, no-icon decision and `DRAFT_MODE` gating for `/status` all preserved. |
| 4 | **14/14 TDD suites**, **53/53 assertions** (new `DOCS1`), 28/28 queries, 10/10 repeatability, bundle equivalence, negative control, **0 stale document hashes**, manifest sums match `relate info`. Graph `anti-slop-method-graph-v0.8`. No change to `diagnose.py`, the bundle or any detector. |
| 5 | Version `f33acb80-f975-42f5-a808-9cbcdc71d62b` (100%), workers.dev only. Live `verify_live.py` **40/40**. Real browser at 1440x900 and 390x844: no horizontal overflow, 2px focus ring, 8 ToC links, 5 tables, 6 code blocks, **0** clipped tables/code, **0** failed network requests, **0** console errors. Long command lines wrap on phones. Vision check of the four-panel contact sheet confirms a sidebar + content-first layout with no hero, CTA or marketing card, and no clipping on any panel. |

## Gate changes
- `sync.py`: new `REQUIRED_MARKERS` for the docs sections, `NO_MARKETING`
  assertions, and an allowlist of Worker routes (`/status`, `/_health`) so the
  static-asset guard stays strict without rejecting a real runtime link.
- `check.mjs`: eight section ids; same Worker-route allowlist.
- `verify_live.py`: 13 docs markers (was 8 landing-page markers).
- `verify.py`: `DOCS1` durable invariant.
- `site/src/styles.css`: appended a documentation layout (sidebar, masthead,
  meta grid, reference tables, h3 hierarchy, responsive stacking). All 19
  shadcn HSL tokens remain declared and applied; the distorted flow plate is
  retained as a faint masthead background.

## Preserved
Dark shadcn theme, distorted flowing imagery direction, `anti-slop` name,
text-only header, no favicon asset, truth strip flag injection, `/status` draft
gating, 3 placeholders, runtime read-only contract, fail-closed store check,
graph-sourced fixes, plain-language CLI output, abstentions (`null / untested`),
10/10 repeatability, Worker name/URL.

## Honest limits
- Still a **single page** — no new routes, multi-page docs, search, client-side
  JS, forms, accounts or analytics. CSP stays `script-src 'none'`.
- The earlier reader-first landing-page audit (`research/current-content-audit.md`)
  is superseded and kept as history. The `BRAND.md` hero/CTA draft is archived
  in place with a NOT FOR USE banner.
- The Worker name and `workers.dev` URL still contain `citation-needed` — a
  technical preview address, separate from the brand.
- Domain/trademark unchecked; no public repo, `relate` topic tag or Devpost
  submission. Accuracy and value created remain `null / untested`. No user
  research on the layout decision; it is a direct owner request.
