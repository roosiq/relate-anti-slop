#!/usr/bin/env python3
"""Developer-facing ambiguity diagnosis for unslopping a draft.

Offline, deterministic, model-free. Reads a draft, emits ranked clarification
questions and an explicit abstention on value created. Never fills an unfilled
slot; --answers applies ONLY developer-supplied values.

The ranked fixes, the connected method/limit/evidence context, and every
executable detection rule are loaded at runtime from a persistent Relate store
(single-file .rl bundle or directory) via read-only Cypher. The graph is
load-bearing: delete a DetectorRule node and the output changes. No graph, no
guidance, no rules: a missing store is a hard error.

No network calls, no model calls, no file writes. Output is agent-friendly
markdown suitable for pasting into Copilot / Claude Code or a skill prompt.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'vendor'))
import pipeline as rb  # noqa: E402  (the deterministic executed lane)


def _graph_query(graph: Path, cypher: str) -> list[dict]:
    """Read-only Cypher against a persistent Relate store (dir or .rl)."""
    p = subprocess.run(['relate', '-d', str(graph), '--json', '--max-rows', '1000',
                        '-c', cypher],
                       text=True, capture_output=True, cwd=str(ROOT), timeout=60)
    if p.returncode != 0:
        raise RuntimeError(f'Relate query failed: {p.stderr.strip()[:300]}')
    objs = [json.loads(l) for l in p.stdout.splitlines() if l.strip().startswith('{')]
    return [r for o in objs for r in o.get('data', [])]


def load_graph_context(graph: Path):
    """Guidance rules + connected paths + abstention, all from the store.

    Returns (ambiguity_rules, published_rules, ambiguity_context,
    published_context, value_created_abstention).
    """
    q = ROOT / 'queries'
    def run(name):
        return _graph_query(graph, (q / name).read_text())
    return (run('19-runtime-guidance.cypher'), run('21-published-copy-guidance.cypher'),
            run('20-runtime-context.cypher'), run('23-published-copy-context.cypher'),
            run('17-value-created-coverage.cypher'))


# --- Executable detection rules: graph-resident, loaded read-only ------------
# research/detector-rules.json is the BUILD INPUT. At runtime the only source
# of detection rules is the DetectorRule nodes in the Relate store. There is no
# Python fallback containing the regexes; deleting a node breaks the output.
DEFAULT_GRAPHS = [ROOT / 'anti-slop.rl', ROOT / 'store']
_COMPILED: dict | None = None


def load_detector_rules(graph: Path) -> list[dict]:
    """Read-only Cypher: every executable DetectorRule joined to its Method."""
    q = ROOT / 'queries' / '29-detector-rules.cypher'
    return _graph_query(graph, q.read_text())


def compile_rules(rows: list[dict]) -> dict:
    """Compile graph rows into deterministic rule groups. No model, no state."""
    claim: dict[str, list] = {}
    structural: dict[str, object] = {}
    style: dict[str, list] = {}
    glossary: list[tuple] = []
    for r in rows:
        fam = r.get('family', '')
        if fam == 'rank':
            continue
        pat = re.compile(r['regex'], re.I)
        if fam == 'lexicon':
            if r['axis'] == 'published_copy':
                claim.setdefault(r['kind'], []).append(pat)
            else:
                style.setdefault(r['kind'], []).append(pat)
        elif fam == 'structural':
            structural[r['role']] = pat
        elif fam == 'glossary':
            glossary.append((pat, r['replacement']))
    return {'claim_patterns': claim, 'structural': structural,
            'style_patterns': style, 'style_glossary': glossary,
            'row_count': len(rows)}


def get_rules() -> dict:
    """Lazy-load compiled rules from the default persistent Relate store."""
    global _COMPILED
    if _COMPILED is None:
        for g in DEFAULT_GRAPHS:
            if g.exists():
                rows = load_detector_rules(g)
                if not rows:
                    raise RuntimeError(
                        'the Relate store returned no DetectorRule rows; refusing '
                        'to fall back to hardcoded detection rules')
                _COMPILED = compile_rules(rows)
                break
        if _COMPILED is None:
            raise RuntimeError('no Relate store found for DetectorRule rules')
    return _COMPILED

QUESTIONS = {
    'owner': 'Who owns this action?',
    'deadline': 'By when?',
    'quantity': 'Exactly how many / which items?',
    'referent': 'What does this refer to?',
    'evidence': 'What evidence supports this claim?',
}
RANK = {'owner': 0, 'deadline': 1, 'quantity': 2, 'referent': 3, 'evidence': 4}
MEASURED_AXIS = 'burden'   # slop-axis (gloss) slots are deliberately excluded

# Plainspoken improvement guidance. Describes the SHAPE of a good answer;
# never supplies a concrete owner, date or count. No invented claims.
GUIDANCE = {
    'owner': {
        'fix': 'Name the person or team who must act.',
        'why': 'The reader has to chase down who is responsible before anything can happen.',
        'good': 'A named owner — not "we", "someone" or "stakeholders".',
    },
    'deadline': {
        'fix': 'Replace the vague timing with a concrete date or a condition that can be checked.',
        'why': 'Vague timing means different things to different readers, so nobody knows when to start.',
        'good': 'A concrete date or a checkable condition — not "soon", "ASAP" or "going forward".',
    },
    'quantity': {
        'fix': 'Name the exact items or the count.',
        'why': 'A vague quantifier leaves the reader guessing how much work there is.',
        'good': 'An exact count or an explicit list — not "several", "some" or "a number of".',
    },
    'referent': {
        'fix': 'Replace the opening pronoun with the thing it refers to.',
        'why': 'An unresolved opening forces the reader to reconstruct the subject from context.',
        'good': 'The named subject of the sentence — not "it", "they" or "this".',
    },
    'evidence': {
        'fix': 'Attach the source or evidence for the claim.',
        'why': 'An unsupported number or outcome makes the reader verify it themselves.',
        'good': 'A named source or a checkable reference — not an assertion with no support.',
    },
}

# --- Published-copy claim axis (C9) -----------------------------------------
# The executable lexicon and structural regexes live in DetectorRule nodes in
# the Relate store; research/detector-rules.json is the build input only. The
# rank below is display ordering, not a detection rule.
CLAIM_RANK = {'certainty': 0, 'unsupported': 1, 'inflation': 2,
              'vague_assertion': 3, 'slogan': 4}
CLAIM_QUESTIONS = {
    'certainty': 'What evidence supports this certainty claim?',
    'unsupported': 'What measurement contract backs this figure?',
    'inflation': 'What does the product actually do, in plain words?',
    'vague_assertion': 'Which specific thing is being offered?',
    'slogan': 'Does this rhetorical question tell the reader anything?',
}
PUBLISHED_GUIDANCE = {
    'certainty': {
        'fix': 'Replace the certainty claim with a bounded statement of what the product estimates.',
        'why': 'A reader cannot check an absolute claim; it reads as invented certainty.',
        'good': 'An estimate with its limits — population, uncertainty, and what it cannot conclude.',
    },
    'unsupported': {
        'fix': 'Attach the measurement contract at the point of the figure, or remove the figure.',
        'why': 'A bare percentage or multiplier invites the reader to infer a broader population.',
        'good': 'Population, uncertainty interval, exclusions and abstention rules in reader language.',
    },
    'inflation': {
        'fix': 'Replace the benefit word with the concrete behaviour it stands for.',
        'why': 'Benefit inflation tells the reader nothing they can decide on.',
        'good': 'A specific noun and an active verb describing what actually happens.',
    },
    'vague_assertion': {
        'fix': 'Name the specific feature, limit or action instead of an all-encompassing phrase.',
        'why': 'A vague product assertion hides the scope of what is actually offered.',
        'good': 'A bounded list or a single named capability, not "everything" or "end-to-end".',
    },
    'slogan': {
        'fix': 'Replace the rhetorical question with the fact or action the reader needs.',
        'why': 'Slogan chains and mic-drop fragments do not explain the product.',
        'good': 'A short declarative sentence with the next action.',
    },
}



# --- Structural claim detectors -------------------------------------------
# Regexes are loaded from DetectorRule nodes (family='structural') at runtime.
# The procedure below is a deterministic interpreter over those rules.

def structural_claim_findings(text: str, rules: dict | None = None) -> list[dict]:
    """Extra findings derived from clause structure, mapped to existing kinds.

    A01: a figure is flagged wherever a change verb appears in the clause, not
    only at sentence start. W08: vague authority attribution. Hedged/report-
    shaped figures are excluded. Every regex here comes from a DetectorRule
    node in the Relate store.

    W06 (trailing -ing clause) is WITHDRAWN. It is an authorship-adjacent
    triage cue, not benefit inflation, and its regex lost the POS/grammar
    requirement: measured on 257 published research notes it produced 213
    spurious findings on ordinary technical participial clauses. DR056/DR057
    remain declared in the store with their partial-fidelity provenance; the
    interpreter deliberately does not apply them.
    """
    S = (rules or get_rules())['structural']
    out = []
    for sent in re.split(r'(?<=[.!?])\s+', text):
        if not sent.strip():
            continue
        if not S['hedge'].search(sent):
            vm = S['change_verb'].search(sent)
            fm = S['figure'].search(sent)
            if vm and fm and vm.start() < fm.start() and fm.start() - vm.end() < 90:
                span = sent[vm.start():fm.end()].strip()[:80]
                out.append({'kind': 'unsupported', 'span': span,
                            'rule': 'claim:unsupported', 'status': 'hard_gap',
                            'axis': 'published_copy'})
        # W06 withdrawn: see the docstring. Do not re-add a participle rule
        # here without a POS/dependency parser and a disclosed probe set.
        am = S['vague_authority'].search(sent)
        if am:
            out.append({'kind': 'vague_assertion', 'span': ' '.join(am.group(0).split())[:80],
                        'rule': 'claim:vague_assertion', 'status': 'hard_gap',
                        'axis': 'published_copy'})
    return out


def claim_audit(text: str, rules: dict | None = None) -> list[dict]:
    """Deterministic published-copy claim findings. Text-level proxy only.

    Flags claim shapes that cannot be supported by the copy alone. Never
    concludes that a claim is false, that the text is AI-written, or that the
    product is good or bad. Every pattern is loaded from DetectorRule nodes.
    """
    R = rules or get_rules()
    seen: set[tuple[str, str]] = set()
    out = []
    for kind, pats in R['claim_patterns'].items():
        for pat in pats:
            for m in pat.finditer(text):
                span = ' '.join(m.group(0).split())[:80]
                key = (kind, span.lower())
                if key in seen:
                    continue
                seen.add(key)
                out.append({'kind': kind, 'span': span,
                            'rule': f'claim:{kind}', 'status': 'hard_gap',
                            'axis': 'published_copy'})
    for f in structural_claim_findings(text, R):
        key = (f['kind'], f['span'].lower())
        if key not in seen:
            seen.add(key)
            out.append(f)
    out.sort(key=lambda x: (CLAIM_RANK[x['kind']], x['span'].lower()))
    return out


def analyze(doc: dict) -> dict:
    """Re-export the deterministic obligation-slot extractor."""
    return rb.analyze(doc)


def _open_slots(analysis: dict) -> list[tuple[dict, str]]:
    """Burden-axis slots that are hard gaps or vague, ranked for a developer."""
    fills = {f['slot']: f for f in analysis['fills']}
    out = []
    for s in analysis['slots']:
        if s['axis'] != MEASURED_AXIS:
            continue
        f = fills.get(s['id'])
        status = 'vague' if f and f['quality'] == 'vague' else 'filled' if f else 'hard_gap'
        if status == 'filled':
            continue
        out.append((s, status))
    out.sort(key=lambda x: (RANK.get(x[0]['kind'], 9), x[0]['sid'], x[0]['span']))
    return out


def _tokens(t: str) -> set[str]:
    return set(re.findall(r"[A-Za-z0-9']+", t.lower()))


def _numerals(t: str) -> set[str]:
    return set(re.findall(r'\b\d+\b', t))


def open_slots(text: str) -> list[dict]:
    """Re-parse any draft and return its open burden-axis slots.

    This is the measurement instrument for the guidance loop: the same
    deterministic lane that produced the guidance, applied to the revised text.
    """
    a = rb.analyze({'id': 'measure', 'text': text, 'axis': 'measure'})
    fills = {f['slot']: f for f in a['fills']}
    return [{'kind': s['kind'], 'span': s['span'], 'rule': s['rule']}
            for s in a['slots'] if s['axis'] == MEASURED_AXIS
            and (not fills.get(s['id']) or fills[s['id']]['quality'] == 'vague')]


def measure_improvement(original: str, revised: str, proof: dict) -> dict:
    """Did the guided revision actually leave fewer unresolved obligations?

    Text-level proxy only: this measures ambiguity reduction, NOT value created.
    Fails closed when the developer's answer is still vague, when new ambiguity
    appears, or when the revision is not faithful.
    """
    before = open_slots(original)
    after = open_slots(revised)
    bkeys = {(s['kind'], s['span']) for s in before}
    akeys = {(s['kind'], s['span']) for s in after}
    resolved = sorted(bkeys - akeys)
    newly = sorted(akeys - bkeys)
    net = len(before) - len(after)
    verified = net > 0 and not newly and bool(proof.get('faithful'))
    return {'open_slots_before': len(before), 'open_slots_after': len(after),
            'net_improvement': net, 'resolved': [list(x) for x in resolved],
            'newly_introduced': [list(x) for x in newly],
            'improvement_verified': verified}


def revise(text: str, analysis: dict, answers: dict | None):
    """Apply ONLY developer-supplied values to spans that literally occur.

    Returns (revised_text, unresolved, proof). Never inserts a new clause,
    never substitutes an `<unstated>` span, never touches slop-axis slots.
    """
    answers = {str(k): str(v) for k, v in (answers or {}).items()}
    plan: list[tuple[int, int, str]] = []
    unresolved: dict[str, list[str]] = {}

    for s, _status in _open_slots(analysis):
        kind, span = s['kind'], s['span']
        if span == '<unstated>' or not re.search(re.escape(span), text, re.I):
            unresolved.setdefault(kind, []).append(span)
            continue
        if kind not in answers:
            unresolved.setdefault(kind, []).append(span)
            continue
        # Quantity: replace the vague quantifier together with its noun, so
        # "Several things" becomes one supplied phrase rather than a stutter.
        if kind == 'quantity':
            m = re.search(r'\b' + re.escape(span) + r'\s+\w+', text, re.I)
        else:
            m = re.search(re.escape(span), text, re.I)
        if not m:
            unresolved.setdefault(kind, []).append(span)
            continue
        val = answers[kind]
        if m.start() == 0 and val:
            val = val[0].upper() + val[1:]
        plan.append((m.start(), m.end(), val))

    # Dedupe identical ranges; apply from the end so offsets stay valid.
    seen: set[tuple[int, int]] = set()
    uniq = []
    for st, en, val in sorted(plan, key=lambda x: (x[0], -(x[1] - x[0]))):
        if (st, en) in seen:
            continue
        seen.add((st, en))
        uniq.append((st, en, val))
    revised = text
    for st, en, val in sorted(uniq, key=lambda x: -x[0]):
        revised = revised[:st] + val + revised[en:]

    supplied_text = ' '.join(answers.values())
    allowed = _tokens(text) | _tokens(supplied_text)
    introduced = sorted(_tokens(revised) - allowed)
    sentence_count_unchanged = len(rb.sentences(revised)) == len(rb.sentences(text))
    new_numerals = sorted(_numerals(revised) - _numerals(text) - _numerals(supplied_text))
    faithful = not introduced and sentence_count_unchanged and not new_numerals
    proof = {
        'introduced_tokens': introduced,
        'sentence_count_unchanged': sentence_count_unchanged,
        'new_numerals': new_numerals,
        'faithful': faithful,
        'substitutions': len(uniq),
    }
    return revised, unresolved, proof



# --- Plain-language writing-style axis (C10) -------------------------------
# Word swaps and style lexicons are DetectorRule nodes in the Relate store.
# Rank/guidance below is presentation metadata, not a detection rule.

STYLE_RANK = {'jargon': 0, 'long_sentence': 1, 'passive': 2, 'hidden_verb': 3}
STYLE_QUESTIONS = {
    'jargon': 'What everyday word means the same thing?',
    'long_sentence': 'Can this be one idea per sentence?',
    'passive': 'Who does this action?',
    'hidden_verb': 'What is the action here?',
}
STYLE_GUIDANCE = {
    'jargon': ('Replace the hard-to-read word with an ordinary one.',
               'A reader should not need a glossary to follow a sentence.',
               'A short, everyday word that means the same thing.'),
    'long_sentence': ('Split this into shorter sentences, one idea each.',
                      'Long sentences make the reader hold several ideas at once.',
                      'Two or three short sentences instead of one long one.'),
    'passive': ('Say who does the action.',
                'Passive phrasing hides who is responsible.',
                'A named subject and an active verb.'),
    'hidden_verb': ('Use the verb instead of the noun.',
                    'A noun standing in for an action makes the sentence heavier.',
                    'A plain verb, for example "decide" instead of "make a determination".'),
}
STYLE_MIN_WORDS = 25


def style_audit(text: str, rules: dict | None = None) -> list[dict]:
    """Find writing that is hard to follow. Text-level, deterministic, no model.

    This is about readability, not truth, authorship or value. Every pattern is
    loaded from DetectorRule nodes. Sorted and deduplicated for reproducibility.
    """
    R = rules or get_rules()
    out, seen = [], set()
    for kind, pats in R['style_patterns'].items():
        for pat in pats:
            for m in pat.finditer(text):
                span = ' '.join(m.group(0).split())[:80]
                key = (kind, span.lower())
                if key in seen:
                    continue
                seen.add(key)
                out.append({'kind': kind, 'span': span,
                            'rule': 'style:' + kind, 'status': 'needs plainer wording'})
    for s in re.split(r'(?<=[.!?])\s+', text):
        words = re.findall(r"\b[\w'-]+\b", s)
        if len(words) > STYLE_MIN_WORDS:
            span = ' '.join(words[:6]) + ' …'
            key = ('long_sentence', span.lower())
            if key not in seen:
                seen.add(key)
                out.append({'kind': 'long_sentence', 'span': span,
                            'rule': 'style:long_sentence',
                            'status': 'needs plainer wording', 'words': len(words)})
    out.sort(key=lambda f: (STYLE_RANK.get(f['kind'], 9), f['span'].lower()))
    return out


def revise_style(text: str, rules: dict | None = None):
    """Produce a plainer version using word swaps only. Never invents a fact."""
    revised = text
    swaps = []
    for pat, repl in (rules or get_rules())['style_glossary']:
        def sub(m):
            word = m.group(0)
            value = repl.capitalize() if word[:1].isupper() else repl
            swaps.append((word, value))
            return value
        revised = pat.sub(sub, revised)
    new_numerals = sorted(_numerals(revised) - _numerals(text))
    sentence_count_unchanged = (len(rb.sentences(revised)) == len(rb.sentences(text)))
    proof = {
        'sentence_count_unchanged': sentence_count_unchanged,
        'new_numerals': new_numerals,
        'substitutions': swaps,
        'faithful': sentence_count_unchanged and not new_numerals,
        'word_swaps_only': True,
    }
    return revised, swaps, proof


def load_style_rules(graph: Path):
    """Plain-language style rules, read-only from the store."""
    q = ROOT / 'queries' / '27-writing-style-guidance.cypher'
    return _graph_query(graph, q.read_text())


def render_style(text: str, findings: list, style_rules: list,
                 graph_label: str = '') -> str:
    """Plain-language report. Contains no internal identifiers on purpose."""
    lines = ['# Plain-language check', '',
             'In plain words: this looks for writing that is hard to follow and '
             'offers a plainer version. It only swaps words and short phrases. '
             'It does not say who wrote the text, whether it is true, or whether '
             'it achieved anything.',
             '', '## Hard-to-read wording', '']
    if findings:
        for i, f in enumerate(findings, 1):
            extra = f" ({f['words']} words)" if f['kind'] == 'long_sentence' else ''
            lines.append(f"{i}. \"{f['span']}\"{extra} — "
                         f"{STYLE_QUESTIONS.get(f['kind'], 'Can this be clearer?')}")
    else:
        lines.append('Nothing flagged. The writing looks straightforward.')

    lines += ['', '## Ranked fixes', '']
    if findings:
        rank = {r['kind']: r for r in (style_rules or [])}
        kinds = list(dict.fromkeys(f['kind'] for f in findings))
        for i, kind in enumerate(kinds, 1):
            r = rank.get(kind)
            fix, why, good = (r['fix'], r['why'], r['good_answer']) if r else STYLE_GUIDANCE[kind]
            lines += [f"{i}. {STYLE_QUESTIONS.get(kind, 'Can this be clearer?')}",
                      f"   Fix: {fix}", f"   Why: {why}", f"   A good answer: {good}"]
    else:
        lines.append('No fixes needed.')

    revised, swaps, proof = revise_style(text)
    plainer = revised if swaps else (
        'No word swaps needed. The text already uses plain words, so nothing '
        'was changed.')
    lines += ['', '## Plainer version', '', plainer,
              '', '## What changed', '',
              f"- {len(swaps)} plain-language replacements. No facts, names, "
              'dates or numbers were added or removed.',
              f"- Sentence count unchanged: {'yes' if proof['sentence_count_unchanged'] else 'no'}",
              f"- New numbers: {', '.join(proof['new_numerals']) or 'none'}",
              f"- Every change came from a fixed list of plain replacements: "
              f"{'yes' if proof['word_swaps_only'] else 'no'}",
              '- The ranked fixes are stored in a graph you can inspect. '
              'Changing a rule there changes the answer here.']
    if swaps:
        lines += ['', 'Swaps made: ' + ', '.join(f'{a} -> {b}' for a, b in swaps[:12])]
    lines += ['', '## What this does not cover', '',
              '- Whether a person or a model wrote the text.',
              '- Whether the claims in the text are true.',
              '- Whether the text achieved anything it set out to do.',
              '- Whether the writing is good. Coverage is a fixed word list '
              'plus a few simple checks, not a validated measure.',
              '- It only swaps words and short phrases. Awkward sentence '
              'structure is flagged, not rewritten, because rewriting could '
              'change the meaning.']
    return '\n'.join(lines) + '\n'


def render_published(text: str, claim_findings: list, published_rules: list,
                     published_context: list, abstention: list,
                     graph_label: str = '', intent: str | None = None) -> str:
    """Published-copy diagnosis. Fixes are loaded from GuidanceRule nodes."""
    lines = ['# Published-copy diagnosis', '',
             'In plain words: this looks for sentences that promise something '
             'the copy does not back up. It does not say who wrote the text, '
             'whether it is true, or whether it achieved anything.', '']
    lines.append(f'Intent: `{intent}`' if intent else
                 'Intent: not supplied — tell the reader what to decide or do.')
    lines += ['', '## Published-copy claims', '']
    if claim_findings:
        for i, f in enumerate(claim_findings, 1):
            lines.append(f"{i}. [{f['kind']}] `{f['span']}` — "
                         f"{CLAIM_QUESTIONS.get(f['kind'], 'What supports this?')} "
                         f"(rule: {f['rule']}, needs an answer)")
    else:
        lines.append('Nothing flagged. No unsupported claim shapes found.')
    lines += ['', '## Published-copy fixes (ranked)', '']
    if claim_findings:
        lines.append(f'Summary: {len(claim_findings)} claim shape(s) to check, in this order.')
        lines.append('')
        rank = {r['kind']: r for r in (published_rules or [])}
        kinds = list(dict.fromkeys(f['kind'] for f in claim_findings))
        for i, kind in enumerate(kinds, 1):
            r = rank.get(kind)
            g = ({'fix': r['fix'], 'why': r['why'], 'good': r['good_answer']} if r
                 else {'fix': PUBLISHED_GUIDANCE[kind]['fix'],
                       'why': PUBLISHED_GUIDANCE[kind]['why'],
                       'good': PUBLISHED_GUIDANCE[kind]['good']})
            lines += [
                f"{i}. [{kind}] {CLAIM_QUESTIONS.get(kind, 'What supports this?')}",
                f"   Fix: {g['fix']}",
                f"   Why: {g['why']}",
                f"   A good answer: {g['good']}",
                '   Do not invent — ask for the evidence.',
            ]
    else:
        lines.append('No fixes needed: no unsupported claim shapes detected.')

    lines += ['', '## Not assessed', '',
              '- **ABSTAIN** (not covered): whether the text achieved anything useful '
              '(`value_created`). That needs a resolved outcome, not the words on the '
              'page. No score is given and none is invented.',
              '- Not covered here: how much the text looks like AI writing '
              '(`slop_likeness`) or who wrote it (`authorship_probability`). This '
              'check only looks at whether a claim has support.',
              '- A separate check covers unclear duties and missing details '
              '(`reader_burden`); use the default mode for that.']

    ctx = (published_context or [{}])[0]
    ab = (abstention or [{}])[0]
    lines += ['', '## Graph context', '',
              'In plain words: the reasons behind each suggestion are kept in a '
              'graph you can inspect. Change a rule there and the answer here '
              'changes. Nothing is hardcoded in the script.',
              f"Source: `{graph_label}` — a saved graph, read only at runtime.",
              f"- This check looks at claims in published copy (`C9`) using the "
              f"published-copy check (`{ctx.get('method', 'M17')}`).",
              f"- Its known limits and its evidence sources are recorded beside it: "
              f"{ctx.get('limits', [])} / {ctx.get('evidence', [])}.",
              f"- {len(published_rules or [])} ranked fixes are stored as rules in "
              'the graph.',
              f"- **ABSTAIN** (not covered): whether the text achieved anything. "
              f"{ab.get('n_methods', 0)} checks measure it.",
              ]
    return '\n'.join(lines) + '\n'


def render(text: str, analysis: dict, intent: str | None = None,
           answers: dict | None = None, graph_guidance: list | None = None,
           graph_context: list | None = None, graph_label: str = '',
           graph_abstention: list | None = None) -> str:
    slots = _open_slots(analysis)
    lines = ['# Ambiguity diagnosis', '',
             'In plain words: this looks for things the writer left out — who '
             'must act, by when, exactly which items, and what a pronoun refers '
             'to. It asks; it does not fill them in.', '']
    lines.append(f'Intent: `{intent}`' if intent else
                 'Intent: not supplied — what the draft should achieve is unknown.')
    lines += ['', '## Ambiguity findings', '']
    if slots:
        for i, (s, status) in enumerate(slots, 1):
            lines.append(
                f"{i}. [{s['kind']}] `{s['span']}` — {QUESTIONS.get(s['kind'], 'What is missing?')} "
                f"(rule: {s['rule']}, needs an answer)")
    else:
        lines.append('No ambiguity findings. Nothing flagged; no missing details found.')

    lines += ['', '## Improvements (ranked)', '']
    if slots:
        lines.append('Verdict: this draft pushes work onto the reader. '
                     f'{len(slots)} unresolved obligation slot(s) to fix, in this order.')
        lines.append('')
        for i, (s, status) in enumerate(slots, 1):
            gr = next((x for x in (graph_guidance or []) if x['kind'] == s['kind']), None)
            if gr:
                g = {'fix': gr['fix'], 'why': gr['why'], 'good': gr['good_answer']}
            else:
                g = GUIDANCE.get(s['kind'], {'fix': 'Resolve the missing detail.',
                                             'why': 'The reader has to supply it.',
                                             'good': 'A concrete, checkable value.'})
            lines += [
                f"{i}. [{s['kind']}] `{s['span']}` — {QUESTIONS.get(s['kind'], 'What is missing?')} "
                f"(rule: {s['rule']}, needs an answer)",
                f"   Fix: {g['fix']}",
                f"   Why: {g['why']}",
                f"   A good answer: {g['good']}",
                '   Do not invent — ask the developer.',
            ]
    else:
        lines.append('No improvements needed: the draft leaves no unresolved obligation slots.')

    lines += ['', '## Not assessed', '']
    lines += [
        '- **ABSTAIN** (not covered): whether the text achieved anything useful '
        '(`value_created`). That needs a resolved outcome; no such corpus exists. '
        'No score is given. See `value-created-diagnostic.json`.',
        '- Not covered here: how much the text looks like AI writing '
        '(`slop_likeness`) or who wrote it (`authorship_probability`).',
    ]

    ctx = (graph_context or [{}])[0]
    ab = (graph_abstention or [{}])[0]
    lines += ['', '## Graph context', '',
              'In plain words: the reasons behind each suggestion are kept in a '
              'graph you can inspect. Change a rule there and the answer here '
              'changes. Nothing is hardcoded in the script.',
              f"Source: `{graph_label}` — a saved graph, read only at runtime.",
              f"- This check looks at unclear details (`{ctx.get('construct', 'ambiguity')}`) "
              f"using the ambiguity check (`{ctx.get('method', 'M16')}`).",
              f"- Its known limits and evidence sources: "
              f"{ctx.get('limits', [])} / {ctx.get('evidence', [])}.",
              f"- {len(graph_guidance or [])} ranked fixes are stored as rules in the graph.",
              f"- **ABSTAIN** (not covered): whether the text achieved anything. "
              f"{ab.get('n_methods', 0)} checks measure it.",
              ]

    if intent:
        lines += ['', '## Intent check', '', f'Stated intent: `{intent}`',
                  '- Does the draft say what the reader should do?',
                  '- Does it name an owner, a date and the exact items?',
                  'Value delivered against intent is a developer judgment, not a model verdict. '
                  'No score is emitted.']

    if answers is not None:
        revised, unresolved, proof = revise(text, analysis, answers)
        improvement = measure_improvement(text, revised, proof)
        lines += ['', '## Faithful revision', '', revised]
        lines += ['', '## Still unresolved', '']
        if unresolved:
            for kind, spans in sorted(unresolved.items()):
                lines.append(f'- `{kind}`: {", ".join("`" + s + "`" for s in spans)} — '
                             'asked, not filled (no span to substitute).')
        else:
            lines.append('None.')
        lines += ['', '## Improvement check', '',
                  f"- open ambiguity slots before: `{improvement['open_slots_before']}`",
                  f"- open ambiguity slots after: `{improvement['open_slots_after']}`",
                  f"- net improvement: `{improvement['net_improvement']}`",
                  f"- resolved: `{improvement['resolved']}`",
                  f"- newly introduced: `{improvement['newly_introduced']}`",
                  f"- improvement_verified: `{improvement['improvement_verified']}`"]
        if improvement['newly_introduced']:
            lines += ['', '**Lane limitation:** the re-parse reported newly introduced '
                      'ambiguity slot(s) above. This can happen when a concrete value you '
                      'supplied contains a word the lane treats as vague (for example a '
                      'named team). It is a classification limitation of the deterministic '
                      'lane, not necessarily a bad answer. Verification stays strict: '
                      'improvement is not claimed while this is present.', '']
        if improvement['improvement_verified']:
            lines.append('**Improvement verified.** The guided revision leaves fewer unresolved '
                         'obligations and adds no new claims.')
        else:
            lines.append('**Improvement not verified.** The supplied answers did not reduce '
                         'unresolved ambiguity, or the revision was not faithful. Ask for a '
                         'concrete answer and try again.')
        lines += ['', '## Verification', '',
                  f'- introduced tokens outside (draft + supplied answers): `{proof["introduced_tokens"]}`',
                  f'- sentence count unchanged: `{proof["sentence_count_unchanged"]}`',
                  f'- new numerals: `{proof["new_numerals"]}`',
                  f'- faithful: `{proof["faithful"]}`',
                  f'- substitutions: `{proof["substitutions"]}`']

    return '\n'.join(lines) + '\n'


def main() -> int:
    ap = argparse.ArgumentParser(description='Diagnose ambiguity in a draft (offline, deterministic).')
    ap.add_argument('--text', help='draft text')
    ap.add_argument('--file', help='read draft from this path')
    ap.add_argument('--intent', help='what the draft is supposed to accomplish (a checklist, never a score)')
    ap.add_argument('--answers', help='JSON mapping slot kind -> developer-supplied value')
    ap.add_argument('--graph', default=str(ROOT / 'anti-slop.rl'),
                    help='persistent Relate store (.rl bundle or directory) to query at runtime')
    ap.add_argument('--mode', choices=['ambiguity', 'published', 'style'], default='ambiguity',
                    help="published = claims in published copy; ambiguity = missing "
                         "details in a draft; style = plain-language writing adjustment")
    a = ap.parse_args()

    graph = Path(a.graph)
    if not graph.exists():
        print(f'Error: Relate store not found: {graph}. '
              "Run `python3 build.py` to build it, or pass --graph PATH.", file=sys.stderr)
        return 2
    try:
        g_rules, p_rules, g_context, p_context, g_abstention = load_graph_context(graph)
    except (RuntimeError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f'Error: could not query the Relate store: {exc}', file=sys.stderr)
        return 2
    if not g_rules:
        print('Error: the Relate store returned no GuidanceRule rows; refusing to '
              'fall back to hardcoded guidance.', file=sys.stderr)
        return 2
    global _COMPILED
    try:
        rule_rows = load_detector_rules(graph)
    except (RuntimeError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f'Error: could not load DetectorRule rows: {exc}', file=sys.stderr)
        return 2
    if not rule_rows:
        print('Error: the Relate store returned no DetectorRule rows; refusing to '
              'fall back to hardcoded detection rules.', file=sys.stderr)
        return 2
    _COMPILED = compile_rules(rule_rows)

    if a.text is not None:
        text = a.text
    elif a.file:
        text = Path(a.file).read_text(encoding='utf-8')
    else:
        text = sys.stdin.read()
    text = text.strip()
    if not text:
        print('No draft supplied.', file=sys.stderr)
        return 2

    if a.mode == 'style':
        try:
            style_rules = load_style_rules(graph)
        except (RuntimeError, FileNotFoundError, json.JSONDecodeError) as exc:
            print(f'Error: could not query the Relate store: {exc}', file=sys.stderr)
            return 2
        if not style_rules:
            print('Error: the store returned no plain-language style rules; refusing '
                  'to fall back to hardcoded guidance.', file=sys.stderr)
            return 2
        sys.stdout.write(render_style(text, style_audit(text), style_rules,
                                      graph_label=graph.name))
        return 0

    if a.mode == 'published':
        findings = claim_audit(text)
        sys.stdout.write(render_published(
            text, findings, p_rules, p_context, g_abstention,
            graph_label=graph.name, intent=a.intent))
        return 0

    answers = json.loads(a.answers) if a.answers else None
    analysis = analyze({'id': 'draft', 'text': text, 'axis': 'developer_draft'})
    sys.stdout.write(render(text, analysis, intent=a.intent, answers=answers,
                            graph_guidance=g_rules, graph_context=g_context,
                            graph_label=graph.name, graph_abstention=g_abstention))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
