# Score levers — measured comparison, 2026-12-04

> **STATUS 2026-12-04:** levers **1 (graph-resident rules)**, **2 (README
> template + disclosures)** and **3 (two-minute demo)** are implemented and
> verified. Lever 1's falsification test passes: deleting one `DetectorRule`
> node removes a finding. Lever **0 (publication)** is partially done — the
> public repo and `relate` topic were published on 2026-12-04, but the Devpost
> submission is still open and requires explicit owner authorization. Levers 4
> (human-resolved validation) and 5 (inventive mechanism) remain open. See
> `specs/changes/graph-resident-rules/acceptance.md`, `DEMO.md`, and
> `demo/anti-slop-demo.mp4`. The ladder below is the pre-implementation plan.

> **Verdict:** publication is the only lever that turns an unscored entry into a
> scored one; everything else is marginal until that gate clears. After
> publication, the single highest-ceiling change is making Relate
> computationally load-bearing (+5–8 on the 30-point criterion), because it
> converts the negative result in `research/relate-value-audit.md` from a
> liability into the entry's strongest claim. Realistic ceiling after all
> levers: **low-to-mid 80s**, not the ~99 the naive compounded range suggests.

This is a research-phase comparison, not an implementation. All score deltas are
**[INFERRED] judgments**; the underlying facts are **[VERIFIED]** from tool
output or the cached rules/overview. Judging is "in Neo4j's sole discretion"
(Rules Sec. 5); no judge or competitor calibration was consulted.

## Score ladder (weighted totals computed in code)

| Step | Mid / 100 | Naive range | Kind |
|---|---|---|---|
| Baseline, conditional on being submitted | 68 | 57–80 | — |
| 0. Publish: repo + `relate` tag + Devpost | 68 | — | **GATE** |
| 1. Graph-resident detector rules | 75 | 62–88 | BUILD |
| 2. README template + disclosures | 78 | 64–91 | COPY |
| 3. Two-minute demo | 81 | 65–94 | MEDIA |
| 4. Human-resolved validation | 84 | 67–97 | HUMAN |
| 5. Inventive Relate mechanism | 86 | 68–99 | BUILD |

**Caveat [INFERRED]:** the ranges compound independently and are too wide to be
credible past ~85–88. Treat 86 as an optimistic midpoint ceiling, not a forecast.
Levers 4 and 5 overlap with 1 and may not add cleanly.

## Lever detail

### 0. Publication — effective +68 (0 → scored)
- **[VERIFIED] gate:** `SUBMISSION.md:97-98` and `HACKATHON.md:98` record no
  public GitHub repo, no required `relate` topic tag, no Devpost submission.
  Rules Sec. 3: "submissions without it may be considered incomplete"; overview:
  "Judges should be able to clone it, run it, and see your graph without asking
  you anything". Deadline 6:00 PM PST **2026-12-11**.
- Concrete: push the checkout, add topic `relate` (and recommended
  `relate-neo4j-hackathon`), create the Devpost entry with the draft in
  `SUBMISSION.md`, attach the demo link.
- **Needs explicit owner authorization** — publication is an external,
  not-easily-reversed action. Nothing here pushes or submits.

### 1. Graph-resident detector rules — +5–8 on the 30-point criterion
- **[VERIFIED] gap:** `diagnose.py` has 5 Python `CLAIM_PATTERNS` entries and 5
  compiled structural regexes (`HEDGE_RE`, `CHANGE_VERB_RE`, `FIGURE_RE`,
  `VAGUE_AUTHORITY_RE`, `PARTICIPLE_CLAUSE_RE`). The graph has 93 `Pattern`
  nodes but **0 carry an executable regex/match field** — their
  `detection_recipe` is prose. The 14 `GuidanceRule` nodes hold fixes, not
  detection. Hence `research/relate-value-audit.md`: deleting 333 nodes changes
  nothing and a flat `methods.json` shim reproduces the output.
- Concrete: promote a bounded set (~10) of `Pattern` nodes into executable
  `DetectorRule` nodes (`regex`, `kind`, `axis`, `rank`, `fix_gid`); add a
  `USES_RULE` edge from `Method`; make `diagnose.py` load the rule set via Cypher
  instead of Python constants; keep a fail-closed gate if the query returns
  nothing.
- **Falsification test:** delete one `DetectorRule` node in a cloned store and
  confirm the CLI output loses that finding. If it does not, the change is
  cosmetic and earns nothing.
