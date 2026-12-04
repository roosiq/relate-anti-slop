# Improving the app: one mechanism for content fixes

**Status: design research, 2026-12-04. Nothing here is built.** No code, graph,
site or skill was changed for this note. Full captured run:
`research/content-fix-worked-example.txt`.

---

## One-sentence answer

Make the **fix** the product: one graph-resolved, provenance-backed edit object
whose verdict comes from re-parsing the revised text on **all three axes at once**
and proving the targeted finding is gone, no other axis got worse, and no new
claim leaked in. All the methods we have are just different *generators* of
candidate fixes; the novel part is the closed loop that resolves them.

That is a hypothesis, not a validated advantage, and it is **not novel as a
claim-audit** — a hackathon entry already does graph-backed unsupported-claim
auditing (see the collision check below). It may be novel as a way of handling
fixes.

---

## The real run that shows the gap [VERIFIED]

Exact input (one line):

```
Industry experts argue our platform leverages a robust framework, boosting productivity by 300%.
```

Exact commands and unabridged output: `research/content-fix-worked-example.txt`.
Three measured findings:

1. **`--mode published` flagged nothing.** The sentence contains a bare `300%`
   figure, but the unsupported-figure rule only fires when a claim verb starts
   the sentence. On eight natural sentences with figures, **3/8 were flagged**;
   the three hits were "Boosts productivity by 300%.", "Improves throughput by
   40%." and "A 60% gain …" — forms the rule was written to catch. The
   disclosed 6/6 probe set measures the rule's own shape, not natural copy.
   This is the
   "validate on the deployment corpus, not a convenient one" pitfall made
   concrete.
2. **The default ambiguity lane caught what published missed** — it reported
   `[evidence] <unstated>` for the same sentence. Two lanes disagree about the
   same text and nothing reconciles them.
3. **`--mode style` swapped `leverages → uses` and `robust → reliable`** and
   printed a faithful-revision proof, but left `300%` and "Industry experts
   argue" untouched. Wikipedia's vague-attribution tier ("Experts argue",
   "Industry reports") is flagged by **no** lane; verified separately.

Measured graph state: `GuidanceRule 14`, `ImprovementCheck 5`, `Revision 3`,
`Fix 0`. Fixes today are static text on `GuidanceRule` nodes. Only the ambiguity
axis has an in-memory `improvement_verified`, it is never persisted as a fix
outcome, and published/style modes have no apply/verify loop at all.

---

## Live-field collision check [VERIFIED, with limits]

The `creative-ideation` rule for a judged contest: an in-play collision is a
hard gate. I scanned the 176 distinct project names cached from the
`relate.devpost.com` gallery (169 entries, 8 pages) — 13 matched
fix/rewrite/claim/evidence concepts — and opened three full submissions:

| Entry | What it does | Collision verdict |
|---|---|---|
| **Claim Graph** | Rust CLI + embedded Relate: reads a Markdown draft and a run log into a single-file graph; `audit` reports unsupported claims, missing bibliography entries, superseded experiments and wrong figures; `trace` walks a number back to the metric; every answer is read-only Cypher; 150 tests. | **Hard collision on graph-backed unsupported-claim auditing.** Our published lane is not novel in that dimension. It does **not** propose, apply or verify content fixes — it reports findings. |
| **Supersede** | Revision-aware memory for agent facts; authority resolves conflicts; MCP server with eight read-only tools; timeline/date slider. | Adjacent (revisions, lineage, MCP), no content-fix loop. |
| **Crosswalk** | Audit-prep agent that answers with "receipts": requirement ← control ← evidence path, NIST frameworks. | Adjacent (evidence paths), no content-fix loop. |
| Claim Rings, QENDROVA Evidence Graph, TraceWeaver, AuditGraph, Deadline Trace, credit-trail, Mira, Gladiator Ledger, DeltaX Lineage Desk, PLM Graph Audit | name-level only | Not opened; cannot exclude a collision. |

Two targeted web searches outside Devpost returned no results — that is a
search-engine absence, **not** evidence the idea is globally new. Honest claim:
*no exact collision found among the entries I inspected; the claim-audit
dimension is already occupied by Claim Graph.*

---

## The single governing mechanism (proposal)

**One `Fix` object, one resolver, one proof.** Not a feature per method — every
method becomes a *candidate generator* on the same schema.

```
detected span
  → candidate Fix { axis, rule_id, cited_precedent, plain_question }
  → developer answer  OR  named abstention
  → faithful edit (only the supplied answer / a fixed swap; never invented)
  → RE-PARSE ALL THREE AXES on before and after
  → verdict gate:
        targeted finding gone
        AND no other axis gained a finding
        AND no new numerals / names / claims
        AND no authorship, truth or value verdict introduced
  → persist FixOutcome (hash-only: before/after digests, delta, verdict)
```

Four things make this different from the current build:

- **One fix object across all three lanes.** Today the lanes emit three
  unrelated reports and `GuidanceRule` is static text.
- **Cross-lane non-regression.** The worked example shows a span one lane
  catches and another misses; the resolver parses all axes on both sides.
- **Intervention delta is the outcome.** For a guidance/editing tool, the
  measurable outcome is the before/after delta on the revised artifact with a
  no-new-claims proof — not accuracy, not authorship, not value. Today only
  ambiguity mode computes a delta, in memory, and nothing is persisted.
- **Construct-preservation proof.** A fix can never introduce a claim about who
  wrote the text, whether it is true, or what it achieved. Machine-checked,
  tied to the project's existing honesty boundary.

The **fix, not the score, is the primary output**. That is the one mechanism;
everything else is an input to it.

### How each method feeds it (one mechanism, not one role per input)

