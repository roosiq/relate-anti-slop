# Acceptance — filled after final battery, 2026-12-04

**All gates green.** Owner request: "let's work on improving the score before
submission". Levers 1, 2 and 3 from `research/score-levers.md` implemented;
lever 0 (publication) deliberately left as an explicit owner decision.

## TDD evidence

| Gate | Result |
|---|---|
| RED `test_graph_resident_rules.py` before implementation | `Ran 10 tests`, `FAILED (failures=8)` — 8 real missing-artifact failures |
| GREEN after implementation | `Ran 10 tests ... OK` (re-proven after the final settle cycle) |
| GR5 byte-identical regression | 4 captured baselines match exactly (`research/graph-rules-baseline.json`) |
| GR6 ablation (the falsification) | deleting one `DetectorRule` node removes the finding |
| GR7 edit-in-store | changing a rule's regex changes which spans are flagged |
| GR8 fail-closed | no rules → exit 2, zero stdout, `DetectorRule` in stderr |

## Measured state

- Canonical rules: `research/detector-rules.json`, **125** rules —
  88 lexicon, 6 structural, 31 glossary; 57 published-copy, 68 writing-style.
  Every regex compiles; all ids unique.
- Graph: `anti-slop-method-graph-v0.8`, **784 nodes / 789 relationships** at
  final settle (exact counts live in `manifest.json`), **75 hashed documents**,
  **29 named queries**.
  **125 `DetectorRule` nodes**, **125 `USES_RULE` edges** from Methods M17/M18.
- `diagnose.py` contains no hardcoded `CLAIM_PATTERNS`, `STYLE_GLOSSARY`,
  `STYLE_PATTERNS` or compiled structural regexes. It loads every rule via
  `queries/29-detector-rules.cypher` (read-only) and fails closed if empty.
  `--max-rows 1000` added because Relate defaults to 100 rows and query 29
  returns 125.
- `Detector` nodes updated to `graph_sourced=true`,
  `implementation='cypher-loaded-regex'`, `fix_graph_sourced=true`.

## Verification commands and outcomes

| Command | Result |
|---|---|
| `python3 build.py` | `sum_ok True`; exact counts in `manifest.json` |
| `python3 run.py` | `ok 29`, `failed []`, query 29 → 125 rows |
| `relate clone ./store ./anti-slop.rl` | OK |
| all 15 `test_*.py` suites | `suites=15 failed=0` |
| `python3 verify.py` | `58 passed 58 failed []` (5 new GR gates, INT3 updated) |
| `python3 test_repeat.py` | `{'graph': 10, 'info': 10, 'parquet': 10, 'results': 10}`, bundle `True` |
| stale document hashes | `0` |
| `python3 make_zip.py` | zip rebuilt; includes `demo/anti-slop-demo.mp4`, `DEMO.md`, `queries/29-detector-rules.cypher` |
| `python3 scripts/verify_live.py` (site) | `40/40` |
| `GET /_health` | `{"status":"ok","service":"anti-slop","draft_mode":true}` |

## Lever 2 — documentation

- README now has **How it uses Relate** with `Mode`, `Why this mode`,
  `What the graph models`, `Where the data lives` (official template).
- README **Disclosures** covers AI-assisted development (Hermes Agent,
  `tencent/hy4`; no LLM at runtime), reused earlier code, third-party tools,
  and the exact Relate capabilities used. Host-absolute build paths removed.
- Stale "No web UI / browser acceptance does not apply" corrected in README
  and `HACKATHON.md`; "Nothing is deployed" corrected to reflect the Workers
  preview.

## Lever 3 — demo

- `demo/anti-slop-demo.mp4` — **80 seconds**, H.264, 1280×720, 318 KB, 8 frames.
  Every frame was vision-checked: no clipped or overlapping text.
- `DEMO.md` — full transcript from real captured runs, including the ablation.

## Negative result carried forward

`research/relate-value-audit.md` keeps its original "617 of 648 nodes
decorative at runtime" verdict with a prominent **REMEDIATED** banner pointing
here. It was not deleted or quietly replaced. `research/hackathon-scorecard.md`
and `research/score-levers.md` carry post-implementation status notes.

## Still open (not done, by design)

- **No public GitHub repo, no `relate` topic tag, no Devpost submission.**
  Effective hackathon score remains *not scored / incomplete* until that gate
  clears. Deadline 6:00 PM PST 2026-12-11.
- No human-resolved validation corpus; `accuracy_vs_resolved_outcomes` and
  `value_created_correlation` remain `null / untested`.
- Lever 5 (inventive Relate mechanism) not pursued; crowded gallery cluster.
- No MCP / Bolt / HTTP / WebAssembly / live-agent wiring added.
- The site was not redeployed this turn; no site files changed.
