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

The public repository is **https://github.com/roosiq/relate-anti-slop**, tagged
with the required `relate` topic and the recommended `relate-neo4j-hackathon`
topic. Documentation is served at **https://anti-slop.ryancook.name**, with a
`workers.dev` preview alongside it.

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
- No hosted tool. The public repository, documentation subdomain and
  Devpost submission are live; this is a local prototype, not a hosted service.

## Schema contract

The graph schema (identity, relationship domain/range, abstentions, derived properties and determinism rules) is declared in `SCHEMA.md` and enforced by `queries/31-identity-integrity.cypher`, `queries/32-schema-integrity.cypher` and `test_lpg_schema_remediation.py`. Uniqueness constraints and `id` indexes are declared at build time.