| Method we have | Role — all produce candidates on the same Fix schema |
|---|---|
| Ambiguity lane | `<unstated>` slots + developer-supplied answers; already has a faithful-revision proof to reuse |
| Published-copy lane | evidence questions for claim shapes; never revises into a stronger claim |
| Style lane | fixed word/phrase swaps; already has the "what changed" proof to reuse |
| Graph / `GuidanceRule` | system of record for rules, limits, sources and now fix outcomes |
| Plain-language rule | exactly one plain question per Fix |
| Abstentions | `abstained` fixes carry no numeric value, ever |
| Wikipedia claim-support tier | new candidate rules (vague attributions, superficial analyses, hallucinated citations) with cited precedents, a RED test and a disclosed probe set — **adoption is an open decision** |
| Wikipedia AI-vocabulary tier | **negative-control set only**, recorded as out of scope; never a detector feature. Wikipedia itself calls these probabilistic triage cues |
| Deployed `workers.dev` preview | optional read-only view of the fix queue — an open extension, not core |
| `unslop-draft` skill | the agent-facing contract for asking, never inventing |

---

## Three genuinely different directions [INFERRED]

### A. Fix Resolution Ledger — recommended
- **Customer / problem:** technical writers and editors shipping published copy
  need to know an edit actually removed the problem without quietly adding a new
  one.
- **Product:** a CLI + inspectable graph of resolved fixes with proofs. Offline,
  deterministic, no hosted service.
- **Why valuable without assuming another tool:** no entry I inspected, and no
  lane in our build, proves that an edit removed the exact finding without
  degrading another construct. Claim Graph audits; it does not resolve edits.
- **Cost:** moderate — one Fix schema, one resolver, one RED suite, a
  hash-only persistence path, and a spec. Reuses three existing proofs.
- **Risk:** the delta is a *text* proxy. It cannot show a reader benefited.
  Value created stays an abstention.

### B. Minimal-Edit Rewrite Engine
- **Different mechanism:** search over the smallest faithful edit set that
  clears findings on all axes, with a minimality proof — an optimization
  problem, not a resolution ledger.
- **Different customer:** a CI gate that refuses copy with unresolved findings.
- **Cost / risk:** higher; combinatorial, and minimality can conflict with
  faithfulness. It is a plausible follow-on, not the first move.

### C. Editor Review Queue (MCP / extension)
- **Classification:** a **feature of A**, not a standalone product. It supplies
  the human answers A needs. Standing up an MCP server without the resolver
  gives an integration with nothing to resolve. Claim Graph and Supersede both
  list MCP as "what's next", so it is not differentiating on its own.

**Recommended sequence:** A → measure the intervention delta on the deployment
corpus → then decide whether B or C is worth adding. Each stage states what it
tests and what evidence would change the recommendation.

---

## What building A would require (proposal, not done)

- Repo-local spec at `specs/changes/fix-resolution/` with goal, non-goals,
  acceptance criteria, affected paths, verification commands, and an explicit
  "must not change" list (no raw text in artifacts, abstentions stay null,
  runtime stays read-only, no new product name/domain/deploy).
- A **RED test first**: assert `Fix`/`FixOutcome` node families, the four gate
  conditions, cross-lane non-regression on the worked-example sentence, and that
  an abstained fix carries no `value`. It must fail before implementation.
- Widen the figure-coverage probe set from 6 probe-shaped sentences to natural
  published copy, with the 3/8 result as the regression baseline. Fix the
  sentence-initial-verb rule at the generator, add a build-time assertion, and
  re-run the battery.
- Add Wikipedia's claim-support tier as rules **only if** the open decision is
  approved; keep the AI-vocabulary tier as a negative control.
- Acceptance: 45+ assertions green, 10/10 repeatability, bundle equivalence,
  hash-only store, no raw draft text, and a captured before/after run.

---

## Moat and validation honesty

- **A moat is a hypothesis.** The only potentially defensible asset is a corpus
  of *resolved fix outcomes* (span + rule + axis + delta + proof) that grows
  with use. That corpus does not exist yet. Data, a graph, a lexicon, an MCP
  server and a deployed site are all copyable and prove no advantage by
  themselves.
- **Accuracy stays `null / untested`.** No human-resolved outcome corpus exists;
  a text delta is not proof anyone benefited. Any adoption of Wikipedia's
  patterns as detector features would need a provenance-backed resolved corpus,
  held-out source-diverse calibration and ≥2,000 provenance-backed samples.
  Declared editorial observations are not resolved outcomes.
- **Novelty claim is narrow:** "no exact collision found among the Devpost
  entries I inspected, and the closed-loop fix resolution is not present in the
  three submissions I read in full." Claim Graph occupies the claim-audit
  dimension. Two external searches returned nothing, which is not evidence of
  global novelty.

---

## Open decisions

1. **Which axis to fix first** — the recommended first move is the
   unsupported-figure coverage gap, because it has a measured 3/8 baseline and
   a concrete generator fix. This is the single decision that unblocks the spec.
2. **Whether to adopt Wikipedia's claim-support tier** as new rules. Not adopted.
3. **Whether the fix ledger is visible on the deployed preview** or stays CLI +
   graph only. Not decided. No deployment, name, domain or submission change was
   made here.

## Limits

- I inspected three of 169 Devpost submissions in full; the rest were
  name-level only. Coverage gaps remain.
- The worked example is one sentence plus eight probes; it is a demonstration of
  a coverage gap, not a validated measurement of the product.
- No user research, no switch interviews, no human-resolved verdicts. The
  customer and problem statements above are hypotheses.
- This note is research only: no implementation, no graph rebuild, no deploy.
