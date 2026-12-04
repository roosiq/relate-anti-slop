# Relate knowledge-gap analysis — embedded research

**Status: research only.** No detector, rule, query, CLI, site or deployment
behaviour was changed. Every number below was measured by read-only Cypher
against the live store on 2026-12-04.[1]

**Counts superseded 2026-12-04.** The owner then authorised instantiating the
reconciliations in the graph. This note is now a hashed `Document`, and the
store reads **816 nodes / 880 rels**, **22 Method nodes**, **32 named queries**
and **93 hashed Documents** after the schema remediation in
`specs/changes/lpg-schema-remediation/`. The
tables below are the pre-change measurement, kept for the audit trail; the new
methods, edges and measured results are recorded in
`specs/changes/rule-gap-methods/acceptance.md`.

## Plain answer

Most of these gaps are not missing knowledge — they are missing *edges*. The
Relate store already holds a 93-record atomic pattern registry, 244 tagged
sources, six research streams, three policy-grade precedents, 24 wiki pages,
23 limits and 85 hashed documents; almost none of it is connected to the 125
executable detector rules.[2][3] One gap cannot be closed from inside the graph
at all: accuracy and value created need resolved outcomes, and no Relate store
on this host contains a single `(draft, stated intent, resolved outcome)`
triple.[6][18]

## 1. The gaps, as observed in this session

- **G1 — false positive.** The published lane flagged `marketing, and commerce`
  as inflation on a real public page. The culprit is `DR056`, a trailing
  `-ing`-clause regex (`,\s+([a-z]+ing\b[^.!?]*)[.?]?$`) that matches any
  word ending in `-ing`, including the noun "marketing"; its companion
  `DR057` excludes finite verbs but not coordinated noun lists.[2]
- **G2 — coverage.** A paragraph of purple prose ("poised to revolutionize",
  "just the beginning", "magic") was not flagged, and vague attributions in
  the same article ("Statistics indicate", "A study shows") were not flagged.
  The published lane measures claim *support*, not slop-likeness or authorship;
  that separation is deliberate, but the vague-attribution tier is a real
  hole.[14][5]
- **G3 — validation.** Accuracy against resolved outcomes and the value-created
  correlation are `null / untested`; the graph records this as an abstention,
  not a zero.[6][17]
- **G4 — integration.** No MCP server, editor extension or live agent wiring
  exists; the harness "installation" is a markdown contract plus prompt
  stubs.[14]
- **G5 — publication.** No public repo, custom domain or Devpost submission;
  the deployment node records `draft_mode: true`, `custom_domain: false` and
  `devpost_submission: false`.[2][15]
- **G6 — the meta-gap.** Declared knowledge is in the graph but not wired to
  the runtime, so the system of record knows more than the tool uses.

## 2. Measured inventory of the live store

| Label | Count | What it holds |
|---|---:|---|
| Source | 244 | URL, domain, source class, provenance level, research stream [2] |
| DetectorRule | 125 | the executable lexicon and structural regexes [2] |
| Pattern | 93 | atomic declared patterns: definition, detection recipe, probe hash, false-positive risk, axis, decision [3] |
| Document | 85 | hashed project docs, audits, specs and research notes [2] |
| Query | 29 | named read-only Cypher queries [2] |
| Limit | 23 | stated limits such as "cannot verify a claim without product evidence" [2] |
| WikiPage | 24 | the method wiki pages [2] |
| Method | 18 | 5 executable, 13 declared [2] |
| GuidanceRule | 14 | ranked fixes used by the three lanes [2] |
| Construct | 10 | the separated constructs, including `C7 value_created` [2] |
| AuditFinding | 9 | measured diagnostics plus two ABSTAIN rows [2] |
| Precedent | 3 | Wikipedia policy/advice pages with caveats [2] |
| ResearchStream | 6 | streams A–F with per-source verification levels [2] |

The 93 patterns split into 46 `adopt`, 23 `propose`, 15 `negative_control` and
9 `out_of_scope`; all 93 carry `status: declared`.[3] Their axes are 37
`authorship_triage`, 22 `claim_support`, 11 `content_framing`, 8
`negative_control`, 7 `structural_gap`, 6 `readability` and 2
`self_reference`.[3] The registry also declares eleven parsing strategies
(P1–P11), including grammar-derived detection, named negative controls and
"descriptive, not prescriptive" handling.[4]

## 3. Where the disconnect is (measured edges)

- **0** edges between any `Pattern` and any `DetectorRule`; **0** edges between
  any `Pattern` and any `Query`.[1] The registry is an island.
- **244** sources, but only **43** are linked to a method via `EVIDENCED_BY`,
  **146** are linked to a research stream, and **67** have neither link.[1][2]
