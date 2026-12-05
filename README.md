# Anti-Slop Methods → Relate

## Quick start

From a checkout. Python 3 (standard library) and the `relate` CLI are the only
prerequisites.

```bash
# Install Relate — signature-checked, installs to ~/.local/bin
curl -sSfL https://relatedb.ai/install.sh | bash
export PATH="$HOME/.local/bin:$PATH"        # if `relate` is not on PATH yet
relate --version
relate skill install --agent claude-code    # optional: teach your coding agent Relate
relate agent-context                        # command reference for the installed version

git clone https://github.com/roosiq/relate-anti-slop.git
cd relate-anti-slop
python3 build.py                            # rebuild the directory store
python3 run.py                              # execute all 32 named queries
python3 diagnose.py --mode published --file ./copy.html
python3 diagnose.py --mode style --file ./copy.html
```

A missing store is a hard error. The check prints to stdout and writes no files.
The full install guide is at https://relatedb.ai/docs/get-started/install/.
The graph model, the runtime query, measured counts and disclosures are on the
technical detail page: https://anti-slop.ryancook.name/technical.

## Prerequisites

- **Python 3** — standard library only; there is no `pip` / `npm` dependency.
- **The `relate` CLI** — built and verified against **Relate v1.5.0**, installed
  with the signature-checked one-liner above. Confirm with `relate --version`.
  Every command below shells out to `relate`; nothing else is required.
- No account, signup, server, or network access at runtime.

Everything the build needs is under `vendor/` (see `vendor/README.md`). The
`relate` binary is the only external dependency; no path outside the checkout
is used at build or run time.

## Setup and run

The Devpost README template asks one question directly: how are you using
Relate, and why?

- **Mode:** both, persistently. `store/` is a directory store (build target and
  system of record); `anti-slop.rl` is a single-file clone with identical rows.
  In-memory mode is not used.
- **Why this mode:** in-memory data disappears when the app stops, so a judge
  could not inspect it. Either form is queried with `relate -d <path>` with no
  server, signup or network access.
- **What the graph models:** methods and the constructs they measure versus the
  constructs they are marketed as measuring; evidence sources, limits,
  abstentions, hashed documents, named queries, 93 declared patterns,
  3 precedents, 3 detectors, 1 deployment, and **125 executable
  `DetectorRule` nodes** joined to their methods by `USES_RULE`.
- **Where the data lives:** `store/` and `anti-slop.rl`, both in this repository.
  `python3 build.py` rebuilds the directory; `python3 run.py` runs all
  32 named queries; `diagnose.py` loads fixes, connected provenance and every
  detection rule from the store via read-only Cypher at runtime.

## Where the data lives

`store/` is the native directory store; `anti-slop.rl` is the portable
single-file clone produced with `relate clone ./store ./anti-slop.rl`. Both are
committed. `graph.json` is the canonical parameter file and `manifest.json`
records node and edge counts. No raw draft or published-page text is stored —
documents are hashed only. Rebuild is idempotent and deterministic.

Run anti-slop on the file you're writing, from an agent command or skill
contract. It points at the filler - inflated numbers, buzzwords, empty slogans
- and asks one plain question per line, so you can cut the slop and keep the
facts before the draft ships. That check is backed by a
persistent Relate graph of the **anti-slop method landscape**: methods, the
constructs they actually measure, the constructs they are sold as measuring,
their sources, limits, cooperation assumptions, explicit abstentions, and the
real findings of two executed deterministic lanes.

Built from an earlier 23-page local method review and an axis-separated
reader-burden slot prototype, both by the same author (see
`vendor/README.md` for exact origins). Relate v1.5.0. The public repository is
**https://github.com/roosiq/relate-anti-slop**, tagged with the required
`relate` topic and the recommended `relate-neo4j-hackathon` topic. A labelled
The documentation is served at **https://anti-slop.ryancook.name**, with a
`workers.dev` preview alongside it. **No Devpost submission has been made** —
that remains an explicit owner decision.

## How it uses Relate

The README template asks one question directly, so here it is.

- **Mode:** both, persistently. `store/` is a **directory** store (the build
  target and system of record); `anti-slop.rl` is a **single-file** bundle
  cloned from it and returns identical query rows. In-memory mode is not used.
