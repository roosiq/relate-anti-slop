# Acceptance — writing-style lane (2026-12-04)

## RED gate
`test_writing_style.py` first run: `Ran 7 tests / FAILED (failures=7)` — all
missing-artifact assertions (`style_audit()` absent, `revise_style()` absent,
`--mode style` rejected, query 27 missing, internal jargon present in the
public page). No import or syntax errors. Final run **7/7 OK**.

## Measured results

| AC | Result |
|----|--------|
| 1 | `--mode style` flags all four kinds (`jargon`, `long_sentence`, `passive`, `hidden_verb`); the clean control returns 0. |
| 2 | `revise_style()` is faithful: 5 swaps on the jargon example, sentence count unchanged, no new numerals, `word_swaps_only = True`. Demo: "Prior to publication, the committee will make a determination and provide assistance regarding utilization." -> "Before publication, the committee will decide and help explain how it is used." |
| 3 | All three modes open with `In plain words`. `status: hard_gap` replaced by "needs an answer"; Not-assessed and Graph-context sections rewritten in ordinary sentences; no internal identifiers in `--mode style` output (WS4 asserts 10 banned tokens are absent). HG3 updated to assert the plain wording. |
| 4 | `C10 writing_plainness`, `M18`, and 4 `GuidanceRule` nodes (`axis='writing_style'`) added to `methods.json`; query 27 returns 4 rows; CLI fails closed with no rules. Graph `anti-slop-method-graph-v0.6`, 522 nodes / 552 relationships. |
| 5 | `site/src/index.html` rewritten in plain English; WS7 rejects 13 internal terms. `verify_live.py` 35/35 on the redeployed page. |
| 6 | 9 TDD suites / 63 tests OK; 27/27 queries; 45/45 assertions; 10/10 repeatability; bundle equivalence; negative control; 0 stale document hashes. |

Deployment: `https://citation-needed.r-k-cook.workers.dev`, workers.dev only,
version `5e945a94-0d3d-4141-9f9e-87eb74820538` (100%), labelled preview with
`DRAFT_MODE=true`. No custom domain, route, DNS change, commit or push.

> **Later deployments:** the site was renamed `anti-slop`, had its
> geometric mark removed and was converted to technical documentation
> (all 2026-12-04). See `site/README.md` for the current deployed
> version. This record keeps the version that was live at its own
> sign-off.

Abstentions unchanged: accuracy and value created remain `null / untested`.
The style lane does not judge truth, authorship, value or writing quality in
general; coverage is a fixed hand-written list. No command publishes anything.
