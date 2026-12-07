#!/usr/bin/env python3
"""Clean Hermes harness lane for the anti-slop LLM pass.

The LLM pass runs through the USER'S AGENT HARNESS, never a local model
endpoint. Two paths use this module:

  * headless / evaluation: a fresh one-shot Hermes session
    (`--oneshot -Q --ignore-rules -t '' --max-turns 1`) using the harness's
    configured provider and credentials. No model id, base URL, or API key is
    hardcoded here -- that belongs to the user's Hermes config.
  * the installed skill: the agent running the skill performs the inference
    itself and supplies findings via `diagnose.py --agent-findings`. This
    module is not needed on that path at all.

The lane is CLEAN: a brand-new session (no --resume/--continue), no tools,
no AGENTS.md/SOUL.md/memory/preloaded-skills injection. Nothing from a prior
conversation can contaminate the answer.

No hardcoded local references: the binary is resolved from PATH, all paths
are relative or derived from the environment.
"""
from __future__ import annotations

import os
import re
import subprocess

BIN = os.environ.get('ANTISLOP_HERMES_BIN', 'hermes')
TIMEOUT = float(os.environ.get('ANTISLOP_HERMES_TIMEOUT', '180'))
SOURCE_TAG = 'antislop-llm-pass'

# Optional per-lane overrides. Empty means "use the harness's configured
# model/provider" -- which is exactly what the owner asked for.
MODEL = os.environ.get('ANTISLOP_HERMES_MODEL', '')
PROVIDER = os.environ.get('ANTISLOP_HERMES_PROVIDER', '')

_STARTUP_NOISE = re.compile(
    r'^\s*(?:hermes:\s.*|session_id:\s.*|\[.*\b(?:warning|warn)\b.*\])\s*$',
    re.I)


def build_command() -> list[str]:
    """A fresh, isolated, tool-free one-shot Hermes agent call."""
    cmd = [BIN, 'chat', '--query-file', '-', '--oneshot', '-Q',
           '--format', 'text', '--ignore-rules', '-t', '',
           '--max-turns', '1']
    if MODEL:
        cmd += ['-m', MODEL]
    if PROVIDER:
        cmd += ['--provider', PROVIDER]
    return cmd


def clean_output(raw: str) -> str:
    """Strip startup warnings and the trailing session_id line."""
    lines = []
    for line in (raw or '').splitlines():
        if _STARTUP_NOISE.match(line):
            continue
        lines.append(line)
    return '\n'.join(lines).strip()


def body_to_prompt(body: dict) -> str:
    """Flatten an OpenAI-style chat body into one stdin-safe query."""
    parts = []
    for msg in body.get('messages', []):
        role = (msg.get('role') or '').strip()
        content = (msg.get('content') or '').strip()
        if not content:
            continue
        parts.append(f'[{role.upper()}]\n{content}' if role else content)
    return '\n\n'.join(parts)


def _default_runner(cmd: list[str], input_text: str, timeout: float):
    return subprocess.run(cmd, input=input_text, capture_output=True,
                          text=True, timeout=timeout)


def call_clean(prompt: str, runner=None, timeout: float | None = None) -> str:
    """Run one clean harness call; fail closed on any error."""
    t = timeout if timeout is not None else TIMEOUT
    run = runner or _default_runner
    try:
        result = run(build_command(), prompt, t)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f'Hermes clean lane unavailable: '
                           f'{type(exc).__name__}: {exc}') from exc
    out = getattr(result, 'stdout', '') or ''
    err = getattr(result, 'stderr', '') or ''
    rc = getattr(result, 'returncode', 0)
    if rc != 0:
        raise RuntimeError(f'Hermes clean lane exit {rc}: {err.strip()[:200]}')
    cleaned = clean_output(out)
    if not cleaned:
        raise RuntimeError('Hermes clean lane returned no content')
    return cleaned


def call(body: dict, timeout: float | None = None) -> str:
    """Harness transport with the same signature the old endpoint used."""
    return call_clean(body_to_prompt(body), timeout=timeout)
