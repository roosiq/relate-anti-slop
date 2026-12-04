# UNSLOP — agent command contract

**Use when** a developer wants to unslop **user-facing published copy**
(landing pages, product pages, docs, release notes) inside Copilot, Claude Code,
Hermes, or a similar agent. The goal is to **guide the developer to make
improvements based on the parsing results** — not to classify the text, not to
detect AI authorship, and not to score its value.

Three modes, each on its own construct. In every mode you make the edit; the
check only shows you where to look:

- **`--mode published`** for published copy. It flags promises with no proof,
  numbers with no explanation, inflated benefit words, vague offers and
  rhetorical slogans. It asks for the evidence and never rewrites a claim into
  something stronger.
- **`--mode style`** for hard-to-read writing. It flags hard-to-read words,
  long sentences, passive phrasing and nouns standing in for verbs, then offers
  a plainer version built only from fixed, meaning-preserving word and short
  phrase swaps. It adjusts wording; it does not grade the writing.
- **Default (no flag)** for short action-commitment drafts. It looks for who
  must act, by when, exactly which items, and what a pronoun refers to. This is
  the only mode with the apply/verify loop below.

Five constructs stay separate: published-copy claim support, ambiguity,
writing plainness, slop-likeness and authorship probability. `value_created` is
an explicit abstention. No lane is a validated product.

**Plain language is the default for all output.** Every mode opens with an
`In plain words` summary that says what the check does and what it does not
conclude. Internal names such as `hard_gap`, `ABSTAIN` and `Construct(C9 ...)`
are explained in ordinary sentences; a machine token stays only in a small
parenthetical where a test needs it for traceability. Do not reintroduce jargon
into user-facing output.

The tool is offline, deterministic, model-free, makes no network calls and
writes no files. It **queries a persistent Relate store at runtime** — the
ranked fixes come from `GuidanceRule` nodes via read-only Cypher, so the graph
is the source of truth. Pass `--graph PATH` to point at a different store; the
default is `anti-slop.rl`. A missing store is a hard error, not a silent
fallback — run `python3 build.py` first if needed.

## Install

Copy this file into your agent's command/prompt location:

- **Copilot:** `.github/prompts/unslop.prompt.md`
- **Claude Code:** a slash command in `.claude/commands/unslop.md`, or paste
  into `CLAUDE.md`
- **Hermes:** the installed `unslop-draft` skill (`skill_view(name='unslop-draft')`)

All commands run from the checkout root.

## The workflow

**Step 1 — diagnose.** Run the CLI on the published copy:

```
cd <checkout>
python3 diagnose.py --mode published --text "<the published copy>"
```

The output has `# Published-copy diagnosis`, `## Published-copy claims` and
`## Published-copy fixes (ranked)`: one row per flagged span, then ranked
`Fix:` / `Why:` / `A good answer:` entries. A `## Not assessed` section names
what the check does not cover, and `## Graph context` explains in plain words
that the reasons behind each suggestion are stored in a graph you can inspect,
with its limits and sources recorded beside it.

For hard-to-read prose use `--mode style` and read `## Plainer version` plus
`## What changed`. The proof there (no new numerals, sentence count unchanged,
fixed-list-only swaps) is what makes the revision trustworthy.

For a short action-commitment draft, drop both flags to use the ambiguity axis;
that mode emits `## Ambiguity findings` and `## Improvements (ranked)` instead.

Optional `--intent "<what the draft is supposed to accomplish>"` adds a short
checklist in the ambiguity mode.

**Step 2 — ask, never invent.** Present the ranked fixes to the developer and
ask for the missing values. **Never invent** an owner, date, count, referent or
source. The guidance describes only the *shape* of a good answer. A
`<unstated>` span cannot be substituted at all — it must be asked about, never
filled. In published and style modes, collect the answers and revise the copy in
the agent, preserving every claim.

**Steps 3 and 4 apply to the ambiguity (default) mode only.** Published mode
ignores `--answers` and emits no `## Improvement check`; style mode emits its
own `## What changed` proof instead.

**Step 3 (ambiguity only) — apply only supplied values.** When the developer
answers, pass them as JSON keyed by slot kind (`owner`, `deadline`, `quantity`,
`referent`, `evidence`):

```
python3 diagnose.py --text "<draft>" \
  --answers '{"quantity": "the three open items", "deadline": "by 2026-12-20"}'
```

The `## Faithful revision` substitutes only developer-supplied values into
spans that literally occur. The `## Verification` block proves no token outside
(draft + supplied answers), unchanged sentence count, and no new numerals.

**Step 4 (ambiguity only) — check the improvement.** The `## Improvement check`
re-parses the revised draft with the same deterministic lane and reports open
ambiguity slots before/after, `resolved`, `newly_introduced` and
`improvement_verified`.

- `**Improvement verified.**` — fewer unresolved obligations, no new claims.
- `**Improvement not verified.**` — the supplied answer was still vague, or the
  revision was not faithful. Ask for a concrete answer and try again. Do not
  claim success.
