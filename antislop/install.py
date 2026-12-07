#!/usr/bin/env python3
"""Install the full anti-slop Relate DB + skill package into ANY workspace.

Two modes, both producing the SAME verified install:

  * OFFLINE (clone/copy this folder): the bundled single-file Relate store,
    queries, vendor modules, checker and SKILL.md travel with the package.
    No network.
  * FROM SOURCE (one-line curl of just this file): pull MANIFEST.json and each
    listed file from the public repo at --ref, verifying every SHA-256 before
    anything is written. No hardcoded local paths, no credentials.

The installed skill's LLM pass uses the HARNESS'S OWN AGENT CALLS:
  * primary: the agent running the skill supplies findings via
    `diagnose.py --agent-findings <json>` (no model call by the tool at all)
  * headless/CI: `diagnose.py --llm` runs a clean one-shot Hermes lane that
    uses the harness's configured provider and credentials.

Usage:
    python3 install.py [--dir DIR] [--skills-dir DIR] [--no-commands]
                       [--ref REF] [--skip-pull]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_REPO = "https://github.com/roosiq/relate-anti-slop"
RAW_BASE = os.environ.get(
    'ANTISLOP_SOURCE_BASE',
    'https://raw.githubusercontent.com/roosiq/relate-anti-slop')
DEFAULT_REF = 'main'

SKIP_SUFFIX = {'.pyc', '.pyo'}
SKIP_NAMES = {'__pycache__', 'install.py', 'README.md', 'MANIFEST.json',
              'SOURCE.json', 'AGENT.md', '.DS_Store'}
HOME_REF = re.compile(rb'/home/[A-Za-z0-9._-]+')


def local_files() -> list[Path]:
    out = []
    for p in sorted(HERE.rglob('*')):
        if not p.is_file() or p.suffix in SKIP_SUFFIX:
            continue
        if any(part in SKIP_NAMES for part in p.parts) or p.name in SKIP_NAMES:
            continue
        out.append(p)
    return out


def fetch(url: str, timeout: float = 60) -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': 'antislop-installer'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def pull_from_source(ref: str) -> dict[str, bytes]:
    """Fetch MANIFEST.json + every listed file, verify hashes, return bytes."""
    base = f'{RAW_BASE}/{ref}/antislop'
    manifest = json.loads(fetch(f'{base}/MANIFEST.json').decode())
    version = manifest.get('version')
    if version != 1:
        raise RuntimeError(f'unsupported manifest version: {version}')
    files = manifest['files']
    out = {}
    for rel in sorted(files):
        if rel.startswith('/') or '..' in Path(rel).parts:
            raise RuntimeError(f'unsafe path in manifest: {rel}')
        data = fetch(f'{base}/{rel}')
        got = hashlib.sha256(data).hexdigest()
        if got != files[rel]:
            raise RuntimeError(f'integrity mismatch for {rel}: {got} != {files[rel]}')
        out[rel] = data
    print(f'  pulled {len(out)}/{len(files)} files from source @ {ref}')
    return out


def write_files(blobs: dict[str, bytes], dest: Path) -> dict[str, str]:
    hashes = {}
    for rel, data in sorted(blobs.items()):
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        hashes[rel] = hashlib.sha256(data).hexdigest()
    return hashes


def skill_dir(args) -> Path:
    if args.skills_dir:
        return Path(args.skills_dir).expanduser()
    home = os.environ.get('HERMES_HOME')
    base = Path(home) if home else Path.home() / '.hermes'
    return base / 'skills'


def install_skill(target_skills: Path, dest: Path) -> Path:
    d = target_skills / 'antislop'
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dest / 'SKILL.md', d / 'SKILL.md')
    return d / 'SKILL.md'


def command_text(rel_dir: str) -> str:
    return f"""# Unslop published copy (portable skill package)

