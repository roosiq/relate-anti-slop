#!/usr/bin/env python3
"""antislop — portable installer. No local references; everything from source.

Drop this single file into ANY workspace and run:

    python3 install.py

It pulls the checker from the public source repository at a pinned commit,
verifies the pull against one aggregate SHA-256, writes a self-contained folder
next to this script (default ``.antislop``), installs a couple of agent command
files, and runs a self-check.

Everything needed for install comes from source:
  * checker files  -> https://raw.githubusercontent.com/roosiq/relate-anti-slop/<REF>/
  * `relate` CLI   -> https://relatedb.ai/install.sh (official installer, see README)

There are NO hardcoded local paths in this file or in anything it writes. All
destinations are relative to the workspace, source locations are URLs, and the
one host-specific byte sequence present in upstream provenance strings is
normalized away with a same-length replacement (see normalize()).

Python 3 standard library only. Offline after install. No credentials by default.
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

SOURCE_REPO = "https://github.com/roosiq/relate-anti-slop"
REF = "5b9d1da501e70a54db116fb2991ba87c1b965b4a"
RAW_BASE = "https://raw.githubusercontent.com/roosiq/relate-anti-slop"

# The official installer and docs are the source of truth for the one external
# prerequisite (the `relate` CLI). This installer never hardcodes a home dir.
RELATE_INSTALL_CMD = "curl -sSfL https://relatedb.ai/install.sh | bash"
RELATE_DOCS_URL = "https://relatedb.ai/docs/get-started/install/"

# Integrity pin: SHA-256 over sorted (relative-path + NUL + raw file bytes) of
# the 43 upstream files at REF. Verified BEFORE normalization.
SOURCE_AGGREGATE_SHA256 = "9124c26faf34d8a664b28989c41f82720f237f390330d081036ffe79b6ca319e"

QUERY_NAMES = [
    "01-construct-method-matrix.cypher", "02-marketed-vs-measured.cypher",
    "03-competency-authorship.cypher", "04-unmeasured-constructs.cypher",
    "05-unevidenced-methods.cypher", "06-cooperation-assumptions.cypher",
    "07-evidence-chain.cypher", "08-executed-findings-by-axis.cypher",
    "09-construct-mismatch.cypher", "10-abstention-ledger.cypher",
    "11-example-abstentions.cypher", "12-non-executable-methods.cypher",
    "13-wiki-map.cypher", "14-source-provenance.cypher",
    "15-store-profile.cypher", "16-second-pass-limits.cypher",
    "17-value-created-coverage.cypher", "18-ambiguity-coverage.cypher",
    "19-runtime-guidance.cypher", "20-runtime-context.cypher",
    "21-published-copy-guidance.cypher", "22-published-copy-findings.cypher",
    "23-published-copy-context.cypher", "24-runtime-finding-to-evidence.cypher",
    "25-system-of-record-coverage.cypher", "26-abstention-integrity.cypher",
    "27-writing-style-guidance.cypher", "28-integration-overview.cypher",
    "29-detector-rules.cypher", "30-rule-gap-coverage.cypher",
    "31-identity-integrity.cypher", "32-schema-integrity.cypher",
]
FILES = [
    "UNSLOP.md", "diagnose.py", "anti-slop.rl", "LICENSE",
    "vendor/pipeline.py", "vendor/sources.py", "vendor/fixtures.json",
    "vendor/wiki-pages.json", "vendor/_hermes_home.py",
    "vendor/diagram_primitives.py", "vendor/README.md",
] + ["queries/" + n for n in QUERY_NAMES]

# Upstream provenance strings embed the original author's home directory. Those
# are inert metadata, never a runtime path, but this installer strips them anyway
# so no host-specific path survives. We match the generic POSIX home-directory
# shape rather than naming any particular user, and replace with a SAME-LENGTH
# generic token so binary structures (including the single-file .rl store) keep
# their byte lengths and stay valid.
HOME_REF = re.compile(rb"/home/[A-Za-z0-9._-]+")
GENERIC = b"/orig-host"


def _same_length(match: "re.Match[bytes]") -> bytes:
    n = len(match.group(0))
    return (GENERIC + b"_" * max(0, n - len(GENERIC)))[:n]

SAMPLE = ("Achieve up to 80% automation with AI Agents that deliver "
          "better outcomes.")


def pull(ref: str) -> dict[str, bytes]:
    base = f"{RAW_BASE}/{ref}/"
    out: dict[str, bytes] = {}
    for i, rel in enumerate(FILES, 1):
        url = base + rel
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                data = r.read()
        except (urllib.error.URLError, OSError) as e:
            raise SystemExit(f"pull failed for {rel}: {e}\nurl: {url}")
        if not data:
            raise SystemExit(f"pull returned empty content for {rel}: {url}")
        out[rel] = data
        if i % 10 == 0 or i == len(FILES):
            print(f"  pulled {i}/{len(FILES)}", flush=True)
    return out


def verify(raw: dict[str, bytes], ref: str) -> None:
    h = hashlib.sha256()
    for rel in sorted(raw):
        h.update(rel.encode() + b"\0")
        h.update(raw[rel])
    got = h.hexdigest()
    if ref == REF:
        if got != SOURCE_AGGREGATE_SHA256:
            raise SystemExit(
                "source integrity check FAILED\n"
                f"  expected {SOURCE_AGGREGATE_SHA256}\n  got      {got}\n"
                "The pinned source content changed. Refusing to install.")
        print(f"  integrity: OK (matches pinned {REF[:12]})")
    else:
        print(f"  integrity: pin skipped (custom ref {ref[:12]}); "
              f"aggregate {got[:16]}…")


def normalize(raw: dict[str, bytes]) -> dict[str, bytes]:
    changed = []
    out = {}
    for rel, data in raw.items():
        if HOME_REF.search(data):
            data = HOME_REF.sub(_same_length, data)
            changed.append(rel)
        out[rel] = data
    print(f"  normalized inert provenance strings in {len(changed)} files")
    return out


def write_files(files: dict[str, bytes], dest: Path) -> None:
    for rel, data in files.items():
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    (dest / "SOURCE.json").write_text(json.dumps({
        "source_repo": SOURCE_REPO,
        "source_ref": REF,
        "raw_base": RAW_BASE,
        "integrity": "sha256 over sorted (path + NUL + raw bytes)",
        "aggregate_sha256": SOURCE_AGGREGATE_SHA256,
        "normalization": "inert host-home provenance strings replaced "
                         "with a same-length generic token",
        "files": sorted(files),
    }, indent=1) + "\n")


def command_text(rel_dir: str) -> str:
    # No absolute paths: rel_dir is the workspace-relative path to the folder.
    return f"""# Unslop published copy (portable)

