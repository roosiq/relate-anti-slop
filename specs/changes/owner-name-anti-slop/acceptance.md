# Acceptance — owner name decision: anti-slop

**All gates green, 2026-12-04.** Owner decision: "just call it anti-slop".

## RED gate
`test_owner_name.py` first run: `Ran 8 tests / FAILED (failures=7)` — name
token still the old proposal, name still an open decision, old name on 10
brand/public surfaces, draft status still claiming the name was unpicked,
`final-product-name` placeholder still asserting an unconfirmed name,
generated wordmark still bracketed, and the graph's `Deployment` node had no
decided name. N8 (Wikipedia template preserved) was a green guard. Final run
**8/8 OK**.

## Measured results

| AC | Result |
|----|--------|
| 1 | `brand/brand.json`: `name: anti-slop`, `wordmark: anti-slop`, `status: OWNER DECIDED — 2026-12-04`, `decided_by: owner`, `superseded_name_archive` points to the archived rejected proposal. "Final product name" removed from `open_decisions`. |
| 2 | RED gate 7 real failures → **8/8 OK**. |
| 3 | **Swap test**: one token edit (`ZZ-SWAP-TEST`) regenerates `wordmark.svg`, `lockup.svg`, `og-card.svg`, `design-system.svg`; each shows the sentinel and none contains the old name. Restored and regenerated. No old name in generators, sheet titles or CSS comments. |
| 4 | `wordmark_body()` now adds brackets **only when the token itself is bracketed**. The decided wordmark is unbracketed editable SVG `<text>`: `<tspan fill="#fafafa">anti-slop</tspan>`. Contrast ratios unchanged (foreground 19.06:1, primary 6.81:1, muted 7.76:1). |
| 5 | **0** old-name occurrences across 18 checked brand/public/doc surfaces (URLs stripped). `index.html`, `status.html`, `404.html`, `styles.css`, `worker.js`, `fragments.js` (regenerated), site docs, `BRAND.md`, brand book, website brief and `SUBMISSION.md` all carry the decided name. Draft status row now reads "The name is decided: anti-slop" and keeps "Not implemented, never relabelled DONE". `data-pending="final-product-name"` became `data-pending="custom-domain"`; still 3 placeholders. |
| 6 | Graph `Deployment` node: `name='anti-slop'`, `name_status='decided'`, `name_decided_at='2026-12-04'`, `version_id='1554720b-d060-48b5-8784-5740e4f5b2e3'`, `deployed_at='2026-12-04T04:00:49Z'`. `INT6` asserts it. |
| 7 | **12/12 TDD suites**, **51/51 assertions** (new `INT6`), 28/28 queries, 10/10 repeatability, bundle equivalence, negative control, **0 stale document hashes**, manifest sums match `relate info`. Graph `anti-slop-method-graph-v0.8`, **644 nodes / 664 relationships**. |
| 8 | Redeployed to the same Worker: version `1554720b-d060-48b5-8784-5740e4f5b2e3` (100%). Live `verify_live.py` **36/36** (2 new name checks). `/_health` returns `service: "anti-slop"`. Real browser at 1440x900 and 390x844: no overflow, 2px focus ring, 0 broken images, 0 failed requests, 0 console errors; `oldName: false` on root, mobile, status and 404; status table 6 rows with the decided-name row. |

> **Later deployments:** the site was renamed `anti-slop`, had its
> geometric mark removed and was converted to technical documentation
> (all 2026-12-04). See `site/README.md` for the current deployed
> version. This record keeps the version that was live at its own
> sign-off.

## Preserved on purpose
- **Visual direction unchanged**: shadcn/ui dark + distorted flowing imagery. It
  was a separate owner decision; the earlier light/geometric direction stays
  archived under `brand/assets/_superseded-light/`.
- **Rejected proposal archived**: `brand/assets/_superseded-name/README.md`
  keeps the full Jobs-to-be-Done analysis with a "NOT FOR USE" banner.
- **`{{citation needed}}` in `research/pattern-registry.*` and
  `research/build_pattern_registry.py` is a Wikipedia maintenance template**,
  not our brand. N8 asserts it remains verbatim.
- Truth strip flag injection, `DRAFT_MODE` gating for `/status`, 3 placeholders,
  shadcn tokens, runtime read-only contract, fail-closed store check,
  graph-sourced fixes, abstentions (`null / untested`), 10/10 repeatability.

## Honest limits
- The **Worker name and `workers.dev` URL still contain `citation-needed`**.
  That is a technical preview address, not a public brand surface; renaming a
  Worker creates a new URL and is a separate infrastructure decision. The
  target repository/domain remains open.
- Domain and trademark availability were **not checked**. No public repo,
  `relate` topic tag or Devpost submission was created.
- No accuracy or value claim; `accuracy_vs_resolved_outcomes` and
  `value_created_correlation` remain `null / untested`.
- No user research was done on the name. The fit rationale is [INFERRED].
- Historical acceptance records keep the version IDs that were live at their
  own sign-off, with a pointer to this later deploy.
