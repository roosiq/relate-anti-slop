#!/usr/bin/env python3
"""Structural parsing PROTOTYPE — demonstration only, not a detector.

Implements four grammar/structure-derived recipes from pattern-registry.json on
real text. It is a regex approximation of coordination/POS structure, NOT a POS
tagger and NOT a validated detector. No accuracy claim is made.

Run: python3 parsing_probe.py
"""
from __future__ import annotations
import re
from pathlib import Path

SITE = Path('/tmp/site_now.txt')
EXAMPLE = 'Industry experts argue our platform leverages a robust framework, boosting productivity by 300%.'
CONTROL = 'The check reads one paragraph and names the exact words it flags.'
FIGURES = [
    'Boosts productivity by 300%.',
    'Improves throughput by 40%.',
    'Our platform boosts productivity by 300%.',
    'We improve throughput by 40% with our new engine.',
    'The update reduces latency by 25% across all regions.',
    'Industry experts argue our platform leverages a robust framework, boosting productivity by 300%.',
    'Customers see a 3x lift in output after onboarding.',
    'A 60% gain in throughput was recorded in the benchmark.',
]


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]


def neg_parallelism(s):
    """L04 — coordination under negation: not X, but Y."""
    return bool(re.search(r'\bnot\b[^.!?,]{1,90},\s*\bbut\b', s, re.I)
               or re.search(r'\bnot\s+(?:just|only)\b[^.!?]{1,90}\bbut\b', s, re.I))


def rule_of_three(s):
    """L07 — three coordinated constituents in one clause."""
    return bool(re.search(r'\b[^,.;!?]{2,40},\s*[^,.;!?]{2,40},\s*(?:and|or)\s+[^,.;!?]{2,40}', s))


def trailing_participle(s):
    """W06 — sentence-final -ing clause with no finite verb inside it."""
    for m in re.finditer(r',\s+([a-z]+ing\b[^.!?]*)[.!?]?$', s, re.I):
        clause = m.group(1)
        if not re.search(r'\b(?:is|are|was|were|has|have|had|will|can|should|that|which)\b', clause, re.I):
            return True
    return False


def vague_authority(s):
    """W08 — indefinite plural authority subject + reporting verb."""
    return bool(re.search(r'\b(?:experts?|observers?|critics?|industry\s+reports?|sources?|'
                         r'publications?|analysts?|commentators?|reports?)\b[^.!?]{0,30}?'
                         r'\b(?:argue|claim|say|suggest|report|believe|note|cite|contend|assert)\b',
                         s, re.I))


def numeral_percent_anywhere(s):
    """A01 grammar-derived replacement: a %/x numeral anywhere in the clause,
    not only after a sentence-initial claim verb."""
    return bool(re.search(r'\b\d+(?:\.\d+)?\s*%|\b\d+x\b|\bby\s+\d+(?:\.\d+)?x\b', s, re.I))


def run(label, text):
    print(f'--- {label} ---')
    ss = sentences(text)
    counts = {k: 0 for k in ['L04_neg_parallelism', 'L07_rule_of_three',
                             'W06_trailing_participle', 'W08_vague_authority',
                             'A01_numeral_percent']}
    shown = 0
    for s in ss:
        hits = {
            'L04_neg_parallelism': neg_parallelism(s),
            'L07_rule_of_three': rule_of_three(s),
            'W06_trailing_participle': trailing_participle(s),
            'W08_vague_authority': vague_authority(s),
            'A01_numeral_percent': numeral_percent_anywhere(s),
        }
        for k, v in hits.items():
            counts[k] += int(v)
        if any(hits.values()) and shown < 8:
            print('  ', ','.join(k for k, v in hits.items() if v), '|', s[:150])
            shown += 1
    print('  sentences:', len(ss), '| hits:', counts)
    print()
    return counts


print('STRUCTURAL PARSING PROTOTYPE — demonstration only, not a POS tagger or validated detector')
print()
site = SITE.read_text(encoding='utf-8') if SITE.exists() else ''
if site:
    run('LIVE SITE PROSE (self-audit)', site)
run('WORKED EXAMPLE', EXAMPLE)
run('CLEAN CONTROL', CONTROL)
print('--- A01: numeral+% anywhere vs the current sentence-initial-verb rule ---')
n = sum(numeral_percent_anywhere(s) for s in FIGURES)
print(f'  structural detector: {n}/{len(FIGURES)} flagged')
print('  current published lane (measured 2026-12-04): 3/8 flagged')
print()
print('NOTE: these are structural regex approximations. A production version must')
print('derive from POS tags / dependency structure per deterministic-text-extraction,')
print('be pinned to one tokenizer, and be validated on held-out human-resolved data.')
print('Accuracy remains null / untested. No implementation was added to the app.')
