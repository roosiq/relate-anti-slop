#!/usr/bin/env python3
"""RED: W06 trailing-participle cues must not be mislabeled benefit inflation.

Measured on 257 published research notes: 213 spurious `inflation` findings,
each a legitimate technical participial clause. W06's own registry entry names
the false-positive risk ("Legitimate participial clauses describing a real
consequence") and the graph records DR056 as a partial-fidelity derivation that
"lost the POS/grammar requirement; a noun ending in -ing fires the rule".
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diagnose  # noqa: E402

# Real sentences taken from the published research wikis, plus the W06 probe.
PARTICIPLE_CASES = [
    ('TREC distinguishes the statement of information need (the topic) from the data '
     'structure given to the system (the query), framing the query as an encoding of the need.',
     'research trailing analysis'),
    ('In TREC, participants submit ranked runs that NIST pools and judges, feeding '
     'assessments back into the collection.', 'procedural consequence'),
    ('Cosine similarity compares length-normalized vectors, discounting absolute '
     'document length.', 'legitimate consequence clause'),
    ('Next: 02 · Relevance, ranking and the retrieval problem.', 'noun ending in -ing'),
    ('The census recorded 56,998 inhabitants, creating a lively community within '
     'its borders.', 'W06 probe sentence'),
]


def kinds(text):
    return {f['kind'] for f in diagnose.claim_audit(text)}


class W06Withdrawal(unittest.TestCase):

    def test_real_participle_clauses_are_not_inflation(self):
        for sentence, why in PARTICIPLE_CASES:
            with self.subTest(why=why):
                self.assertNotIn('inflation', kinds(sentence),
                                 f'{why} still flagged as benefit inflation (RED)')

    def test_no_inflation_finding_starts_with_an_ing_word(self):
        text = '\n'.join(s for s, _ in PARTICIPLE_CASES)
        bad = [f['span'] for f in diagnose.claim_audit(text)
               if f['kind'] == 'inflation' and f['span'].lower().split()[0].endswith('ing')]
        self.assertEqual(bad, [], f'participle spans still emitted: {bad[:5]} (RED)')

    def test_genuine_inflation_words_are_still_flagged(self):
        k = kinds('Our platform will leverage seamless AI to transform your workflow.')
        self.assertIn('inflation', k, 'real inflation words lost (RED)')

    def test_A01_figure_rule_still_fires(self):
        self.assertIn('unsupported', kinds('It improves productivity by 300%.'),
                      'A01 structural figure rule regressed (RED)')

    def test_W08_vague_authority_still_fires(self):
        self.assertIn('vague_assertion',
                      kinds('Industry experts argue the approach improves retention.'),
                      'W08 vague authority regressed (RED)')

    def test_withdrawal_is_recorded_in_the_graph(self):
        p = subprocess.run(
            ['relate', '-d', str(ROOT / 'anti-slop.rl'), '--json', 'query'],
            input="MATCH (d:Detector {id:'DET02'}) RETURN d.implementation AS impl, "
                  "d.graph_sourced AS gs, d.note AS note",
            text=True, capture_output=True, cwd=str(ROOT), timeout=60)
        rows = [r for l in p.stdout.splitlines() if l.strip().startswith('{')
                for r in json.loads(l).get('data', [])]
        self.assertEqual(len(rows), 1, f'DET02 missing: {rows}')
        self.assertEqual(rows[0]['impl'], 'withdrawn', 'withdrawal not recorded (RED)')
        self.assertFalse(rows[0]['gs'], 'detector still marked graph-sourced (RED)')
        self.assertIn('W06', rows[0]['note'], 'reason not recorded (RED)')

    def test_spec_record_exists(self):
        self.assertTrue(
            (ROOT / 'specs/changes/withdraw-w06-participle-rule/acceptance.md').is_file(),
            'no durable decision record (RED)')


if __name__ == '__main__':
    unittest.main(verbosity=2)
