# Hackathon scorecard — internal estimate, 2026-12-04

> **STATUS 2026-12-04 (gallery audit).** The public repo and the `relate` topic
> are now published at https://github.com/roosiq/relate-anti-slop. The Devpost
> submission is still the only unmet hard gate, so the effective verdict remains
> **not scored / incomplete**. A separate 188-entry gallery scoring run measured
> a field mean of 61.2 and a maximum of 75 from submission text only; those
> numbers are not comparable to this full-repo self-assessment. The original
> estimates below are preserved for the record.

> **UPDATED 2026-12-04 (levers 1–3 implemented).** Conditional estimate is now
> **~81/100** (judgment range **70–90**): Relate context 18→25, Documentation
> 11→14, Functionality 21→23, Usefulness 13→14; Creativity unchanged at 5.
> These are still **judgments, not measurements**. The two hard eligibility
> gates below are **still unmet** — no public repo, no Devpost submission — so
> the effective score remains *not scored / incomplete*. Original reasoning is
> preserved below for the record. See `research/score-levers.md` and
> `specs/changes/graph-resident-rules/acceptance.md`.

> **Verdict:** ~**68/100** (judgment range **57–80**) against the published
> rubric, **conditional on the entry existing at all**. Two hard eligibility
> gates are unmet — no Devpost submission, no public GitHub repo with the
> required `relate` topic tag — so the *effective* score today is **not scored /
> incomplete**, not 68. Gates are not score deductions; a high score does not
> survive a gate. Deadline: **6:00 PM PST Friday, December 11, 2026**.

This is an **internal judgment**, not a measured result and not a judge's
score. The Official Rules state "Neo4j's scoring is in its sole discretion."
Every sub-score below is **[INFERRED]**; the evidence it rests on is **[VERIFIED]**
from local tool output or the cached rules/overview pages.

## Score (weighted totals computed in code, reproducibly)

| Criterion | Max | Estimate | Range | Share |
|---|---|---|---|---|
| Creativity | 10 | 5 | 4–6 | 50% |
| Relate and connected context | 30 | 18 | 14–22 | 60% |
| Functionality and completeness | 25 | 21 | 19–23 | 84% |
| Usefulness | 20 | 13 | 11–16 | 65% |
| Documentation and reproducibility | 15 | 11 | 9–13 | 73% |
| **Total** | **100** | **68** | **57–80** | **68%** |

Rubric verbatim from `https://relate.devpost.com/rules` Sec. 5 and the overview
"Judging Criteria" section; cached copies live-verified 2026-12-04T04:53Z.

## Per-criterion reasoning

### Creativity — 5/10 [INFERRED]
- **[VERIFIED] for:** "ask for the evidence" instead of "detect AI"; explicit
  construct separation (ambiguity / published-copy claims / slop-likeness /
  authorship / value created); abstention and limits as first-class graph nodes;
  a documented negative-result audit (`research/relate-value-audit.md`).
- **[VERIFIED] against:** 186 distinct entry titles across the 8 cached gallery
  pages, with a crowded adjacent cluster — `Claim Graph`, `CiteWeave`, `CiteMap`,
  `Claim Rings`, `AuditGraph`, `QENDROVA Evidence Graph`, `PaperGraph`,
  `ClauseGraph`, `Crosswalk`, `FloorProof`. No exact title collision with
  `anti-slop`, but the idea lands in an occupied neighborhood. Relate usage
  itself (persistent store + read-only Cypher) is conventional.
- **[OPEN DECISION]:** whether to build a genuinely inventive Relate mechanism
  (graph-resident detection rules / traversable inference) or keep the current
  catalogue pattern.

### Relate and connected context — 18/30 [INFERRED]
- **[VERIFIED] for:** 649 nodes / 664 relationships, 28 named queries, directory
  store plus query-identical single-file `.rl` bundle, `relate info` / `clone`,
  read-only Cypher on every draft (6 runtime queries), connected-path queries 24
  and 28, construct-separation edges, abstention as nodes, `test_HG4` proving a
  `GuidanceRule` edit changes CLI output, 10/10 repeatability. Judges can explore
  the graph with the documented commands.
