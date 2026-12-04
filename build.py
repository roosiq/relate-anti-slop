#!/usr/bin/env python3
"""Build the anti-slop method knowledge graph in a persistent Relate store.

The graph is the product: methods, constructs, evidence sources, limits,
abstentions and the findings of the executed deterministic lanes are all
first-class nodes, joined by relationships that Cypher queries traverse.

Every CREATE statement is self-contained (MATCH binds its own variables):
Relate does not carry statement-local variables across `;` separators.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
READER_BURDEN = ROOT / 'vendor'
sys.path.insert(0, str(READER_BURDEN))
import pipeline as rb  # noqa: E402  (the executed lane)
import sor  # noqa: E402  (v0.5 system-of-record layer)

RELATE = os.environ.get('RELATE_BIN', 'relate')

# Explicit manifest partition. Edge families are everything else, so adding a
# family no longer requires editing two fragile comprehensions.
NODE_KEYS = {
    'constructs', 'limits', 'assumptions', 'out_of_scope', 'methods', 'sources',
    'streams', 'wiki_pages', 'examples', 'findings', 'guidance_rules',
    'published_pages', 'claim_findings',
    'documents', 'queries', 'audits', 'audit_findings', 'runs',
    'run_findings', 'run_answers', 'revisions', 'improvement_checks',
    'patterns', 'precedents', 'detectors', 'deployments', 'detector_rules',
    'axes',
}


FAMILY_LABEL = {
    'constructs': 'Construct', 'limits': 'Limit', 'assumptions': 'Assumption',
    'out_of_scope': 'OutOfScope', 'methods': 'Method', 'sources': 'Source',
    'streams': 'ResearchStream', 'wiki_pages': 'WikiPage', 'examples': 'Example',
    'findings': 'Finding', 'guidance_rules': 'GuidanceRule',
    'published_pages': 'PublishedPage', 'claim_findings': 'ClaimFinding',
    'documents': 'Document', 'queries': 'Query', 'audits': 'Audit',
    'audit_findings': 'AuditFinding', 'runs': 'Run', 'run_findings': 'RunFinding',
    'run_answers': 'RunAnswer', 'revisions': 'Revision',
    'improvement_checks': 'ImprovementCheck', 'patterns': 'Pattern',
    'precedents': 'Precedent', 'detectors': 'Detector',
    'deployments': 'Deployment', 'detector_rules': 'DetectorRule',
    'axes': 'Axis',
}

DDL = '\n'.join(
    [f"CREATE CONSTRAINT uniq_{l.lower()}_uid IF NOT EXISTS FOR (n:{l}) REQUIRE n.uid IS UNIQUE;"
     for l in sorted(set(FAMILY_LABEL.values()))] +
    [f"CREATE INDEX idx_{l.lower()}_id IF NOT EXISTS FOR (n:{l}) ON (n.id);"
     for l in sorted(set(FAMILY_LABEL.values()))])

BUILD_CYPHER = DDL + "\n" + """UNWIND $g.constructs AS r CREATE (:Construct {uid:r.uid, id:r.id, name:r.name, question:r.question});
UNWIND $g.limits AS r CREATE (:Limit {uid:r.uid, id:r.id, text:r.text});
UNWIND $g.assumptions AS r CREATE (:Assumption {uid:r.uid, id:r.id, text:r.text});
UNWIND $g.out_of_scope AS r CREATE (:OutOfScope {uid:r.uid, id:r.id, name:r.name, reason:r.reason});
UNWIND $g.methods AS r CREATE (:Method {uid:r.uid, id:r.id, name:r.name, family:r.family, stage:r.stage, mechanism:r.mechanism, executable:r.executable, graph_sourced:r.graph_sourced, status:r.status, abstains:r.abstains, basis_status:r.basis_status, human_adjudication:r.human_adjudication, required_basis:r.required_basis, executed_lane:r.executed_lane, graph_resident_rules:r.graph_resident_rules});
UNWIND $g.sources AS r CREATE (:Source {uid:r.uid, id:r.id, url:r.url, source_class:r.source_class, provenance:r.provenance, domain:r.domain, accessed:r.accessed, ledger_id:r.ledger_id});
UNWIND $g.streams AS r CREATE (:ResearchStream {uid:r.uid, id:r.id, name:r.name, status:r.status});
UNWIND $g.wiki_pages AS r CREATE (:WikiPage {uid:r.uid, id:r.id, file:r.file, title:r.title});
UNWIND $g.examples AS r CREATE (:Example {uid:r.uid, id:r.id, axis:r.axis, category:r.category, verbatim:r.verbatim, source:r.source});
UNWIND $g.findings AS r CREATE (:Finding {uid:r.uid, id:r.id, doc:r.doc, sid:r.sid, kind:r.kind, span:r.span, rule:r.rule, axis:r.axis, status:r.status});
UNWIND $g.method_measures AS r MATCH (m:Method {id:r.mid}), (c:Construct {id:r.cid}) CREATE (m)-[:MEASURES {claim_strength:r.claim_strength}]->(c);
UNWIND $g.method_marketed AS r MATCH (m:Method {id:r.mid}), (c:Construct {id:r.cid}) CREATE (m)-[:MARKETED_AS]->(c);
UNWIND $g.method_limits AS r MATCH (m:Method {id:r.mid}), (l:Limit {id:r.lid}) CREATE (m)-[:LIMITED_BY]->(l);
UNWIND $g.method_requires AS r MATCH (m:Method {id:r.mid}), (a:Assumption {id:r.aid}) CREATE (m)-[:REQUIRES]->(a);
UNWIND $g.method_abstains AS r MATCH (m:Method {id:r.mid}), (o:OutOfScope {id:r.oid}) CREATE (m)-[:ABSTAINS_ON]->(o);
UNWIND $g.method_evidence AS r MATCH (m:Method {id:r.mid}), (s:Source {id:r.sid}) CREATE (m)-[:EVIDENCED_BY]->(s);
UNWIND $g.method_wiki AS r MATCH (m:Method {id:r.mid}), (w:WikiPage {id:r.wid}) CREATE (m)-[:DOCUMENTED_IN]->(w);
UNWIND $g.source_stream AS r MATCH (s:Source {id:r.sid}), (st:ResearchStream {id:r.tid}) CREATE (s)-[:REPORTED_BY]->(st);
UNWIND $g.example_finding AS r MATCH (e:Example {id:r.eid}), (f:Finding {id:r.fid}) CREATE (e)-[:HAS_FINDING]->(f);
UNWIND $g.finding_method AS r MATCH (f:Finding {id:r.fid}), (m:Method {id:r.mid}) CREATE (f)-[:PRODUCED_BY]->(m);
UNWIND $g.finding_construct AS r MATCH (f:Finding {id:r.fid}), (c:Construct {id:r.cid}) CREATE (f)-[:ON_CONSTRUCT {status:r.status}]->(c);
UNWIND $g.example_abstain AS r MATCH (e:Example {id:r.eid}), (o:OutOfScope {id:r.oid}) CREATE (e)-[:DECLARES_ABSTENTION]->(o);
UNWIND $g.construct_abstains AS r MATCH (c:Construct {id:r.cid}), (o:OutOfScope {id:r.oid}) CREATE (c)-[:CONSTRUCT_ABSTAINS_ON]->(o);
UNWIND $g.construct_part_of AS r MATCH (a:Construct {id:r.aid}), (b:Construct {id:r.bid}) CREATE (a)-[:PART_OF {note:r.note}]->(b);
UNWIND $g.guidance_rules AS r CREATE (:GuidanceRule {uid:r.uid, id:r.id, kind:r.kind, axis:r.axis, rank:r.rank, fix:r.fix, why:r.why, good_answer:r.good_answer});
UNWIND $g.method_guidance AS r MATCH (m:Method {id:r.mid}), (gr:GuidanceRule {id:r.gid}) CREATE (m)-[:USES_GUIDANCE]->(gr);
UNWIND $g.guidance_construct AS r MATCH (gr:GuidanceRule {id:r.gid}), (c:Construct {id:r.cid}) CREATE (gr)-[:APPLIES_TO]->(c);
UNWIND $g.published_pages AS r CREATE (:PublishedPage {uid:r.uid, id:r.id, slug:r.slug, path:r.path, sha256:r.sha256, chars:r.chars, n_claims:r.n_claims});
UNWIND $g.claim_findings AS r CREATE (:ClaimFinding {uid:r.uid, id:r.id, page:r.page, kind:r.kind, span:r.span, rule:r.rule, axis:r.axis});
UNWIND $g.published_page_finding AS r MATCH (p:PublishedPage {id:r.pid}), (f:ClaimFinding {id:r.fid}) CREATE (p)-[:HAS_CLAIM_FINDING]->(f);
UNWIND $g.claim_finding_construct AS r MATCH (f:ClaimFinding {id:r.fid}), (c:Construct {id:r.cid}) CREATE (f)-[:CLAIM_ON_CONSTRUCT {status:'measured'}]->(c);
UNWIND $g.published_page_method AS r MATCH (p:PublishedPage {id:r.pid}), (m:Method {id:r.mid}) CREATE (p)-[:EVALUATED_BY]->(m);

