#!/usr/bin/env python3
"""RED suite: make the public submission match what the gallery audit rewarded.

Evidence: the 188-entry gallery scoring run (2026-12-04) found Documentation
was the field's weakest criterion (7.2/15); the top entries shared
copy-pasteable setup, README-template answers, judge testing instructions,
explicit ablations, current repo status and honest disclosures. Our own
README/handoff docs lacked exactly those.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return (ROOT / rel).read_text()


def section(text, heading, next_prefix='## '):
    i = text.find(heading)
    if i < 0:
        return ''
    j = text.find(next_prefix, i + len(heading))
    return text[i:j if j > 0 else len(text)]


class SubmissionReadiness(unittest.TestCase):

    def test_quick_start_precedes_prerequisites(self):
        r = read('README.md')
        self.assertIn('## Quick start', r, 'no quick start section (RED)')
        self.assertLess(r.find('## Quick start'), r.find('## Prerequisites'),
                        'quick start must come before prerequisites (RED)')

    def test_official_installer_in_readme(self):
        r = read('README.md')
        self.assertIn('curl -sSfL https://relatedb.ai/install.sh | bash', r,
                      'official signature-checked installer missing (RED)')
        self.assertIn('relate --version', r)
        self.assertIn('relate skill install', r, 'agent skill install missing (RED)')

    def test_setup_and_run_and_where_data_lives_headings(self):
        r = read('README.md')
        self.assertIn('## Setup and run', r, 'Devpost template heading missing (RED)')
        self.assertIn('## Where the data lives', r, 'Devpost template heading missing (RED)')

    def test_setup_section_answers_the_four_template_questions(self):
        s = section(read('README.md'), '## Setup and run')
        self.assertTrue(s, 'no Setup and run section (RED)')
        for marker in ('**Mode:**', '**Why this mode:**',
                       '**What the graph models:**', '**Where the data lives:**'):
            self.assertIn(marker, s, f'{marker} missing from Setup and run (RED)')

    def test_quick_start_commands_are_pasteable(self):
        s = section(read('README.md'), '## Quick start')
        for cmd in ('python3 build.py', 'python3 run.py',
                    'python3 diagnose.py --mode published --file'):
            self.assertIn(cmd, s, f'{cmd} missing from quick start (RED)')

    def test_public_repo_status_is_current(self):
        r = read('README.md')
        self.assertIn('https://github.com/roosiq/relate-anti-slop', r,
                      'published repo URL missing (RED)')
        self.assertNotIn('no public GitHub repository', r,
                         'stale no-repo claim (RED)')
        self.assertNotIn('no `relate` topic tag', r,
                         'stale no-topic-tag claim (RED)')

    def test_no_stale_query_counts(self):
        r = read('README.md')
        self.assertNotIn('29 named queries', r, 'stale 29-query count (RED)')
        self.assertIn('32 named queries', r, 'current 32-query count missing (RED)')
        for f in ('SUBMISSION.md', 'HACKATHON.md'):
            self.assertNotIn('29 named queries', read(f), f'stale count in {f} (RED)')

    def test_agents_md_carries_the_official_block(self):
        p = ROOT / 'AGENTS.md'
        self.assertTrue(p.exists(), 'AGENTS.md missing (RED)')
        t = p.read_text()
        for marker in ('relate skill install', 'relate agent-context',
                       '--mode envelope', '--read-only', '--database ./anti-slop.rl'):
            self.assertIn(marker, t, f'{marker} missing from AGENTS.md (RED)')

    def test_judge_verification_and_ablation_section(self):
        r = read('README.md')
        self.assertIn('## Verify it yourself', r, 'judge testing section missing (RED)')
        self.assertIn('ablation', r.lower(), 'no ablation documented (RED)')
        self.assertIn('relate clone', r, 'no clone command for judges (RED)')
        self.assertIn('test_graph_resident_rules.py', r,
                      'ablation proof not named (RED)')

    def test_load_bearing_claim_is_reconciled(self):
        s = section(read('README.md'), '## How it uses Relate')
        self.assertTrue(s, 'no How it uses Relate section (RED)')
        self.assertIn('The graph is load-bearing', s)
        self.assertIn('queryable catalogue', s,
                      'load-bearing claim not reconciled with the value audit (RED)')
        self.assertIn('DetectorRule', s)

    def test_unslo_paths_are_portable(self):
        t = read('UNSLOP.md')
        host_path = str(Path.home() / 'relate-anti-slop')
        self.assertNotIn(host_path, t,
                         'host-specific path in the portable contract (RED)')

    def test_submission_checklist_is_current(self):
        t = read('SUBMISSION.md')
        self.assertIn('https://github.com/roosiq/relate-anti-slop', t,
                      'published repo not recorded (RED)')
        self.assertNotIn('NOT DONE** — all work is local', t,
                         'stale NOT DONE public-repo row (RED)')
        self.assertIn('Devpost submission | **NOT DONE**', t,
                      'Devpost gate must stay honestly open (RED)')

    def test_hackathon_gaps_are_current(self):
        t = read('HACKATHON.md')
        self.assertNotIn('No public GitHub repo, no `relate` topic tag', t,
                         'stale no-repo gap (RED)')
        self.assertIn('No live Copilot / Claude Code / MCP runtime integration', t,
                      'the real open gap must stay (RED)')

    def test_demo_transcript_annotates_historical_counts(self):
        t = read('DEMO.md')
        self.assertIn('816 nodes', t,
                      'captured 782-node count not annotated with current state (RED)')

    def test_readme_names_all_five_judging_criteria(self):
        r = read('README.md')
        for name in ('Relate and connected context', 'Functionality and completeness',
                     'Usefulness', 'Documentation and reproducibility', 'Creativity'):
            self.assertIn(name, r, f'{name} not named in README (RED)')

    def test_spec_record_exists(self):
        self.assertTrue((ROOT / 'specs/changes/gallery-audit-improvements/proposal.md').exists(),
                        'no spec record for this change (RED)')


if __name__ == '__main__':
    unittest.main(verbosity=2)