Run the local checker from this workspace. Everything is offline, deterministic,
model-free and makes no network calls.

```
cd {rel_dir}
python3 diagnose.py --mode published --text "<the copy you are about to publish>"
```

Other modes: `--mode style` for hard-to-read prose; no flag for short
action-commitment drafts (the diagnose/ask/apply/verify loop).

Read `## Published-copy claims` and `## Published-copy fixes (ranked)`, then ASK
the developer for the missing values. Never invent an owner, date, count,
referent or source. Keep the final cut with the developer.

The full portable contract is `{rel_dir}/UNSLOP.md`. The reasons behind each
suggestion are stored in the single-file Relate store `{rel_dir}/anti-slop.rl`
(read-only at runtime); a missing store is a hard error. The `relate` CLI is the
one external prerequisite — install it from source:
{RELATE_INSTALL_CMD}
Docs: {RELATE_DOCS_URL}

Not assessed / ABSTAIN: whether the text achieved anything useful, how much it
looks like AI writing, or who wrote it. This check only points at claims that
need a decision. It does not claim to improve quality or measure value created.
"""


def install_commands(workspace: Path, dest: Path) -> list[str]:
    try:
        rel_dir = os.path.relpath(dest, workspace)
    except ValueError:
        rel_dir = str(dest)
    rel_dir = rel_dir.replace(os.sep, "/")
    text = command_text(rel_dir)
    written = []
    targets = [
        workspace / ".github" / "prompts" / "unslop.prompt.md",
        workspace / ".claude" / "commands" / "unslop.md",
    ]
    for t in targets:
        t.parent.mkdir(parents=True, exist_ok=True)
        if t.exists():
            print(f"  left existing {t.relative_to(workspace)}")
            continue
        t.write_text(text)
        written.append(str(t.relative_to(workspace)))
    return written


def scan_for_local_refs(dest: Path) -> list[str]:
    hits = []
    for p in dest.rglob("*"):
        if p.is_file() and p.suffix != ".pyc":
            if HOME_REF.search(p.read_bytes()):
                hits.append(str(p.relative_to(dest)))
    return hits


def self_check(dest: Path) -> bool:
    if not shutil.which("relate"):
        print("  self-check SKIPPED: `relate` CLI not on PATH")
        return False
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        r = subprocess.run(
            [sys.executable, "diagnose.py", "--mode", "published",
             "--text", SAMPLE],
            cwd=str(dest), capture_output=True, text=True, timeout=120,
            env=env)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"  self-check FAILED to run: {e}")
        return False
    ok = r.returncode == 0 and "# Published-copy diagnosis" in r.stdout
    print(f"  self-check: {'OK' if ok else 'FAILED'} "
          f"(exit {r.returncode}, {len(r.stdout)} chars)")
    if not ok:
        print((r.stdout + r.stderr)[:800])
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", default=".antislop",
                    help="destination folder, workspace-relative (default .antislop)")
    ap.add_argument("--ref", default=REF,
                    help="source commit/tag/branch to pull (default: pinned commit)")
    ap.add_argument("--no-commands", action="store_true",
                    help="do not write agent command files into the workspace")
    ap.add_argument("--skip-pull", action="store_true",
                    help="reuse an existing destination (offline re-verify only)")
    args = ap.parse_args()

    workspace = Path.cwd()
    dest = (workspace / args.dir).resolve()

    print(f"workspace : {workspace}")
    print(f"target    : {dest.relative_to(workspace)}")
    print(f"source    : {SOURCE_REPO} @ {args.ref[:12]}")

    if not args.skip_pull:
        print("pulling from source …")
        raw = pull(args.ref)
        verify(raw, args.ref)
        files = normalize(raw)
        if dest.exists():
            shutil.rmtree(dest)
        write_files(files, dest)
    else:
        if not (dest / "diagnose.py").exists():
            raise SystemExit("--skip-pull but destination has no diagnose.py")

    hits = scan_for_local_refs(dest)
    print(f"  local-reference scan: {'CLEAN' if not hits else hits}")

    cmds = [] if args.no_commands else install_commands(workspace, dest)
    if cmds:
        print("  agent commands: " + ", ".join(cmds))

    relate = shutil.which("relate")
    if relate:
        print(f"  relate CLI: found ({relate})")
    else:
        print("  relate CLI: NOT FOUND — install from source with:\n"
              f"    {RELATE_INSTALL_CMD}\n    docs: {RELATE_DOCS_URL}")

    ok = self_check(dest)
    print("\nDone. " + ("Verified working." if ok else
                        "Installed; run the self-check after installing `relate`."))
    print(f"Try:  cd {os.path.relpath(dest, workspace).replace(os.sep, '/')} "
          "&& python3 diagnose.py --mode published --text \"...\"")
    return 0 if ok or not args.skip_pull else 1


if __name__ == "__main__":
    sys.exit(main())
