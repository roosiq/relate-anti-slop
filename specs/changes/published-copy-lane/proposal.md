---
change-id: published-copy-lane
status: approved-for-implementation
authorization: "I want a strong submission, so let's fix this and then we need to build the branding and business case" (owner, 2026-12-03)
date: 2026-12-03
extends: specs/changes/hackathon-graph-runtime
target: /home/ryan/relate-anti-slop
---

# Re-aim the runtime lane at published copy, then build the submission case

## Part A — fix the construct mismatch

The stated product is **user-facing published copy**. Measured on 106 real
LLM-generated published pages (`concept.cooking/public/lab/*`) the current tool
returned 100 findings, almost all one repeated `quantity: many` false positive
from descriptive creative prose; on two real product pages it returned zero; on
16 public pages containing hype vocabulary it flagged owner/deadline/referent
and missed every hype word. The runtime lane measures obligation/ambiguity
slots, which published copy largely lacks, while the constructs that matter
(benefit inflation, invented certainty, unsupported claims, vague product
assertions, slogan chains) have no lane because the slop proxy was deliberately
excluded.

### Goal

1. Add a **fourth construct axis** `C9 published_copy_claims`, kept structurally
   separate from ambiguity (`C8`), slop-likeness (`C2`), authorship (`C1`) and
   value created (`C7`). Question: "Does this copy make claims the product
   cannot support?"
2. Add `M17 Published-copy claim audit (executed lane)` measuring C9, with
   `GuidanceRule` nodes in the Relate store (so fixes stay graph-sourced) and a
   read-only runtime Cypher path.
3. Deterministic, lexicon-based detection of five claim kinds: `inflation`,
   `certainty`, `unsupported`, `vague_assertion`, `slogan`. No model, no network.
   Uses the `public-product-copy` truth boundary: supported / bounded /
   prohibited claims.
4. Keep ask-never-invent: flag the claim, ask for the evidence, never rewrite a
   claim into something stronger. Keep `improvement_verified` strict.
5. Store real published pages as `PublishedPage` / `ClaimFinding` nodes with
   file hashes and detected terms (no raw page text in durable artifacts), and
   expose a connected-data query over them.
6. Fixtures: the 16 hype pages, 106 lab pages, and the plain CorporateSlop page,
   with a real RED gate before implementation.

### Non-goals

- No accuracy claim. Accuracy against human-resolved outcomes stays
  `null` / `untested`; no human verdicts, no >=2,000 provenance-backed
  instances, no held-out calibration.
- No slop-likeness / authorship scoring, no "AI-written" verdict.
- No model, no network, no training, no writes to the store at runtime.
- No live agent integration, no web UI, no browser acceptance.
- No deploy, publish, push, merge, or Devpost submission without explicit
  authorization.

### Acceptance criteria

| ID | Criterion |
|----|-----------|
| PC1 | Store has `C9`, `M17`, 5 published-copy `GuidanceRule` nodes with `axis='published_copy'`; `21` returns them. |
| PC2 | `claim_audit()` is deterministic and flags all 5 kinds on known fixtures, with span + rule per finding. |
| PC3 | On the 16 real hype pages the published lane flags hype terms the old lane missed; on the quiet controls it abstains. |
| PC4 | `--mode published` emits `## Published-copy claims` + `## Published-copy fixes (ranked)` + `## Graph context` (C9 path) + explicit ABSTAIN. |
| PC5 | Fixes come from the graph (clone-and-edit proof), and no invented claim/date/name appears in guidance. |
| PC6 | Existing four TDD suites and all prior verifications stay green. |
| PC7 | `## Part B` artifacts exist and are verified: BRAND.md, assets/mark.svg + rendered PNG, BUSINESS-CASE.md with a verified citation ledger, SUBMISSION.md. |

### Verification commands

```
python3 test_published_copy.py        # RED first, then GREEN
python3 build.py && python3 run.py && python3 verify.py && python3 test_repeat.py
relate -d ./anti-slop.rl --json < queries/22-published-copy-findings.cypher
python3 diagnose.py --mode published --text "<published copy>"
python3 /home/ryan/.hermes/skills/research/grounded-citations/scripts/sources.py verify BUSINESS-CASE.md
```

## Part B — branding and business case

- `BRAND.md` — voice system and copy contract following `public-product-copy`:
  truth boundary, observable editorial choices, exclusions, hero/subhead/CTA
  copy, local-prototype truth strip, DONE/STAND-IN/OPEN/CLOSED status. **No
  invented product name**; the working label stays replaceable and the naming
  decision is recorded as an open owner decision.
- `assets/mark.svg` + rendered `assets/mark.png` — a text-neutral geometric
  mark; render verified with a real tool.
- `BUSINESS-CASE.md` — problem, who has it, evidence with verified numbered
  citations from the wiki ledger, product, explicit non-claims, adoption and
  business-model **hypotheses labelled OPEN**, competition, risks, and what
  would validate it. No invented customers, pricing, traction, market size,
  uptime or SLAs.
- `SUBMISSION.md` — plain-language project description, demo script, judge
  walkthrough, Devpost checklist with honest gaps.

## Must not change

- `/home/ryan/antemuse/**`, `/home/ryan/concept.cooking/**`,
  `/home/ryan/atelier-memory/**`, `/home/ryan/reader-burden/**`, the wiki.
- The 26 real examples, `fixtures.json`, `sources.json`, the wiki ledger.
- The existing 22 executed findings, 6 conflation rows, C4 negative control,
  `value_created_correlation: null`, `accuracy_vs_resolved_outcomes: null`.
- No deploy, publish, push, merge or submission.
