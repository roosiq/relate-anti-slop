#!/usr/bin/env python3
"""Opt-in LLM second pass for the published-copy lane (--llm).

The deterministic DetectorRule nodes in the Relate store stay load-bearing:
they supply the ranked fixes and the abstentions. This pass adds ONE thing a
fixed rule list cannot do - name exact short phrases that a skeptical reader
would question even when their wording has never been seen before, and attach
ONE claim-specific question to each. It is allowed to be NON-deterministic.

Safety boundary (kept even though determinism is not required):
  * every emitted phrase must be an exact substring of the input (no invented text)
  * whole-sentence spans are refused
  * overlapping/duplicate spans collapse by position
  * it fails closed - an unreachable or unparseable endpoint raises, never
    silently falls back to a fake result
  * it invents no facts; the output is questions, not answers

Configuration: none required. The pass runs through the user's agent
harness (see hermes_lane.py), which owns the model, provider and credentials.
Optional per-lane overrides: ANTISLOP_HERMES_BIN / _MODEL / _PROVIDER /
_TIMEOUT. No local model endpoint, no API key, no hardcoded paths.

This is NOT a model of truth, authorship, AI-likeness or value created. No
numeric accuracy claim is made; accuracy and value remain ABSTAIN.
"""
from __future__ import annotations

import json
import os
import re

import hermes_lane

SYSTEM = (
    'You are an editor that finds slop in published marketing copy. Given one '
    'piece of copy, list EVERY exact short phrase that a skeptical reader '
    'would question:\n'
    '- claims with no evidence behind them (numbers, user counts, '
    'percentages, superlatives like "lowest", "best", "leading")\n'
    '- inflated, vague or hype words and phrases (idioms, "powered by AI", '
    '"level up", "impossible to ignore", "maximum value")\n'
    '- promises of benefit with no measurement or referent\n'
    'For EACH phrase write ONE short, specific question asking for the '
    'missing evidence, measurement, baseline or referent. Do NOT give a '
    'generic "what does this mean" question.\n'
    'Factual, hedged or measured prose has NO such phrases: return [].\n'
    'Return ONLY a JSON array of objects {"phrase": "...", "question": "..."}. '
    'Phrases must be exact substrings of the input, 1-8 words, never the '
    'whole sentence.')

CANNED_QUESTION = 'What does this actually mean, in plain words?'


def _norm(s: str) -> str:
    return re.sub(r'\s+', ' ', (s or '').strip().lower()).strip(
        ' .,;:"\u201c\u201d\u2018\u2019\u2014\u2013-')


def parse_response(content: str) -> list[dict]:
    """Parse a raw LLM response into [{'span', 'question'}]."""
    c = re.sub(r'^```(?:json)?\s*|\s*```$', '', (content or '').strip(),
               flags=re.S).strip()
    j = re.search(r'\[.*\]', c, re.S)
    if not j:
        return []
    try:
        arr = json.loads(j.group(0))
    except (ValueError, TypeError):
        return []
    out = []
    for x in arr:
        if isinstance(x, str):
            out.append({'span': x, 'question': ''})
        elif isinstance(x, dict):
            span = None
            for k in ('phrase', 'span', 'text', 'quote'):
                if isinstance(x.get(k), str):
                    span = x[k]
                    break
            if span is None:
                continue
            q = ''
            for k in ('question', 'q', 'ask'):
                if isinstance(x.get(k), str):
                    q = x[k]
                    break
            out.append({'span': span, 'question': q})
    return out


def _fallback_question(span: str) -> str:
    """Shape-based question when the model omitted or genericised one."""
    s = span.lower()
    if re.search(r'\d|%', s):
        return 'What backs this number?'
    if re.search(r'\b(?:best|leading|lowest|highest|most|only|#1|faster|'
                 r'better|more|unmatched|world.class)\b', s) or s.endswith('est'):
        return 'Measured against what?'
    if re.search(r'\b(?:every|all|any|entire|whole|always|never|nothing)\b', s):
        return 'Which specific cases does this cover?'
    return 'What specific evidence supports this phrase?'


