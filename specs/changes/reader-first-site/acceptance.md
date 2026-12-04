# Acceptance — reader-first site + measured claim fixes

**All gates green, 2026-12-04.**

## RED gate
`test_site_content_fixes.py` first run: `Ran 8 tests / FAILED (failures=6)` —
6 real misses (5 natural figure sentences missed, trailing `-ing` analysis
missed, vague authority missed, 0 reader-facing headings, 49% negation ratio,
no worked example). SF2 (report-shaped controls) and SF5 (five kinds) were
green guards. Final run **8/8 OK**.

## Measured results

| AC | Result |
|----|--------|
| 1 | Reader-facing `<h2>` headings: 2 of 5 ("Your page, before and after", "Try it on your page"). Negation ratio **4/42 = 9.5%** (was 26/54 = 48%). Rule-of-three triads **0** (was 5). `6 of 6` stat removed. "Why a saved file helps" section deleted. One real before/after worked example with a captured CLI run (`research/site-worked-example.txt`). |
| 2 | `claim_audit()` flags **8/8** natural figure sentences (was 3/8), trailing `-ing` analyses and vague authority attributions, with **0** false positives on the disclosed report-shaped controls. All mapped to existing kinds; five-kind contract intact. |
| 3 | 10/10 TDD suites green (71 tests), 27/27 queries, 45/45 assertions, 10/10 repeatability, bundle equivalence, negative control, 0 stale document hashes, abstentions carry no numeric value. |
| 4 | `sync.py` guards, `check.mjs`, `wrangler --dry-run` all pass. Live `verify_live.py` **34/34**. |
| 5 | Real browser: desktop 1440x900 + mobile 390x844, 0 overflow, 2px focus ring, 0 broken images, 0 failed requests, 0 console errors, 0 internal jargon; worked-example panels verified legible at both widths. Four-panel contact sheet + example-section captures vision-checked clean. |

## Deployment
`https://citation-needed.r-k-cook.workers.dev`, version
`026d8d17-7982-41e7-b3df-564697a8c85e` (100%), workers.dev only, labelled
preview with `DRAFT_MODE=true`. No custom domain, route, DNS change, commit or
push.

## Honest limits
The worked example is one sentence plus one human-supplied revision, not a
validated corpus. The three new detectors are structure-derived regex
approximations, not a POS tagger; accuracy and value created remain
`null / untested`. The site is still a local prototype with no in-page
affordance (an open product decision). No user research was done.

> **Later deployments:** the site was renamed `anti-slop`, had its
> geometric mark removed and was converted to technical documentation
> (all 2026-12-04). See `site/README.md` for the current deployed
> version. This record keeps the version that was live at its own
> sign-off.