- **Why this mode:** in-memory data disappears when the app stops, so a judge
  could not inspect it. The directory is what `build.py` writes; the single
  file is what ships in `relate-anti-slop.zip`. Either can be queried with
  `relate -d <path>` without a server, signup or network access.
- **What the graph models:** methods and the constructs they measure versus
  the constructs they are marketed as measuring; evidence sources, limits,
  explicit abstentions, hashed documents, named queries, 93 declared patterns,
  3 precedents, 3 detectors, 1 deployment — and **125 executable
  `DetectorRule` nodes** joined to their methods by `USES_RULE`.
- **Where the data lives:** `store/` and `anti-slop.rl`, both in this
  repository. `python3 build.py` rebuilds the directory; `python3 run.py`
  runs all 32 named queries; `diagnose.py` loads fixes, connected provenance
  and **every detection rule** from the store via read-only Cypher at runtime.

The graph is load-bearing, not decorative: delete one `DetectorRule` node in a
cloned store and the CLI stops flagging that phrase. That claim is deliberately
narrow — the 125 `DetectorRule` nodes are load-bearing, while the rest of the
graph is a **queryable catalogue and audit trail**, not a detector:
`research/relate-value-audit.md` removed 333 catalogue nodes with no output
change, whereas deleting a rule does change the output.
`test_graph_resident_rules.py` proves the ablation;
`research/graph-rules-baseline.json` proves the output did not change when the
rules moved out of Python.

## Disclosures

- **AI-assisted development:** this project was built with an AI coding agent
  (Hermes Agent, model `tencent/hy4`) that wrote the code, specs,
  documentation and assets under the owner's direction. **No LLM is called at
  runtime** — every detector is a deterministic regex loaded from the graph.
  There are no model calls, network calls, API keys or paid services.
- **Reused earlier code:** `vendor/pipeline.py` and `vendor/fixtures.json`
  come from an earlier local reader-burden prototype by the same author;
  the 23-page method review that seeded `sources.json` is also earlier local
  work by the same author. Origins are listed in `vendor/README.md`. All are
  included in this repository under its MIT LICENSE.
- **Third-party tools:** Relate v1.5.0 (the hackathon product), Python 3
  standard library, and Cloudflare Workers / Wrangler for the preview
  documentation site. No other runtime dependency.
- **Product capabilities used:** CLI, persistent directory store, single-file
  clone, and read-only Cypher queries. MCP, Bolt, HTTP, WebAssembly, Aura and
  Neo4j connections are **not** used.

## Verify it yourself

A judge can clone the public repo and check everything without asking the
author:

```bash
git clone https://github.com/roosiq/relate-anti-slop.git
cd relate-anti-slop
python3 build.py && python3 run.py && python3 verify.py && python3 test_repeat.py
relate info -d ./anti-slop.rl --json
relate clone ./store ./anti-slop.rl
```

**Ablation — the graph is load-bearing.** Clone the store, delete one
`DetectorRule` node, and re-run the CLI. The flagged phrase disappears:

```bash
cp -r store ./store-copy
relate -d ./store-copy --json -c "MATCH (r:DetectorRule {id:'DR039'}) DETACH DELETE r"
python3 diagnose.py --graph ./store-copy --mode published --text "We delve into the details."
# Full store: one [inflation] finding for `delve into`.
# After the deletion: "Nothing flagged. No unsupported claim shapes found."
```

`test_graph_resident_rules.py` asserts that regression. The full demo script is
in `SUBMISSION.md`; the captured transcript is `DEMO.md` and the 80-second
video is `demo/anti-slop-demo.mp4`. Both store forms are inspectable with
`relate info -d <path> --json`.

## A worked example (real output)

The single most useful query in the store is `queries/02-marketed-vs-measured.cypher`.
It asks a question a flat list cannot: **which methods are sold as measuring one
construct but actually measure another?**

```bash
relate -d ./anti-slop.rl --json < queries/02-marketed-vs-measured.cypher
```

Real rows (`results/02-marketed-vs-measured.json`):

| method | name | measures | sold_as |
| --- | --- | --- | --- |
| M01 | Statistical / zero-shot text detection | authorship_probability | slop_likeness |
| M03 | Generation-time watermarking (SynthID) | provenance_origin | authorship_probability |
| M05 | Mandatory disclosure (EU AI Act Art. 50) | provenance_origin | authorship_probability |
| M07 | Community and editorial gates | slop_likeness | authorship_probability |
| M12 | Slop-likeness scoring | slop_likeness | authorship_probability |
| M14 | Surface register proxy (executed lane) | slop_likeness | reader_burden |

