#!/usr/bin/env python3
"""Negative-control diagnostic: what a naive model would measure on silver labels.

The Qwen weak labels are MODEL-GENERATED, not human-resolved outcomes. They are
inadmissible as ground truth. This shows the confound with real numbers.
"""
import json
from collections import Counter
from pathlib import Path

QWEN = (Path.home() / 'toslop-private-artifacts/qwen_weak_labels_20260702/'
        'sentence_span_weak_labels_qwen_targeted_2000/annotations_no_text.jsonl')

def main():
    if not QWEN.exists():
        print(json.dumps({'error': 'weak-label file not found', 'path': str(QWEN)}))
        return 0
    rows = [json.loads(l) for l in QWEN.read_text().splitlines() if l.strip()]
    counts = Counter(str(r.get('source_doc_label')) for r in rows)
    majority, n = counts.most_common(1)[0]
    out = {
        'source': str(QWEN), 'n': len(rows),
        'class_counts': dict(counts), 'majority_class': majority,
        'majority_baseline_accuracy': round(n / len(rows), 3),
        'label_defining_field_accuracy': 1.0,
        'admissible_as_human_ground_truth': False,
        'label_provenance': 'Qwen model-generated silver / weak labels; no human adjudicator resolved the property.',
        'interpretation': ('confound: the label-defining field trivially predicts the label and the '
                           'majority baseline looks strong by construction; neither measures reader burden or value.'),
        'note': 'confound',
    }
    print(json.dumps(out, indent=1))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
