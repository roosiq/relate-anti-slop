# Submission — Relate by Neo4j Hackathon

Challenge: **Context, connected** — show how connected data helps agents, apps
or people find and use the relationships that matter.

## Project description (plain language, draft)

**Public repository:** https://github.com/roosiq/relate-anti-slop — topics
`relate` (required) and `relate-neo4j-hackathon` (recommended).
**Documentation:** https://anti-slop.ryancook.name. **Devpost submission:** not
yet made; it remains an explicit owner decision.

> You are writing a page and it reads like generic AI slop. Run the check on
> the file. anti-slop names the flagged phrases — a "300% boost" with nothing behind it,
> "leverage" and "seamless", an empty slogan — and asks one question per
> line, so you can cut the slop or put a fact behind it before anyone reads it.
> You keep final cut; the tool never fills in a fact for you. The questions it
> asks come from a saved graph of detection and guidance rules, so an agent can
> show you why a line was flagged. The rules are hand-curated and their partial
> coverage is disclosed in `claim-coverage.json`. It runs locally, offline,
> from a checkout you can inspect.

Short version: **an editor for the page you are about to publish — it shows you
the lines that need your decision, backed by connected data rather than a style
score.**

Technical detail — the graph model, the Cypher query that runs on every check,
measured counts, install and disclosures — is on the
**[technical detail page](https://anti-slop.ryancook.name/technical)**. The
meaning stays here; the machinery is there.

## Demo script (exact commands, all verified)

```bash
cd relate-anti-slop

# 1. Show the persistent store judges can inspect
relate info -d ./store --json
relate info -d ./anti-slop.rl --json      # single-file bundle, same graph

# 2. Show the connected-data path behind a fix
relate -d ./anti-slop.rl --json -c "$(cat queries/21-published-copy-guidance.cypher)"
relate -d ./anti-slop.rl --json -c "$(cat queries/23-published-copy-context.cypher)"
relate -d ./anti-slop.rl --json -c "$(cat queries/22-published-copy-findings.cypher)"

# 3. Run the tool on published copy containing inflated claims
python3 diagnose.py --mode published --text \
  "Our platform transform your workflow with seamless, game-changing AI that unlocks effortless productivity. It detects AI with 100% accuracy and is private by design. Everything you need, all-in-one. Ready to reimagine work?"

# 4. Run it on a real published page from another project
python3 diagnose.py --mode published --file \
  vendor/published-pages/2026-10-11-clean-tier-label/index.html

# 5. Prove the fixes are graph-sourced, not hardcoded
python3 test_published_copy.py        # PC5 clones the store, edits one GuidanceRule, CLI output changes

# 6. Full verification
python3 build.py && python3 run.py && python3 verify.py && python3 test_repeat.py
python3 test_system_of_record.py && python3 test_claim_figures.py

# 7. Clean-room check: the extracted bundle has no host-only dependencies
python3 -c "import build,sys; print('pipeline from:',build.rb.__file__)"

```

`user-journey-transcript.md` shows the full diagnose → ask → apply → verify
loop with real CLI output. `accuracy-and-value-audit.md` records what the tool
does not claim.

## Judge walkthrough against the criteria

> **Measured boundary (2026-12-04):** "load-bearing" here means the CLI is
> wired to fail closed without a store, not that the graph computes something a
> flat file cannot. `research/relate-value-audit.md` ablated 333 of 648 nodes
> with no output change and reproduced the CLI output from `methods.json` alone.
> The graph is a queryable catalogue and audit trail, not a detector.

- **Relate and connected context (30 pts).** The graph is the system of
  record: audits, all 32 named queries, hashed documents, verification evidence
  and five executed runs are nodes too. Query `24` traverses a run finding to
  its guidance rule, construct, method, limits and sources. Runtime read-only Cypher on every
  draft. The ranked fixes are `GuidanceRule` nodes reached via
  `Method - USES_GUIDANCE -> GuidanceRule - APPLIES_TO -> Construct`. The graph
  also stores real published pages as `PublishedPage` / `ClaimFinding` nodes
  with `CLAIM_ON_CONSTRUCT` and `EVIDENCED_BY` paths. Thirty-two named queries
  include marketed-vs-measured mismatches, a negative control with zero
  methods, and explicit abstentions as nodes.
- **Functionality and completeness (25 pts).** End-to-end CLI, persistent
  store plus portable `.rl` bundle, idempotent rebuild, five TDD suites with
  real RED gates, 10/10 fresh-process repeatability.
- **Usefulness (20 pts).** A real developer workflow: published copy in,
  ranked evidence questions out, no invented claims.
- **Creativity (10 pts).** Reframing "detect AI" into "cut the slop",
  with construct separation and an explicit abstention on value created.
- **Documentation and reproducibility (15 pts).** README, four spec/change
  directories, `BRAND.md`, `BUSINESS-CASE.md` with a verified citation ledger,
  `HACKATHON.md`, and exact verification commands.

## Devpost checklist — honest status

| Requirement | Status |
|---|---|
| Persistent Relate store (directory or single file) | **DONE**: `store/` + `anti-slop.rl`; counts in `manifest.json` |
| Working code and prompts | **DONE**: `diagnose.py`, `build.py`, `UNSLOP.md`, skill `unslop-draft` |
| README | **DONE** — Quick start, official installer, Setup and run, Where the data lives, disclosures |
| LICENSE | **DONE** — MIT |
| Self-contained / reproducible bundle | **DONE** — no paths outside the checkout; `vendor/` ships all inputs |
| Project description | **DONE**: draft above, plus `BUSINESS-CASE.md` |
| Technical detail page | **DONE**: https://anti-slop.ryancook.name/technical |
| Demo (video ≤2 min or working demo link) | **DONE**: `demo/anti-slop-demo.mp4` (80s), transcript `DEMO.md` |
| Disclosures (AI use, reused code, capabilities) | **DONE**: README "Disclosures" |
| Public GitHub repo tagged with topic `relate` | **DONE**: https://github.com/roosiq/relate-anti-slop; topics `relate`, `relate-neo4j-hackathon` |
| Devpost submission | **NOT DONE** — needs explicit authorization |

## Open owner decisions

1. **Public product name.** Not invented here; the working label is
   replaceable. The name `anti-slop` is an owner decision (2026-12-04);
   `BRAND.md` records it. Domain, trademark and publication remain open.
2. **Publication.** The public repo and `relate` topic were published on
   2026-12-04. The Devpost submission still requires explicit authorization.
3. **Live agent wiring.** No MCP server or Copilot/Claude Code runtime install;
   the command files are plain text.

## Honest limitations

- Accuracy against human-resolved outcomes is `null` / `untested`; value
  created is an explicit abstention. No human review corpus exists.
- Detector balanced accuracy against research labels was 0.512, with two
  trivial baselines beating it. This tool is a guidance loop, not a validated
  detector.
- The published-copy claim lexicons are hand-curated, not learned, and the
  fixtures are local published pages.
- No live agent integration, no web UI (browser acceptance does not apply).