M14 is the exact conflation corrected earlier in this project: jargon/style
signals were being counted as reader burden until the axes were split. The graph
now makes that mismatch a first-class, queryable fact rather than a note.

A second query (`04-unmeasured-constructs.cypher`) returns one row:
`C4 factual_accuracy — "Is the content true?"` has **no method** in the whole
catalogue. A third (`03-competency-authorship.cypher`) answers "how can I tell
if text is AI-written?" with the only two detection methods and their four
documented limits each — including "Cannot prove authorship" and "Systematic
bias against non-native English writers".

## Graph model

Node families — exact counts live in `manifest.json` and
`relate info -d ./store --json` (they change as evidence is added):
`Construct`, `Method`, `Source`, `Limit`, `Assumption`, `OutOfScope`,
`WikiPage`, `Example`, `Finding`, `ResearchStream`, `GuidanceRule`,
`PublishedPage`, `ClaimFinding`, `Document`, `Query`, `Audit`,
`AuditFinding`, `Run`, `RunFinding`, `RunAnswer`, `Revision`,
`ImprovementCheck`.

Relationship types:

- `(:Method)-[:MEASURES {claim_strength}]->(:Construct)` — what it actually measures
- `(:Method)-[:MARKETED_AS]->(:Construct)` — what it is sold as
- `(:Method)-[:LIMITED_BY]->(:Limit)`, `-[:REQUIRES]->(:Assumption)`,
  `-[:ABSTAINS_ON]->(:OutOfScope)`
- `(:Method)-[:EVIDENCED_BY]->(:Source)`, `-[:DOCUMENTED_IN]->(:WikiPage)`
- `(:Source)-[:REPORTED_BY]->(:ResearchStream)`
- `(:Example)-[:HAS_FINDING]->(:Finding)`, `-[:DECLARES_ABSTENTION]->(:OutOfScope)`
- `(:Finding)-[:PRODUCED_BY]->(:Method)`, `-[:ON_CONSTRUCT {status}]->(:Construct)`

Six constructs are kept distinct: `authorship_probability`, `slop_likeness`,
`reader_burden`, `factual_accuracy`, `provenance_origin`,
`distribution_integrity`. A method may measure none of them (M11 media input
protection, M15 human review) and declares that instead of being silently scored
as zero.

## What is real, what is declared

- **Executed locally (2 lanes).** `M13 burden slot extraction` and
  `M14 surface register proxy` actually ran the deterministic commitment-slot
  extractor over the 26 real examples collected 2026-12-02, producing 22
  `Finding` nodes with `status` = `hard_gap` / `vague` / `filled`.
- **Declared, not reproduced (11 methods).** C2PA, SynthID, EU AI Act, Google
  spam policy, Stack Overflow / Wikipedia gates, commercial detectors, plain
  language, workslop norms, media protection, human review. These are modelled
  with their real primary sources and limits; no cryptographic signing,
  watermarking, ranking, or moderation was run.
- **Abstained explicitly.** 23 method-level `ABSTAINS_ON` edges, 1
  construct-level `CONSTRUCT_ABSTAINS_ON` edge and 7
  example-level `DECLARES_ABSTENTION` edges cover factual errors, unreviewed
  process, social cost and task mismatch — constructs that need evidence
  outside the text.
- **Evidence provenance is visible.** 98 `Source` nodes are parent-verified
  from the first-pass sweep; 146 are second-pass stream sources. Ten of those
  were re-fetched and checked by the parent (`parent-verified (second pass,
  re-fetched)`); the remaining 136 are labelled `child-verified
  (stream-fetched; not parent re-fetched)`. `14-source-provenance.cypher`
  separates all three levels.

## Second pass (the six research streams)

