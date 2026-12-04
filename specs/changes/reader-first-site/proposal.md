# Reader-first site rewrite + three measured detector fixes

## Goal
Apply `research/current-content-audit.md` to the deployed page, and fix the
three measured gaps that make its hero claim untrue. The site must lead with
the reader's page, show one real captured before/after, and stop making a
capability claim the product does not deliver.

## Non-goals
- No interactive form / client-side JS (CSP is `script-src 'none'`; F10 is an
  open product decision).
- No custom domain, route, DNS change, commit or push.
- No product name, branding or token changes.
- No new claim kinds (new patterns map to existing kinds so PC2 stays valid).
- No accuracy or value claim. Coverage remains `null / untested`.

## Acceptance
1. Site has >=2 reader-facing `<h2>` headings; negation ratio <25% of prose
   sentences; no `6 of 6` stat; no "Why a saved file helps" section; zero
   rule-of-three hits under the structural prototype; one real worked example
   with a captured run.
2. `claim_audit()` flags 8/8 natural figure sentences, trailing `-ing` analyses
   and vague authority attributions, with no new false positives on the
   disclosed report-shaped controls.
3. RED test fails before implementation; all 9 existing suites stay green.
4. Graph rebuilt, 45/45 assertions, 10/10 repeatability, 0 stale hashes.
5. Site redeployed, live verification green, desktop/mobile browser QA green.

## Affected paths
`diagnose.py`, `site/src/index.html`, `site/src/status.html`,
`site/scripts/verify_live.py`, `site/SPEC.md`, `site/README.md`,
`brand/WEBSITE-BRIEF.md`, `research/*` (durable evidence only).

## Must not change
No raw page text in the bundle; abstentions carry no numeric value; runtime
stays read-only; truth strip stays flag-injected; `/status` stays draft-gated;
3 `data-pending` placeholders stay; no external requests; shadcn tokens intact.
