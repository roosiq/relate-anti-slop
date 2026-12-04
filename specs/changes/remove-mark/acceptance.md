# Acceptance — remove the geometric mark

**All gates green, 2026-12-04.** Owner request: "remove the weird icon".

## RED gate
`test_remove_mark.py` first run: `Ran 7 tests / FAILED (failures=6)` — index
still had a `favicon.svg` link and header `<img>`, draft pages still linked the
favicon, generated Worker fragments still injected it, `sync.py` still deployed
it and `verify_live.py` still required it, `lockup.svg` / `og-card.svg` still
contained the mark geometry, and `favicon.svg` was still generated. M7 (name and
placeholder regression guard) was green. Final run **7/7 OK**.

## Measured results

| AC | Result |
|----|--------|
| 1 | **0** `favicon.svg` references and **0** `<img>` elements in served HTML. `index.html`, `status.html`, `404.html`, `truth-strip.html` and the regenerated `fragments.js` are all clean. `/assets/favicon.svg` now returns **404** (asset no longer deployed). |
| 2 | `sync.py` deploys 3 assets (`flow-hero.webp`, `og-card.png`, `wordmark.svg`) — no favicon. `verify_live.py` gained `no geometric mark icon on the live page`. Live verification **35/35** (down from 36: the favicon asset contributed two assertions; one icon gate added). |
| 3 | Regenerated `lockup.svg` and `og-card.svg`: **0** `<circle>` mark elements, `anti-slop` wordmark intact. The generator's `mark()` function and its three call sites were removed; `favicon.svg` is no longer generated. Vision check confirms the text-only lockup is legible, balanced and unclipped. |
| 4 | **13/13 TDD suites**, **52/52 assertions** (new `MARK1`), 28/28 queries, 10/10 repeatability, bundle equivalence, negative control, **0 stale document hashes**, manifest sums match `relate info`. Graph `anti-slop-method-graph-v0.8`. |
| 5 | Version `c098d521-3514-4458-bbd2-2f48b7fd7b87` (100%), workers.dev only. Real browser at 1440x900 and 390x844: **0** images, **0** broken images, **0** failed network requests, **0** console errors, no overflow, 2px focus ring, `anti-slop` wordmark legible. Header crop vision-checked: text-only, no triangle or dot. Status (6 rows) and 404 likewise icon-free. |

## The `/favicon.ico` 404
With no icon link, Chrome auto-probes `/favicon.ico` and logs a 404. All three
pages now declare `<link rel="icon" href="data:,">` — a standard empty-icon
declaration that ships **no icon asset** and stops the probe. After this,
`failed: []` in the browser resource audit. `verify_live.py` still asserts no
`favicon.svg` and no `<img>` on the page.

## Archived, not deleted
Generated `favicon.svg` / `favicon.png` moved to
`brand/assets/_superseded-mark/README.md` ("NOT FOR USE"). The original
`assets/mark.svg` / `assets/mark.png` remain in place as archived design
artifacts — `test_published_copy.py` asserts they exist. `BRAND.md`,
`BRAND-BOOK.md`, `WEBSITE-BRIEF.md`, `HACKATHON.md` and `README.md` now record
the retirement.

> **Later deployments:** the site was renamed `anti-slop`, had its
> geometric mark removed and was converted to technical documentation
> (all 2026-12-04). See `site/README.md` for the current deployed
> version. This record keeps the version that was live at its own
> sign-off.

## Honest limits
- The Worker name and `workers.dev` URL still contain `citation-needed` — a
  technical preview address, not a public brand surface.
- No icon of any kind is emitted; browsers show their default tab treatment.
- Domain/trademark unchecked; no public repo, `relate` topic tag or Devpost
  submission. Accuracy and value created remain `null / untested`.
- No user research on the icon decision; the change is a direct owner request.
