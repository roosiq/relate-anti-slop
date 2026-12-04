# Proposal — remediate the adversarial audit findings C1, I1, I2

## Goal

Apply the fix pass authorized after `ADVERSARIAL-AUDIT.md`: make the shipped
bundle reproducible on a clean machine, remove the numeric abstention sentinel
from the graph, and widen the unsupported-figure detection. Then re-run the
full battery and re-audit the changed tree.

## Non-goals

- Do not publish, push, tag, submit to Devpost, or deploy. Those remain separate
  explicit decisions.
- Do not change the validated claims: `accuracy_vs_resolved_outcomes` and
  `value_created_correlation` stay `null / untested`.
- Do not claim detector accuracy or human validation.
- Do not add a live write path that mutates `anti-slop.rl`.

## Acceptance

1. Zero absolute `/home/ryan/...` runtime dependencies in shipped Python.
2. A clean-room extraction of the zip can rebuild the graph and run the CLI
   without any host project directory.
3. No `AuditFinding` with `status='ABSTAIN'` carries a numeric `value`; a
   graph-level gate enforces this.
4. Bare-figure claim probes pass, with no new false positives on clean prose.
5. README documents how to obtain `relate` and states the version; LICENSE exists.
6. Full battery green: 6+ TDD suites, all queries, verify, repeat, citations,
   images, zip.
7. `ADVERSARIAL-AUDIT.md` updated with resolved findings and a fresh verdict.