- Effort: medium — new node family, one loader, a RED→green TDD gate, rebuild.
- **[OPEN DECISION]:** approval of the spec before implementation (workspace
  policy requires a spec + acceptance criteria for a behavior change).

### 2. README template + disclosures — +2–3 on Documentation (15)
- **[VERIFIED] gap:** the official README template asks "how are you using
  Relate, and why?" with `Mode`, `Why this mode`, `What the graph models`,
  `Where the data lives`. Our README mentions `store/` (directory) and
  `anti-slop.rl` (single file) and Prerequisites, but has no explicit mode
  rationale section. Rules Sec. 3: "must describe any significant AI use";
  Sec. 4: statement of Product capabilities, third-party and AI tools. Both are
  only partially covered. `HACKATHON.md` still says "No web UI, so browser
  acceptance does not apply" — stale now that a docs site is deployed.
- Concrete: one "How it uses Relate" section (~25 lines), one disclosure
  paragraph, one stale-line fix. Effort: low. Confidence: high — the rules
  literally require it.

### 3. Two-minute demo — +1–3 across Functionality and Usefulness
- **[VERIFIED]:** Rules Sec. 4 requires "a video of up to 2 minutes or a link to
  a working demo". No video files exist; `SUBMISSION.md:20` has exact demo
  commands; the deployed `citation-needed.r-k-cook.workers.dev` site is static
  documentation, not a running demo.
- Concrete: capture `build.py` → `diagnose.py` → `relate -c queries/24…` showing
  the connected path, or point the demo link at an interactive run. Effort:
  low–medium.

### 4. Human-resolved validation — +2–3 on Usefulness, **with a trap**
- **[VERIFIED]:** `accuracy-and-value-audit.json` has
  `accuracy_vs_resolved_outcomes: null`, `result: untested`;
  `value_created_correlation: null`. No human adjudication corpus exists.
- **Trap [INFERRED]:** a token or pseudo-label study would be *worse* than the
  current honest abstention. The standing standard requires human-resolved
  verdicts and provenance-backed scale; unlabeled crawls and pseudo-labels are
  not improvement evidence. A small "validation" section that cannot meet that
  bar risks the Documentation and Usefulness criteria both.
- Recommendation: either do it properly with an abstention predeclared, or keep
  the honest `null / untested` and spend the effort on lever 1.

### 5. Inventive Relate mechanism — +1–2 on Creativity (10)
- **[VERIFIED]:** 186 distinct gallery titles across 8 cached pages, with
  `Claim Graph`, `CiteWeave`, `CiteMap`, `Claim Rings`, `AuditGraph`,
  `QENDROVA Evidence Graph`, `ClauseGraph`, `Crosswalk` in the adjacent cluster.
- Ceiling is low (max 10 points) and this overlaps lever 1. Do not optimize this
  independently.

## What not to do

- **Do not hide or delete `research/relate-value-audit.md`.** It is a hashed
  `Document` in the shipped bundle. Removing it would break the "graph is the
  system of record" claim and would be dishonest. Fix the underlying weakness
  instead (lever 1).
- **Do not invent accuracy, adoption, customer, or outcome figures.** All remain
  explicitly untested.
- **Do not claim a validated product.** The abstentions stay.
- **Do not rename the Worker/URL or restyle the site for points.** No criterion
  rewards that; the docs-site work is done.
- **Do not add MCP / live-agent wiring just because it is an open decision.**
  It only earns points if it makes the graph load-bearing.

## Honest limits

- Sub-score deltas are this agent's judgments; no judge, competitor score, or
  historical calibration exists. Ranges compound optimistically.
- Gallery scan is title-only from 8 cached `project-gallery` pages; not
  exhaustive, may miss entries or duplicates.
- Cached rules/overview were live-verified 2026-12-04T04:53Z; the Resources tab,
  `relate-ideas` repo and Neo4j Community Discord were not re-checked.
- No implementation was performed this turn. No files outside `research/` and
  `sor.py` changed; no deployment, push, tag or submission occurred.

## Sources

- `https://relate.devpost.com/rules`, `https://relate.devpost.com/` — cached
  under `/orig-host/.hermes/cache/web/relate.devpost.com-*.md`
- `/orig-host/relate-anti-slop/research/hackathon-scorecard.md`,
  `research/relate-value-audit.md`
- `/orig-host/relate-anti-slop/diagnose.py` (`CLAIM_PATTERNS`, regexes),
  `graph.json` (`patterns`, `guidance_rules`), `accuracy-and-value-audit.json`
- `/orig-host/relate-anti-slop/SUBMISSION.md`, `HACKATHON.md`, `README.md`
