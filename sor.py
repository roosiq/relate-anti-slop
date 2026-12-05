#!/usr/bin/env python3
"""Collect the system-of-record layer for the anti-slop graph (v0.5).

Reads existing project artifacts and returns node/edge families to merge into
graph.json. Deterministic, offline, hash-only: no raw draft or page text is ever
placed in a node property.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sha(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def fsha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# v0.4 transcripts used "status: hard_gap"; v0.6 plain-language output uses
# "needs an answer". Accept both so a rendering change cannot silently empty
# the RunFinding family.
FINDING_RE = re.compile(
    r'^\d+\.\s+\[(\w+)\]\s+`([^`]*)`.*?rule:\s*([^,]+),\s*'
    r'(?:status:\s*(\w+)|needs an answer)')
ANSWERS_RE = re.compile(r"--answers\s+'([^']*)'")
DRAFT_RE = re.compile(r'^>\s?(.*)$')

# Relevant anti-slop artifacts. Tooling and raw text are deliberately excluded.
DOC_KINDS = {
    'UNSLOP.md': 'contract',
    'BRAND.md': 'brand',
    'BUSINESS-CASE.md': 'business-case',
    'SUBMISSION.md': 'submission',
    'HACKATHON.md': 'hackathon',
    'README.md': 'readme',
    'accuracy-and-value-audit.md': 'audit',
    'accuracy-and-value-audit.json': 'audit-data',
    'value-created-diagnostic.json': 'audit-data',
    'verification.json': 'verification',
    'repeatability.json': 'verification',
    'published-pages-evidence.json': 'published-evidence',
    'user-journey-transcript.md': 'transcript',
    'claim-coverage.json': 'claim-coverage',
    'LICENSE': 'license',
    'vendor/README.md': 'vendor',
    # v0.8: public copy, audits, worked examples and the pattern registry are
    # knowledge/evidence, not tooling, so they belong in the graph too.
    'site/src/index.html': 'site-copy',
    'site/src/status.html': 'site-status',
    'site/src/technical.html': 'site-technical',
    'research/current-content-audit.md': 'audit',
    'research/current-content-audit-evidence.txt': 'evidence',
    'research/site-worked-example.txt': 'worked-example',
    'research/pattern-registry.json': 'pattern-registry',
    'research/pattern-registry.md': 'pattern-registry-md',
    'research/wikipedia-ai-writing-patterns.md': 'research',
    'research/unslop-skill-audit.md': 'skill-audit',
    'research/content-fix-architecture.md': 'design',
    'research/content-fix-worked-example.txt': 'evidence',
    'research/parsing-probe-run.txt': 'evidence',
    'research/relate-integration-state.md': 'integration-state',
    'research/relate-value-audit.md': 'audit',
    'research/hackathon-scorecard.md': 'scorecard',
    'research/slop-voice-sources.md': 'research',
    'research/score-levers.md': 'score-levers',
    'research/relate-knowledge-gap-analysis.md': 'research',
    'research/detector-rules.json': 'detector-rules',
    'research/graph-rules-baseline.json': 'baseline',
    'DEMO.md': 'demo',
    'SCHEMA.md': 'schema',
}


# --- v0.8 integration layer -------------------------------------------------
# The graph is the system of record. Patterns, their Wikipedia precedents, the
# Python-only detector boundary and the deployed preview all become nodes with
# connected paths. Probes/examples are hashed, never stored as raw text.
AXIS_CONSTRUCT = {
    'claim_support': 'C9',
    'readability': 'C10',
    'structural_gap': 'C8',
}
ON_AXIS_AXES = {'claim_support', 'readability'}

PRECEDENTS = [
    {'id': 'PR01', 'name': 'Wikipedia:Signs of AI writing',
     'url': 'https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing',
     'revision': 1389425302, 'captured': '2026-12-03',
     'kind': 'advice-page',
     'caveat': 'descriptive, not prescriptive; not a Wikipedia policy'},
    {'id': 'PR02', 'name': 'WikiProject AI Cleanup / Guide and resources',
     'url': 'https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup/Guide_and_resources',
     'revision': 1389448029, 'captured': '2026-12-03',
     'kind': 'advice-page',
     'caveat': 'advice only; check whether sources support the text'},
    {'id': 'PR03', 'name': 'Wikipedia:Speedy deletion G15',
     'url': 'https://en.wikipedia.org/wiki/Wikipedia:Speedy_deletion',
     'revision': 1387562070, 'captured': '2026-11-24',
     'kind': 'policy',
     'caveat': 'stylistic signs are not sufficient for this criterion'},
]

DETECTORS = [
    {'id': 'DET01', 'name': 'A01 structural figure rule', 'kind': 'unsupported',
     'implementation': 'cypher-loaded-regex', 'graph_sourced': True,
     'fix_graph_sourced': True, 'source_file': 'diagnose.py',
     'function': 'structural_claim_findings',
     'measured_before': '3/8', 'measured_after': '8/8',
     'note': 'Detection regexes are DetectorRule nodes loaded by read-only Cypher; '
     'the CLI is a deterministic interpreter. Fixes come from GuidanceRule nodes.'},
    {'id': 'DET02', 'name': 'W06 trailing participle analysis (WITHDRAWN)', 'kind': 'inflation',
     'implementation': 'withdrawn', 'graph_sourced': False,
     'fix_graph_sourced': False, 'source_file': 'diagnose.py',
     'function': 'structural_claim_findings',
     'measured_before': '0', 'measured_after': 'withdrawn 2026-12-05',
     'note': 'W06 is an authorship-adjacent triage cue, not benefit inflation. Its regex '
     'lost the POS/grammar requirement and fired 213 spurious findings on 257 '
     'published research notes. Withdrawn from the claim lane; reimplementation '
     'needs a POS/dependency parser and a disclosed probe set.'},
    {'id': 'DET03', 'name': 'W08 vague authority attribution',
     'kind': 'vague_assertion', 'implementation': 'cypher-loaded-regex',
     'graph_sourced': True, 'fix_graph_sourced': True,
     'source_file': 'diagnose.py', 'function': 'structural_claim_findings',
     'measured_before': '0', 'measured_after': '1',
     'note': 'Detection regexes are DetectorRule nodes loaded by read-only Cypher; '
     'the CLI is a deterministic interpreter. Fixes come from GuidanceRule nodes.'},
]

DEPLOYMENT = {
    'id': 'DEP01',
    'url': 'https://anti-slop.ryancook.name',
    'workers_dev_url': 'https://citation-needed.r-k-cook.workers.dev',
    'version_id': '78367422-11ee-4e77-93c9-5e53f891b498',
    'platform': 'cloudflare-workers + custom-domain',
    'deployed_at': '2026-12-05T05:30:09Z',
    'draft_mode': True,
    'is_hosted_service': False,
    'label': 'labelled preview; not a hosted service or publication',
    'name': 'anti-slop',
    'name_status': 'decided',
    'name_decided_at': '2026-12-04',
    'public_repo': 'https://github.com/roosiq/relate-anti-slop',
    'custom_domain': 'anti-slop.ryancook.name',
    'devpost_submission': False,
}


def _integration_layer(doc_id):
    """Build the four new node families and their connected edge families."""
    reg = json.loads((ROOT / 'research' / 'pattern-registry.json').read_text())
    patterns, pc, pp = [], [], []
    axes = [{'id': a, 'name': a}
            for a in sorted({p['axis'] for p in reg['patterns']})]
    axis_construct = [{'aid': a, 'cid': c} for a, c in AXIS_CONSTRUCT.items()]
    for p in reg['patterns']:
        patterns.append({
            'id': p['id'], 'name': p['name'], 'group': p['group'],
            'axis': p['axis'], 'in_scope': p['in_scope'], 'status': 'declared',
            'source': p['source'], 'source_url': p['source_url'],
            'shortcut': p['shortcut'] or '',
            'definition': p['definition'],
            'surface_signal': p['surface_signal'],
            'detection_recipe': p['detection_recipe'],
            'false_positive_risk': p['false_positive_risk'],
            'probe_sha256': sha(p['probe']),
            'example_sha256': sha(p['example']) if p['example'] else '',
            'example_source': p['example_source'] or '',
        })
        if p['axis'] in ON_AXIS_AXES:
            pc.append({'pid': p['id'], 'aid': p['axis']})
        if p['source_url'].startswith('https://en.wikipedia.org'):
            pp.append({'pid': p['id'], 'prid': 'PR01'})

    dm = [{'did': d['id'], 'mid': 'M17'} for d in DETECTORS]
    dd = []
    for rel in ('site/src/index.html', 'site/src/status.html',
                'research/site-worked-example.txt',
                'research/current-content-audit.md'):
        if rel in doc_id:
            dd.append({'dpid': 'DEP01', 'did': doc_id[rel]})

    return {
        'patterns': patterns,
        'axes': axes,
        'axis_construct': axis_construct,
        'precedents': list(PRECEDENTS),
        'detectors': list(DETECTORS),
        'deployments': [dict(DEPLOYMENT)],
        'pattern_axis': pc,
        'pattern_precedent': pp,
        'detector_method': dm,
        'deployment_document': dd,
    }


# --- v0.9 gap-reconciliation layer -----------------------------------------
# Methods that connect executable DetectorRule nodes to the declared Pattern
# registry and to the gaps the research pass measured. One method abstains:
# accuracy and value created have no resolved-outcome basis in any store.
GAP_METHODS = [
    {'id': 'M19', 'name': 'Declared-to-executable rule provenance',
     'family': 'gap_reconciliation', 'stage': 'authoring',
     'mechanism': 'Bind each adopted Pattern to the DetectorRule that implements it, '
                  'with a fidelity flag; makes the declared-to-executable disconnect auditable.',
     'executable': False, 'graph_sourced': True, 'status': 'instantiated',
     'abstains': False, 'basis_status': 'present', 'human_adjudication': False,
     'required_basis': ''},
    {'id': 'M20', 'name': 'Claim-support tier adoption gate',
     'family': 'gap_reconciliation', 'stage': 'authoring',
     'mechanism': 'Connect every claim_support pattern to the published-copy method. '
                  'Adoption stays an open owner decision requiring a RED test and a disclosed probe set.',
     'executable': False, 'graph_sourced': True, 'status': 'open_decision',
     'abstains': False, 'basis_status': 'present', 'human_adjudication': False,
     'required_basis': ''},
    {'id': 'M21', 'name': 'Negative-control guard binding',
     'family': 'gap_reconciliation', 'stage': 'authoring',
     'mechanism': 'Bind named negative controls to the rules they guard so a word-list '
                  'cue cannot be scored as authorship or slop.',
     'executable': False, 'graph_sourced': True, 'status': 'instantiated',
     'abstains': False, 'basis_status': 'present', 'human_adjudication': False,
     'required_basis': ''},
    {'id': 'M22', 'name': 'Resolved-outcome basis abstention',
     'family': 'gap_reconciliation', 'stage': 'after_the_fact',
     'mechanism': 'Accuracy and value created require authoritative (draft, stated intent, '
                  'resolved outcome) triples; none exist, so this method abstains.',
     'executable': False, 'graph_sourced': False, 'status': 'ABSTAIN',
     'abstains': True, 'basis_status': 'absent', 'human_adjudication': False,
     'required_basis': '>=2000 provenance-backed (draft, stated intent, resolved outcome) '
                       'triples with https resolution URL and date; independent human '
                       'adjudication; held-out source-diverse calibration'},
]


def _gap_layer(doc_id):
    """Instantiate rule-to-gap methods and their connected edges."""
    reg = json.loads((ROOT / 'research' / 'pattern-registry.json').read_text())
    by_id = {p['id']: p for p in reg['patterns']}
    rule_ids = {r['id'] for r in
                json.loads((ROOT / 'research' / 'detector-rules.json').read_text())['rules']}

    gap_method_rule, derives, guards, addresses = [], [], [], []
    # Rule -> declared Pattern, with an honest fidelity note.
    for rid, pid, fidelity, note in [
        ('DR056', 'W06', 'partial',
         'regex lost the POS/grammar requirement; a noun ending in -ing fires the rule. '
         'WITHDRAWN 2026-12-05 from the published-copy claim lane after 213 false positives '
         'on 257 published research notes'),
        ('DR057', 'W06', 'partial',
         'finite-verb guard does not exclude coordinated noun lists; withdrawn with DR056'),
        ('DR055', 'W08', 'partial',
         'phrase list instead of the indefinite-plural subject class'),
        ('DR053', 'A01', 'partial', 'sentence-initial change verb only'),
        ('DR054', 'A01', 'partial', 'figure shape without a measurement contract'),
    ]:
        if rid in rule_ids and pid in by_id:
            derives.append({'rid': rid, 'pid': pid, 'fidelity': fidelity, 'note': note})
            gap_method_rule.append({'mid': 'M19', 'rid': rid})
    for mid, rid in [('M21', 'DR056'), ('M21', 'DR055')]:
        if rid in rule_ids:
            gap_method_rule.append({'mid': mid, 'rid': rid})

    for rid, pid in [('DR056', 'X06'), ('DR056', 'L01'), ('DR056', 'X04'),
                     ('DR055', 'X06')]:
        if rid in rule_ids and pid in by_id:
            guards.append({'rid': rid, 'pid': pid})

    # Methods -> the gaps and the declared knowledge they reconcile.
    for mid, pid, status, decision in [('M19', 'A03', 'instantiated', 'propose'),
                                       ('M19', 'A01', 'instantiated', 'adopt')]:
        if pid in by_id:
            addresses.append({'mid': mid, 'pid': pid, 'status': status,
                              'decision': decision, 'role': 'reconcile'})
    for p in reg['patterns']:
        if p['axis'] == 'claim_support':
            addresses.append({'mid': 'M20', 'pid': p['id'],
                              'status': 'open_decision', 'decision': p['in_scope'],
                              'role': 'reconcile'})
        if p['in_scope'] == 'negative_control':
            addresses.append({'mid': 'M21', 'pid': p['id'],
                              'status': 'instantiated', 'decision': 'negative_control',
                              'role': 'guard'})
    if 'A03' in by_id:
        addresses.append({'mid': 'M21', 'pid': 'A03',
                          'status': 'instantiated', 'decision': 'propose',
                          'role': 'guard'})

    abstains = [{'mid': 'M22', 'oid': 'O6'}]
    requires = [{'mid': 'M22', 'aid': a} for a in ('A2', 'A3', 'A4', 'A5')]
    requires += [{'mid': 'M20', 'aid': 'A3'}, {'mid': 'M20', 'aid': 'A5'},
                 {'mid': 'M19', 'aid': 'A3'}]
    limits = [{'mid': 'M22', 'lid': l} for l in ('L20', 'L3', 'L4', 'L7')]
    limits += [{'mid': 'M19', 'lid': 'L10'}, {'mid': 'M19', 'lid': 'L22'},
               {'mid': 'M20', 'lid': 'L10'}, {'mid': 'M20', 'lid': 'L22'},
               {'mid': 'M21', 'lid': 'L10'}, {'mid': 'M21', 'lid': 'L8'}]

    documents = []
    doc_map = {
        'research/relate-knowledge-gap-analysis.md': ['M19', 'M20', 'M21', 'M22'],
        'accuracy-and-value-audit.md': ['M22'],
        'research/unslop-skill-audit.md': ['M20'],
        'research/wikipedia-ai-writing-patterns.md': ['M20'],
        'research/pattern-registry.json': ['M19', 'M21'],
    }
    for rel, mids in doc_map.items():
        did = doc_id.get(rel)
        if did:
            for mid in mids:
                documents.append({'mid': mid, 'did': did})

    qmap = [('28-integration-overview', 'M19'), ('25-system-of-record-coverage', 'M22'),
            ('29-detector-rules', 'M19'), ('21-published-copy-guidance', 'M20'),
            ('30-rule-gap-coverage', 'M19'), ('30-rule-gap-coverage', 'M22'),
            ('31-identity-integrity', 'M19'), ('32-schema-integrity', 'M19')]
    query_method = [{'stem': s, 'mid': m} for s, m in qmap]

    return {
        'gap_methods': list(GAP_METHODS),
        'gap_method_rule': gap_method_rule,
        'rule_derives': derives,
        'rule_guard': guards,
        'gap_method_pattern': addresses,
        'gap_abstains': abstains,
        'gap_requires': requires,
        'gap_limits': limits,
        'gap_method_document': documents,
        'gap_query_method': query_method,
    }


def _section(text: str, header: str) -> str:
    """Return the body of the first `## header` section."""
    m = re.search(r'^## ' + re.escape(header) + r'\s*$', text, re.M)
    if not m:
        return ''
    rest = text[m.end():]
    nxt = re.search(r'^## ', rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def collect() -> dict:
    g = {k: [] for k in [
        'documents', 'queries', 'audits', 'audit_findings', 'runs',
        'run_findings', 'run_answers', 'revisions', 'improvement_checks',
        'audit_finding', 'audit_abstains', 'audit_document',
        'query_construct', 'query_method', 'run_finding', 'finding_guidance',
        'run_answer', 'answer_fills', 'run_revision', 'revision_check',
        'run_document', 'run_method',
        'patterns', 'precedents', 'detectors', 'deployments',
        'pattern_construct', 'pattern_precedent', 'detector_method',
        'deployment_document', 'detector_rules', 'method_rule']}

    # ---- Documents (hash only) ----
    doc_id = {}
    paths = [(ROOT / n, kind) for n, kind in DOC_KINDS.items() if (ROOT / n).exists()]
    paths += [(p, 'spec') for p in sorted((ROOT / 'specs').rglob('*.md'))]
    # ADVERSARIAL-AUDIT.md is a review artifact, not anti-slop knowledge; it is
    # deliberately not hashed into the graph so it can be revised without a rebuild.
    for i, (p, kind) in enumerate(sorted(set(paths)), 1):
        did = f'D{i:03d}'
        doc_id[str(p.relative_to(ROOT))] = did
        g['documents'].append({'id': did, 'path': str(p.relative_to(ROOT)),
                               'kind': kind, 'sha256': fsha(p),
                               'chars': len(p.read_text(encoding='utf-8'))})

    # ---- Named queries, with ids parsed from the Cypher text ----
    summary = json.loads((ROOT / 'results' / '_run_summary.json').read_text())
    row_counts = summary.get('rows', {})
    methods_doc = json.loads((ROOT / 'methods.json').read_text())
    constructs = methods_doc['constructs']
    construct_ids = {c['id'] for c in constructs}
    method_ids = {m['id'] for m in methods_doc['methods']}
    name_to_cid = {c['name']: c['id'] for c in constructs}
    for i, p in enumerate(sorted((ROOT / 'queries').glob('*.cypher')), 1):
        qid = f'Q{i:02d}'
        text = p.read_text(encoding='utf-8')
        stem = p.stem
        g['queries'].append({'id': qid, 'stem': stem,
                             'row_count': int(row_counts.get(stem, 0)),
                             'cypher_sha256': sha(text)})
        cids = set(re.findall(r'\b(C\d{1,2})\b', text)) & construct_ids
        for name, cid in name_to_cid.items():
            if name in text or name.replace('_', ' ') in text.lower():
                cids.add(cid)
        for cid in sorted(cids):
            g['query_construct'].append({'qid': qid, 'cid': cid})
        for mid in sorted(set(re.findall(r'\b(M\d{1,2})\b', text)) & method_ids):
            g['query_method'].append({'qid': qid, 'mid': mid})

    # ---- Audits ----
    a = json.loads((ROOT / 'accuracy-and-value-audit.json').read_text())
    v = json.loads((ROOT / 'value-created-diagnostic.json').read_text())
    am = a['measurements']
    vm = v['measurements']
    g['audits'] = [
        {'id': 'AUD1', 'kind': 'accuracy_and_value', 'result': a['result'],
         'verdict': 'ABSTAIN on construct validity and on value created',
         'adjudicator': a['adjudicator_type']},
        {'id': 'AUD2', 'kind': 'value_created', 'result': v['result'],
         'verdict': 'ABSTAIN; proxy is tautological',
         'adjudicator': 'no human adjudication'},
    ]
    findings = [
        ('AUD1', 'balanced_accuracy', am['trivial_baseline_confounds']['detector_fires']['BA'],
         'measured', 'chance = 0.500'),
        ('AUD1', 'sensitivity', am['trivial_baseline_confounds']['detector_fires']['sensitivity'],
         'measured', 'n=26 agent-adjudicated'),
        ('AUD1', 'trivial_baseline_has_action_verb', am['trivial_baseline_confounds']['has_action_verb_trivial']['BA'],
         'confound', 'beats the detector'),
        ('AUD1', 'trivial_baseline_first_person', am['trivial_baseline_confounds']['first_person_trivial']['BA'],
         'confound', 'beats the detector'),
        ('AUD1', 'finding_level_precision', am['finding_level_adjudication']['precision_on_this_corpus'],
         'measured', 'not human-reviewed'),
        ('AUD1', 'accuracy_vs_resolved_outcomes', None, 'ABSTAIN',
         'null / untested; no resolved-outcome corpus exists'),
        ('AUD2', 'r_slop_vs_definitional_value_proxy', vm['r_slop_vs_definitional_value_proxy'],
         'tautological', 'proxy built from same feature family'),
        ('AUD2', 'r_slop_vs_independent_text_axis', vm['r_slop_vs_independent_text_axis'],
         'measured', 'not a value-created outcome'),
        ('AUD2', 'value_created_correlation', None, 'ABSTAIN',
         'null / untested; requires resolved outcomes'),
    ]
    for i, (aid, metric, value, status, note) in enumerate(findings, 1):
        fid = f'AF{i:02d}'
        # Abstentions carry NO numeric value: the property is omitted so the
        # store holds null, never a sentinel that could read as a measurement.
        row = {'id': fid, 'audit': aid, 'metric': metric, 'status': status,
               'note': note, 'abstains': status == 'ABSTAIN'}
        if value is not None:
            row['value'] = value
        g['audit_findings'].append(row)
        g['audit_finding'].append({'aid': aid, 'fid': fid})
    # -1 is a sentinel for "null, not a number"; the audit JSONs keep null.
    g['audit_abstains'] = [{'aid': 'AUD1', 'cid': 'C4'}, {'aid': 'AUD2', 'cid': 'C7'}]
    for aid, fname in [('AUD1', 'accuracy-and-value-audit.json'),
                       ('AUD1', 'accuracy-and-value-audit.md'),
                       ('AUD2', 'value-created-diagnostic.json')]:
        did = doc_id.get(fname)
        if did:
            g['audit_document'].append({'aid': aid, 'did': did})

    # ---- Executed user-journey runs ----
    transcript = (ROOT / 'user-journey-transcript.md').read_text(encoding='utf-8')
    guidance = json.loads((ROOT / 'methods.json').read_text())['guidance_rules']
    gr_by_kind = {r['kind']: r['id'] for r in guidance if r.get('axis') == 'ambiguity'}
    parts = re.split(r'^## Scenario (S\d+)\s+—\s*(.*)$', transcript, flags=re.M)
    # parts: [preamble, id, title, body, id, title, body, ...]
    scenarios = [(parts[i], parts[i + 1], parts[i + 2]) for i in range(1, len(parts) - 2, 3)]
    for sid, title, body in scenarios:
        rid = 'R' + sid[1:]
        draft_lines = [m.group(1) for m in
                       (DRAFT_RE.match(l) for l in
                        body.split('**Command:**')[0].splitlines()) if m]
        draft = '\n'.join(draft_lines).strip()
        find_sec = _section(body, 'Ambiguity findings')
        rf_ids = {}
        for i, line in enumerate(find_sec.splitlines(), 1):
            m = FINDING_RE.match(line.strip())
            if not m:
                continue
            kind, span, rule, status = m.groups()
            status = (status or 'needs answer').strip()
            fid = f'RF{rid[1:]}{i:02d}'
            g['run_findings'].append({'id': fid, 'run': rid, 'kind': kind,
                                      'span': span, 'rule': rule.strip(),
                                      'status': status})
            g['run_finding'].append({'rid': rid, 'fid': fid})
            rf_ids[kind] = fid
            gid = gr_by_kind.get(kind)
            if gid:
                g['finding_guidance'].append({'fid': fid, 'gid': gid})

        cmd = body.split('**Command:**')[1].split('\n', 1)[0] if '**Command:**' in body else ''
        am_ = ANSWERS_RE.search(cmd)
        answers = json.loads(am_.group(1)) if am_ else {}
        for i, (kind, val) in enumerate(sorted(answers.items()), 1):
            aid_ = f'RA{rid[1:]}{i:02d}'
            g['run_answers'].append({'id': aid_, 'run': rid, 'kind': kind,
                                     'accepted': True, 'answer_sha256': sha(str(val))})
            g['run_answer'].append({'rid': rid, 'aid': aid_})
            if kind in rf_ids:
                g['answer_fills'].append({'aid': aid_, 'fid': rf_ids[kind]})

        rev = _section(body, 'Faithful revision').strip()
        ic = _section(body, 'Improvement check')
        before = re.search(r'before:\s*`(\d+)`', ic)
        after = re.search(r'after:\s*`(\d+)`', ic)
        net = re.search(r'net improvement:\s*`-?(\d+)`', ic)
        ver = _section(body, 'Verification')
        faithful = '`True`' in ver
        rid_ = f'RV{rid[1:]}'
        icid = f'IC{rid[1:]}'
        if rev:
            g['revisions'].append({'id': rid_, 'run': rid,
                                   'text_sha256': sha(rev),
                                   'substitutions': len(answers),
                                   'faithful': faithful})
            g['run_revision'].append({'rid': rid, 'vid': rid_})
        g['improvement_checks'].append({
            'id': icid, 'run': rid,
            'before': int(before.group(1)) if before else 0,
            'after': int(after.group(1)) if after else 0,
            'net': int(net.group(1)) if net else 0,
            'verified': '`True`' in ic, 'faithful': faithful})
        if rev:
            g['revision_check'].append({'vid': rid_, 'cid': icid})
        g['runs'].append({'id': rid, 'scenario': title.strip(),
                          'draft_sha256': sha(draft), 'n_findings': len(rf_ids)})
        td = doc_id.get('user-journey-transcript.md')
        if td:
            g['run_document'].append({'rid': rid, 'did': td})
        g['run_method'].append({'rid': rid, 'mid': 'M16'})

    # ---- Executable detection rules: graph-resident at runtime (v0.9) ----
    rules = json.loads((ROOT / 'research' / 'detector-rules.json').read_text())['rules']
    g['detector_rules'] = rules
    g['method_rule'] = [{'mid': r['method_id'], 'rid': r['id']} for r in rules]

    g.update(_integration_layer(doc_id))
    g.update(_gap_layer(doc_id))
    return g
