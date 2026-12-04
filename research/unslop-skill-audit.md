# Audit — the `unslop-draft` skill and the portable `UNSLOP.md` contract

> **SUPERSEDED IN PART, 2026-12-04.** The owner decided the product name
> `anti-slop`. The `/_health` service identifier in the table below is now
> `anti-slop`, and the graph is `anti-slop-method-graph-v0.8` (642 nodes / 664
> relationships, 28 queries). The v0.6 counts and quoted copy here are kept as
> the dated snapshot they were, not as current values.

**As of 2026-12-04.** Checked against the live v0.6 code, the deployed preview,
and the Wikipedia primary sources fetched in
`research/wikipedia-ai-writing-patterns.md`. Findings are tagged **[VERIFIED]**
(reproduced with tool output), **[INFERRED]** (judgement), **[OPEN]** (needs a
decision).

---

## Verdict

The **installed `unslop-draft` skill is current** on the v0.6 changes. The
**project's `UNSLOP.md` is stale in six places**, including a hardcoded node
count that its own skill forbids and a workflow that describes the wrong mode's
output. Neither document says anything about Wikipedia's AI-writing patterns,
which is the gap this research turn exposes.

---

## Source register [VERIFIED]

| Artifact | Path | State |
|---|---|---|
| Installed skill | `/home/ryan/.hermes/skills/unslop-draft/SKILL.md` | 168 lines, plain file (not a symlink, not a git repo), mtime 2026-12-03 20:26 |
| Skill reference | `/home/ryan/.hermes/skills/unslop-draft/references/build-and-verify-pipeline.md` | 66 lines |
| Portable contract | `/home/ryan/relate-anti-slop/UNSLOP.md` | 125 lines, hashed as a `Document` by `sor.py` |
| Graph | `anti-slop-method-graph-v0.6` | `relate info`: 522 nodes / 552 relationships |
| Query files | `queries/*.cypher` | 27; `results/_run_summary.json`: 27 ok, 0 failed |
| Runtime queries | `diagnose.py::load_graph_context()` | 5 (`19`, `21`, `20`, `23`, `17`), plus `27` in style mode |
| Deployed preview | `https://citation-needed.r-k-cook.workers.dev` | `/_health`: `{"status":"ok","service":"citation-needed","draft_mode":true}` |

---

## Real CLI surface [VERIFIED, exact headers]

```
published  # Published-copy diagnosis / ## Published-copy claims /
           ## Published-copy fixes (ranked) / ## Not assessed / ## Graph context
style      # Plain-language check / ## Hard-to-read wording / ## Ranked fixes /
           ## Plainer version / ## What changed / ## What this does not cover
ambiguity  # Ambiguity diagnosis / ## Ambiguity findings /
           ## Improvements (ranked) / ## Not assessed / ## Graph context
```

The `## Graph context` section in all modes is now plain English: "In plain
words: the reasons behind each suggestion are kept in a graph you can inspect…".
It no longer prints `Construct <- MEASURES - Method`, `EVIDENCED_BY`,
`USES_GUIDANCE -> GuidanceRule` or `ABSTAIN` as a traversal string (the word
ABSTAIN remains, explained).

---

## `UNSLOP.md` defects [VERIFIED]

1. **Wrong mode described.** Step 1 says run `--mode published`, then says the
   output has `## Ambiguity findings` and `## Improvements (ranked)`. Those are
   the **default ambiguity** headers; published mode has
   `## Published-copy claims` / `## Published-copy fixes (ranked)`.
2. **Stale graph-context description.** Lines 57–60 describe the pre-v0.6
   internal traversal strings that no longer appear.
3. **Hardcoded stale counts.** "383 nodes / 416 relationships" — measured
   522 / 552. The skill's own hard rule says "never hardcode a node, query, or
   byte total in a skill, doc, or figure".
4. **Wrong query list.** "runs three read-only Cypher queries on every draft:
   19, 20, 17" — actually five (`19`, `21`, `20`, `23`, `17`), plus `27` for
   style mode; 27 query files exist and all 27 execute.
5. **Steps 3–4 are mis-scoped.** `--answers`, `## Faithful revision`,
   `## Verification` and `## Improvement check` are **ambiguity-only**. Published
   mode ignores `--answers` and emits no `## Improvement check`, yet the doc
   presents them as the workflow following `--mode published`.