- `**Lane limitation:**` — the re-parse flagged a word the developer just
  supplied (for example a named team). Verification stays strict; explain this
  to the developer rather than lowering the bar.

## Why the graph matters

`diagnose.py::load_graph_context()` runs five read-only Cypher queries on every
draft — `19-runtime-guidance.cypher`, `21-published-copy-guidance.cypher`,
`20-runtime-context.cypher`, `23-published-copy-context.cypher` and
`17-value-created-coverage.cypher`. Style mode additionally loads
`27-writing-style-guidance.cypher`. The repository holds 32 named queries and
`run.py` executes all of them; the exact counts are in
`results/_run_summary.json`.

Changing a `GuidanceRule` in the graph changes the CLI output without touching
Python — verified by `test_graph_runtime.py::test_HG4` and
`test_published_copy.py::test_PC5`. Query the store for current counts with
`relate info -d ./anti-slop.rl --json`; **never hardcode a node, query or byte
total** in a skill, doc or figure. The persistent store (`store/` or
`anti-slop.rl`) is inspectable.

## Structural claim detectors (v0.7)

`claim_audit()` now also derives findings from clause structure, mapped to the
existing kinds: a change verb followed by a bare figure anywhere in a clause
(not only at sentence start), an unattributed trailing `-ing` analysis, and a
vague authority attribution. Hedged or report-shaped figures are excluded by a
closed hedge class. No new kinds were added, so the five-kind contract and the
graph-sourced ranking are unchanged. RED suite: `test_site_content_fixes.py`.

## Wikipedia's AI-writing patterns — not adopted

Research note: `research/wikipedia-ai-writing-patterns.md`.

Wikipedia's `WP:AISIGNS` is an **unreviewed advice page** from WikiProject AI
Cleanup, not policy. It calls its list "descriptive, not prescriptive" and
"potential signs of a problem, not the problem itself", warns that humans are
near chance at detection, and the cleanup guide says the most reliable check is
"check whether the sources support the text". The only policy-grade criterion
(G15) explicitly says the stylistic signs are "not sufficient".

Its well-known word clusters (`delve`, `tapestry`, `underscore`, `pivotal`,
`vibrant`, "not just X but Y", rule of three) are **not** lexicon rules here.
They are authorship-adjacent triage cues for encyclopedic text, not measures of
claim support or readability, and they are declared editorial observations, not
resolved outcomes. Adding them as detector features would conflate the
constructs and would be unvalidated.

The transferable tier is Wikipedia's *claim-support* material: vague
attributions ("Experts argue", "Industry reports"), superficial unattributed
analysis, and hallucinated citations. Adopting any of it is an **open decision**
that would need new guidance rules, a RED test and a disclosed probe set. It has
not been done.

## Hard rules

1. **Never invent** an owner, date, count, referent, evidence or claim. The
   tool asks; the developer answers.
2. **ABSTAIN on `value_created`.** It is a resolved outcome, not a text
   property. No numeric value score is emitted, and the correlation with slop
   is `untested` (`null`). See `value-created-diagnostic.json`.
3. `slop_likeness` and `authorship_probability` are **off this surface** by
   design. The style lane adjusts wording without emitting a style score,
   AI-likeness verdict or authorship verdict.
4. Do not lower `improvement_verified` to make a result look better. Fail
   closed and explain.
5. Each mode measures only its own construct. A text delta is not proof anyone
   benefited; value created stays an abstention.
6. Do not run the CLI without a Relate store present; there is no silent
   fallback. Run `python3 build.py` first if needed.
7. **Before changing any emitted string**, grep the repo for regexes and
   assertions that match it. Generated transcripts are re-parsed into graph
   nodes; a rendering change that drops a matched token can silently empty an
   entire node family. Accept both old and new forms in the parser, then
   compare node/edge counts against the pre-change baseline.
8. When self-auditing the project's own page, feed **one paragraph of visible
   prose**, not the whole flattened DOM. Space-joining headings, nav and body
   text creates artificial long sentences. Quoted examples of flagged language
   inside `<code>` are a positive control, not a regression.

## Honest limits

- The lexicons are hand-curated and measured on disclosed probe sets and local
  published pages. Accuracy against human-resolved outcomes is
  `null / untested`; see `accuracy-and-value-audit.md`.
- No MCP server, editor extension or live agent runtime wiring is included;
  this contract is portable, not installed into a specific product.
- No draft text is persisted by the CLI, and the canonical bundle is immutable
  at runtime.
- A `workers.dev` preview exists as a **labelled draft**. It is not a hosted
  service or a publication. The public repo is
  https://github.com/roosiq/relate-anti-slop (topics `relate`,
  `relate-neo4j-hackathon`); the Devpost submission remains an open owner
  decision. See `SUBMISSION.md` and `HACKATHON.md`.
