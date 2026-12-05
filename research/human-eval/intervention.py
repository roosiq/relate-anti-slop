#!/usr/bin/env python3
"""Measure the guidance intervention delta on two real artifacts (text-level proxy).

Usage: intervention.py BEFORE AFTER [SUPPLIED_VALUES_JSON]
Runs the same deterministic published-copy lane on both files, then fails closed.
This does NOT establish value created, truth of supplied values, or reader benefit.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPAN = re.compile(r'^\d+\. \[(\w+)\] `([^`]+)`', re.M)

def findings(path):
    p = subprocess.run([sys.executable, str(ROOT / 'diagnose.py'), '--mode', 'published',
                        '--file', str(path)], text=True, capture_output=True, timeout=120)
    return set(SPAN.findall(p.stdout or ''))

def numerals(t): return set(re.findall(r'\b\d[\d.,%]*\b', t))
def tokens(t): return set(re.findall(r"[a-z0-9']+", t.lower()))

def measure(before, after, supplied=None):
    b, a = findings(before), findings(after)
    bt, at = Path(before).read_text(), Path(after).read_text()
    resolved, introduced = b - a, a - b
    new_numerals = numerals(at) - numerals(bt)
    allowed = tokens(' '.join(supplied or []))
    new_tokens = tokens(at) - tokens(bt) - allowed
    faithful = not new_tokens
    verified = bool(resolved) and not introduced and not new_numerals and faithful
    return {
        'before': str(before), 'after': str(after),
        'before_findings': len(b), 'after_findings': len(a),
        'resolved': len(resolved), 'newly_introduced': len(introduced),
        'new_numerals': sorted(new_numerals),
        'unsupplied_new_tokens': sorted(new_tokens)[:20],
        'faithful': faithful,
        'improvement_verified': verified,
        'result': 'improvement_verified' if verified else 'improvement_not_verified',
        'text_level_proxy': True,
        'world_level_value_created': None,
        'note': 'A text delta is a proxy; it does not prove anyone benefited.',
    }

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('usage: intervention.py BEFORE AFTER [SUPPLIED_VALUES_JSON]', file=sys.stderr)
        sys.exit(2)
    supplied = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else None
    print(json.dumps(measure(sys.argv[1], sys.argv[2], supplied), indent=1))
