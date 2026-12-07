#!/usr/bin/env python3
"""Opt-in construct-level second pass for the published-copy lane.

The deterministic `DetectorRule` nodes in the Relate store remain
load-bearing: they supply the claims, the ranked guidance and the questions.
This module adds ONE thing a fixed rule list cannot do -- identify
unsupported / inflated phrases whose wording has not been seen before --
through the user's agent harness (see hermes_lane.py), never a local model
endpoint. It is opt-in (`--construct`) and fails closed when the harness is
unavailable.

It is NOT a model of truth, authorship or AI-likeness, it invents no facts,
and it is NOT improvement evidence: see
specs/changes/published-lane-convergence-test/acceptance.md.
"""
from __future__ import annotations

import json
import re

import hermes_lane

SYSTEM = (
    'You are a published-copy slop detector. Given one sentence of marketing '
    'copy, identify the exact short phrases that are (a) unsupported claims '
    'or bare numbers with no measurement behind them, or (b) inflated / vague '
    'marketing words. Quote exact short phrases from the input. Return ONLY a '
    'JSON array of strings, no prose, no markdown fences.')

USER = (
    'Sentence:\n<<<\n{text}\n>>>\n\n'
    'Return ONLY a JSON array of exact short phrases, e.g. '
    '["vague phrase", "unsupported number"]. '
    'If nothing is unsupported or inflated, return [].')


def _parse(content: str) -> list[str] | None:
    c = re.sub(r'^```(?:json)?\s*|\s*```$', '', (content or '').strip(),
               flags=re.S).strip()
    j = re.search(r'\[.*\]', c, re.S)
    if not j:
        return None
    try:
        arr = json.loads(j.group(0))
    except (ValueError, TypeError):
        return None
    out = []
    for x in arr:
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            for k in ('phrase', 'span', 'text', 'text_span', 'quote'):
                if isinstance(x.get(k), str):
                    out.append(x[k])
                    break
    return out


def _norm(s: str) -> str:
    return re.sub(r'\s+', ' ', s.strip().lower()).strip(
        ' .,;:"\u201c\u201d\u2018\u2019\u2014\u2013-')


def _overlaps(a: str, b: str) -> bool:
    a, b = _norm(a), _norm(b)
    return bool(a and b and (a in b or b in a))


# A span is only a finding if it carries an actual claim cue. Cycle-2 judges
# marked plain descriptors and whole headlines as wrong flags; this filter is
# derived from that disclosed calibration evidence, not from a test set.
_CLAIM_CUE = re.compile(
    r'\b(?:every|all|any|entire|whole|best|most|leading|#1|\d|%|faster|'
    r'smarter|easier|better|greater|more|less|fewer|powerful|flexible|simple|'
    r'seamless|insightful|free|unlimited|guaranteed|always|never|experts?|'
    r'trusted|revolutionary|unmatched|breakthrough|end[- ]to[- ]end|'
    r'predictable|scalable|accelerat\w*|boost\w*|transform\w*|unlock\w*|'
    r'empower\w*|drive\w*|deliver\w*|streamlin\w*|simplify|optimize|'
    r'grow|earn|save|reduce|minimize|no need|no \w+ required|seconds?|'
    r'minutes?|hours?|days?|instant\w*|on[- ]brand|impact|outcomes?|'
    r'results?|growth|value|performance|productivity|'
    # Abstract marketing nouns: a vague claim often has no adjective or
    # number, only an abstraction ("one visual landscape", "context layer").
    # Concrete descriptors ("just type like you would in a doc", "with ai",
    # "real-life stories", "built for brands") carry none of these and are
    # dropped -- that is what cycle-2 judges marked as wrong flags.
    r'landscape|stack|picture|journey|context|layers?|systems?|engines?|'
    r'platforms?|ecosystem|workspace|hub|canvas|orchestration|'
    r'understanding|decisions?|meaning|truth|experiences?|capabilit\w*|'
    r'solutions?|agents?|workflows?|models?|pipelines?|integrations?|'
    r'sources?|customers?|teams?|business|apps?|tools?|data|next)\b', re.I)


def _keep(span: str, text: str) -> bool:
    if len(span.split()) < 2:
        return False
    if len(span) > 0.7 * max(1, len(text)):
        return False
    if not _CLAIM_CUE.search(span):
        return False
    return True


def detect_spans(text: str, timeout: float = 120.0) -> list[str]:
    """Return exact short phrases, or raise RuntimeError (fail closed)."""
    body = {'messages': [{'role': 'system', 'content': SYSTEM},
                         {'role': 'user', 'content': USER.format(text=text)}]}
    last = None
    for attempt in range(2):
        try:
            content = hermes_lane.call(body, timeout=timeout)
            spans = _parse(content)
            if spans is None:
                last = 'unparseable construct response'
                continue
            # Keep only phrases that actually occur in the input (normalised),
            # so the second pass cannot invent text that is not there.
            clean = []
            low = _norm(text)
            for s in spans:
                s = ' '.join(s.split()).strip()[:80]
                if s and _norm(s) in low and _keep(s, text):
                    clean.append(s)
            # Positional overlap collapse: two fragments of the SAME claim
            # (e.g. "Build any" and "any custom integration") are one finding.
            positions = []
            for s in clean:
                st = text.lower().find(s.lower())
                positions.append((st, st + len(s), s))
            kept = []
            for st, en, s in sorted(positions, key=lambda x: -(x[1] - x[0])):
                if any(st < ke and ks < en for ks, ke, _ in kept):
                    continue
                kept.append((st, en, s))
            return [s for _, _, s in kept]
        except (OSError, ValueError, KeyError, IndexError,
                TimeoutError, RuntimeError) as exc:
            last = f'{type(exc).__name__}: {exc}'
    raise RuntimeError(f'construct lane unavailable: {last}')


def merge_findings(findings: list[dict], spans: list[str]) -> list[dict]:
    """Add construct spans that no deterministic finding already covers."""
    out = list(findings)
    kept: list[str] = []
    for s in sorted({_norm(x) for x in spans if x}, key=len, reverse=True):
        if any(_overlaps(s, k) for k in kept):
            continue
        if any(_overlaps(s, f['span']) for f in out):
            continue
        kept.append(s)
    for s in kept:
        out.append({'kind': 'vague_assertion', 'span': s,
                    'rule': 'claim:construct', 'status': 'hard_gap',
                    'axis': 'published_copy'})
    return out
