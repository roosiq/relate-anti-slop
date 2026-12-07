# Acceptance — audit remediation (2026-12-03)

## RED gates (real failures before implementation)

- `test_claim_figures.py`: `Ran 4 tests / FAILED (failures=2)` — five of six
  bare-figure claims missed, `claim-coverage.json` absent. Final run 4/4 OK.
- `test_system_of_record.py::test_SOR9` added for the abstention sentinel.

## Measured results

| AC | Result |
|----|--------|
| 1 | Zero `/orig-host/...` runtime paths in shipped Python (excluding provenance comments). All inputs under `vendor/`. |
| 2 | Clean-room: an extracted zip rebuilds the graph with `build.rb.__file__` resolving **inside** the extracted tree; `python3 build.py` and the CLI run there. |
| 3 | `AuditFinding` abstentions carry `value: null` and `abstains: true`; query 26 + `verify.py` gate enforce it. No numeric sentinel. |
| 4 | Six of six bare-figure claims flagged, zero of five clean controls fired; disclosed in `claim-coverage.json`. Existing `test_published_copy.py` remains green. |
| 5 | README Prerequisites section (Relate v1.5.0, Python 3 stdlib only, no network) and MIT `LICENSE` added. |
| 6 | Full battery green; exact counts in `manifest.json`, `results/_run_summary.json`, `verification.json`. |
| 7 | `ADVERSARIAL-AUDIT.md` updated with resolved findings and a fresh verdict. |

Abstention gates unchanged: `accuracy_vs_resolved_outcomes` and
`value_created_correlation` remain `null / untested`. No human-resolved
verdicts exist. No command publishes, pushes, tags, submits or deploys.