def validate_spans(text: str, items: list[dict]) -> list[dict]:
    """Keep only exact, non-duplicate, non-whole-sentence, well-asked spans."""
    low = _norm(text)
    out = []
    for it in items:
        span = ' '.join((it.get('span') or '').split()).strip()[:90]
        if not span:
            continue
        ns = _norm(span)
        if ns not in low:                       # no invented text
            continue
        if len(ns) > 0.7 * max(1, len(low)):    # not the whole sentence
            continue
        # A bare figure/symbol is not itself a claim. The deterministic lane
        # already owns bare-figure detection; refusing a numeral-only span here
        # removes the "6,250" / "10,000" class of over-flag without a phrase
        # list. Phrases that carry words ("17 million users", "up to 50%")
        # are unaffected.
        if not any(ch.isalpha() for ch in span):
            continue
        q = ' '.join((it.get('question') or '').split()).strip()
        if not q.endswith('?') or q == CANNED_QUESTION:
            q = _fallback_question(span)
        st = text.lower().find(span.lower())
        out.append({'span': span, 'question': q, '_pos': st if st >= 0 else 0})
    kept = []
    for it in sorted(out, key=lambda x: -(len(x['span']))):
        st, en = it['_pos'], it['_pos'] + len(it['span'])
        if any(st < k['_pos'] + len(k['span']) and k['_pos'] < en
               for k in kept):
            continue
        kept.append(it)
    return [{'span': k['span'], 'question': k['question']} for k in kept]


VERIFY_SYSTEM = (
    'You are a strict editor reviewing candidate "slop" flags in marketing '
    'copy. For each candidate phrase decide whether a skeptical reader would '
    'genuinely question it as an unsupported claim, an inflated/vague/hype '
    'word, or a benefit promise with no measurement.\n'
    'DROP a candidate when it is: a heading, title, section label or version '
    'number ("Avatar 6"); a bare numeral or bare number fragment ("7 more", '
    '"10,000"); a plain functional description of what the product does '
    '("create, share, and run", "put them on your site"); a plain connector '
    'or comparison fragment ("than guest checkout"); a single ordinary word '
    'with no claim behind it.\n'
    'KEEP a candidate when a reader would reasonably ask for evidence, a '
    'metric, a baseline, a referent or a scope. For each kept phrase write '
    'ONE short, specific question asking for that missing thing. Never use a '
    'generic "what does this mean" question.\n'
    'Return ONLY a JSON array of objects '
    '{"phrase": "...", "keep": true, "question": "..."} for the KEPT '
    'phrases. Omit dropped phrases entirely.')


def _verify_body(text: str, items: list[dict]) -> dict:
    listed = '\n'.join(
        f'{i + 1}. {it["span"]!r} (question: {it["question"]!r})'
        for i, it in enumerate(items))
    return {'messages': [{'role': 'system', 'content': VERIFY_SYSTEM},
                         {'role': 'user',
                          'content': ('Copy:\n<<<\n' + text + '\n>>>\n\n'
                                      'Candidate flags:\n' + listed)}],
            'max_tokens': 800, 'temperature': 0}


def verify_spans(text: str, items: list[dict], respond=None,
                 timeout: float = 120.0, attempts: int = 2) -> list[dict]:
    """Second LLM pass: drop plain descriptors, keep genuine claims.

    Injectable `respond` for tests. Fails closed on an unreachable or
    unparseable endpoint. Emits [{'span', 'question'}] only for kept phrases
    that are still exact substrings of the input.
    """
    if not items:
        return []
    body = _verify_body(text, items)
    last = None
    for _ in range(max(1, attempts)):
        try:
            content = respond(body) if respond else _call_endpoint(body, timeout)
            parsed = parse_response(content)
            allowed = {_norm(it['span']): it for it in items}
            out = []
            for p in parsed:
                key = _norm(p['span'])
                if key not in allowed:          # cannot invent new spans
                    continue
                q = ' '.join((p.get('question') or '').split()).strip()
                if not q.endswith('?') or q == CANNED_QUESTION:
                    q = allowed[key]['question']
                out.append({'span': allowed[key]['span'], 'question': q})
            return validate_spans(text, out)
        except (OSError, ValueError, KeyError, IndexError,
                TimeoutError, RuntimeError) as exc:
            last = f'{type(exc).__name__}: {exc}'
    raise RuntimeError(f'LLM verification failed closed: {last}')


