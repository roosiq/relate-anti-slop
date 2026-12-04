# Acceptance — person-first copy (2026-12-04)

Owner correction: "why is this so much about evidence" → "make it more about
what the person does and how it helps them". **All gates green.**

## What changed (copy only)
- Canonical voice in `brand/brand.json`: tagline **"See the promises in your
  page before you publish."**; one-liner and job-to-be-done rewritten around
  paste → see → decide → edit → publish; added a `voice` field.
- Site (`site/src/index.html`, `status.html`, generated `fragments.js`): lede,
  "In plain words", overview, worked example, reference/status tables and the
  limits table now lead with the reader. Section ids, headings, sidebar, ToC,
  tables, code blocks, truth strip, draft gating, no-icon and honest limits
  all preserved. One compact boundary sentence remains in "In plain words".
- `BRAND.md`, `brand/BRAND-BOOK.md`, `brand/WEBSITE-BRIEF.md`, `README.md`,
  `SUBMISSION.md`, `UNSLOP.md`: positioning and voice reframed. Internal
  research/audit docs keep their "evidence" vocabulary — that is their subject.
- All 8 share copies and all 8 videos rewritten. No "evidence", "verified
  facts", "accuracy: null / untested" or abstention lines remain in any video
  or share copy. The limits stay on the docs page and in status/audit records.

## Measured
| Check | Result |
|---|---|
| "evidence" in served public prose | **0** (was 6 in the site source) |
| "evidence" in all 8 share copies | **0** |
| `npx hyperframes check --json`, 7 compositions | `ok: true`, **0 errors** in all 7 sections |
| 8 videos | 20.000s, 600 video frames, H.264 + AAC, poster baked as frame 0 |
| Poster contact sheet (8 panels) | vision-checked: no clipping, overlap or blank panels |
| `python3 site/scripts/sync.py`, `node site/scripts/check.mjs` | `ok: true` |
| 15 TDD suites | `suites=15 failed=0` |
| `python3 verify.py` | **60 passed 60 failed []** (2 new COPY gates) |
| `python3 test_repeat.py` | 10/10 on graph/info/parquet/results, bundle `True` |
| stale document hashes | **0** |
| site live checks | **40/40** |
| browser QA desktop 1440×900 / mobile 390×844 | no overflow, 5 tables, 6 code blocks, 0 clipped, 0 imgs |
| `/_health` | `{"status":"ok","service":"anti-slop","draft_mode":true}` |

## Deployment
`https://citation-needed.r-k-cook.workers.dev`, version
`ae516c58-2eb9-482d-8ccd-7e4aaa413699`, created `2026-12-04T05:59:33Z`,
100%. Labelled `workers.dev` preview only — no custom domain, route, DNS,
push, tag or Devpost submission. The graph's `Deployment` node and
`site/README.md` carry the new version id.

## Honest limits
No new features, no product rename, no graph schema change, no CLI output or
detector change, no validation claim. `accuracy_vs_resolved_outcomes` and
`value_created_correlation` remain `null / untested`. Publication (public
repo + `relate` tag + Devpost entry) remains an explicit owner decision.