6. **Hard rule 3 is now ambiguous.** "Do not report style or AI-likeness
   verdicts" — there is now a style lane. It adjusts wording without grading;
   the rule should say that explicitly.

## Installed skill — current [VERIFIED]

`/home/ryan/.hermes/skills/unslop-draft/SKILL.md` already documents `--mode
style`, `C10`-equivalent writing plainness, five separate constructs, the
plain-language mandate, `test_writing_style.py`, the transcript-parser
regression ("before changing any emitted string, grep the repo…"), the
self-audit pitfall (do not feed a whole flattened DOM), and the labelled
workers.dev preview. No correctness defects found.

Small items: `version: 1.0.0` despite the v0.6 content; "Three modes, three
separate constructs" reads as if there are only three constructs; "No public
product name" is stale now that the owner has decided the name `anti-slop`
(2026-12-04); the
reference's step-2 suite list omits `test_claim_figures.py`,
`test_clean_room.py` and `test_writing_style.py`.

---

## Gap relative to Wikipedia's AI-writing patterns [INFERRED]

Neither document mentions Wikipedia's patterns at all. That matters because a
future worker reading the Wikipedia research could reasonably try to add
`delve`, `tapestry`, `underscore`, `pivotal` or "Experts argue" as new lexicon
rules. Three reasons that would be wrong without a decision:

- **Construct separation.** `WP:AISIGNS` targets *undisclosed LLM-generated
  content on Wikipedia* — an authorship-adjacent, Wikipedia-specific editorial
  judgement. This project's lanes measure published-copy claim support, missing
  details in a draft, and readability. A word cluster that correlates with LLM
  output does not measure any of those.
- **Wikipedia says so itself.** `WP:AISIGNS` is an unreviewed advice page:
  "descriptive, not prescriptive", "potential signs of a problem, not the
  problem itself", and it warns humans are near chance at detection. G15
  (the only policy-grade criterion) explicitly says the stylistic signs are
  "not sufficient". The cleanup guide's most reliable method is "check whether
  the sources support the text" — which is the claim-support construct, not an
  authorship verdict.
- **Validation bar.** These are declared editorial observations, not resolved
  outcomes. Adopting them as detector features would need a provenance-backed
  resolved corpus, held-out source-diverse calibration and ≥2,000
  provenance-backed samples. Accuracy remains `null / untested`.

**Measured overlap [VERIFIED]** (from the Wikipedia research turn): 37 of
Wikipedia's watch-terms run through `claim_audit()` / `style_audit()` — 10
flagged (all hype words already in the claim lexicon, plus `robust` in the
style glossary), 27 not flagged. Consistent with the constructs being separate.

**What is genuinely transferable [INFERRED]:** the claim-support tier — vague
attributions, superficial unattributed analysis, hallucinated citations. That
is an **OPEN** product decision, not a defect.

---

## Actions taken

- Rewrote `UNSLOP.md`: correct mode headers, plain graph context, no hardcoded
  counts (point to `relate info`), correct query inventory, ambiguity-only
  scoping for steps 3–4, clarified style rule, and a short
  "Wikipedia's AI-writing patterns — not adopted" section.
- Patched the installed skill: version `1.1.0`, precise construct phrasing,
  proposed-name status, corrected reference suite list, and the same
  Wikipedia construct-separation section.
- Rebuilt the graph because `UNSLOP.md` is a hashed `Document`; re-ran the
  battery. See the completion report for measured results.

## Open decisions

1. Whether to adopt Wikipedia's **claim-support tier** (vague attributions,
   superficial analyses, hallucinated citations) as new guidance rules with a
   RED test and a disclosed probe set — or keep the lexicons as they are.
2. Whether to flip `DRAFT_MODE` off / attach a custom domain to the preview.
   Neither was changed here.

## Honest limits

- I read the four artifacts named in the source register; I did not audit every
  other skill or doc in the profile.
- The Wikipedia claims are grounded in the four pages fetched in the companion
  research artifact; I did not re-open every example diff or DOI in this pass.
- No accuracy, authorship or value claim is made. The abstention remains
  `null / untested`.