- **93** patterns, but only **28** carry `ON_AXIS` to a construct — and all 28
  land on just two constructs: 22 on `C9 published_copy_claims` and 6 on
  `C10 writing_plainness`.[1][12] Only **12** of the 46 `adopt` patterns have
  that construct link at all.
- `M16` (ambiguity clarification) has **5** guidance rules but **0** detector
  rules; its detection lives in the vendored `pipeline.py`, so one of the three
  lanes is not fully graph-resident.[1][2]
- `25-system-of-record-coverage.cypher` states the exclusions explicitly:
  raw draft/published text, build machinery, test scripts and live capture of a
  user draft are deliberately out of the hashed store.[13]

## 4. Gap → knowledge already in the store → what leveraging it would mean

Proposals only; none implemented.

**G1 — the graph already holds the correct specification.** Pattern `W06`
("Superficial analyses", `adopt`, `claim_support`) says to detect a *VBG
participle clause* after a comma or at sentence end, with no finite verb and no
reporting verb — explicitly "the grammar-derived replacement for the word
list".[3] `DR056` implemented that as `[a-z]+ing\b`, which loses the grammar
and admits nouns.[2] `W06` also carries a false-positive risk note ("legitimate
participial clauses describing a real consequence"), `L10` warns that a
declared surface word-list proxy is not a construct claim, and `X06` is a named
negative control against conflating constructs.[2][3][4] Leveraging this means:
make the rule honour `W06`'s grammatical recipe, add a provenance edge
`DR056 -> W06`, and use "marketing, and commerce" as a disclosed negative
control in a RED test. Boundary: a real POS/coordination test, not another
word list; P3 and P5 in the registry say so.[4]

**G2 — the transferable tier is already catalogued.** `W08` ("Vague
attributions", `adopt`) specifies detecting the *subject class* of an
indefinite plural NP before a reporting verb, not a phrase list — which is
exactly what "Statistics indicate" and "A study shows" need.[3] `A03` ("App
gap: Wikipedia claim-support tier unflagged", `propose`) literally records
this gap and its detection recipe: implement `W06` and `W08` with a RED test and
a disclosed probe set.[3] Eleven further `claim_support` patterns are marked
`propose`, ten `authorship_triage` patterns are `propose` or
`negative_control`, and the three `Precedent` nodes carry the Wikipedia
caveats that stylistic signs are "not sufficient" and that the reliable check
is whether sources support the text.[2][5] The open decision is recorded in
`research/unslop-skill-audit.md`: whether to adopt the claim-support tier as
new guidance rules, or keep the lexicons as they are.[8] Boundary: the 37
`authorship_triage` patterns must stay on their own axis as negative controls —
`X01`, `X04`, `X06`, `L01` explicitly warn that scoring them punishes
competent human writers and conflates constructs.[3][5]

**G3 — cannot be closed from inside the graph.** The store already holds the
*specification of the missing basis*: `C7 value_created`, `O6` (which names
`(draft, stated intent, resolved outcome)` triples), `L20`, assumptions `A2`,
`A3`, `A4`, audits `A1`/`A2` and the ABSTAIN findings `AF06`/`AF09`.[2][6][17]
`accuracy-and-value-audit.md` states the bar: at least 2,000 provenance-backed
triples each with an https resolution URL and date, independent human
adjudication with a written rubric, held-out source-diverse calibration, and a
value measure independent of the text features that define slop.[6] That audit
also states that no such triples exist. A label-and-name inventory of all five
distinct `.rl` stores on this host found no resolved-outcome node family: 0
nodes whose name mentions an outcome, resolution or label, and the largest
other store holds 265 `Slot`, 133 `Gap`, 132 `Filler`, 53 `Commitment` and 36
`Document` nodes — text-internal commitment-slot data, not resolved
outcomes.[18] **This is a hard blocker, not a tuning problem**: more graph
knowledge cannot produce the missing authority-resolved labels.

**G4 — a product decision, not a knowledge gap.** `research/content-fix-architecture.md`
already proposes a "Fix Resolution Ledger" with a RED test and a repo-local
spec, and lists an "Editor Review Queue (MCP / extension)" as one of three
directions; it also says the Wikipedia tier may only be added if the open
decision is approved.[7] `research/relate-integration-state.md` separates
runtime integration (present) from site integration (absent) and names what
"fully integrated" would require.[9] `UNSLOP.md` states plainly that no MCP
server, editor extension or live agent wiring is included.[14] Boundary: these
are declared proposals, not implemented integrations; do not read them as
native capability.

**G5 — the graph already quantifies the lever.** `research/score-levers.md`
measures publication as the largest effective lever (+68, because an
unpublished entry scores zero), and `research/hackathon-scorecard.md` lists
the hard eligibility gates and prioritized actions.[10][11] `SUBMISSION.md`
keeps a Devpost checklist with honest status and open owner decisions.[15]
The deployment node confirms the current state.[2] This is an owner decision,
not something knowledge discovery can close.

**G6 — discoverability.** A new named query could return, per `Pattern`, its
decision, its construct, its precedent and whether any `DetectorRule` cites
it — turning the 0-edge finding into an auditable coverage report. `APPLIES_TO`
edges from the 46 `adopt` patterns to their constructs, and `CITED_PRECEDENT`
provenance on new rules, would make the declared-to-executable chain visible
without changing any output.[12][13] Boundary: `25-system-of-record-coverage.cypher`
must keep its exclusions — hash-only, no raw text, canonical bundle immutable
at runtime.[13]

## 5. Conditions before anything is adopted

1. Constructs stay separate: `C9` claim support, `C10` plainness, `C8`
   ambiguity, `C2` slop-likeness, `C1` authorship and `C7` value created must
   never share a score or a verdict.[2][5]
2. The 15 negative-control patterns stay on their own axis and are never
   scored as zero.[3][4]
3. Every new rule needs a RED test first, a disclosed probe set, and a measured
   before/after against a clean control.[7][8]
4. Hash-only, no raw draft or published-page text, runtime store stays
   read-only, and the canonical bundle remains immutable at runtime.[13][14]
5. Accuracy and value created remain `null / untested` until a resolved-outcome
   corpus with human adjudication exists; a green test suite, 10/10
   repeatability or a bundle check is code validity, not accuracy.[6][17]
6. Publication, custom domain, an extension or a Devpost entry remain owner
   decisions; no deployment was performed here.[15]

## 6. Negative findings and limits

- No resolved-outcome node family in any of the five distinct Relate stores on
  this host (label-and-name inventory), including the separate `reader-burden`
  project's stores; the audit itself states no human-resolved triples exist.[6][18]
- 0 `Pattern`–`DetectorRule` edges and 0 `Pattern`–`Query` edges; 46 `adopt`
  patterns have no executable rule.[1]
- All 93 patterns are `status: declared`; they are editorial observations, not
  parsed from running code and not validated outcomes.[3]
- 67 of 244 sources are unlinked to both a method and a research stream;
  provenance is recorded per source but 136 are child-verified and not
  parent re-fetched.[2]
- The `reader-burden` stores belong to a different project; they were checked
  only for resolved-outcome data and none was found.[18]
- This is a research comparison with measured evidence, not an implementation.
  No rule, query, CLI output, site page, deployment or figure behaviour was
  changed.

## Sources

[1] file:///home/ryan/relate-anti-slop/anti-slop.rl — anti-slop.rl
[2] file:///home/ryan/relate-anti-slop/graph.json — graph.json
[3] file:///home/ryan/relate-anti-slop/research/pattern-registry.json — research/pattern-registry.json
[4] file:///home/ryan/relate-anti-slop/research/pattern-registry.md — research/pattern-registry.md
[5] file:///home/ryan/relate-anti-slop/research/wikipedia-ai-writing-patterns.md — research/wikipedia-ai-writing-patterns.md
[6] file:///home/ryan/relate-anti-slop/accuracy-and-value-audit.md — accuracy-and-value-audit.md
[7] file:///home/ryan/relate-anti-slop/research/content-fix-architecture.md — research/content-fix-architecture.md
[8] file:///home/ryan/relate-anti-slop/research/unslop-skill-audit.md — research/unslop-skill-audit.md
[9] file:///home/ryan/relate-anti-slop/research/relate-integration-state.md — research/relate-integration-state.md
[10] file:///home/ryan/relate-anti-slop/research/score-levers.md — research/score-levers.md
[11] file:///home/ryan/relate-anti-slop/research/hackathon-scorecard.md — research/hackathon-scorecard.md
[12] file:///home/ryan/relate-anti-slop/queries/28-integration-overview.cypher — queries/28-integration-overview.cypher
[13] file:///home/ryan/relate-anti-slop/queries/25-system-of-record-coverage.cypher — queries/25-system-of-record-coverage.cypher
[14] file:///home/ryan/relate-anti-slop/UNSLOP.md — UNSLOP.md
[15] file:///home/ryan/relate-anti-slop/SUBMISSION.md — SUBMISSION.md
[17] file:///home/ryan/relate-anti-slop/research/relate-value-audit.md — research/relate-value-audit.md
[18] file:///home/ryan/reader-burden/graph/commitment-slots.rl — reader-burden commitment-slots.rl
