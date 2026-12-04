# Proposal — improve the submission from the gallery scoring audit

## Goal

Use the measured 188-entry gallery scoring run (2026-12-04) to close the gaps
that separate our public repo from the highest-scoring submissions. That run
found Documentation was the field's weakest criterion (mean 7.2/15); the top
entries consistently had copy-pasteable setup, the Devpost README-template
answers, judge testing instructions, an explicit ablation with captured
evidence, current publication status, and honest disclosures. Our own README,
UNSLOP.md and handoff docs lacked those.

## Evidence used

- Gallery scoring report: `anti-slop-gallery-scoring-report.md` (outside repo).
- Full rubric: `anti-slop-hackathon-rubric.json` (outside repo).
- Hackathon standards audit: `anti-slop-hackathon-standards-audit.md` (outside repo).
- Usability audit: `anti-slop-usability-audit.md` (outside repo).

## Changes

- README: add `## Quick start` above Prerequisites with the official
  signature-checked installer, `relate skill install`, `relate agent-context`,
  and three pasteable commands reaching a first result.
- README: add `## Setup and run` and `## Where the data lives` answering the
  four Devpost template questions (Mode / Why / What / Where).
- README: add `## Verify it yourself` with a clean-clone walkthrough and the
  `DR039` ablation that proves the rule nodes are load-bearing.
- README: name all five official criteria with point values, record the
  published repo URL and topics, keep the Devpost gate honestly open, and
  reconcile the "load-bearing" claim with the value audit's catalogue finding.
- `AGENTS.md`: the official `## relate` block adapted to `./anti-slop.rl`,
  including `--read-only`, `--mode envelope`, exit codes and read-only MCP.
- `UNSLOP.md`: remove the host-specific checkout path, update query counts,
  record the published repo.
- `SUBMISSION.md`, `HACKATHON.md`, `DEMO.md`, `research/hackathon-scorecard.md`,
  `research/score-levers.md`: correct stale "no public repo", "no demo video",
  "29 named queries" and captured-count claims while preserving the historical
  reasoning in place.

## Non-goals / must not change

- No `diagnose.py` output, detector regex, guidance rule, CLI behaviour or
  accuracy claim change.
- No accuracy or value-created score; the abstention stays `null / untested`.
- No raw draft or published-page text in nodes; hash-only stays.
- No wall-clock timestamps; 10/10 repeatability stays green.
- No site copy change and no deployment: the Workers preview is untouched.
- No Devpost submission: that remains an explicit owner decision.
- No change to the 188-submission scoring corpus or the gallery report.

## Acceptance criteria

- `test_submission_readiness.py`: 16/16 pass, having failed 16/16 first.
- Full battery: all `test_*.py` suites pass, `verify.py` 65/65, repeat 10/10,
  0 stale document hashes.
- `python3 build.py` and `python3 run.py` succeed; named-query count is 32.
- The published GitHub repo is updated and a fresh clone builds and verifies
  green.
- No `/home/ryan/` host path in `UNSLOP.md`; no "29 named queries" anywhere in
  the handoff docs.

## Verification commands

```bash
python3 test_submission_readiness.py
python3 build.py && python3 run.py
python3 verify.py && python3 test_repeat.py
for t in test_*.py; do python3 "$t" >/dev/null || echo "FAIL $t"; done
```