def _is_headline_fragment(text: str) -> bool:
    """The reframe retry is scoped to short headline/title fragments only.

    A full measured sentence (semicolon, sentence-ending period, or a long
    clause chain) is prose the general proposal pass is responsible for;
    reframing it is what produced false flags on hedged, measured clean text.
    """
    if re.search(r'[.;!?]', text):
        return False
    return len(text.split()) <= 20


REFRAME_SYSTEM = (
    'You are an editor looking specifically for claims hidden in short '
    'headlines, titles and fragments of marketing copy. A fragment can still '
    'make a claim a skeptical reader would question: a growth or revenue '
    'figure with no cohort or time window, a superlative with no comparison '
    'set, a promise of benefit with no measurement, or an inflated/vague '
    'phrase.\n'
    'List EVERY exact short phrase from the input that makes such a claim, '
    'including exact substrings of a headline. If the copy is a plain '
    'functional instruction, a factual record, or a terse list with no claim, '
    'return [].\n'
    'For EACH phrase write ONE short question asking for the missing cohort, '
    'measurement, baseline, referent or scope. Never a generic "what does '
    'this mean" question.\n'
    'Return ONLY a JSON array of objects {"phrase": "...", "question": "..."}. '
    'Phrases must be exact substrings of the input, 1-8 words.')


def _reframe_body(text: str) -> dict:
    return {'messages': [{'role': 'system', 'content': REFRAME_SYSTEM},
                         {'role': 'user',
                          'content': 'Copy:\n<<<\n' + text + '\n>>>'}],
            'max_tokens': 700, 'temperature': 0}


def _call_endpoint(body: dict, timeout: float) -> str:
    """Transport through the user's agent harness, never a local model."""
    return hermes_lane.call(body, timeout=timeout)


def detect(text: str, respond=None, timeout: float = 120.0,
           attempts: int = 2) -> list[dict]:
    """Return validated LLM findings, or raise RuntimeError (fail closed).

    `respond` is injectable for tests: a callable taking the request body and
    returning the raw content string. Without it the configured endpoint is
    used. Non-determinism of the model is explicitly permitted.
    """
    body = {'messages': [{'role': 'system', 'content': SYSTEM},
                         {'role': 'user',
                          'content': 'Copy:\n<<<\n' + text + '\n>>>'}],
            'max_tokens': 700, 'temperature': 0}
    last = None
    for _ in range(max(1, attempts)):
        try:
            content = respond(body) if respond else _call_endpoint(body, timeout)
            parsed = parse_response(content)
            if not parsed and not re.search(r'\[\s*\]', content or ''):
                last = 'unparseable LLM response'
                continue
            proposed = validate_spans(text, parsed)
            if not proposed:
                # ONE reframed retry, scoped to short headline/title fragments
                # the general proposal pass returned [] for. It must NOT fire
                # on full measured prose, where it produced false flags.
                # Same exact-substring and fail-closed boundaries apply.
                if not _is_headline_fragment(text):
                    return []
                rbody = _reframe_body(text)
                rcontent = (respond(rbody) if respond
                            else _call_endpoint(rbody, timeout))
                reframed = parse_response(rcontent)
                return validate_spans(text, reframed)
            # Second pass: drop plain descriptors / titles / bare numerals,
            # refine questions. Same fail-closed boundary applies.
            verify = (lambda b: respond(b)) if respond else None
            return verify_spans(text, proposed, respond=verify)
        except (OSError, ValueError, KeyError, IndexError,
                TimeoutError, RuntimeError) as exc:
            last = f'{type(exc).__name__}: {exc}'
    raise RuntimeError(f'LLM lane failed closed: {last}')


def _overlaps(a: str, b: str) -> bool:
    a, b = _norm(a), _norm(b)
    return bool(a and b and (a in b or b in a))


def merge_findings(findings: list[dict], llm_items: list[dict]) -> list[dict]:
    """Append only new shapes; deterministic findings keep their position."""
    out = list(findings)
    kept: list[str] = []
    for it in llm_items:
        s = _norm(it.get('span') or '')
        if not s or any(_overlaps(s, k) for k in kept):
            continue
        if any(_overlaps(s, f['span']) for f in out):
            continue
        kept.append(s)
        out.append({'kind': 'vague_assertion', 'span': it['span'],
                    'rule': 'claim:llm', 'question': it['question'],
                    'status': 'hard_gap', 'axis': 'published_copy'})
    return out
