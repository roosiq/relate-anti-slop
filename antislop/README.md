# antislop — a drop-in content-quality check for any workspace

One file (`install.py`) adds an offline, deterministic checker to any repository.
It pulls everything it needs **from source**, writes no hardcoded local paths,
and needs no credentials by default.

> Honest scope: this points at claims that need a decision and asks for the
> evidence. It does not classify authorship, does not emit a style score, and
> explicitly **ABSTAINS** on `value_created` / measured improvement. "Helps you
> decide what to fix" is the claim; "improves quality" is not measured.

## Add it to a workspace

```bash
curl -sSfL -o install.py https://raw.githubusercontent.com/roosiq/relate-anti-slop/main/antislop/install.py
python3 install.py
```

Or copy `install.py` in by hand. It creates:

- `.antislop/` — the checker (`diagnose.py`), the single-file Relate store
  (`anti-slop.rl`), `vendor/`, `queries/`, `UNSLOP.md`, `LICENSE`, and
  `SOURCE.json` (source URL, pinned commit, integrity hash).
- `.github/prompts/unslop.prompt.md` and `.claude/commands/unslop.md` — agent
  commands that tell Copilot / Claude Code how to run it (relative paths only).

Options: `--dir DIR`, `--ref REF` (source commit/tag/branch), `--no-commands`,
`--skip-pull` (offline re-verify of an existing folder).

## Use it

```bash
cd .antislop
python3 diagnose.py --mode published --text "<copy you are about to publish>"
```

Three modes: `published` (unsupported claims / inflated words), `style`
(hard-to-read prose), default (short action-commitment drafts with an
ask/apply/verify loop). The tool is offline, deterministic, model-free, makes
no network calls, writes no files, and queries the bundled store read-only.
A missing store is a hard error, not a silent fallback.

## Where everything comes from

| What | Source |
|---|---|
| Checker files (43) | `https://github.com/roosiq/relate-anti-slop`, pinned commit `5b9d1da501e70a54db116fb2991ba87c1b965b4a` via `raw.githubusercontent.com` |
| Integrity | one aggregate SHA-256 over sorted `(path + NUL + raw bytes)`, verified before anything is written; a mismatch refuses to install |
| `relate` CLI (one prerequisite) | official installer `https://relatedb.ai/install.sh` (signature-checked); docs `https://relatedb.ai/docs/get-started/install/` |

**No hardcoded local references.** Every destination is workspace-relative;
all source locations are URLs. Upstream provenance strings contain a handful of
inert absolute home-directory paths (in comments, JSON metadata and one hashed
path inside the store). They are never runtime paths — the checker runs fine from
a foreign workspace — but the installer still strips them with a **same-length**
byte replacement (`/orig-host`), so the single-file `.rl` bundle keeps its
lengths and stays valid. The installer verifies this with a post-install scan.

The installer does not install the `relate` CLI automatically (running a
remote installer without consent is a bad default). If `relate` is missing it
prints the official command and skips the self-check; install it and re-run
with `--skip-pull`.

## Verify

```bash
python3 install.py --skip-pull      # re-scan + self-check, no network
```

The self-check runs `diagnose.py --mode published` on a sample and requires the
`## Published-copy claims` output. A real run from a clean foreign workspace
produced: `integrity OK`, `normalized inert provenance strings in 5 files`,
`local-reference scan: CLEAN`, `self-check: OK`.

## Disclosures / limits

- Detection rules are hand-curated lexicons with disclosed coverage gaps; they
  are not a learned or validated detector. Accuracy against human-resolved
  outcomes is `null / untested`.
- Accuracy and value created remain ABSTAIN. No numeric accuracy claim is made.
- The optional 5-independent-model slop panel is **not** part of this drop-in:
  it needs a paid API key, so it stays opt-in and fails closed. Under the
  hackathon rules a judge would supply their own key.
- Upstream project is MIT licensed (`LICENSE` is pulled from source).
