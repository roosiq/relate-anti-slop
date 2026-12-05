#!/usr/bin/env python3
"""Fail-closed assessment for the human-resolved evaluation instrument.

Never emits an accuracy or value number while any predeclared bar is unmet.
Usage: assess.py [--validate-corpus PATH]
"""
import json, re, sys
from pathlib import Path

HE = Path(__file__).resolve().parent
LABELS = HE / 'labels.resolved.json'
FRAME = HE / 'sampling-frame.json'
BARS = {
    'min_provenance_backed_instances': 2000,
    'min_dev_sources': 2,
    'min_seeded_splits': 10,
    'require_human_adjudicator': True,
}
REQUIRED = ('record_id', 'subject', 'statement_excerpt', 'resolution_source',
            'resolution_url', 'resolution_date', 'ruling_excerpt', 'outcome',
            'intent_adjudicated', 'pattern_tags', 'adjudicator_type')
OUTCOMES = {'true', 'false', 'control'}
ISO_DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')

class RaisingScorer:
    """Proof that no detector/scorer is consulted while any bar is unmet."""
    def __init__(self, *a, **k):
        raise AssertionError('scorer constructed while abstained')
    def __getattr__(self, n):
        raise AssertionError(f'scorer.{n} accessed while abstained')

def synthetic_labels(n, sources, classes, include_final=True):
    """Fixture helper ONLY. Never writes the production resolved corpus."""
    out = []
    for i in range(n):
        out.append({
            'record_id': f'fx{i:05d}', 'subject': f'fx{i:05d}',
            'statement_excerpt': 'fixture excerpt',
            'resolution_source': 'human adjudicator (fixture)',
            'resolution_url': 'https://example.invalid/ruling/fx%05d' % i,
            'resolution_date': '2026-12-04', 'ruling_excerpt': 'fixture ruling',
            'statement_is_verbatim': False, 'ruling_is_verbatim': True,
            'outcome': classes[i % len(classes)],
            'intent_adjudicated': False, 'pattern_tags': ['fixture'],
            'adjudicator': 'fixture-human', 'adjudicator_type': 'human',
            'source_key': sources[i % len(sources)],
            'split': ('protected_final' if include_final and i % 5 == 4 else 'dev'),
        })
    return out

def validate_corpus(records):
    """Return schema violations; empty list means the finished corpus is admissible."""
    errs, seen = [], set()
    for i, r in enumerate(records):
        for k in REQUIRED:
            v = r.get(k)
            if v is None or v == '' or v == []: errs.append(f'row {i}: missing {k}')
        rid = r.get('record_id')
        if rid in seen: errs.append(f'row {i}: duplicate id {rid}')
        seen.add(rid)
        u = r.get('resolution_url') or ''
        if not u.startswith('https://'): errs.append(f'row {i}: non-https resolution_url')
        if not ISO_DATE.match(str(r.get('resolution_date') or '')): errs.append(f'row {i}: bad date')
        if r.get('outcome') not in OUTCOMES: errs.append(f'row {i}: bad outcome')
        if r.get('adjudicator_type') != 'human': errs.append(f'row {i}: non-human adjudicator')
        if not isinstance(r.get('statement_is_verbatim'), bool): errs.append(f'row {i}: bad verbatim flag')
        if not isinstance(r.get('ruling_is_verbatim'), bool): errs.append(f'row {i}: bad ruling flag')
    return errs

def assess(labels, frame, scorer_factory=RaisingScorer, seeded_splits=0):
    """Chained, separately named abstention states. Never collapses to one boolean."""
    adjudicated = [r for r in labels
                   if r.get('adjudicator') and r.get('outcome') is not None
                   and r.get('resolution_url') and r.get('adjudicator_type') == 'human']
    checked = []
    scorer_used = False
    result = {
        'state': None, 'reasons': [], 'states_checked': checked,
        'accuracy_vs_resolved_outcomes': None, 'value_created': None,
        'result': 'untested', 'research_only': True,
        'corpus_size': len(frame), 'adjudicated': len(adjudicated),
        'seeded_splits': seeded_splits,
        'scorer_constructed': scorer_used, 'bars': BARS,
    }
    if not adjudicated:
        result['state'] = 'no_human_adjudication'
        result['reasons'].append('No record has been resolved by a named human adjudicator.')
        checked.append('no_human_adjudication')
        return result
    checked.append('no_human_adjudication')
    if len(adjudicated) < BARS['min_provenance_backed_instances']:
        result['state'] = 'insufficient_provenance'
        result['reasons'].append(f'{len(adjudicated)} adjudicated < bar {BARS["min_provenance_backed_instances"]}.')
        checked.append('insufficient_provenance')
        return result
    checked.append('insufficient_provenance')
    dev = [r for r in adjudicated if r.get('split') == 'dev']
    fin = [r for r in adjudicated if r.get('split') == 'protected_final']
    for gate, cond, msg in [
        ('insufficient_dev_source_diversity', len({r.get('source_key') for r in dev}) < BARS['min_dev_sources'],
         'dev has fewer than two sources'),
        ('single_class_dev', len({r.get('outcome') for r in dev}) < 2, 'dev has one outcome class'),
        ('no_protected_final_eval', not fin, 'no protected final records'),
        ('single_class_protected_final', len({r.get('outcome') for r in fin}) < 2,
         'protected final has one outcome class'),
        ('not_calibrated', seeded_splits < BARS['min_seeded_splits'],
         'fewer than 10 seeded stratified splits'),
    ]:
        checked.append(gate)
        if cond:
            result['state'] = gate
            result['reasons'].append(msg)
            return result
    # Only the calibrated path may consult a scorer, and it is still research-only.
    scorer = scorer_factory(adjudicated)
    scorer_used = True
    result['scorer_constructed'] = scorer_used
    result['state'] = 'calibrated'
    result['reasons'].append('All predeclared bars met; descriptive statistics only.')
    return result

def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--validate-corpus':
        errs = validate_corpus(json.loads(Path(sys.argv[2]).read_text()))
        print(json.dumps({'violations': errs, 'admissible': not errs}, indent=1))
        return 1 if errs else 0
    labels = json.loads(LABELS.read_text()) if LABELS.exists() else []
    frame = json.loads(FRAME.read_text())['records']
    print(json.dumps(assess(labels, frame), indent=1))
    return 0

if __name__ == '__main__':
    sys.exit(main())