UNWIND $g.documents AS r CREATE (:Document {uid:r.uid, id:r.id, path:r.path, kind:r.kind, sha256:r.sha256, chars:r.chars, build_id:r.build_id});
UNWIND $g.queries AS r CREATE (:Query {uid:r.uid, id:r.id, stem:r.stem, row_count:r.row_count, cypher_sha256:r.cypher_sha256, build_id:r.build_id});
UNWIND $g.audits AS r CREATE (:Audit {uid:r.uid, id:r.id, kind:r.kind, result:r.result, verdict:r.verdict, adjudicator:r.adjudicator});
UNWIND $g.audit_findings AS r CREATE (:AuditFinding {uid:r.uid, id:r.id, audit:r.audit, metric:r.metric, value:r.value, status:r.status, note:r.note, abstains:r.abstains});
UNWIND $g.runs AS r CREATE (:Run {uid:r.uid, id:r.id, scenario:r.scenario, draft_sha256:r.draft_sha256, n_findings:r.n_findings});
UNWIND $g.run_findings AS r CREATE (:RunFinding {uid:r.uid, id:r.id, run:r.run, kind:r.kind, span:r.span, rule:r.rule, status:r.status});
UNWIND $g.run_answers AS r CREATE (:RunAnswer {uid:r.uid, id:r.id, run:r.run, kind:r.kind, accepted:r.accepted, answer_sha256:r.answer_sha256});
UNWIND $g.revisions AS r CREATE (:Revision {uid:r.uid, id:r.id, run:r.run, text_sha256:r.text_sha256, substitutions:r.substitutions, faithful:r.faithful});
UNWIND $g.improvement_checks AS r CREATE (:ImprovementCheck {uid:r.uid, id:r.id, run:r.run, before:r.before, after:r.after, net:r.net, verified:r.verified, faithful:r.faithful});
UNWIND $g.audit_finding AS r MATCH (a:Audit {id:r.aid}), (f:AuditFinding {id:r.fid}) CREATE (a)-[:HAS_AUDIT_FINDING]->(f);
UNWIND $g.audit_abstains AS r MATCH (a:Audit {id:r.aid}), (c:Construct {id:r.cid}) CREATE (a)-[:AUDIT_ABSTAINS_FOR]->(c);
UNWIND $g.audit_document AS r MATCH (a:Audit {id:r.aid}), (d:Document {id:r.did}) CREATE (a)-[:AUDIT_DOCUMENTED_IN]->(d);
UNWIND $g.query_construct AS r MATCH (q:Query {id:r.qid}), (c:Construct {id:r.cid}) CREATE (q)-[:INTERROGATES]->(c);
UNWIND $g.query_method AS r MATCH (q:Query {id:r.qid}), (m:Method {id:r.mid}) CREATE (q)-[:USES_METHOD]->(m);
UNWIND $g.run_finding AS r MATCH (r0:Run {id:r.rid}), (f:RunFinding {id:r.fid}) CREATE (r0)-[:HAS_RUN_FINDING]->(f);
UNWIND $g.finding_guidance AS r MATCH (f:RunFinding {id:r.fid}), (gr:GuidanceRule {id:r.gid}) CREATE (f)-[:APPLIES_GUIDANCE]->(gr);
UNWIND $g.run_answer AS r MATCH (r0:Run {id:r.rid}), (a:RunAnswer {id:r.aid}) CREATE (r0)-[:ANSWERED_WITH]->(a);
UNWIND $g.answer_fills AS r MATCH (a:RunAnswer {id:r.aid}), (f:RunFinding {id:r.fid}) CREATE (a)-[:FILLS]->(f);
UNWIND $g.run_revision AS r MATCH (r0:Run {id:r.rid}), (v:Revision {id:r.vid}) CREATE (r0)-[:REVISED_AS]->(v);
UNWIND $g.revision_check AS r MATCH (v:Revision {id:r.vid}), (c:ImprovementCheck {id:r.cid}) CREATE (v)-[:CHECKED_BY]->(c);
UNWIND $g.run_document AS r MATCH (r0:Run {id:r.rid}), (d:Document {id:r.did}) CREATE (r0)-[:RECORDED_IN]->(d);
UNWIND $g.run_method AS r MATCH (r0:Run {id:r.rid}), (m:Method {id:r.mid}) CREATE (r0)-[:EXECUTED_WITH_METHOD]->(m);
UNWIND $g.patterns AS r CREATE (:Pattern {uid:r.uid, id:r.id, name:r.name, group:r.group, axis:r.axis, in_scope:r.in_scope, status:r.status, source:r.source, source_url:r.source_url, shortcut:r.shortcut, definition:r.definition, surface_signal:r.surface_signal, detection_recipe:r.detection_recipe, false_positive_risk:r.false_positive_risk, probe_sha256:r.probe_sha256, example_sha256:r.example_sha256, example_source:r.example_source});
UNWIND $g.precedents AS r CREATE (:Precedent {uid:r.uid, id:r.id, name:r.name, url:r.url, revision:r.revision, captured:r.captured, kind:r.kind, caveat:r.caveat});
UNWIND $g.detectors AS r CREATE (:Detector {uid:r.uid, id:r.id, name:r.name, kind:r.kind, implementation:r.implementation, graph_sourced:r.graph_sourced, fix_graph_sourced:r.fix_graph_sourced, source_file:r.source_file, function:r.function, measured_before:r.measured_before, measured_after:r.measured_after, note:r.note});
UNWIND $g.deployments AS r CREATE (:Deployment {uid:r.uid, id:r.id, url:r.url, version_id:r.version_id, platform:r.platform, deployed_at:r.deployed_at, draft_mode:r.draft_mode, is_hosted_service:r.is_hosted_service, label:r.label, name:r.name, name_status:r.name_status, name_decided_at:r.name_decided_at, public_repo:r.public_repo, custom_domain:r.custom_domain, devpost_submission:r.devpost_submission});
UNWIND $g.axes AS r CREATE (:Axis {uid:r.uid, id:r.id, name:r.name});
UNWIND $g.pattern_axis AS r MATCH (p:Pattern {id:r.pid}), (a:Axis {id:r.aid}) CREATE (p)-[:ON_AXIS]->(a);
UNWIND $g.pattern_precedent AS r MATCH (p:Pattern {id:r.pid}), (pr:Precedent {id:r.prid}) CREATE (p)-[:CITED_PRECEDENT]->(pr);
UNWIND $g.detector_method AS r MATCH (d:Detector {id:r.did}), (m:Method {id:r.mid}) CREATE (d)-[:IMPLEMENTS]->(m);
UNWIND $g.deployment_document AS r MATCH (dp:Deployment {id:r.dpid}), (d:Document {id:r.did}) CREATE (dp)-[:PUBLISHES]->(d);
UNWIND $g.detector_rules AS r CREATE (:DetectorRule {uid:r.uid, id:r.id, kind:r.kind, axis:r.axis, family:r.family, role:r.role, regex:r.regex, replacement:r.replacement, rank:r.rank, method_id:r.method_id, source:r.source});
UNWIND $g.method_rule AS r MATCH (m:Method {id:r.mid}), (dr:DetectorRule {id:r.rid}) CREATE (m)-[:USES_RULE]->(dr);
UNWIND $g.gap_method_rule AS r MATCH (m:Method {id:r.mid}), (d:DetectorRule {id:r.rid}) CREATE (m)-[:BINDS_RULE]->(d);
UNWIND $g.rule_derives AS r MATCH (d:DetectorRule {id:r.rid}), (p:Pattern {id:r.pid}) CREATE (d)-[:DERIVES_FROM {fidelity:r.fidelity, note:r.note}]->(p);
UNWIND $g.rule_guard AS r MATCH (d:DetectorRule {id:r.rid}), (p:Pattern {id:r.pid}) CREATE (d)-[:GUARDED_BY]->(p);
UNWIND $g.gap_method_pattern AS r MATCH (m:Method {id:r.mid}), (p:Pattern {id:r.pid}) CREATE (m)-[:ADDRESSES {status:r.status, decision:r.decision, role:r.role}]->(p);
UNWIND $g.gap_abstains AS r MATCH (m:Method {id:r.mid}), (o:OutOfScope {id:r.oid}) CREATE (m)-[:ABSTAINS_ON]->(o);
UNWIND $g.gap_requires AS r MATCH (m:Method {id:r.mid}), (a:Assumption {id:r.aid}) CREATE (m)-[:REQUIRES]->(a);
UNWIND $g.gap_limits AS r MATCH (m:Method {id:r.mid}), (l:Limit {id:r.lid}) CREATE (m)-[:LIMITED_BY]->(l);
UNWIND $g.gap_method_document AS r MATCH (m:Method {id:r.mid}), (d:Document {id:r.did}) CREATE (m)-[:DOCUMENTED_IN_DOC]->(d);
UNWIND $g.gap_query_method AS r MATCH (q:Query {id:r.qid}), (m:Method {id:r.mid}) CREATE (q)-[:USES_METHOD]->(m);
UNWIND $g.axis_construct AS r MATCH (a:Axis {id:r.aid}), (c:Construct {id:r.cid}) CREATE (a)-[:MAPS_TO]->(c);
"""


def relate(args, stdin=None, raw=False):
    p = subprocess.run([RELATE] + args, input=stdin, text=True,
                       capture_output=True, cwd=str(ROOT), timeout=180)
    if p.returncode != 0:
        raise RuntimeError(f"relate exit {p.returncode}: {p.stderr.strip()}\n{p.stdout[:600]}")
    objs = [json.loads(l.strip()) for l in p.stdout.splitlines() if l.strip().startswith('{')]
    return objs if raw else [o.get('data', []) for o in objs]


def collect():
    methods = json.loads((ROOT / 'methods.json').read_text())
    src = json.loads((ROOT / 'sources.json').read_text())
    fixtures = json.loads((READER_BURDEN / 'fixtures.json').read_text())

    g = {k: [] for k in [
        'constructs', 'limits', 'assumptions', 'out_of_scope', 'methods', 'sources',
        'streams', 'wiki_pages', 'examples', 'findings', 'method_measures',
        'method_marketed', 'method_limits', 'method_requires', 'method_abstains',
        'method_evidence', 'method_wiki', 'source_stream', 'example_finding',
        'finding_method', 'finding_construct', 'example_abstain',
        'construct_abstains', 'construct_part_of',
        'guidance_rules', 'method_guidance', 'guidance_construct',
        'published_pages', 'claim_findings', 'published_page_finding',
        'claim_finding_construct', 'published_page_method']}

    g['constructs'] = methods['constructs']
    g['limits'] = methods['limits']
    g['assumptions'] = methods['assumptions']
    g['out_of_scope'] = methods['out_of_scope']
    g['construct_abstains'] = methods.get('construct_abstains', [])
    g['construct_part_of'] = methods.get('construct_part_of', [])
    g['guidance_rules'] = methods['guidance_rules']
    g['method_guidance'] = methods['method_guidance']
    g['guidance_construct'] = methods['guidance_construct']
    for k in ('published_pages', 'claim_findings', 'published_page_finding',
              'claim_finding_construct', 'published_page_method'):
        g[k] = methods.get(k, [])

    for m in methods['methods']:
        g['methods'].append({k: m[k] for k in ('id', 'name', 'family', 'stage', 'mechanism', 'executable')})
        for cid in m['measures']:
            g['method_measures'].append({'mid': m['id'], 'cid': cid, 'claim_strength': m['claim_strength']})
        if m['marketed_as']:
            g['method_marketed'].append({'mid': m['id'], 'cid': m['marketed_as']})
        for lid in m['limits']:
            g['method_limits'].append({'mid': m['id'], 'lid': lid})
        for aid in m['requires']:
            g['method_requires'].append({'mid': m['id'], 'aid': aid})
        for oid in m['abstains']:
            g['method_abstains'].append({'mid': m['id'], 'oid': oid})
        for sid in m['source_ids']:
            g['method_evidence'].append({'mid': m['id'], 'sid': f'S{sid:03d}'})
        page_id = 'WP' + m['wiki'].split('-')[0]
        g['method_wiki'].append({'mid': m['id'], 'wid': page_id})

    # Sources: first-pass parent-verified, second-pass stream sources, and any
    # remaining weaker leads. Provenance is explicit on every Source node.
    for s in src['parent_verified']:
        g['sources'].append(s)
    for s in src['second_pass_verified']:
        g['sources'].append(s)
    for s in src['child_leads']:
        g['sources'].append({'id': s['id'], 'url': s['url'], 'source_class': 'unclassified',
                             'provenance': s['provenance'], 'domain': re.sub(r'^https?://(www\.)?', '', s['url']).split('/')[0]})
    streams = sorted({x for s in src['second_pass_verified'] for x in s['stream'].split(',')} |
                     {s['stream'] for s in src['child_leads']})
    g['streams'] = [{'id': f'T{x}', 'name': f'Research stream {x}',
                     'status': 'second-pass findings; verification level recorded per Source'} for x in streams]
    for s in src['second_pass_verified']:
        for x in s['stream'].split(','):
            g['source_stream'].append({'sid': s['id'], 'tid': f'T{x}'})
    for s in src['child_leads']:
        g['source_stream'].append({'sid': s['id'], 'tid': f'T{s["stream"]}'})

    # Wiki pages (exact filenames only).
    wiki_names = json.loads((ROOT / 'vendor' / 'wiki-pages.json').read_text())['pages']
    for name in sorted(wiki_names):
        num = name.split('-')[0]
        stem = name[:-3] if name.endswith('.md') else name
        wid = 'WP' + (num if num.isdigit() else stem)
        g['wiki_pages'].append({'id': wid, 'file': name, 'title': stem})

    # Executed lane: the deterministic commitment-slot graph on the real examples.
    axis_to = {'burden': ('M13', 'C3'), 'slop': ('M14', 'C2')}
    for d in fixtures['documents']:
        did = d['id']
        g['examples'].append({'id': did, 'axis': d['axis'], 'category': d['category'],
                             'verbatim': bool(d['verbatim']), 'source': d.get('source', '')})
        a = rb.analyze(d)
        fills = {f['slot']: f for f in a['fills']}
        for s in a['slots']:
            f = fills.get(s['id'])
            if f and f['quality'] == 'vague':
                status = 'vague'
            elif f:
                status = 'filled'
            else:
                status = 'hard_gap'
            fid = s['id']
            mid, cid = axis_to[s['axis']]
            g['findings'].append({'id': fid, 'doc': did, 'sid': s['sid'], 'kind': s['kind'],
                                  'span': s['span'], 'rule': s['rule'], 'axis': s['axis'], 'status': status})
            g['example_finding'].append({'eid': did, 'fid': fid})
            g['finding_method'].append({'fid': fid, 'mid': mid})
            g['finding_construct'].append({'fid': fid, 'cid': cid, 'status': status})
        for ab in a['abstentions']:
            oid = {'factual_error': 'O1', 'unreviewed_process': 'O2',
                   'social_cost': 'O3', 'task_mismatch': 'O4'}.get(ab['category'])
            if oid:
                g['example_abstain'].append({'eid': did, 'oid': oid})

    # v0.5: the graph is also the system of record for the project's own
    # evidence and executed runs (hashes/numbers only, never raw text).
    g.update(sor.collect())

    # ---- v1.0 schema remediation: identity, homogeneity, provenance -----
    g['methods'].extend(g.pop('gap_methods', []))
    COMMON = {'executable': False, 'graph_sourced': None, 'status': '',
              'abstains': False, 'basis_status': '', 'human_adjudication': False,
              'required_basis': '', 'executed_lane': False,
              'graph_resident_rules': False}
    LANES = {'M13', 'M14', 'M16', 'M17', 'M18'}
    RULES = {'M17', 'M18'}
    for m in g['methods']:
        for k, v in COMMON.items():
            m.setdefault(k, v)
        if m['graph_sourced'] is None:
            m['graph_sourced'] = m['id'] in LANES
        m['executed_lane'] = m['id'] in LANES
        m['graph_resident_rules'] = m['id'] in RULES
    doc_digest = '\n'.join(f"{d['path']}:{d['sha256']}" for d in g['documents'])
    build_id = hashlib.sha256(doc_digest.encode('utf-8')).hexdigest()[:16]
    for d in g['documents']:
        d['build_id'] = build_id
    for q in g['queries']:
        q['build_id'] = build_id
    for s in g['sources']:
        s.setdefault('accessed', '')
        s.setdefault('ledger_id', 0)
    stem_to_qid = {q['stem']: q['id'] for q in g['queries']}
    for e in g['gap_query_method']:
        if 'stem' in e:
            e['qid'] = stem_to_qid[e['stem']]
            del e['stem']
    for fam, label in FAMILY_LABEL.items():
        for rec in g.get(fam, []):
            rec['uid'] = f'{label}:{rec["id"]}'
    seen = set()
    for fam, label in FAMILY_LABEL.items():
        for rec in g.get(fam, []):
            key = (label, rec['id'])
            if key in seen:
                raise RuntimeError(f'duplicate (label,id) in {fam}: {key}')
            seen.add(key)
    uids = [rec['uid'] for fam in FAMILY_LABEL for rec in g.get(fam, [])]
    if len(uids) != len(set(uids)):
        raise RuntimeError('duplicate uid values')

    # Canonical ordering: rebuilds must not depend on dict/file iteration order.
    for k in g:
        g[k].sort(key=lambda x: json.dumps(x, sort_keys=True))
    return g


def build(store: Path, gfile: Path, g: dict):
    # Rebuild must replace, not append: CREATE on an existing store would
    # duplicate every node and turn MATCH-based edge creation into a cross product.
    if store.exists():
        shutil.rmtree(store)
    gfile.write_text(json.dumps(g, sort_keys=True, separators=(',', ':')), encoding='utf-8')
    store.mkdir(parents=True, exist_ok=True)
    relate(['-d', str(store), '--fetch-params', f'g=file://{gfile}', '--json', 'query'], stdin=BUILD_CYPHER)


def info(store: Path):
    objs = relate(['info', '-d', str(store), '--json'], raw=True)
    return objs[0] if objs else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--store', default=str(ROOT / 'store'))
    ap.add_argument('--graph', default=str(ROOT / 'graph.json'))
    a = ap.parse_args()
    g = collect()
    store, gfile = Path(a.store).resolve(), Path(a.graph).resolve()
    store.parent.mkdir(parents=True, exist_ok=True)
    build(store, gfile, g)
    i = info(store)
    manifest = {
        'graph_version': json.loads((ROOT / 'methods.json').read_text())['version'],
        'relate_version': subprocess.run([RELATE, '--version'], capture_output=True, text=True).stdout.strip().splitlines()[0],
        'nodes': {k: len(g[k]) for k in sorted(NODE_KEYS & set(g))},
        'edges': {k: len(g[k]) for k in sorted(set(g) - NODE_KEYS)},
        'store_info': i,
        'executed_lanes': ['M13 burden slot extraction', 'M14 surface register proxy'],
        'declared_only_methods': [m['id'] for m in json.loads((ROOT/'methods.json').read_text())['methods'] if not m['executable']],
    }
    (store.parent / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True))
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