- **[VERIFIED] against (our own audit, not a competitor's):**
  `research/relate-value-audit.md` — 6 of 28 queries run at runtime; they touch
  31 of 649 nodes; deleting 333 nodes changes no output; a flat `methods.json`
  shim reproduces the CLI output; 617 nodes are off the runtime path. That audit
  is **hashed into the submission bundle**, so a judge can read it. The criterion
  asks how *effectively* graph relationships support the main use case — a
  catalogue supports it, but not as computation.
- **[INFERRED]:** a judge who reads the audit scores lower (14–16); one who only
  runs the 28 queries and sees the connected paths scores higher (20–22).

### Functionality and completeness — 21/25 [INFERRED]
- **[VERIFIED]:** 3 CLI modes; 14 TDD suites / 103 tests; 53/53 assertions;
  28/28 queries; 10/10 repeatability; bundle equivalence; fail-closed on a
  missing store; runtime writes nothing; deployed documentation site (200);
  portable zip with `vendor/` inputs; no external runtime dependencies.
- **[VERIFIED] limits:** detection is hand-curated regex with disclosed coverage
  gaps; `accuracy_vs_resolved_outcomes` and `value_created_correlation` are
  `null / untested`; no MCP / live-agent wiring (explicit open decision); the
  demo surface is static docs, not an interactive run.

### Usefulness — 13/20 [INFERRED]
- **[VERIFIED] for:** a named intended user (people publishing landing pages,
  product pages, docs, release notes), a concrete friction, plain-language
  output, one real captured before/after worked example, offline / no signup /
  no data leaving the checkout, fixes that ask rather than invent facts.
- **[VERIFIED] against:** no user research, no human-resolved validation corpus,
  no evidence of adoption, no measured improvement. The criterion asks whether
  the project *clearly shows* who benefits — it shows it, but does not validate it.

### Documentation and reproducibility — 11/15 [INFERRED]
- **[VERIFIED] for:** README (26k chars), 66 hashed `Document` nodes, per-change
  specs and acceptance records, `verification.json`, `repeatability.json`,
  `manifest.json`, exact build/run/verify commands, MIT LICENSE,
  `BUSINESS-CASE.md` with a citation ledger, self-contained bundle, 0 stale
  document hashes.
- **[VERIFIED] gaps:** no public repo, so a judge cannot clone it; the README
  does **not** explicitly answer the official template's "Mode / Why this mode /
  What the graph models / Where the data lives" (it mentions directory and
  single-file stores but not the mode rationale); no demo video; no explicit
  AI-assisted-development disclosure. `HACKATHON.md` still says "No web UI, so
  browser acceptance does not apply", which is stale now that a docs site exists.

## Hard eligibility gates (separate from the score)

| Gate | Status | Rule text |
|---|---|---|
| Devpost submission by 2026-12-11 18:00 PST | **NOT DONE** | Rules Sec. 4, "A complete submission includes…" |
| Public GitHub repo, topic `relate` (required) | **NOT DONE** | Rules Sec. 3; overview "submissions without it may be considered incomplete" |
| Judges can clone, run, see graph unaided | **BLOCKED** by no repo | Overview Requirements |
| Demo: video ≤2 min or working demo link | **PARTIAL** — static docs site only | Rules Sec. 4 |
| New project started on/after 2026-11-11 | **PASS** (Dec 2026) | Rules Sec. 3 |
| Disclose reused earlier code / significant AI use | **PARTIAL** | Rules Sec. 3 "must describe any significant AI use" |
| Statement of Product capabilities, third-party and AI tools | **PARTIAL** | Rules Sec. 4 |
| Persistent inspectable Relate store | **PASS** | Overview checklist |
| "Only prompts or AI-generated text, with no running Relate integration" | **PASS** — real running CLI + store | Overview "GOOD TO KNOW" |

Sources for gate status: `SUBMISSION.md:97-98,105`; `HACKATHON.md:98`;
`research/relate-value-audit.md`.

## Prioritized actions (by points at stake, not effort)

1. **Publication (unblocks all 100 points).** Public repo + `relate` topic tag +
   Devpost entry before Dec 11. Without this nothing else counts.
2. **README template alignment (+1–3 on Documentation).** Add a short "How it
   uses Relate" section: mode chosen (directory + single-file bundle), why, what
   the graph models, where the store lives. Add the AI-use and reused-code
   disclosure.
3. **Demo (+1–3 across Functionality/Usefulness).** A 2-minute capture of
   `build.py` → `diagnose.py` → `relate -c queries/24…` showing the graph.
4. **Make Relate computationally load-bearing (+4–8 on the 30-point criterion,
   highest ceiling).** Move detection rules into traversable graph nodes so an
   ablation breaks the output — the change that converts last turn's negative
   result into a strength. This is a build, not a copy edit.
5. **Validation evidence (+2–4 on Usefulness).** A small human-resolved sample
   with abstention predeclared. Currently explicitly `null / untested`.

## Honest limits

- Sub-scores are **judgments** by this agent, not measurements and not judge
  scores. No judge, competitor score, or historical calibration was consulted.
- Gallery scan: 186 distinct titles extracted from 8 cached `project-gallery`
  pages; extraction is title-only and may miss entries or duplicates. No exact
  name collision was found, but the scan is not exhaustive.
- Cached rules/overview copies were live-verified today; the Resources tab,
  `relate-ideas` repo and Neo4j Community Discord were not re-checked.
- No accuracy, adoption, or outcome claim is made; all three remain untested.
- Deadline and eligibility facts come from the Official Rules; this is not legal
  or contest-advice.

## Sources

- `https://relate.devpost.com/rules` — `/home/ryan/.hermes/cache/web/relate.devpost.com-3a3ab12304.md`
- `https://relate.devpost.com/` — `/home/ryan/.hermes/cache/web/relate.devpost.com-5436a69dea6e490a.cache.md`
- `project-gallery` pages 1–8 — `/home/ryan/.hermes/cache/web/relate.devpost.com-*.cache.md`
- `/home/ryan/relate-anti-slop/manifest.json`, `verification.json`,
  `repeatability.json`, `graph.json`
- `/home/ryan/relate-anti-slop/SUBMISSION.md`, `HACKATHON.md`, `README.md`
- `/home/ryan/relate-anti-slop/research/relate-value-audit.md`
