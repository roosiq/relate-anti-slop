#!/usr/bin/env python3
"""Measure published-copy unsupported-figure coverage on the disclosed probe set.

Writes claim-coverage.json. Deterministic; no model, no network.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diagnose  # noqa: E402
from test_claim_figures import CLAIMS, CONTROLS  # noqa: E402


def unsupported(text):
    return [f for f in diagnose.claim_audit(text) if f['kind'] == 'unsupported']


def main():
    flagged = [{'text': t, 'n': len(unsupported(t)),
                'spans': [f['span'] for f in unsupported(t)]} for t in CLAIMS]
    controls = [{'text': t, 'n': len(unsupported(t))} for t in CONTROLS]
    out = {
        'version': 'claim-coverage-v0.1',
        'note': 'Disclosed probe set for the hand-curated unsupported-figure '
                'lexicon. Not a validation set: no human-resolved verdicts.',
        'n_claims': len(CLAIMS),
        'claims_flagged': sum(1 for r in flagged if r['n'] > 0),
        'claim_recall': round(sum(1 for r in flagged if r['n'] > 0) / len(CLAIMS), 3),
        'n_controls': len(CONTROLS),
        'control_false_positives': sum(r['n'] for r in controls),
        'claims': flagged, 'controls': controls,
    }
    (ROOT / 'claim-coverage.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ('claims', 'controls')}, indent=2))


if __name__ == '__main__':
    main()
