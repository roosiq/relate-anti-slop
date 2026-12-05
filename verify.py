#!/usr/bin/env python3
"""Acceptance assertions for the anti-slop Relate store. Exits non-zero on failure."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
R = ROOT / 'results'
checks = []


def check(name, cond, detail=''):
    checks.append({'check': name, 'pass': bool(cond), 'detail': detail})


def load(n):
    return json.loads((R / (n + '.json')).read_text())


manifest = json.loads((ROOT / 'manifest.json').read_text())
rep = json.loads((ROOT / 'repeatability.json').read_text())
run_summary = json.loads((R / '_run_summary.json').read_text())

check('all named queries ran without error',
      len(run_summary['failed']) == 0 and len(run_summary['ok']) == len(list((ROOT / 'queries').glob('*.cypher'))),
      f"ok={len(run_summary['ok'])} failed={len(run_summary['failed'])}")
check('store node count equals sum of node arrays',
      sum(manifest['nodes'].values()) == manifest['store_info']['node_count'],
      f"{sum(manifest['nodes'].values())} vs {manifest['store_info']['node_count']}")
check('store relationship count equals sum of edge arrays',
      sum(manifest['edges'].values()) == manifest['store_info']['rel_count'],
      f"{sum(manifest['edges'].values())} vs {manifest['store_info']['rel_count']}")
check('second pass grew the graph (more nodes than first pass 334)',
      manifest['store_info']['node_count'] > 334, str(manifest['store_info']['node_count']))
check('second-pass verified limitations are queryable',
      len(load('16-second-pass-limits')) == 13, f"{len(load('16-second-pass-limits'))} rows")

# --- v0.2 acceptance (agent-diagnose-value-abstention) ---
vc = load('17-value-created-coverage')
check('AC1 value_created has zero measuring methods and an explicit ABSTAIN',
      len(vc) == 1 and vc[0]['n_methods'] == 0 and vc[0]['verdict'] == 'ABSTAIN'
      and len(vc[0]['abstention_reasons']) >= 1,
      json.dumps(vc[0]) if vc else 'no rows')
check('AC1 abstention reason records the untested correlation',
      any('untested' in r and 'null' in r for r in vc[0]['abstention_reasons']) if vc else False)
check('AC1 value_created stays in the unmeasured-construct query',
      any(r['id'] == 'C7' and r['name'] == 'value_created' for r in load('04-unmeasured-constructs')))

amb = load('18-ambiguity-coverage')
check('AC2 ambiguity has its own executed lane M16 with both limits',
      len(amb) == 1 and amb[0]['method'] == 'M16'
      and {'L20', 'L21'}.issubset(set(amb[0]['limits']))
      and 'C3' in amb[0]['part_of'], json.dumps(amb[0]) if amb else 'no rows')

diag = json.loads((ROOT / 'value-created-diagnostic.json').read_text())
check('AC1 the recorded value-created correlation is null / untested, never a number',
      diag['value_created_correlation'] is None and diag['result'] == 'untested',
      str(diag.get('result')))

# --- accuracy-and-value gate (not just code validity) ---
av = json.loads((ROOT / 'accuracy-and-value-audit.json').read_text())
check('accuracy against resolved outcomes is null / untested, never a fabricated number',
      av['accuracy_vs_resolved_outcomes'] is None and av['result'] == 'untested'
      and av['adjudicator_type'].startswith('agent-adjudicated'), str(av.get('result')))
check('audit records the trivial-baseline confound explicitly',
      av['measurements']['trivial_baseline_confounds']['detector_fires']['BA'] <
      av['measurements']['trivial_baseline_confounds']['has_action_verb_trivial']['BA'])
check('audit records that no resolved-outcome corpus exists',
      av['corpus_inventory']['resolved_outcome_corpus_exists'] is False)

# --- guidance-loop gate (owner: guide improvements from parsing results) ---
gl = av['measurements']['guidance_intervention_outcome']
we = gl['worked_example']
check('GC3 guided revision measurably reduces ambiguity (3 -> 1, net 2, verified)',
      we['open_slots_before'] == 3 and we['open_slots_after'] == 1 and
      we['net_improvement'] == 2 and we['improvement_verified'] is True and we['faithful'] is True)
check('GC4 fail-closed: vague supplied answers are never reported as improvement',
      gl['standin_set']['all_fail_closed_cases_correctly_rejected'] is True)
check('GC5 the strict verification bar was not lowered to hide the lane defect',
      'known_lane_defect' in gl and gl['standin_set']['verified_count'] < gl['standin_set']['n_standin_drafts'],
      f"{gl['standin_set']['verified_count']}/{gl['standin_set']['n_standin_drafts']} verified")
# --- hackathon graph-runtime gate (Relate is load-bearing at runtime) ---
gr = load('19-runtime-guidance')
check('HG1 five GuidanceRule rows are queryable from the store',
      len(gr) == 5 and {r['kind'] for r in gr} ==
      {'owner', 'deadline', 'quantity', 'referent', 'evidence'}, f'{len(gr)} rows')
ctx = load('20-runtime-context')
check('HG2 connected runtime path returns ambiguity/M16 with limits and evidence',
      len(ctx) == 1 and ctx[0]['construct'] == 'ambiguity' and ctx[0]['method'] == 'M16'
      and bool(ctx[0]['limits']) and bool(ctx[0]['evidence']))
check('HG3 hackathon notes and portable contract describe the runtime graph',
      (ROOT / 'HACKATHON.md').is_file() and 'USES_GUIDANCE' in (ROOT / 'HACKATHON.md').read_text()
      and '--graph' in (ROOT / 'UNSLOP.md').read_text())

# --- published-copy lane + submission case (v0.4) ---
pcr = load('21-published-copy-guidance')
check('PC1 five published-copy GuidanceRule rows are queryable',
      len(pcr) == 5 and {r['kind'] for r in pcr} ==
      {'inflation', 'certainty', 'unsupported', 'vague_assertion', 'slogan'}
      and all(r['axis'] == 'published_copy' for r in pcr), f'{len(pcr)} rows')
pcf = load('22-published-copy-findings')
check('PC2 real published pages are stored as connected ClaimFinding nodes',
      len(pcf) > 0 and all(r['construct'] == 'published_copy_claims' for r in pcf),
      f'{len(pcf)} rows')
pcc = load('23-published-copy-context')
check('PC3 C9 connected path returns M17 with limits and evidence',
      len(pcc) == 1 and pcc[0]['construct_id'] == 'C9' and pcc[0]['method'] == 'M17'
      and bool(pcc[0]['limits']) and bool(pcc[0]['evidence']))
check('PC4 the portable contract documents published mode',
      '--mode published' in (ROOT / 'UNSLOP.md').read_text())
check('PC7 branding, business case, submission doc and rendered mark exist',
      all((ROOT / f).is_file() for f in ['BRAND.md', 'BUSINESS-CASE.md',
          'SUBMISSION.md', 'assets/mark.svg', 'assets/mark.png', 'brand-ledger.json'])
      and (ROOT / 'assets/mark.png').stat().st_size > 1000)

# --- user-facing entry point / user-journey gate ---
uj_root = ROOT
contract = uj_root / 'UNSLOP.md'
transcript = uj_root / 'user-journey-transcript.md'
check('UJ1 portable agent contract exists with the exact CLI commands',
      contract.is_file() and 'python3 diagnose.py' in contract.read_text()
      and 'never invent' in contract.read_text().lower())
check('UJ3 the real user journey produced a transcript covering S1-S5',
      transcript.is_file() and all(f'Scenario S{i}' in transcript.read_text() for i in range(1, 6))
      and 'Improvement verified' in transcript.read_text()
      and 'Improvement not verified' in transcript.read_text(),
      f'transcript {transcript.stat().st_size if transcript.is_file() else 0} bytes')
check('UJ7 documented commands are copy-pasteable and intent renders cleanly',
      transcript.is_file() and "--answers '{\"" in transcript.read_text()
      and 'Intent: `"' not in transcript.read_text())
check('AC10 no regression: 22 executed findings and 6 conflation rows',
      sum(r['n'] for r in load('08-executed-findings-by-axis')) == 22 and len(load('02-marketed-vs-measured')) == 6)

mm = load('02-marketed-vs-measured')
check('construct conflation is visible (6 methods sold as measuring something else)', len(mm) == 6,
      f'{len(mm)} rows: ' + ', '.join(r['method'] for r in mm))
check('M14 surface register proxy is sold as reader_burden (the corrected conflation)',
      any(r['method'] == 'M14' and r['sold_as'] == 'reader_burden' and r['measures'] == 'slop_likeness' for r in mm))

uc = load('04-unmeasured-constructs')
check('factual_accuracy has no method', any(r['id'] == 'C4' and r['name'] == 'factual_accuracy' for r in uc),
      str([r['name'] for r in uc]))

comp = load('03-competency-authorship')
check('authorship question returns only detection methods with limits', len(comp) == 2 and all(r['limits'] for r in comp),
      f'{len(comp)} methods, all with limits')

axis = load('08-executed-findings-by-axis')
check('executed lanes produced 22 findings', sum(r['n'] for r in axis) == 22, str(sum(r['n'] for r in axis)))
check('slop_not_burden examples produce slop-axis findings',
      any(r['example_axis'] == 'slop_not_burden' and r['finding_axis'] == 'slop' for r in axis))
mism = load('09-construct-mismatch')
check('construct mismatch is visible (5 burden hard gaps on slop-not-burden examples)',
      any(r['example_axis'] == 'slop_not_burden' and r['finding_construct'] == 'reader_burden' and r['n'] == 5 for r in mism))

sp = load('14-source-provenance')
check('three explicit evidence-verification levels are distinguished',
      len({r['provenance'] for r in sp}) >= 3 and
      any('re-fetched' in r['provenance'] for r in sp) and
      any('not parent re-fetched' in r['provenance'] for r in sp),
      str(sorted({r['provenance'] for r in sp})))

check('repeatability 10/10 on graph, info, parquet and query results',
      all(v == 10 for v in rep['stability_out_of_N'].values()), str(rep['stability_out_of_N']))
check('single-file .rl bundle matches directory store', rep['single_file_bundle_matches_directory'] is True)
check('negative control: no method measures C4', rep['negative_control_passes'] is True)

# --- v0.5 system-of-record layer ---
g_raw = json.loads((ROOT / 'graph.json').read_text())
NEW_NODE_FAMILIES = ['documents', 'queries', 'audits', 'audit_findings', 'runs',
                     'run_findings', 'run_answers', 'revisions', 'improvement_checks']
NEW_EDGE_FAMILIES = ['audit_finding', 'audit_abstains', 'audit_document',
                     'pattern_axis', 'query_construct', 'query_method',
                     'run_finding', 'finding_guidance', 'run_answer',
                     'answer_fills', 'run_revision', 'revision_check',
                     'run_document', 'run_method']
check('SOR1 all 9 new node families are present and non-empty',
      all(k in g_raw and g_raw[k] for k in NEW_NODE_FAMILIES),
      str({k: len(g_raw.get(k, [])) for k in NEW_NODE_FAMILIES}))
check('SOR2 all 14 new edge families are present',
      all(k in g_raw for k in NEW_EDGE_FAMILIES),
      str({k: len(g_raw.get(k, [])) for k in NEW_EDGE_FAMILIES}))
_blob = json.dumps(g_raw)
check('SOR3 no raw draft text or rendered CLI output stored in the graph',
      'Several things need to be handled soon.' not in _blob
      and '## Ambiguity findings' not in _blob
      and '## Published-copy claims' not in _blob
      and 'Faithful revision' not in _blob)
paths = load('24-runtime-finding-to-evidence')
check('SOR4 executed run findings connect to guidance, construct, method, limits and sources',
      len(paths) >= 10 and all(p['guidance'] and p['construct'] and p['method']
                               and p['limits'] and p['source'] for p in paths),
      f'{len(paths)} connected paths')
abst = load('26-abstention-integrity')
check('AUDIT1 graph-level abstentions carry null, never a numeric sentinel',
      len(abst) == 3 and all(r['value'] is None and r['abstains'] is True for r in abst),
      f'{len(abst)} abstention findings; values={[r["value"] for r in abst]}')

cov = load('25-system-of-record-coverage')
check('SOR5 coverage records both represented artifacts and deliberate exclusions',
      len(cov) >= 9 and any(r['coverage'].startswith('REPRESENTED') for r in cov)
      and any(r['coverage'].startswith('EXCLUDED') for r in cov),
      f'{len(cov)} coverage lines; {cov[0]["n_docs"]} docs, {cov[0]["n_queries"]} queries')

# --- v0.8 integration-layer invariants ---
_int = {k: g_raw.get(k, []) for k in (
    'patterns', 'precedents', 'detectors', 'deployments',
    'pattern_axis', 'pattern_precedent', 'detector_method',
    'deployment_document')}
check('INT1 93 declared patterns, 3 precedents, 3 detectors, 1 deployment',
      len(_int['patterns']) == 93 and len(_int['precedents']) == 3
      and len(_int['detectors']) == 3 and len(_int['deployments']) == 1,
      str({k: len(v) for k, v in _int.items()}))
check('INT2 pattern probes and examples are hashed, never raw text',
      all('probe_sha256' in p and 'probe' not in p and 'example' not in p
          for p in _int['patterns']))
_det = {d['id']: d for d in _int['detectors']}
check('INT3 detectors declare the graph-resident boundary honestly',
      len(_det) == 3
      and all(_det[i]['graph_sourced'] is True
              and _det[i]['fix_graph_sourced'] is True
              and 'cypher' in _det[i]['implementation'] for i in ('DET01', 'DET03'))
      and _det['DET02']['implementation'] == 'withdrawn'
      and _det['DET02']['graph_sourced'] is False
      and _det['DET02']['fix_graph_sourced'] is False)
check('INT4 the deployed preview is not recorded as a hosted service',
      len(_int['deployments']) == 1
      and _int['deployments'][0]['is_hosted_service'] is False
      and _int['deployments'][0]['draft_mode'] is True)
check('INT5 all four integration edge families are non-empty',
      all(_int[k] for k in ('pattern_axis', 'pattern_precedent',
                            'detector_method', 'deployment_document')))
check('INT6 the decided product name is recorded on the Deployment node',
      len(_int['deployments']) == 1
      and _int['deployments'][0].get('name') == 'anti-slop'
      and _int['deployments'][0].get('name_status') == 'decided')

# --- v0.8 mark-retirement invariants ---
_idx = (ROOT / 'site' / 'src' / 'index.html').read_text()
_assets = {f: (ROOT / 'brand' / 'assets' / f).read_text()
           for f in ('lockup.svg', 'og-card.svg')}
check('MARK1 no icon on the public page or generated brand compositions',
      'favicon.svg' not in _idx and '<img' not in _idx
      and all('<circle' not in t and 'anti-slop' in t for t in _assets.values()))

# --- v0.8 documentation-site invariants ---
_doc = (ROOT / 'site' / 'src' / 'index.html').read_text()
check('DOCS1 the page is documentation, not a marketing landing page',
      'class="docs-sidebar"' in _doc and 'On this page' in _doc
      and 'In plain words' in _doc
      and all(b not in _doc for b in
              ('See it work', 'Try your page', 'hero-actions', 'class="btn')))

# --- v0.9 graph-resident detection rules ---
_gr = json.loads((ROOT / 'research' / 'detector-rules.json').read_text())['rules']
_gsrc = (ROOT / 'diagnose.py').read_text()
_g = json.loads((ROOT / 'graph.json').read_text())
check('GR1 125 executable rules, unique ids, every regex compiles',
      len(_gr) == 125 and len({r['id'] for r in _gr}) == len(_gr)
      and all(re.compile(r['regex'], re.I) for r in _gr))
check('GR2 diagnose.py has no hardcoded lexicon or compiled structural regexes',
      all(b not in _gsrc for b in
          ('CLAIM_PATTERNS = {', 'STYLE_GLOSSARY = [', 'STYLE_PATTERNS = {',
           'HEDGE_RE = re.compile(', 'CHANGE_VERB_RE = re.compile(')))
check('GR3 every DetectorRule is joined to its Method by USES_RULE',
      len(_g['detector_rules']) == len(_gr)
      and len(_g['method_rule']) == len(_gr))
check('GR4 named query 29 loads the rules read-only at runtime',
      (ROOT / 'queries' / '29-detector-rules.cypher').exists()
      and 'USES_RULE' in (ROOT / 'queries' / '29-detector-rules.cypher').read_text())
check('GR5 captured pre-change baselines exist for regression proof',
      (ROOT / 'research' / 'graph-rules-baseline.json').exists()
      and len(json.loads((ROOT / 'research' / 'graph-rules-baseline.json').read_text())) == 4)

# --- v0.10 slop-voice copy contract ---
# Public copy talks about slop the way people do. The retired audit vocabulary
# belongs in the internal contract and the limits table, not in prose.
_pc = (ROOT / 'site' / 'src' / 'index.html').read_text()
_pc = re.sub(r'<(?:pre|code)\b.*?</(?:pre|code)>', ' ', _pc, flags=re.S | re.I).lower()
_bj = json.loads((ROOT / 'brand' / 'brand.json').read_text())
_shares = list((ROOT / 'brag-output').glob('share-copy.txt')) + \
          list((ROOT / 'brag-output-full').glob('*/share-copy.txt'))
_comps = sorted((ROOT / 'brag-output-full').glob('*/composition/index.html'))
_voice = ('filler', 'the slop', 'generic', 'soulless', 'unslop',
          'cut the slop', 'final cut', 'ai tells', 'slop it')
_retired = ('evidence', 'abstain', 'null / untested', 'verified fact')
check('SLOP1 public prose uses slop vernacular, not the audit posture',
      any(v in _pc for v in _voice)
      and all(w not in _pc for w in _retired))
check('SLOP2 tagline and all 8 share copies use the same voice',
      any(v in _bj['tagline'].lower() for v in ('cut the slop', 'slop', 'filler', 'unslop'))
      and len(_shares) == 8
      and all(any(v in s.read_text().lower() for v in _voice)
              and not any(w in s.read_text().lower() for w in _retired)
              for s in _shares))
check('SLOP3 all 7 video compositions carry the same voice',
      len(_comps) == 7
      and all(any(v in p.read_text().lower() for v in _voice) for p in _comps))
_pb = (ROOT / 'site' / 'src' / 'index.html').read_text()
_pw = re.sub(r'<(?:pre|code)\b.*?</(?:pre|code)>', ' ', _pb, flags=re.S | re.I)
_pw = re.sub(r'<[^>]+>', ' ', _pw).split()
check('SLOP4 public prose stays short (<=480 words)', len(_pw) <= 480,
      f'{len(_pw)} words')
_lede = re.search(r'<p class="lede">(.*?)</p>', _pb, re.S)
check('SLOP5 the lede says what the tool does',
      bool(_lede) and 'anti-slop' in _lede.group(1).lower()
      and any(v in _lede.group(1).lower() for v in
              ('flags', 'points', 'marks', 'catches')),
      'lede must name the tool and its function')
check('SLOP6 no paste verb on any public surface',
      not re.search(r'\bpaste\b', _pc)
      and all(not re.search(r'\bpaste\b', s.read_text().lower()) for s in _shares)
      and all(not re.search(r'\bpaste\b', p.read_text().lower()) for p in _comps))
check('SLOP7 public copy places the check in the writing loop',
      any(v in _pc for v in ('file you', 'you are writing', "you're writing",
                             "you're editing", 'agent command', 'skill',
                             'command contract')))

failed = [c for c in checks if not c['pass']]
(ROOT / 'verification.json').write_text(json.dumps({'checks': checks, 'failed': len(failed)}, indent=2))
print(json.dumps({'total': len(checks), 'passed': len(checks) - len(failed), 'failed': failed}, indent=2))
sys.exit(1 if failed else 0)
