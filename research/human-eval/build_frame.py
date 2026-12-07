#!/usr/bin/env python3
"""Regenerate the hash-only human-evaluation sampling frame (portable).

Reads real published pages from local checkouts pointed at by
ANTISLOP_SOURCE_ROOT (default: the user's home dir, matching the four project
names below). It stores REPOSITORY-RELATIVE provenance, never an absolute host
path, and writes NO raw text into the repo. The protected text tree is local
scratch and is intentionally NOT shipped; the frame is hash-only.

Deterministic: no timestamps, no randomness. Generation date is a fixed
constant so a clean clone reproduces the same bytes.
"""
import hashlib, json, os
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
HE = ROOT / 'research' / 'human-eval'
SOURCE_ROOT = Path(os.environ.get('ANTISLOP_SOURCE_ROOT', str(Path.home())))
PROTECTED = Path(os.environ.get(
    'ANTISLOP_PROTECTED_DIR',
    str(Path.home() / '.hermes/cache/scratch/human-eval-protected')))
GENERATED = '2026-12-04'

SOURCES = {
    'antemuse': ('antemuse/public', 'https://antemuse.com/'),
    'toslop': ('toslop/public', 'https://toslop.com/'),
    'concept.cooking': ('concept.cooking/public', 'https://concept.cooking/'),
    'ryancook.name': ('ryancook.name/public', 'https://ryancook.name/'),
}
FROZEN_EVAL_HASHES = set()  # none declared; printed count must be zero


def main():
    Path(PROTECTED).mkdir(parents=True, exist_ok=True)
    raw = []
    for repo, (relbase, url) in SOURCES.items():
        b = Path(SOURCE_ROOT) / relbase
        if not b.exists():
            continue
        for p in sorted(b.rglob('index.html')):
            if any(x in p.parts for x in ('.git', 'node_modules')):
                continue
            data = p.read_bytes()
            h = hashlib.sha256(data).hexdigest()
            if h in FROZEN_EVAL_HASHES:
                continue
            rel = p.relative_to(b)
            doc_type = 'lab_note' if 'lab' in rel.parts else 'published_page'
            src_url = url + (str(rel.parent) + '/' if str(rel.parent) != '.' else '')
            # Repository-relative provenance: portable to any machine. The
            # https source_url is the recoverable authority; no absolute host
            # path is ever written into a committed artifact.
            raw.append({
                'record_id': f'{repo}-{h[:12]}',
                'source_repo': repo,
                'source_path': f'{repo}/public/{rel.as_posix()}',
                'source_url': src_url,
                'source_key': urlparse(url).netloc,
                'doc_type': doc_type,
                'content_sha256': h,
                'construct_axis': 'published_copy_claims',
                'published_boundary': 'hash_only',
                'text_location': f'protected/{h}.html',
                'verbatim_source_available': False,
                'verbatim_text_shipped': False,
                'note': ('Verbatim text is excluded from the repository by '
                         'design (hash-only frame); regenerate locally with '
                         'ANTISLOP_SOURCE_ROOT to rebuild the protected tree.'),
            })
            (Path(PROTECTED) / (h + '.html')).write_bytes(data)

    # Round-robin within (source, doc-type) groups so both splits are source-diverse
    groups = {}
    for r in raw:
        groups.setdefault((r['source_key'], r['doc_type']), []).append(r)
    for key in sorted(groups):
        for i, r in enumerate(sorted(groups[key], key=lambda x: x['source_path'])):
            r['split'] = 'protected_final' if i % 5 == 4 else 'dev'
            r['order_index'] = i
    records = sorted(raw, key=lambda x: (x['source_key'], x['doc_type'], x['source_path']))
    sources = sorted({r['source_key'] for r in records})
    dev = [r for r in records if r['split'] == 'dev']
    fin = [r for r in records if r['split'] == 'protected_final']

    (HE / 'sampling-frame.json').write_text(json.dumps({
        'version': 'human-eval-frame-v0.1',
        'generated': GENERATED,
        'note': ('Hash-only sampling frame from real published pages in our '
                 'own projects. No raw text stored. Paths are repository-'
                 'relative; https source_url is the authority.'),
        'frozen_eval_hashes_excluded': len(FROZEN_EVAL_HASHES),
        'n_records': len(records),
        'sources': sources,
        'n_dev': len(dev), 'n_protected_final': len(fin),
        'records': records,
    }, indent=1, sort_keys=True) + '\n')

    blank = []
    for r in records:
        blank.append({
            'record_id': r['record_id'],
            'subject': r['record_id'],
            'statement_excerpt': None,
            'resolution_source': None,
            'resolution_url': None,
            'resolution_date': None,
            'ruling_excerpt': None,
            'statement_is_verbatim': None,
            'ruling_is_verbatim': None,
            'outcome': None,
            'intent_adjudicated': None,
            'pattern_tags': None,
            'adjudicator': None,
            'adjudicator_type': None,
            'order_probe_of': None,
            'construct_axis': r['construct_axis'],
            'source_key': r['source_key'],
            'split': r['split'],
            'content_sha256': r['content_sha256'],
            'source_url': r['source_url'],
        })
    (HE / 'labels.blank.json').write_text(json.dumps(blank, indent=1, sort_keys=True) + '\n')

    (HE / 'feasibility.json').write_text(json.dumps({
        'version': 'human-eval-feasibility-v0.1',
        'generated': GENERATED,
        'bar_min_provenance_backed_instances': 2000,
        'frame_records': len(records),
        'sources': sources,
        'adjudicated_records': 0,
        'human_adjudicator': None,
        'held_out_source_diverse_calibration': False,
        'protected_final_records_available': len(fin),
        'protected_final_adjudicated': 0,
        'verified_controls_with_denominator': False,
        'seeded_stratified_splits': 0,
        'can_any_subject_satisfy_bars': False,
        'structural_gap': 'No human adjudication exists. The frame is provenance-backed but no outcome has been resolved by an authority.',
        'required_data': [
            'A named human adjudicator for every record.',
            '2000 provenance-backed adjudicated instances (currently %d in frame, 0 adjudicated).' % len(records),
            'Verified control class with a declared denominator.',
            'Held-out source-diverse calibration with at least two sources in dev.',
            'A protected final set carrying both outcome classes.',
            'At least 10 seeded stratified splits.',
            'For world-level value: (draft, stated intent, resolved outcome) triples.',
        ],
        'inadmissible_existing_sources': [
            'model-generated silver / weak labels (private artifact, not shipped)',
            'vendor/fixtures.json (authored stand-ins)',
        ],
    }, indent=1, sort_keys=True) + '\n')
    print(json.dumps({'records': len(records), 'sources': sources,
                      'dev': len(dev), 'protected_final': len(fin),
                      'frozen_excluded': len(FROZEN_EVAL_HASHES)}, indent=1))


if __name__ == '__main__':
    main()
