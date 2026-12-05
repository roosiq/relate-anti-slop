# Acceptance — W06 withdrawal (2026-12-05)

## Verified

| Gate | Result |
|---|---|
| `test_w06_false_positive_fix.py` RED | 8 failures / 7 tests, positive controls already green |
| `test_w06_false_positive_fix.py` GREEN | 7/7 OK |
| Five real participle cases (incl. W06 probe) | no `inflation` finding |
| Positive controls | lexicon inflation, A01 figure, W08 vague authority still fire |
| Graph | DET02 `implementation='withdrawn'`, `graph_sourced=false`, reason in `note` |
| All TDD suites | green |
| `verify.py` | 65/65 |
| `test_repeat.py` | 10/10 |
| Stale document hashes | 0 after the final settle |
| Fresh public clone | builds and passes every suite |

Exact command output and the 257-note before/after corpus comparison are in the
external evidence report `/home/ryan/antislop-w06-fix-evidence.md` (not hashed,
so it can carry the post-settle measurement without making the graph stale).

## What changed

- `diagnose.py` — `structural_claim_findings` no longer emits W06 participle
  findings; docstring states why.
- `sor.py` — DET02 marked withdrawn; DR056/DR057 `DERIVES_FROM` notes record
  the withdrawal and its measured reason.
- `test_site_content_fixes.py` — SF3 now asserts the withdrawal. The old
  assertion measured the wrong observable: a legitimate participial clause is
  not benefit inflation.
- `test_w06_false_positive_fix.py` — new RED gate.
- `specs/changes/withdraw-w06-participle-rule/` — hashed decision record.
- No change to `research/detector-rules.json`: DR056/DR057 remain declared with
  their partial-fidelity provenance. The interpreter declines to apply them.

## Honest boundaries

- W06 is withdrawn, **not** reimplemented. A correct implementation needs a
  POS/dependency parser and a disclosed human-adjudicated probe set; neither
  exists here. This is recorded as an abstention, not fixed by a word list.
- No accuracy or value figure is claimed. The published lane remains
  hand-curated and unvalidated with human verdicts.
- No detector rule was deleted from the graph, so rule/gap provenance and the
  22-method / rule counts are unchanged.
