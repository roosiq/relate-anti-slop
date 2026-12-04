#!/usr/bin/env python3
"""RED gate: all 15 LPG schema audit findings are remediated."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / 'anti-slop.rl'


def query(cypher):
    p = subprocess.run(['relate', '-d', str(BUNDLE), '--json', '--max-rows', '10000', '-c', cypher],
                       input=None, text=True, capture_output=True, cwd=str(ROOT), timeout=60)
    if p.returncode != 0:
        raise RuntimeError((p.stderr.strip() or p.stdout.strip())[:300])
    return [r for l in p.stdout.splitlines() if l.strip().startswith('{')
            for r in json.loads(l).get('data', [])]


def one(cypher):
    r = query(cypher)
    return r[0] if r else {}


class SchemaRemediation(unittest.TestCase):

    def test_R1_constraints_and_indexes_declared(self):
        c = query('SHOW CONSTRAINTS')
        self.assertTrue(c, 'no uniqueness constraints declared')
        i = query('SHOW INDEXES')
        props = {p for r in i for p in (r.get('properties') or [])}
        self.assertTrue({'id', 'uid'} & set(props), f'no id/uid index: {props}')

    def test_R2_uid_is_globally_unique(self):
        r = one('MATCH (n) WHERE n.uid IS NULL RETURN count(n) AS n')
        self.assertEqual(r.get('n'), 0, 'a node has no uid')
        r = one('MATCH (n) RETURN count(n) AS total, count(DISTINCT n.uid) AS uniq')
        self.assertEqual(r['total'], r['uniq'], 'duplicate uid values')

    def test_R3_no_cross_label_id_collisions(self):
        rows = query('MATCH (n) RETURN n.id AS id, labels(n)[0] AS lbl')
        seen = {}
        for r in rows:
            seen.setdefault(r['id'], set()).add(r['lbl'])
        self.assertEqual({k: sorted(v) for k, v in seen.items() if len(v) > 1}, {},
                         'id values still collide across labels')

    def test_R4_method_schema_is_homogeneous(self):
        rows = query('MATCH (m:Method) RETURN keys(m) AS k, count(*) AS n')
        self.assertEqual(len({tuple(sorted(r['k'])) for r in rows}), 1,
                         'Method still has heterogeneous property sets')
        r = one('MATCH (m:Method) WHERE m.graph_sourced IS NULL RETURN count(m) AS n')
        self.assertEqual(r.get('n'), 0, 'graph_sourced not declared on every Method')
        self.assertEqual(one('MATCH (m:Method) RETURN count(m) AS n')['n'], 22)

    def test_R5_relationship_types_have_one_domain_range(self):
        rows = query('MATCH (a)-[r]->(b) RETURN type(r) AS t, labels(a)[0] AS s, '
                     'labels(b)[0] AS e, count(*) AS n')
        pairs = {}
        for r in rows:
            pairs.setdefault(r['t'], set()).add((r['s'], r['e']))
        for t in ('ABSTAINS_ON', 'DOCUMENTED_IN', 'HAS_FINDING', 'USES_METHOD', 'ON_CONSTRUCT'):
            self.assertLessEqual(len(pairs.get(t, set())), 1, f'{t} still overloaded: {pairs.get(t)}')

    def test_R6_no_reciprocal_evidences_edges(self):
        self.assertEqual(one('MATCH ()-[r:EVIDENCES]->() RETURN count(r) AS n').get('n', 0), 0)

    def test_R7_fk_properties_are_declared_derived(self):
        schema = (ROOT / 'SCHEMA.md').read_text()
        self.assertIn('derived', schema.lower(), 'FK properties not documented as derived')
        self.assertTrue((ROOT / 'queries' / '31-identity-integrity.cypher').is_file())

    def test_R8_source_provenance_persisted(self):
        r = one('MATCH (s:Source) WHERE s.accessed IS NULL OR s.ledger_id IS NULL '
                'RETURN count(s) AS n')
        self.assertEqual(r.get('n'), 0, 'Source provenance still dropped')
        r = one('MATCH (d:Document) WHERE d.build_id IS NULL RETURN count(d) AS n')
        self.assertEqual(r.get('n'), 0, 'Document has no build_id')

    def test_R9_abstention_gate_is_label_agnostic(self):
        q = (ROOT / 'queries' / '26-abstention-integrity.cypher').read_text()
        self.assertIn('MATCH (n)', q, 'query 26 still scoped to AuditFinding')
        rows = query(q)
        self.assertEqual(len(rows), 3, f'expected 3 abstaining nodes, got {len(rows)}')
        self.assertTrue(all(r.get('abstains') is True and r.get('value') is None for r in rows))

    def test_R10_no_literal_derived_query_ids(self):
        import re
        self.assertEqual(re.findall(r'\bQ\d{2}\b', (ROOT / 'sor.py').read_text()), [],
                         'sor.py still hardcodes derived Q ids')

    def test_R11_axis_ontology_exists(self):
        self.assertEqual(one('MATCH (a:Axis) RETURN count(a) AS n').get('n'), 7)
        r = one('MATCH (:Pattern)-[:ON_AXIS]->(a:Axis) RETURN count(*) AS n')
        self.assertEqual(r.get('n'), 28)
        r = one('MATCH (:Axis)-[:MAPS_TO]->(:Construct) RETURN count(*) AS n')
        self.assertEqual(r.get('n'), 3)

    def test_R12_manifest_matches_method_label(self):
        m = json.loads((ROOT / 'manifest.json').read_text())['nodes']
        self.assertEqual(m.get('methods'), 22, 'manifest still splits gap_methods')
        self.assertNotIn('gap_methods', m)

    def test_R13_executable_semantics_split(self):
        r = one('MATCH (m:Method) WHERE m.executed_lane IS NULL '
                'OR m.graph_resident_rules IS NULL RETURN count(m) AS n')
        self.assertEqual(r.get('n'), 0)

    def test_R14_query_row_count_versioned(self):
        r = one('MATCH (q:Query) WHERE q.build_id IS NULL RETURN count(q) AS n')
        self.assertEqual(r.get('n'), 0)

    def test_R15_addresses_role_separated(self):
        r = one('MATCH ()-[r:ADDRESSES]->() WHERE r.role IS NULL RETURN count(r) AS n')
        self.assertEqual(r.get('n'), 0)

    def test_R16_precedent_revision_is_typed(self):
        rows = query('MATCH (p:Precedent) RETURN p.revision AS rev')
        self.assertTrue(all(isinstance(r['rev'], int) for r in rows),
                        'Precedent.revision still a string')

    def test_R17_schema_document_and_integrity_query(self):
        self.assertTrue((ROOT / 'SCHEMA.md').is_file())
        self.assertTrue((ROOT / 'queries' / '32-schema-integrity.cypher').is_file())


if __name__ == '__main__':
    unittest.main(verbosity=2)
