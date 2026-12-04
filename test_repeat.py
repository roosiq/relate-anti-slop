#!/usr/bin/env python3
"""Repeatability suite for the anti-slop Relate store.

Rebuilds the graph in N fresh directories/processes, runs every named query,
and compares hashes of all outputs. Also checks the single-file .rl clone is
query-identical to the directory store.
"""
from __future__ import annotations
import hashlib, importlib.util, json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
# Load by path: a stdlib-installed package named `build` can shadow a plain import.
_spec = importlib.util.spec_from_file_location('anti_slop_build', ROOT / 'build.py')
assert _spec is not None and _spec.loader is not None
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)
import run  # noqa: E402

N = 10


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def parquet_hash(store: Path):
    h = hashlib.sha256()
    for p in sorted(store.rglob('*.parquet')):
        h.update(hashlib.sha256(p.read_bytes()).hexdigest().encode())
    return h.hexdigest()


def one(i: int):
    d = ROOT / 'repeats' / f'run{i:02d}'
    d.mkdir(parents=True, exist_ok=True)
    g = build.collect()
    store, gfile = d / 'store', d / 'graph.json'
    build.build(store, gfile, g)
    info = build.info(store)
    results = {}
    for p in sorted((ROOT / 'queries').glob('*.cypher')):
        results[p.stem] = run.query(store, p.read_text(encoding='utf-8'))
    return {
        'graph': hashlib.sha256(gfile.read_bytes()).hexdigest(),
        'info': sha(info),
        'parquet': parquet_hash(store),
        'results': sha(results),
        'n_findings': next((r['n'] for r in results['15-store-profile'] if r['labels'] == ['Finding']), None),
    }


def main():
    rp = ROOT / 'repeats'
    if rp.exists(): shutil.rmtree(rp)
    rp.mkdir()
    runs = [one(i) for i in range(N)]
    base = runs[0]
    keys = ['graph', 'info', 'parquet', 'results']
    stability = {k: sum(r[k] == base[k] for r in runs) for k in keys}

    # The single-file bundle must answer the same questions as the directory.
    bundle = ROOT / 'anti-slop.rl'
    bundle_rows = run.query(bundle, (ROOT / 'queries' / '02-marketed-vs-measured.cypher').read_text())
    dir_rows = run.query(ROOT / 'repeats' / 'run00' / 'store',
                         (ROOT / 'queries' / '02-marketed-vs-measured.cypher').read_text())
    bundle_match = bundle_rows == dir_rows

    # Negative control: a construct with no method must return no rows.
    no_method = run.query(ROOT / 'repeats' / 'run00' / 'store',
        "MATCH (c:Construct {id:'C4'})<-[:MEASURES]-(m:Method) RETURN m.id AS method ORDER BY method;")

    report = {
        'graph_version': json.loads((ROOT / 'methods.json').read_text())['version'],
        'relate_version': subprocess.run(['relate', '--version'], capture_output=True, text=True).stdout.strip().splitlines()[0],
        'n_runs': N,
        'stability_out_of_N': stability,
        'findings_per_run': [r['n_findings'] for r in runs],
        'single_file_bundle_matches_directory': bundle_match,
        'negative_control_no_method_for_C4': no_method,
        'negative_control_passes': no_method == [],
    }
    (ROOT / 'repeatability.json').write_text(json.dumps(report, indent=2, sort_keys=True))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