The full Relate graph and checker live in `{rel_dir}/`. The skill contract is
`{rel_dir}/SKILL.md` (also installed into this agent's skills directory).

Deterministic check, offline:

```
cd {rel_dir}
python3 diagnose.py --mode published --text "<copy you are about to publish>"
```

Then YOU are the LLM second pass: name exact short phrases a skeptical reader
would still question, with one claim-specific question each, write them as a
JSON list of {{"span","question"}} objects, and merge:

```
python3 diagnose.py --mode published --agent-findings <findings.json> --text "<same copy>"
```

For a headless run, `--llm` uses a clean one-shot Hermes lane with the
harness's own provider. Never use both. Ask the developer for missing values;
never invent an owner, date, count, referent or source.

Not assessed: whether the copy achieved anything useful, how AI-like it is, or
who wrote it. Accuracy and value created remain ABSTAIN.
"""


def install_commands(workspace: Path, dest: Path) -> list[str]:
    rel = os.path.relpath(dest, workspace).replace(os.sep, '/')
    text = command_text(rel)
    written = []
    for target in (workspace / '.github' / 'prompts' / 'unslop.prompt.md',
                   workspace / '.claude' / 'commands' / 'unslop.md',
                   dest / 'AGENT.md'):
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            continue
        target.write_text(text)
        written.append(str(target.relative_to(workspace)))
    return written


def self_check(dest: Path) -> bool:
    findings = dest / '_antislop_probe.json'
    findings.write_text(json.dumps([
        {'span': 'up to 80%', 'question': 'What backs this number?'},
        {'span': 'never in this copy', 'question': 'Where did this come from?'},
    ]))
    try:
        r = subprocess.run(
            [sys.executable, 'diagnose.py', '--mode', 'published',
             '--agent-findings', str(findings), '--text',
             'Achieve up to 80% automation with AI Agents.'],
            cwd=str(dest), capture_output=True, text=True, timeout=120,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        ok = (r.returncode == 0 and 'up to 80%' in r.stdout
              and 'never in this copy' not in r.stdout)
        print(f"  self-check: {'OK' if ok else 'FAILED'} (exit {r.returncode})")
        return ok
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f'  self-check FAILED to run: {e}')
        return False
    finally:
        findings.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dir', default='.antislop',
                    help='checker folder, workspace-relative (default .antislop)')
    ap.add_argument('--skills-dir', default=None,
                    help="agent skills dir (default $HERMES_HOME/skills or ~/.hermes/skills)")
    ap.add_argument('--no-commands', action='store_true',
                    help='do not write agent command files')
    ap.add_argument('--ref', default=DEFAULT_REF,
                    help='source commit/tag/branch when pulling (default main)')
    ap.add_argument('--skip-pull', action='store_true',
                    help='re-verify an existing folder, do not rewrite files')
    args = ap.parse_args()

    workspace = Path.cwd()
    dest = (workspace / args.dir).resolve()
    print(f'workspace : {workspace}')
    print(f'target    : {dest.relative_to(workspace)}')

    offline = (HERE / 'anti-slop.rl').exists()
    mode = 'offline bundle' if offline else f'from source @ {args.ref}'
    print(f'mode      : {mode}')

    if not args.skip_pull:
        try:
            if offline:
                blobs = {str(p.relative_to(HERE)): p.read_bytes()
                         for p in local_files()}
            else:
                blobs = pull_from_source(args.ref)
        except (OSError, urllib.error.URLError, ValueError, KeyError,
                json.JSONDecodeError, RuntimeError) as exc:
            print(f'Error: could not obtain package files: {exc}', file=sys.stderr)
            return 1

        dirty = sorted(rel for rel, data in blobs.items() if HOME_REF.search(data))
        print(f"  local-reference scan: {'CLEAN' if not dirty else dirty}")
        if dirty:
            print('Refusing to install files containing hardcoded local paths.')
            return 1

        if dest.exists():
            shutil.rmtree(dest)
        hashes = write_files(blobs, dest)
        (dest / 'SOURCE.json').write_text(json.dumps({
            'source_repo': SOURCE_REPO,
            'install': mode,
            'ref': args.ref if not offline else None,
            'files': sorted(hashes),
            'sha256': hashes,
        }, indent=1) + '\n')
        print(f'  installed {len(blobs)} files into {dest.relative_to(workspace)}')

    skill = install_skill(skill_dir(args), dest)
    print(f'  skill: {skill}')
    if not args.no_commands:
        cmds = install_commands(workspace, dest)
        if cmds:
            print('  agent commands: ' + ', '.join(cmds))

    installed = [p for p in dest.rglob('*') if p.is_file() and p.suffix != '.pyc']
    hits = [str(p.relative_to(dest)) for p in installed
            if HOME_REF.search(p.read_bytes())]
    print(f"  post-install scan: {'CLEAN' if not hits else hits}")
    if hits:
        return 1

    ok = self_check(dest)
    print('\nDone. ' + ('Verified working.' if ok else 'Self-check failed.'))
    print("Next: read SKILL.md in your agent's skills dir, then run "
          f"`cd {os.path.relpath(dest, workspace).replace(os.sep, '/')} && "
          'python3 diagnose.py --mode published --text "..."`.')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
