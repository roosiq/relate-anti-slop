---
name: antislop
description: Use when checking published copy for unsupported claims and slop. Bundles a full Relate graph; the agent running this skill IS the optional LLM pass.
version: 2.0.0
author: Ryan Cook
license: MIT
metadata:
  hermes:
    tags: [writing, content-quality, relate, dev-tools]
    related_skills: []
---

# anti-slop — published copy check

A single-file Relate graph is the system of record for the rules, guidance and
abstentions. The checker is deterministic and offline. **You, the agent running
this skill, are the optional LLM second pass** — no local model, no API key, no
separate endpoint. That is the whole reason this ships as a skill.

## Hard rules (never relax)

- **Never invent** an owner, date, count, referent, source or measurement. The
  tool asks; the developer answers.
- **ABSTAIN** on `value_created`, accuracy against resolved outcomes,
  authorship probability and AI-likeness. No numeric quality score exists.
- **Hash-only / no raw text in durable artifacts.** Do not persist a real
  user's draft into the judge-inspectable bundle.
- **No hardcoded local paths.** All commands are relative to this workspace.
- The graph stays read-only at runtime. A missing store is a hard error, not a
  silent fallback.
- Plain language in every user-facing surface. Explain internal names in
  ordinary words.

## Where everything is

`install.py` in this folder creates `.antislop/` with the checker
(`diagnose.py`), the single-file Relate store (`anti-slop.rl`), `queries/`,
`vendor/`, `UNSLOP.md` and `LICENSE`. Everything it needs is pulled from the
public source repo; no local machine paths are baked in. If `.antislop/` is
absent, run the installer first.

## Workflow

**1. Deterministic pass.** From the workspace root:

```
python3 .antislop/diagnose.py --mode published --text "<the copy you are about to publish>"
```

Read `## Published-copy claims` and `## Published-copy fixes (ranked)`. This
catches the fixed rule shapes: bare figures, absolute quantifiers, inflation
words, vague promises. It also tells you what it does NOT cover.

**2. YOU are the LLM second pass.** For the same copy, name the exact short
phrases a skeptical reader would still question — idioms, superlatives, bare
social-proof numbers, hype words, benefit promises with no measurement or
referent. This is your own inference, using the harness that is already running
this skill. Factual, hedged or measured prose has none: return `[]`.

For EACH phrase write ONE short, specific question asking for the missing
evidence, measurement, baseline, referent or scope. No generic "what does this
mean" question. Phrases must be exact substrings of the copy, 1–8 words, never
the whole sentence. Do not invent text that is not in the copy.

Write a JSON list to a scratch file (outside `.antislop/`):

```
[{"span": "moving the needle", "question": "Which metric changes, and by how much?"}]
```

**3. Merge.** Run again with the same `--text`:

```
python3 .antislop/diagnose.py --mode published --agent-findings <scratch.json> --text "<same copy>"
```

The checker validates every span (exact substring, no whole sentences, no bare
numerals, dedup), attaches your question, merges with the deterministic
findings, and renders one ranked list. Invalid or invented spans are dropped.

**4. Present and ask.** Show the ranked findings and ask the developer for the
missing values. Keep the final cut with the developer. Never fill in a fact.

## Headless / CI path

When no agent is in the loop, the same LLM pass can run as a clean one-shot
Hermes lane using the harness's configured provider and credentials:

```
python3 .antislop/diagnose.py --mode published --llm --text "<copy>"
```

`hermes_lane.py` launches a fresh isolated session (`--oneshot -Q
--ignore-rules -t '' --max-turns 1`): no tools, no memory, no AGENTS.md, no
prior conversation. It owns no model id, base URL or API key. It fails closed
and the checker falls back to deterministic findings with a disclosed note.

Use `--agent-findings` (step 3) when you ARE the harness. Use `--llm` only for
blind evaluation or CI. Never use both.

## Other modes

- `--mode style` flags hard-to-read prose and emits a `## Plainer version`
  built only from fixed, meaning-preserving word swaps.
- Default (no flag) is the short action-commitment draft loop: diagnose, ask,
  apply only supplied values, verify no new claims.

## Disclosures

Detection rules are hand-curated with disclosed coverage gaps. Accuracy against
human-resolved outcomes is `null / untested`; value created is an explicit
abstention. Judge verdicts in the evaluation record are model-adjudicated, not
human gold labels. This is diagnostic validation, not improvement evidence.
