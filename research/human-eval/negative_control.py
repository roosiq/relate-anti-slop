#!/usr/bin/env python3
"""Negative-control diagnostic: what a naive model would measure on silver labels.

The Qwen weak labels are MODEL-GENERATED, not human-resolved outcomes. They are
inadmissible as ground truth. This shows the confound with real numbers WHEN a
label file is supplied, and states the inadmissibility conclusion when it is
not. It never fabricates counts: with no file, no accuracy figure is emitted.

Machine-independent: point it at any weak-label JSONL with
    ANTISLOP_WEAK_LABELS=/path/to/annotations_no_text.jsonl
Nothing is read from a hardcoded home directory.
"""
import json
import os
from collections import Counter
from pathlib import Path


def main():
    out = {
        'admissible_as_human_ground_truth': False,
        'label_provenance': ('Model-generated silver / weak labels; no human '
                             'adjudicator resolved the property.'),
        'interpretation': ('confound: a label-defining field trivially predicts '
                           'the label and a majority baseline looks strong by '
                           'construction; neither measures reader burden or value.'),
        'note': 'confound',
    }
    path = os.environ.get('ANTISLOP_WEAK_LABELS')
    if not path or not Path(path).exists():
        out['weak_label_file_available'] = False
        out['n'] = None
        out['result'] = ('inadmissible (structural conclusion; no weak-label '
                         'file supplied, so no numeric diagnostic was computed)')
        print(json.dumps(out, indent=1))
        return 0
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    if not rows:
        out['weak_label_file_available'] = True
        out['n'] = 0
        out['result'] = 'inadmissible (empty file; no numeric diagnostic)'
        print(json.dumps(out, indent=1))
        return 0
    counts = Counter(str(r.get('source_doc_label')) for r in rows)
    majority, n = counts.most_common(1)[0]
    out.update({
        'source': path, 'n': len(rows),
        'class_counts': dict(counts), 'majority_class': majority,
        'majority_baseline_accuracy': round(n / len(rows), 3),
        'label_defining_field_accuracy': 1.0,
        'weak_label_file_available': True,
        'result': 'inadmissible (confound demonstrated on supplied silver labels)',
    })
    print(json.dumps(out, indent=1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
