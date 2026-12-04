#!/usr/bin/env python3
"""Run every named Cypher query against the persisted anti-slop Relate store.

Results are written to results/<query-stem>.json. Timings are stripped so the
outputs can be hashed for the repeatability suite.
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RELATE = 'relate'


def query(store: Path, cypher: str):
    p = subprocess.run([RELATE, '-d', str(store), '--json', '--max-rows', '1000',
                        'query'],
                       input=cypher, text=True, capture_output=True,
                       cwd=str(ROOT), timeout=120)
    if p.returncode != 0:
        raise RuntimeError((p.stderr.strip() or p.stdout.strip())[:400])
    objs = [json.loads(l.strip()) for l in p.stdout.splitlines() if l.strip().startswith('{')]
    return objs[0].get('data', []) if objs else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--store', default=str(ROOT / 'store'))
    ap.add_argument('--results', default=str(ROOT / 'results'))
    a = ap.parse_args()
    store, results = Path(a.store), Path(a.results)
    results.mkdir(parents=True, exist_ok=True)
    ok, failed = [], []
    summary = {}
    for p in sorted((ROOT / 'queries').glob('*.cypher')):
        try:
            rows = query(store, p.read_text(encoding='utf-8'))
            (results / (p.stem + '.json')).write_text(json.dumps(rows, indent=2, sort_keys=True))
            ok.append(p.stem)
            summary[p.stem] = len(rows)
        except Exception as e:  # noqa: BLE001
            failed.append({'query': p.stem, 'error': str(e)[:400]})
    (results / '_run_summary.json').write_text(json.dumps({'ok': ok, 'failed': failed, 'rows': summary}, indent=2, sort_keys=True))
    print(json.dumps({'queries_run': len(ok) + len(failed), 'ok': len(ok),
                      'failed': failed, 'rows': summary}, indent=2))


if __name__ == '__main__':
    main()