After the first build, six parallel research streams (detection,
provenance/regulation, platform, community, code/media, workplace) returned
findings files with verbatim quotes in the earlier local research directory.
Their 163 raw URLs were registered; ten consequential primary URLs were
re-fetched and their key sentences checked before being used. That added 146
new `Source` nodes, 9 new `Limit` nodes (`L11`–`L19`, including "Paraphrase
attacks collapse detection", "C2PA makes no truth judgement", "Content
Credentials can be stripped", and "Construct separation corroborated by
vendors"), 16 new `LIMITED_BY` edges and 16 new `EVIDENCED_BY` edges.
`queries/16-second-pass-limits.cypher` joins them. The wiki gained
`20-supplementary-findings.md` and now has 24 pages / 244 ledger entries.

Nothing was rewritten in place on finished wiki pages: their `## Gaps` sections
now carry a second-pass note pointing to the new page.

## v0.2 — developer-facing ambiguity diagnosis

The work is aimed at a developer unslopping a draft inside Copilot, Claude Code
or a similar agent. That reframes it from "detect slop" to "point at the spans
that leave the reader holding work, then ask". Two constructs are encoded
separately in the graph:

- `C8 ambiguity` — text-internal and measurable; `M16` measures it, and it is
  `PART_OF C3 reader_burden` (a component, not a synonym).
- `C7 value_created` — a resolved outcome, **not** a text property. Zero
  `MEASURES` edges, `CONSTRUCT_ABSTAINS_ON O6`. `17-value-created-coverage.cypher`
  returns `n_methods = 0`, `verdict = ABSTAIN`. `value-created-diagnostic.json`
  records the correlation with slop as `null` / `untested`; the naive value
  proxy built from the same feature family gives r = -0.8107 by construction.

`diagnose.py` is offline, deterministic and model-free. It emits ranked
clarification questions, always abstains on value created, never fills an
unfilled slot, and only substitutes developer-supplied values in `--answers`
mode. It writes no files and makes no network calls. Real output:

```
$ python3 diagnose.py --text "Several things need to be handled soon." \
    --intent "Assign the migration work" \
    --answers '{"quantity": "Three migration items", "deadline": "by Friday"}'

## Ambiguity findings
1. [owner] `<unstated>` — Who owns this action? (rule: action:owner_missing, status: hard_gap)
2. [deadline] `soon` — By when? (rule: action:date_vague, status: vague)
3. [quantity] `several` — Exactly how many / which items? (rule: quantity:unresolved, status: hard_gap)

## Not assessed
- `value_created`: **ABSTAIN** ... No numeric value score is emitted.

## Faithful revision
Three migration items need to be handled by Friday.

## Still unresolved
- `owner`: `<unstated>` — asked, not filled (no span to substitute).

## Verification
- introduced tokens outside (draft + supplied answers): `[]`
- sentence count unchanged: `True` / new numerals: `[]` / faithful: `True`
```

The proof is mechanical: no token outside (draft UNION supplied answers),
sentence count unchanged, no new numerals. The `<unstated>` owner is asked,
never invented. Slop-axis (`gloss`) slots are excluded from this surface
entirely. No MCP server, editor extension or live agent integration is built;
wiring the output into a specific agent is a later change.

## Files

- `store/` — persistent Relate directory store (the system of record)
- `anti-slop.rl` — single-file Relate bundle, cloned from `store/`, query-identical
- `methods.json` — curated method/construct/limit ontology with stable IDs
- `sources.json` — first-pass parent-verified, second-pass stream sources and
  any remaining weaker leads, with an explicit provenance level on each
- `build.py` — builds the store via `UNWIND $g.*` (self-contained statements).
  A rebuild **replaces** `store/`; running it twice produces the same graph,
  never a doubled one (an earlier version appended and was fixed).
- `queries/*.cypher` — all named queries, including `26-abstention-integrity`
- `vendor/` — vendored inputs (pipeline, fixtures, wiki filenames, 22 real
  published pages, citation + diagram helpers) so the bundle rebuilds offline
- `LICENSE` — MIT; `vendor/README.md` records vendored provenance
- `claim-coverage.json` / `build_claim_coverage.py` — disclosed probe set and
  measured coverage for the hand-curated unsupported-figure lexicon
- `ADVERSARIAL-AUDIT.md` — adversarial audit of the full submission
- `run.py` → `results/*.json` — executes every query
- `test_repeat.py` → `repeatability.json` — 10 fresh builds, hash comparison
- `verify.py` → `verification.json` — acceptance assertions (exact count in
  that file); includes a graph-level abstention-integrity gate
- `diagnose.py` — offline CLI with three separate checks: missing details in a
  draft (default), claims in published copy (`--mode published`), and plain
  language (`--mode style`). All output is plain English.
- `test_*.py` — seven TDD acceptance suites
- `specs/changes/*/` — proposal, design, tasks, acceptance per change
- `brand/` — brand book, website brief, `brand.json` (replaceable name token),
  `tokens.css` (shadcn dark), deterministic generators and all art assets.
  Visual direction: shadcn dark + distorted flowing imagery; dark is the brand.
- `manifest.json`, `graph.json` — build manifest and canonical parameter file

## Run

```bash
cd relate-anti-slop
python3 build.py                       # rebuild store/ + manifest.json
python3 run.py                         # run all 15 queries -> results/
relate clone ./store ./anti-slop.rl    # portable single-file bundle
python3 verify.py                      # 14 acceptance checks
python3 test_repeat.py                 # 10 fresh builds + bundle/negative controls
```

Or query the bundle directly:

```bash
relate -d ./anti-slop.rl --json \
  "MATCH (c:Construct)<-[:MEASURES]-(m:Method) RETURN c.name AS construct, m.name AS method ORDER BY construct, method"
```

## Verification (measured, 2026-12-03)

- All named queries executed without error; row counts in
  `results/_run_summary.json`. Exact totals are read from those files.
- All acceptance assertions pass (`verification.json`).
- 8/8 `test_diagnose.py`, 7/7 `test_guidance.py`, 7/7 `test_user_journey.py`,
  7/7 `test_graph_runtime.py`, 8/8 `test_published_copy.py`,
  9/9 `test_system_of_record.py`, 4/4 `test_claim_figures.py`,
  6/6 `test_clean_room.py`, 7/7 `test_writing_style.py` TDD tests pass;
  every suite had a real RED gate.
- Repeatability: **10/10** identical `graph.json`, store info, parquet payload
  bytes, and all query results across 10 independent fresh-process builds.
- Single-file `.rl` bundle returns identical rows to the directory store.
- Negative control passes: `C4 factual_accuracy` has no `MEASURES` edge, so the
  query returns zero rows rather than a fabricated method.
- Store: counts recorded in `manifest.json` and `relate info`. Structural
  invariant holds:
  `sum(manifest.nodes) == node_count` and `sum(manifest.edges) == rel_count`.

## Guidance loop (v0.3, 2026-12-03)

The product goal is to **guide a developer to make improvements from the
parsing results**, not to classify text. `diagnose.py` now emits a verdict and
plainspoken ranked fixes (`Fix:` / `Why:` / `A good answer:`) describing only
the *shape* of a good value, never an invented owner, date or count. When the
developer supplies answers, the tool re-parses the revised draft with the same
deterministic lane and reports an **improvement check**: open slots before and
after, resolved, newly introduced, and `improvement_verified`.

- Worked example: 3 open slots → 1, net improvement 2, faithful `True`,
  `improvement_verified: True`; the unstated owner stays asked, not invented.
- Fail-closed: a vague supplied answer (`soon-ish`) leaves open slots unchanged
  and reports `Improvement not verified` rather than claiming success.
- STAND-IN set of 6 developer-like drafts: mean net improvement 1.17, 4/6
  verified, 6/6 faithful.
- **Real defect found by testing:** `WEAK_OWNERS` contains `team`, so a concrete
  supplied owner is re-flagged as weak. 2 of 6 cases were rejected for this.
  The tool now emits an explicit `Lane limitation` note and keeps the bar
  strict — it was not lowered to make the numbers look better.

This measures ambiguity reduction in the text, not value created; `value_created`
remains `null` / `untested`. Spec: `specs/changes/guidance-loop/`.

## Workflow diagram

![How the published-copy lane does the work](assets/workflow.png)

Two inputs converge: real published copy through `claim_audit()`, and the
persistent Relate store through read-only Cypher. `render_published()` merges
the findings with graph-sourced `GuidanceRule` fixes. The bottom band shows the
three output sections; the caveat strip states what is declared, unvalidated
and not deployed. Source: `diagram_workflow.py` → `assets/workflow.svg` /
`assets/workflow.png` (render inspected with `vision_analyze`). This figure is
an explanation of built structure, not evidence of accuracy.

## The bundle, visualized

![anti-slop.rl inventory](assets/bundle-inventory.png)

All 13 node labels and 17 relationship types with counts, measured from the
bundle itself.

![Typed paths in anti-slop.rl](assets/bundle-path.png)

The connected paths the runtime queries: a real published page to the
construct, the method to graph-sourced fixes, and the explicit abstention.
Sources: `diagram_bundle.py` → `assets/bundle-inventory.svg` /
`assets/bundle-path.svg`. These are **declared** relationships in a hand-built
graph, not learned or validated; the figures are explanations, not evidence.

## System of record (v0.5, 2026-12-03)

Anything relevant to anti-slop is represented in the graph, not only the
declared method catalogue. `sor.py::collect()` reads existing project artifacts
and adds nine node families and fourteen edge families to the same `graph.json`,
so the build stays deterministic and offline.

- `Document` — 29 relevant docs, specs and reports, stored as SHA-256 + kind +
  byte count. **No raw text.**
- `Query` — all 28 named Cypher queries with their row counts and a hash of the
  query text, joined to the constructs and methods they interrogate via
  `INTERROGATES` / `USES_METHOD`.
- `Audit` / `AuditFinding` — the accuracy-and-value and value-created audits:
  balanced accuracy 0.512, precision 0.474, the two trivial baselines that beat
  the detector, the tautological `r = -0.8107` proxy, and both explicit
  `ABSTAIN` verdicts. The `-1` on abstention rows is a sentinel, not a number.
- `Run` / `RunFinding` / `RunAnswer` / `Revision` / `ImprovementCheck` — the five
  executed user-journey scenarios: their findings, the developer's answers, the
  faithful revision (hashed), and the before/after/net improvement numbers.

Query `24-runtime-finding-to-evidence.cypher` traverses an executed finding all
the way to its `GuidanceRule`, `Construct`, `Method`, `Limit` and `Source`.
Query `25-system-of-record-coverage.cypher` states both what is represented and
what is deliberately excluded, with reasons.

Note: `Document.sha256` for `verification.json` / `repeatability.json`, and
`Query.row_count` from `results/_run_summary.json`, are build-time snapshots —
`verify.py`, `test_repeat.py` and `run.py` rewrite those files after each build.
Consecutive rebuilds still produce a byte-identical `graph.json`.

Deliberately excluded: `build.py`, `run.py`, `diagnose.py`, `test_*.py`,
`diagram_*.py`, `make_zip.py`, `assets/*` (machinery, not anti-slop knowledge);
raw draft and published-page text (privacy/retention, and it would break hash
reproducibility); and live capture of a real user's draft at runtime, because it
would mutate the judge-inspectable bundle. Runtime remains read-only.

## Reader-first site + measured claim fixes (v0.7, 2026-12-04)

`diagnose.py` gained three structural detectors mapped to existing claim
kinds: a change verb followed by a bare figure anywhere in a clause (measured
3/8 → 8/8 on natural sentences), an unattributed trailing `-ing` analysis,
and a vague authority attribution. Hedged/report-shaped figures stay clean.
RED suite: `test_site_content_fixes.py`.

The marketing page was rewritten from `research/current-content-audit.md`:
reader-facing headings, one real captured before/after example, the `6 of 6`
stat panel removed, the internals section deleted, negation ratio 48% → 9.5%
and rule-of-three triads 5 → 0.

## Plain-language style lane (v0.6, 2026-12-04)

`--mode style` checks whether writing is easy to understand and offers a
**plainer version**. It flags hard-to-read words, long sentences, passive
phrasing and nouns standing in for verbs. The plainer version uses only a fixed
list of everyday words and short phrases: no facts, names, dates or numbers are
added, and the sentence count cannot change. It does not say who wrote the text,
whether it is true, or whether it achieved anything.

```
python3 diagnose.py --mode style --text "Prior to publication, the committee will make a determination ..."
```

The four ranked fixes come from `GuidanceRule` nodes on the `writing_style`
axis (`C10` / `M18`), read from the store at runtime. All three modes now open
with an **In plain words** summary, and the internal identifiers that used to
fill the output have been replaced with ordinary sentences.

## Published-copy lane + submission case (v0.4, 2026-12-03)

The stated product is **user-facing published copy**. Measured on 106 real
LLM-generated published pages, the previous ambiguity lane produced 100
findings, almost all one repeated `quantity: many` false positive; on two real
product pages it returned zero; on 16 public pages with hype vocabulary it
missed every hype word. The lane measured obligation slots, which published
copy largely lacks.

Fixed by adding a **fourth construct axis** that is structurally separate from
ambiguity, slop-likeness, authorship and value created:

- `C9 published_copy_claims` + `M17 Published-copy claim audit`, with 5
  `GuidanceRule` nodes of `axis='published_copy'` in the store.
- Deterministic `claim_audit()` flags five claim shapes: invented certainty,
  unsupported figures, benefit inflation, vague product assertions, rhetorical
  slogans. The lexicons are **hand-curated with partial coverage** — the
  disclosed probe set is in `claim-coverage.json` (6/6 claim probes flagged,
  0/5 clean controls fired). This is a coverage measurement, not validation.
  Uses the `public-product-copy` truth boundary: supported / bounded /
  prohibited claims.
- `python3 diagnose.py --mode published --text "..."` emits
  `## Published-copy claims`, `## Published-copy fixes (ranked)` (graph-sourced)
  and a `## Graph context` showing the C9 path. It asks for evidence; it never
  rewrites a claim into something stronger.
- Real published pages are stored as `PublishedPage` / `ClaimFinding` nodes
  (file hashes and detected terms only, no raw page text), queryable via
  `22-published-copy-findings.cypher`.
- `BRAND.md` (voice/truth boundary, no invented product name), `BUSINESS-CASE.md`
  (verified citation ledger, hypotheses labelled OPEN), `SUBMISSION.md`
  (description, demo script, honest Devpost gaps), and a rendered
  `assets/mark.svg` / `mark.png` (retired from public surfaces 2026-12-04;
  archived design artifacts only).

Accuracy against human-resolved outcomes is still `null` / `untested`. This
lane is a correction to the construct mismatch, not a validated fix.

## Hackathon relevance — Relate is load-bearing (2026-12-03)

> **Measured boundary (2026-12-04):** "load-bearing" here means the CLI is
> wired to fail closed without a store, not that the graph computes something a
> flat file cannot. `research/relate-value-audit.md` ablated 333 of 648 nodes
> with no output change and reproduced the CLI output from `methods.json` alone.
> The graph is a queryable catalogue and audit trail, not a detector.

Official Rules Sec. 5 scores five criteria out of 100:
**Relate and connected context (30 points)**, **Functionality and completeness
(25)**, **Usefulness (20)**, **Documentation and reproducibility (15)** and
**Creativity (10)**.
Previously the runtime loop bypassed the graph entirely (proved:
byte-identical output with no store present). Now `diagnose.py` queries
`anti-slop.rl` **at runtime** via read-only Cypher on every draft:

- 5 `GuidanceRule` nodes (`fix`/`why`/`good_answer`/`rank`) joined by
  `(:Method M16)-[:USES_GUIDANCE]->(:GuidanceRule)-[:APPLIES_TO]->(:Construct C8)`.
  The `## Improvements (ranked)` text is loaded from these nodes, not a Python
  dict. `test_graph_runtime.py::test_HG4` clones the store, edits one
  `GuidanceRule.fix` in the graph and the CLI output changes with no Python edit.
- A `## Graph context` section shows the traversal:
  `Construct <- MEASURES - Method - LIMITED_BY -> Limit`, `- EVIDENCED_BY -> Source`,
  and the `Construct(C7) - CONSTRUCT_ABSTAINS_ON -> OutOfScope(O6)` abstention.
- `--graph PATH` accepts a bundle or directory store. A missing store is a hard
  error, not a silent fallback. Runtime queries are read-only and create no files.

`HACKATHON.md` maps the project to the judging criteria and requirements. The
public repo and the `relate` topic are in place; the remaining honest gaps are
**no Devpost submission**, no live agent runtime wiring and no hosted tool.

## User-facing entry point (2026-12-03)

"Build it and test it as a user": the tool is now usable by a developer inside
Copilot, Claude Code or Hermes, and the full path was exercised in fresh
processes.

- `UNSLOP.md` — portable agent command contract (copy into `.github/prompts/`,
  `.claude/commands/`, or `CLAUDE.md`). Exact commands, ranked-fix workflow,
  "ask, never invent", improvement check, explicit ABSTAIN on value created.
- Hermes skill `unslop-draft` installed and verified loadable via `skill_view`.
- `user_journey.py` → `user-journey-transcript.md` — five realistic developer
  scenarios (sloppy PR description, concrete answers, vague answer, retry,
  clean draft), each running the real CLI in a fresh process. The transcript is
  the user-visible output, not a description of it.
- `test_user_journey.py` — 7 acceptance tests on user-visible output. RED gate
  was 6 real missing-file assertion failures.

**Two UX defects found by reading the transcript as a user and fixed
test-first (UJ7):** the intent rendered with literal quote characters, and the
displayed `--answers` commands were not directly runnable (JSON unquoted). The
exact documented command was then run verbatim in a real shell and produced
`Improvement verified` (3 -> 1).

**User-perspective finding, left open:** `## Improvements (ranked)` repeats the
full numbered findings list before the fixes, so a 4-finding draft shows those
4 rows twice. Readable but verbose. The CLI has no interactive web UI; a
static documentation site was built and browser-tested at desktop and mobile
viewports. The product target is an agent surface. No live
Copilot/Claude Code runtime wiring was installed — the contract is portable,
not integrated.

## Accuracy and value audit (2026-12-03)

Code validity is not construct validity. Full audit:
`accuracy-and-value-audit.md` / `accuracy-and-value-audit.json`.

- **Accuracy vs resolved outcomes: `null` / `untested`** — no human-resolved
  verdicts, no (draft, intent, outcome) triples, no ≥2,000 provenance-backed
  instances, no held-out source-diverse calibration. The 26 real examples are
  complaint excerpts, not the artifacts that caused the harm.
- **Trivial-baseline confound:** balanced accuracy 0.512 (chance 0.500) against
  the research axis labels. Two trivial baselines beat it — "contains an action
  verb" 0.661, "contains a first-person pronoun" 0.554. Sensitivity 0.357.
- **Value vs a generic 3-question checklist:** the tool's measurable advantage
  is specificity, 9× quieter on clean drafts (1 finding vs 9 generic questions
  across 3 controls). It is silent on 9 of 14 documents carrying the target.
- **Finding-level precision 0.474** (agent-adjudicated, not human-reviewed):
  9 actionable, 1 false positive, 9 complaint-prose artifacts. All 9 actionable
  findings come from authored challenge fixtures plus one quoted line; zero from
  the workplace complaint prose that motivated the work.
- **STAND-IN mechanical recall 8/9** on self-authored slots — a smoke test,
  not accuracy evidence. No lane for wall-of-text, distill-meaning, redo-work
  or task-mismatch complaints.

The 3 new accuracy-and-value assertions in `verify.py` keep the abstention from
being silently replaced by a number. Adjudicator type is recorded explicitly.

## Honest limits

- This is a **knowledge graph and two deterministic lanes**, not a
  reproduction of C2PA, SynthID, Google ranking, or any commercial detector.
- No held-out evaluation, no human-resolved verdicts, no accuracy claim for
  any method, no benchmark. `executable=true` means a local proxy ran; it does
  not mean the real-world method was validated.
- The 22 findings come from 26 self-selected complaint excerpts and curated
  example texts, not from a provenance-backed 2,000-sample corpus.
- The 119 child-reported sources are leads; consequential claims were not
  individually verified against their originals in this build.
- No hosted tool and no Devpost submission. The public repository and the
  documentation subdomain are live; the Devpost entry remains an explicit owner
  decision.

## Why this fits "Context, connected"

The relationships are queryable; the 125 rule nodes are load-bearing by design
(fail-closed runtime) while the rest is a catalogue — see
`research/relate-value-audit.md` for the measured boundary. `MEASURES` vs
`MARKETED_AS` exposes construct conflation; `EVIDENCED_BY` +
`REPORTED_BY` makes evidence provenance queryable; `ABSTAINS_ON` makes gaps
visible instead of hiding them as zeros; `Finding → PRODUCED_BY → Method →
MEASURES → Construct` joins executed output back to the construct it claims.
Every one of those is a Cypher traversal in `queries/`, with saved output in
`results/`.

## Schema contract

The graph schema (identity, relationship domain/range, abstentions, derived properties and determinism rules) is declared in `SCHEMA.md` and enforced by `queries/31-identity-integrity.cypher`, `queries/32-schema-integrity.cypher` and `test_lpg_schema_remediation.py`. Uniqueness constraints and `id` indexes are declared at build time.
